"""Builds a storyboard sheet: 8 vertical panels (540x960) in a 4x2 grid with a header and captions."""
from PIL import Image, ImageDraw, ImageFont
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PW, PH = 540, 960
BEATS = [
    ("0:00", "Наскільки згубні для рослин кукурудзи заморозки?", "Хук: морозне поле, питання"),
    ("0:03", "Нетривалі заморозки від 0 до −1 °C…", "Термометр опускається до −1"),
    ("0:07", "…пошкоджують кінчики листків або ділянки на згині; білясте забарвлення", "Білі кінчики й плями на згині"),
    ("0:16", "…однак упродовж короткого часу листя відновлюється", "Сонце, іній тане, листя зеленіє"),
    ("0:20", "Весняні заморозки до −2–3 °C… можуть знищити надземну частину", "Сходи замерзають і падають"),
    ("0:27", "…якщо точка росту нижче поверхні ґрунту у вологому шарі (до 5 листків) — відростають за тиждень", "Точка росту під ґрунтом → відростання"),
    ("0:37", "Якщо конус наростання вище ґрунту або в сухому шарі — сходи гинуть", "Над ґрунтом / сухий шар → загибель"),
    ("0:45", "Ріст сповільнюється: вегетація +2–3 тижні, врожай −10–20 %", "Наслідки: +2–3 тижні, −10–20 %"),
]
def sheet(panels, title, subtitle, out, bg=(18, 20, 26), fg=(236, 236, 240), acc=(255, 200, 80)):
    cols, rows, gap, capH, headH = 4, 2, 28, 150, 130
    Wt = cols * PW + (cols + 1) * gap; Ht = headH + rows * (PH + capH + gap) + gap
    im = Image.new("RGB", (Wt, Ht), bg); d = ImageDraw.Draw(im)
    d.text((gap, 26), title, font=ImageFont.truetype(FB, 52), fill=acc)
    d.text((gap, 88), subtitle, font=ImageFont.truetype(FR, 26), fill=fg)
    f1, f2, f3 = ImageFont.truetype(FB, 26), ImageFont.truetype(FB, 22), ImageFont.truetype(FR, 20)
    for i, p in enumerate(panels):
        x = gap + (i % cols) * (PW + gap); y = headH + (i // cols) * (PH + capH + gap)
        im.paste(p.convert("RGB").resize((PW, PH)), (x, y))
        tc, line, what = BEATS[i]
        d.text((x, y + PH + 10), f"{i + 1}  ·  {tc}", font=f1, fill=acc)
        d.text((x, y + PH + 44), what, font=f2, fill=fg)
        words, ln, ly = line.split(), "", y + PH + 76
        for w in words:
            if d.textlength(ln + " " + w, font=f3) > PW - 4: d.text((x, ly), ln, font=f3, fill=(170, 172, 182)); ly += 25; ln = w
            else: ln = (ln + " " + w).strip()
        d.text((x, ly), ln, font=f3, fill=(170, 172, 182))
    im.save(out, optimize=True); print("wrote", out)
