# Генератор опису товару у фірмовому стилі «Маїс».
# Запуск: python3 generate.py description.html  (іконки беруться з ./icons/)
import sys, re, os

OUT = sys.argv[1]
ICDIR = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'icons')

# ---------- Кольори та шрифт бренду ----------
G = '#0b3b29'; G2 = '#14513a'; LI = '#c4d40f'; Y = '#f2c200'; R = '#e30613'; T = '#1d2b22'
GREY = '#d6d9d4'
HF = "font-family:'Arial Black','Montserrat',Arial,sans-serif;font-weight:900;font-style:italic"

# ---------- Іконки: усі зберігаються один раз (SVG-спрайт) ----------
SPRITE = {}

def _parse_svg(name, keep=False):
    f = os.path.join(ICDIR, name + '.svg')
    s = open(f).read()
    rules = {}
    m = re.search(r'<style>(.*?)</style>', s, re.S)
    if m:
        for sel, body in re.findall(r'([^{}]+)\{([^}]*)\}', m.group(1)):
            props = dict((k.strip(), v.strip()) for k, v in (x.split(':', 1) for x in body.split(';') if ':' in x))
            for c in sel.split(','):
                rules.setdefault(c.strip().lstrip('.'), {}).update(props)
    s = re.sub(r'<\?xml.*?\?>', '', s, flags=re.S)
    s = re.sub(r'<defs>.*?</defs>', '', s, flags=re.S)
    def cls(mm):
        out = ''
        for c in mm.group(1).split():
            pr = rules.get(c, {})
            fill = pr.get('fill', 'currentColor') if keep else 'currentColor'
            out = f' fill="{fill}"' + (f' fill-rule="{pr["fill-rule"]}"' if 'fill-rule' in pr else '')
        return out
    s = re.sub(r'\sclass="([^"]*)"', cls, s)
    s = re.sub(r'\s(id|data-name)="[^"]*"', '', s)
    s = re.sub(r'>\s+<', '><', s).strip()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    inner = s[s.index('>') + 1:s.rindex('</svg>')]
    # багато дрібних контурів одного кольору -> один контур
    if len(inner) > 8000:
        ps = re.findall(r'<path((?:\s(?:fill|fill-rule)="[^"]*")*)\sd="([^"]+)"/>', inner)
        groups = {}
        for a, d in ps:
            groups.setdefault(a, []).append(d)
        inner = ''.join(f'<path{a} d="{"".join(ds)}"/>' for a, ds in groups.items())
    return vb, inner

def icon(name, h=24, color='currentColor', mr=8, keep=False, style=''):
    key = name + ('-c' if keep else '')
    if key not in SPRITE:
        SPRITE[key] = _parse_svg(name, keep)
    vb = SPRITE[key][0]
    return (f'<svg aria-hidden="true" viewBox="{vb}" style="height:{h}px;width:auto;vertical-align:middle;'
            f'margin-right:{mr}px;color:{color};{style}"><use href="#mi-{key}"/></svg>')

# Комбайн у кукурудзі: комбайн = currentColor, кукурудза помаранчева
def _harvest_symbol():
    src = open(os.path.join(ICDIR, 'vrozhainist_kukurudza.svg')).read()
    paths = re.findall(r'<path class="(cls-\d)" d="([^"]+)"/>', src)
    r1 = lambda d: re.sub(r'(\d*\.\d)\d+', r'\1', d)
    g = r1(''.join(d for c, d in paths if c == 'cls-2'))
    o = r1(''.join(d for c, d in paths if c == 'cls-1'))
    return '0 0 64.47 22.79', f'<path fill="currentColor" d="{g}"/><path fill="#f39200" d="{o}"/>'

def harvest(h, color):
    if 'harvest' not in SPRITE:
        SPRITE['harvest'] = _harvest_symbol()
    return (f'<svg aria-hidden="true" viewBox="0 0 64.47 22.79" style="height:{h}px;width:auto;color:{color};'
            f'vertical-align:middle"><use href="#mi-harvest"/></svg>')

# Карта зон: кожна зона фарбується CSS-змінною; без змінних уся карта = currentColor (іконка)
ZONE_VAR = {'cls-4': '--zp', 'cls-3': '--zl', 'cls-2': '--zsn', 'cls-1': '--zss', 'cls-5': '--zk'}
def _map_symbol():
    src = open(os.path.join(ICDIR, 'zony.svg')).read()
    out = []
    for tag, a in re.findall(r'<(path|polygon)([^>]*)/>', src):
        c = re.search(r'class="([^"]*)"', a).group(1)
        geo = re.search(r'\s(d|points)="([^"]*)"', a)
        out.append(f'<{tag} style="fill:var({ZONE_VAR[c]},currentColor);stroke:var(--mst,none)" '
                   f'{geo.group(1)}="{geo.group(2)}"/>')
    return '0 0 124.48 83.84', ''.join(out)

