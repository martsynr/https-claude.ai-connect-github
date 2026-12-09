# Короткий опис (праворуч від фото, над кнопкою «Купити в 1 клік»).
# Запуск: python3 short.py epos-short.html
import sys, re, os

OUT = sys.argv[1]
ICDIR = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'icons')
G = '#0b3b29'; G2 = '#14513a'; LI = '#c4d40f'; Y = '#f2c200'; R = '#e30613'; T = '#1d2b22'
HF = "font-family:'Arial Black','Montserrat',Arial,sans-serif;font-weight:900;font-style:italic"

SPRITE = {}
def icon(name, h=22, color=G):
    if name not in SPRITE:
        s = open(os.path.join(ICDIR, name + '.svg')).read()
        frule = {}
        m = re.search(r'<style>(.*?)</style>', s, re.S)
        if m:
            for sel, body in re.findall(r'([^{}]+)\{([^}]*)\}', m.group(1)):
                if 'fill-rule' in body:
                    for c in sel.split(','):
                        frule[c.strip().lstrip('.')] = True
        s = re.sub(r'<\?xml.*?\?>', '', s, flags=re.S)
        s = re.sub(r'<defs>.*?</defs>', '', s, flags=re.S)
        s = re.sub(r'\sclass="([^"]*)"', lambda mm: ' fill="currentColor"' + (' fill-rule="evenodd"' if frule.get(mm.group(1)) else ''), s)
        s = re.sub(r'\s(id|data-name)="[^"]*"', '', s)
        s = re.sub(r'>\s+<', '><', s).strip()
        vb = re.search(r'viewBox="([^"]+)"', s).group(1)
        SPRITE[name] = (vb, s[s.index('>') + 1:s.rindex('</svg>')])
    vb = SPRITE[name][0]
    return (f'<svg aria-hidden="true" viewBox="{vb}" style="height:{h}px;width:auto;color:{color};display:block">'
            f'<use href="#ms-{name}"/></svg>')

def pill(t, bg, fg):
    return (f'<span style="display:inline-block;background:{bg};color:{fg};font-size:12px;font-weight:700;letter-spacing:1px;'
            f'text-transform:uppercase;border-radius:12px;padding:4px 12px;margin:0 6px 6px 0">{t}</span>')

def fact(ic, big, small):
    return (f'<div style="display:flex;align-items:center;gap:12px;padding:9px 0;border-bottom:1px solid #e6ece2">'
            f'<div style="flex:0 0 40px;width:40px;height:40px;border-radius:50%;overflow:hidden;background:{G};display:flex;align-items:center;'
            f'justify-content:center">{icon(ic, 14 if ic == 'vrozhainist' else 22, LI)}</div>'
            f'<div style="line-height:1.25"><div style="{HF};color:{G};font-size:17px">{big}</div>'
            f'<div style="font-size:13px;color:#555">{small}</div></div></div>')

body = (
    '<div style="margin:4px 0 14px">'
    + pill('Новинка', LI, G) + pill('ФАО 210', Y, '#111') + pill('Середньоранній', '#eef2ea', G) +
    '</div>'
    + fact('vrozhainist', '14,1 т/га', 'потенціал урожайності')
    + fact('kholod', 'від +8 °C', 'насіння проростає в холодний ґрунт')
    + fact('sazhka', 'Максимальна стійкість', 'до вилягання, пухирчастої та летючої сажки')
    + fact('pin', 'Лісостеп і Полісся', 'рекомендовані зони вирощування')
    + f'<div style="margin:16px 0 6px"><a href="tel:0800302215" style="display:inline-block;background:{Y};color:{G};{HF};'
      f'font-size:19px;padding:10px 20px;border-radius:26px;text-decoration:none">☎ 0 800 30-22-15</a></div>'
      f'<div style="font-size:13px;color:#555;margin-bottom:14px">безкоштовно по Україні · агроном підбере гібрид під ваше поле · '
      f'<a href="#tab-description" style="color:{G2};font-weight:700">усі характеристики ↓</a></div>'
)
sprite = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
          + ''.join(f'<symbol id="ms-{k}" viewBox="{vb}">{inner}</symbol>' for k, (vb, inner) in SPRITE.items()) + '</svg>')
open(OUT, 'w').write(sprite + '<div class="mais-short">' + body + '</div>\n')
