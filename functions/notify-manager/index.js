// Maister — пуш менеджерам, коли з'являється нова заявка (orders/*) або відгук (reviews/*).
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

functions.cloudEvent("notifyManager", async ev => {
  // subject: "documents/orders/<id>" або "documents/reviews/<id>"
  const path = String(ev.subject || "").replace(/^documents\//, "");
  const [col, id] = path.split("/");
  if (!id || !["orders", "reviews"].includes(col)) return;
  const snap = await db.doc(path).get();
  if (!snap.exists) return;
  const d = snap.data();

  let title, body;
  if (col === "orders") {
    title = kindOf(d);
    const fake = /^ПІДРОБКА|^СИНХРОНІЗАЦІЯ/.test(d.hybrid || "");
    body = [d.name, d.phone, fake ? "" : d.hybrid, d.qty ? d.qty + " п. о." : "", d.obl].filter(Boolean).join(" · ");
  } else {
    title = "Новий відгук";
    body = [d.name, d.hybrid, "★".repeat(d.rating || 0)].filter(Boolean).join(" · ");
  }

  // токени всіх менеджерів
  const mgrs = await db.collection("managers").get();
  const owner = new Map(); // token -> uid
  for (const m of mgrs.docs) {
    const u = await db.doc("users/" + m.id).get();
    const x = u.exists ? u.data() : {};
    for (const t of [...(x.mgrPush || []), ...(x.push || [])]) if (t) owner.set(t, m.id);
  }
  const tokens = [...owner.keys()];
  if (!tokens.length) { console.log("Немає токенів менеджерів"); return; }

  const tag = col + "-" + id;
  const res = await admin.messaging().sendEachForMulticast({
    tokens,
    notification: { title, body },
    data: { kind: "mgr", link: "#orders" },
    android: { priority: "high" },
    webpush: {
      headers: { Urgency: "high" },
      notification: { tag, renotify: true, requireInteraction: true, icon: APP + "icon-192.png", badge: APP + "icon-192.png", vibrate: [200, 100, 200] },
      fcmOptions: { link: APP + "#orders" }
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
});