def ukr_map(style, aria=''):
    if 'map' not in SPRITE:
        SPRITE['map'] = _map_symbol()
    a = f'role="img" aria-label="{aria}"' if aria else 'aria-hidden="true"'
    return (f'<svg {a} viewBox="0 0 124.48 83.84" stroke-width=".22" stroke-linejoin="round" '
            f'style="{style}"><use href="#mi-map"/></svg>')

# ---------- Будівельні блоки ----------
row = lambda items, gap=12: f'<div style="display:flex;flex-wrap:wrap;gap:{gap}px">' + ''.join(items) + '</div>'
line_top = f'<div style="height:6px;background:{LI};margin-right:90px;border-radius:0 3px 3px 0"></div>'
def line_bottom():
    return (f'<div style="display:flex;align-items:center;margin-top:18px"><span style="width:50px;height:6px;background:{R}"></span>'
            f'<span style="flex:1;height:6px;background:{LI}"></span><span style="width:22px;height:22px;border-radius:50%;'
            f'background:{Y};margin-left:-4px"></span><span style="width:25%"></span></div>')
circle = f'<div style="position:absolute;top:-60px;right:-60px;width:150px;height:150px;border-radius:50%;background:{Y}"></div>'
def panel(inner, pad='22px 22px 24px'):
    return (f'<div style="position:relative;overflow:hidden;background:{G};color:#fff;border-radius:18px;margin:20px 0 28px">'
            f'{circle}{line_top}<div style="position:relative;padding:{pad}">{inner}</div></div>')

def h3(t, ic=''):
    """Заголовок: червона смуга під першим словом, салатова — під рештою, жовте коло в кінці."""
    words = t.split(' ', 1)
    first, rest = words[0], (words[1] if len(words) > 1 else '')
    u = 'display:inline-block;vertical-align:bottom;padding-bottom:6px;border-bottom:5px solid'
    ic_html = f'<span style="display:inline-block;vertical-align:bottom;margin:0 10px 10px 0;line-height:0">{icon(ic, 28, G, 0)}</span>' if ic else ''
    tail = (f'<span style="{u} {LI};padding-left:.3em">{rest}</span>' if rest
            else f'<span style="{u} {LI};width:50px">&nbsp;</span>')
    return (f'<h3 style="{HF};color:{G};font-size:24px;line-height:1.3;margin:34px 0 18px">{ic_html}'
            f'<span style="{u} {R}">{first}</span>{tail}'
            f'<span style="display:inline-block;vertical-align:bottom;width:13px;height:13px;border-radius:50%;background:{Y};'
            f'margin:0 0 -4px -3px"></span></h3>')

# ---------- 2. Зелений банер ----------
def stat(inner, label, bg='transparent', fg=Y, lc='#dfe9e2', border='2px solid rgba(255,255,255,.25)'):
    return (f'<div style="flex:1 1 150px;background:{bg};border:{border};border-radius:14px;padding:12px 10px;text-align:center;'
            f'display:flex;flex-direction:column;justify-content:center">'
            f'<div style="{HF};font-size:clamp(24px,6vw,30px);color:{fg};line-height:1.1;white-space:nowrap">{inner}</div>'
            f'<div style="font-size:13px;color:{lc};margin-top:4px">{label}</div></div>')

B = []
COB = 'https://mais-seeds.com/wp-content/uploads/2026/03/ДМС-Епос.png'
cob = (f'<div style="flex:0 1 210px;margin:0 auto;max-width:210px">'
       f'<img src="{COB}" alt="Качан гібрида кукурудзи ДМС Епос" width="360" height="403" '
       f'style="display:block;width:100%;height:auto;border:5px solid #fff;border-radius:46% 54% 50% 14% / 40% 46% 54% 16%;'
       f'box-shadow:0 6px 18px rgba(0,0,0,.25)" /></div>')
