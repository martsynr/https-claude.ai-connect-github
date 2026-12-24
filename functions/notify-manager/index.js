// Maister — пуш менеджерам, коли з'являється нова заявка (orders/*), відгук (reviews/*) або повідомлення клієнта в переписці,
// і пуш клієнту, коли менеджер відповів у переписці (threads/*/msgs/*).
// Хмарна функція (Cloud Run functions, Node 20+), тригер Firestore «document created».
// Точка входу: notifyManager. Токени: users/{uid}.mgrPush (і .push) для кожного managers/{uid}.
const functions = require("@google-cloud/functions-framework");
const admin = require("firebase-admin");
admin.initializeApp();
const db = admin.firestore();
const APP = "https://maister.mais-seeds.com/";

const kindOf = d => {
  const h = d.hybrid || "";
  if (/^ПІДРОБКА/.test(h)) return "Повідомлення про підробку";
  if (/^СИНХРОНІЗАЦІЯ/.test(h)) return "Запит синхронізації покупок";
  if (d.photos && !d.qty) return "Фото від клієнта";
  return "Нова заявка";
};

async function mgrTokens() {
  const mgrs = await db.collection("managers").get();
  const owner = new Map(); // token -> uid
  for (const m of mgrs.docs) {
    const u = await db.doc("users/" + m.id).get();
    const x = u.exists ? u.data() : {};
    for (const t of [...(x.mgrPush || []), ...(x.push || [])]) if (t) owner.set(t, m.id);
  }
  return owner;
}

async function userTokens(uid) {
  const owner = new Map();
  const u = await db.doc("users/" + uid).get();
  for (const t of (u.exists && u.data().push) || []) if (t) owner.set(t, uid);
  return owner;
}

async function send(owner, { title, body, tag, link, kind }) {
  const tokens = [...owner.keys()];
  if (!tokens.length) { console.log(tag + ": немає токенів"); return; }
  const res = await admin.messaging().sendEachForMulticast({
    tokens,
    notification: { title, body },
    data: { kind, link },
    android: { priority: "high" },
    webpush: {
      headers: { Urgency: "high" },
      notification: { tag, renotify: true, requireInteraction: kind === "mgr", icon: APP + "icon-192.png", badge: APP + "icon-192.png", vibrate: [200, 100, 200] },
      fcmOptions: { link: APP + link }
    }
  });
  // прибрати недійсні токени
  const bad = [];
  res.responses.forEach((r, i) => {
    const c = r.error && r.error.code;
    if (c === "messaging/registration-token-not-registered" || c === "messaging/invalid-registration-token") bad.push(tokens[i]);
  });
  await Promise.all(bad.map(t => db.doc("users/" + owner.get(t)).update({
    mgrPush: admin.firestore.FieldValue.arrayRemove(t),
    push: admin.firestore.FieldValue.arrayRemove(t)
  }).catch(() => {})));
  console.log(`${tag}: надіслано ${res.successCount}/${tokens.length}, видалено ${bad.length}`);
}

// Розсилка всім токенам із pushTokens/* (id документа — токен), пачками по 500.
async function broadcast(ref, d) {
  const ids = (await db.collection("pushTokens").select().get()).docs.map(x => x.id);
  const link = /^#[a-z]+$/.test(d.link || "") ? d.link : "#home";
  const img = /^https:\/\//.test(d.img || "") ? d.img : undefined;
  let sent = 0, fail = 0, removed = 0;
  for (let i = 0; i < ids.length; i += 500) {
    const tokens = ids.slice(i, i + 500);
    const res = await admin.messaging().sendEachForMulticast({
      tokens,
      notification: { title: d.title, body: d.body || "", ...(img ? { imageUrl: img } : {}) },
      data: { kind: "news", link },
      webpush: { notification: { icon: APP + "icon-192.png", badge: APP + "icon-192.png", ...(img ? { image: img } : {}) }, fcmOptions: { link: APP + link } }
    });
    sent += res.successCount; fail += res.failureCount;
    await Promise.all(res.responses.map((r, k) => {
      const c = r.error && r.error.code;
      if (c === "messaging/registration-token-not-registered" || c === "messaging/invalid-registration-token") { removed++; return db.doc("pushTokens/" + tokens[k]).delete().catch(() => {}); }
    }));
  }
  await ref.update({ done: true, sent, fail, removed, total: ids.length });
  console.log(`broadcast ${ref.id}: ${sent}/${ids.length}, видалено ${removed}`);
}

functions.cloudEvent("notifyManager", async ev => {
  // subject: "documents/orders/<id>", "documents/reviews/<id>", "documents/broadcasts/<id>" або "documents/threads/<id>/msgs/<mid>"
  const path = String(ev.subject || "").replace(/^documents\//, "");
  const [col, id, sub] = path.split("/");
  if (!id) return;
  const snap = await db.doc(path).get();
  if (!snap.exists) return;
  const d = snap.data();

  if (col === "threads" && sub === "msgs") {
    const th = await db.doc("threads/" + id).get();
    if (!th.exists) return;
    const t = th.data(), text = String(d.t || "").slice(0, 180);
    if (d.by === "m") {
      await send(await userTokens(t.uid), { title: "Відповідь менеджера" + (t.hybrid ? " · " + t.hybrid : ""), body: text, tag: "chat-" + id, link: "#msg-" + id, kind: "chat" });
    } else {
      await send(await mgrTokens(), { title: "Повідомлення від клієнта", body: (t.name ? t.name + ": " : "") + text, tag: "chat-" + id, link: "#orders", kind: "mgr" });
    }
    return;
  }
  if (col === "broadcasts") { await broadcast(snap.ref, d); return; }
  if (!["orders", "reviews"].includes(col)) return;

  let title, body;
  if (col === "orders") {
    title = kindOf(d);
    const fake = /^ПІДРОБКА|^СИНХРОНІЗАЦІЯ/.test(d.hybrid || "");
    body = [d.name, d.phone, fake ? "" : d.hybrid, d.qty ? d.qty + " п. о." : "", d.obl].filter(Boolean).join(" · ");
  } else {
    title = "Новий відгук";
    body = [d.name, d.hybrid, "★".repeat(d.rating || 0)].filter(Boolean).join(" · ");
  }
  await send(await mgrTokens(), { title, body, tag: col + "-" + id, link: "#orders", kind: "mgr" });
});