hero_text = (f'<div style="flex:1 1 280px">'
        f'<div style="font-size:14px;letter-spacing:2px;text-transform:uppercase;color:{LI};font-weight:700;padding-right:60px">'
        f'Новинка · середньоранній гібрид</div>'
        f'<h2 style="{HF};color:#fff;font-size:clamp(34px,9vw,44px);line-height:1.05;margin:6px 0 10px">ДМС Епос</h2>'
        f'<p style="color:#e8f0ea;font-size:16px;margin:0">Холодостійкий гібрид кукурудзи для раннього '
        f'посіву в Лісостепу та Поліссі. Насіння проростає вже за +8–10 °C, міцне стебло й максимальна стійкість до сажки '
        f'зберігають урожай до збирання.</p></div>')
hero = (f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:18px 24px;margin-bottom:20px">{hero_text}{cob}</div>'
        + row([
            stat('210', 'ФАО', bg=Y, fg='#111', lc='#222', border=f'2px solid {Y}'),
            stat(f'{harvest(30, LI)}<span style="margin-left:8px;vertical-align:middle">14,1<span style="font-size:14px"> т/га</span></span>',
                 'потенціал урожайності'),
            stat('3 400 ₴', 'ціна'),
        ]) + line_bottom())
B.append(panel(hero))

# ---------- 3. Вступ ----------
B.append('<p><strong>ДМС Епос</strong> — новий середньоранній гібрид кукурудзи селекції компанії «Маїс». Його головна сила — '
         'стартова холодостійкість: сівбу можна починати в ранні строки й не втрачати вологу.</p>')

# ---------- 4. Кому підходить ----------
B.append(h3('Кому підходить'))
def who(ic_html, t, d):
    return (f'<div style="flex:1 1 160px;background:#f3f6ee;border-radius:16px 40px 16px 16px;padding:16px;border-top:5px solid {LI}">'
            f'<div style="width:46px;height:46px;border-radius:50%;background:{G};display:flex;align-items:center;justify-content:center">{ic_html}</div>'
            f'<div style="{HF};color:{G};font-size:17px;margin:10px 0 4px">{t}</div><div style="font-size:14px;color:#444">{d}</div></div>')
B.append(row([
    who(ukr_map(f'width:34px;height:auto;color:{LI}'), 'Лісостеп і Полісся', 'Найкращі результати там, де весна холодна й нестабільна.'),
    who(icon('startovyi_rist', 26, LI, 0), 'Ранній посів', 'Сходи не бояться холоду — сійте раніше й зберігайте вологу.'),
    who(icon('groshi', 28, LI, 0), 'Менше витрат на сушіння', 'Тип рослини «сухий лист» швидко віддає вологу.'),
]))

# ---------- 5. Стійкість ----------
B.append(h3('Стійкість'))
def bar(name, n, lbl, ic):
    seg = ''.join(f'<span style="display:inline-block;width:18%;height:12px;margin-right:2%;border-radius:6px;'
                  f'background:{Y if k < n else "#dfe6d9"}"></span>' for k in range(5))
    return (f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;padding:9px 0;border-bottom:1px solid #e6ece2">'
            f'<div style="flex:0 0 240px;font-size:15px;color:{T};display:flex;align-items:center">'
            f'<span style="display:inline-block;width:32px;flex:0 0 32px;line-height:0">{icon(ic, 22, G, 0)}</span>{name}</div>'
            f'<div style="flex:1 1 160px;line-height:0">{seg}</div>'
            f'<div style="flex:0 0 100px;font-size:13px;font-weight:700;color:{G2}">{lbl}</div></div>')
B.append('<div>' + ''.join([
    bar('Холодостійкість', 5, 'Максимальна', 'kholod'),
    bar('Вилягання', 5, 'Максимальна', 'vyliahannia'),
    bar('Пухирчаста сажка', 5, 'Максимальна', 'sazhka'),
    bar('Летюча сажка', 5, 'Максимальна', 'pylna_sazhka'),
    bar('Посуха', 4, 'Висока', 'posukha'),
    bar('Спека', 4, 'Висока', 'speka'),
    bar('Кукурудзяний метелик', 4, 'Висока', 'metelyk'),
]) + '</div>')

# ---------- 6. Зони ----------
B.append(h3('Вегетація та густота за зонами'))
def zone(n, v, g, rec):
    bg, fc, nc, sub = (G, '#fff', Y, '#cfdcd3') if rec else ('#f1f2f0', '#6b6f6a', '#6b6f6a', '#8a8e89')
    pill = 'display:inline-block;font-size:12px;font-weight:700;border-radius:10px;padding:2px 10px;margin-bottom:6px'
    badge = (f'<div style="{pill};background:{LI};color:{G}">рекомендовано</div>' if rec
             else f'<div style="{pill};background:{GREY};color:#555">не рекомендовано</div>')
    return (f'<div style="flex:1 1 150px;background:{bg};border:2px solid {G if rec else GREY};border-radius:16px 40px 16px 16px;'
            f'padding:14px;text-align:center">{badge}<div style="{HF};font-size:22px;color:{fc}">{n}</div>'
            f'<div style="margin-top:8px;font-size:13px;color:{sub}">Вегетація</div><div style="{HF};font-size:22px;color:{nc}">{v} днів</div>'
            f'<div style="margin-top:8px;font-size:13px;color:{sub}">Густота перед збиранням</div>'
            f'<div style="{HF};font-size:19px;color:{nc}">{g}</div><div style="font-size:12px;color:{sub}">тис. рослин/га</div></div>')
leg = ''.join(f'<div style="display:flex;align-items:center;gap:8px;margin:6px 0;font-size:15px;color:{T}">'
              f'<span style="width:18px;height:18px;border-radius:5px;background:{c}"></span>{n}</div>'
              for n, c in [('Полісся — рекомендовано', G2), ('Лісостеп — рекомендовано', LI), ('Степ — не рекомендовано', GREY)])
map_style = (f'width:100%;height:auto;display:block;color:{GREY};--mst:#fff;'
             f'--zp:{G2};--zl:{LI};--zsn:{GREY};--zss:{GREY};--zk:{GREY}')
B.append(f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:16px 24px;margin:8px 0 20px">'
         f'<div style="flex:1 1 320px;max-width:460px">{ukr_map(map_style, "Карта рекомендованих зон вирощування ДМС Епос")}</div>'
         f'<div style="flex:1 1 180px"><div style="{HF};color:{G};font-size:17px;margin-bottom:6px">Де сіяти ДМС Епос</div>{leg}</div></div>')
B.append(row([zone('Степ', 100, '50–55', False), zone('Лісостеп', 105, '70–80', True), zone('Полісся', 108, '80–90', True)]))

# ---------- 7. Урожайність ----------
B.append(h3('Урожайність у господарствах', 'pin'))
def yb(n, v, pot=False):
    w = round(float(v.replace(',', '.')) / 14.1 * 100)
    c = f'repeating-linear-gradient(45deg,{LI},{LI} 6px,#dbe77a 6px,#dbe77a 12px)' if pot else Y
    return (f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;margin:8px 0">'
            f'<div style="flex:0 0 260px;font-size:14px;color:{T}">{n}</div>'
            f'<div style="flex:1 1 200px;background:#e9efe4;border-radius:13px;height:26px;position:relative">'
            f'<div style="width:{w}%;height:26px;background:{c};border-radius:13px"></div>'
            f'<span style="position:absolute;left:10px;top:3px;font-size:14px;font-weight:700;color:{G}">{v} т/га</span></div></div>')
B.append('<p style="font-size:13px;color:#666;margin:0 0 6px">За вологості зерна 14%</p><div>' + ''.join([
    yb('Генетичний потенціал', '14,1', True),
    yb('м. Вінниця (Вінницька обл.)', '13,0'),
    yb('м. Мена (Чернігівська обл.)', '12,37'),
    yb('с. Репужинці (Чернівецька обл.)', '11,0'),
    yb('смт Катеринопіль (Черкаська обл.)', '8,0'),
]) + '</div>')

# ---------- 8. Характеристики ----------
B.append(h3('Характеристики гібрида'))
RI = {  # назва рядка: (іконка, висота, зберегти кольори)
    'Тип зерна': ('zub', 22, True),
    'Рядів зерен у качані': ('riadnist', 24, True),
    'Тип рослини під час збирання': ('sukhyi_lyst', 24, True),
    'Мінімальна температура проростання': ('kholod', 20, False),
}
rows = [('Група стиглості', 'Середньорання'), ('ФАО', '210'), ('Потенціал урожайності', '14,1 т/га'), ('Тип зерна', 'Зубоподібне'),
        ('Рядів зерен у качані', '12–14'), ('Тип рослини під час збирання', '«Сухий лист»'), ('Мінімальна температура проростання', '+8–10 °C')]
def trow(i, a, b):
    ic = ''
    if a in RI:
        n, h, k = RI[a]
        ic = icon(n, h, G, 0, keep=k)
    return (f'<tr style="background:{"#f3f6ee" if i % 2 == 0 else "#fff"}"><th scope="row" style="text-align:left;padding:10px 12px;'
            f'color:{G};border-left:4px solid {LI if i % 2 == 0 else Y}"><span style="display:inline-block;width:34px;line-height:0;'
            f'vertical-align:middle">{ic}</span>{a}</th><td style="padding:10px 12px">{b}</td></tr>')
B.append('<table style="width:100%;border-collapse:collapse"><tbody>' + ''.join(trow(i, a, b) for i, (a, b) in enumerate(rows)) + '</tbody></table>')

# ---------- 9. Інфографіка ----------
B.append(f'<div style="background:{G};border-radius:24px 80px 24px 24px;padding:14px;margin:28px 0"><img class="size-full wp-image-12882" '
         f'src="https://mais-seeds.com/wp-content/uploads/2025/12/ДМС-Епос.jpg" alt="Інфографіка гібрида кукурудзи ДМС Епос (ФАО 210): '
         f'характеристики, стійкість, регіони" width="1162" height="849" loading="lazy" style="display:block;width:100%;height:auto;'
         f'border:4px solid #fff;border-radius:16px 64px 16px 16px" /></div>')

# ---------- 10. Заклик подзвонити ----------
cta = (f'<div style="{HF};font-size:26px;line-height:1.15;margin-bottom:8px">Хочете ДМС Епос на свої поля?</div>'
       f'<div style="font-size:15px;color:#e1ebe4;margin-bottom:16px;max-width:480px">Агроном підкаже густоту під ваш регіон, '
       f'менеджер назве ціну та умови доставки.</div>'
       f'<div style="display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:14px"><div>'
       f'<a href="tel:0800302215" style="display:inline-block;background:{Y};color:{G};{HF};font-size:22px;padding:12px 24px;'
       f'border-radius:30px;text-decoration:none">☎ 0 800 30-22-15</a>'
       f'<div style="font-size:13px;margin-top:8px;color:#e1ebe4">безкоштовно по Україні · <a href="tel:+380672304098" '
       f'style="color:{LI}">+38 067 230 40 98</a> · <a href="/nasinnia-kukurudzy-tsina/" style="color:{LI}">ціни на насіння</a></div>'
       f'</div><div style="line-height:0">{harvest(60, LI)}</div></div>' + line_bottom())
B.append(panel(cta))

# ---------- 11. Часті запитання ----------
B.append(h3('Часті запитання'))
faq = [
    ('Для яких регіонів найкраще підходить ДМС Епос?', 'Для Лісостепу та Полісся. Завдяки холодостійкості гібрид добре переносить '
     'прохолодну весну цих регіонів. Для Степу ДМС Епос не рекомендований — там краще обрати інший гібрид, менеджер допоможе з вибором.'),
    ('За якої температури ґрунту можна сіяти?', 'Від +8–10 °C. Це дозволяє починати посівну в ранні строки.'),
    ('Яка реальна врожайність гібрида?', 'Генетичний потенціал — 14,1 т/га. У господарствах за вологості 14% гібрид дав 13,0 т/га '
     'у Вінницькій області та 12,37 т/га у Чернігівській.'),
    ('Яку густоту посіву обрати?', 'Густота перед збиранням: Лісостеп — 70–80 тис., Полісся — 80–90 тис. рослин/га.'),
    ('Наскільки гібрид стійкий до хвороб і вилягання?', 'Стійкість до пухирчастої та летючої сажки й до вилягання — максимальна, '
     'до посухи, спеки та кукурудзяного метелика — висока.'),
]
B.append(''.join(f'<details style="background:#f3f6ee;border-left:5px solid {LI};border-radius:0 12px 12px 0;padding:12px 16px;'
                 f'margin:0 0 8px"><summary style="cursor:pointer;font-weight:700;color:{G}">{q}</summary>'
                 f'<p style="margin:8px 0 0">{a}</p></details>' for q, a in faq))

# ---------- 12. Дивіться також ----------
B.append('<p>Дивіться також: <a href="/product-category/serednoranni-fao-200-299/">інші середньоранні гібриди (ФАО 200–299)</a> · '
         '<a href="/katalog-gibrydiv-kukurudzy/">весь каталог гібридів кукурудзи</a> · '
         '<a href="/technologiia-vyroshchuvannia/demonstratsijni-polya/">демонстраційні поля</a></p>')

# ---------- Спрайт з усіма іконками — на початок ----------
sprite = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
          + ''.join(f'<symbol id="mi-{k}" viewBox="{vb}">{inner}</symbol>' for k, (vb, inner) in SPRITE.items()) + '</svg>')
open(OUT, 'w').write('\n\n'.join([sprite] + B) + '\n')
