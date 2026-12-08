import sys,re,os
ICDIR=os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),'icons')
def combo_symbol():
  src=open(os.path.join(ICDIR,'vrozhainist_kukurudza.svg')).read()
  paths=re.findall(r'<path class="(cls-\d)" d="([^"]+)"/>',src)
  r1=lambda d: re.sub(r'(\d*\.\d)\d+',r'\1',d)
  g=r1(''.join(d for c,d in paths if c=='cls-2')); o=r1(''.join(d for c,d in paths if c=='cls-1'))
  return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="mais-harvest" viewBox="0 0 64.47 22.79"><path fill="currentColor" d="{g}"/><path fill="#f39200" d="{o}"/></symbol></svg>'
# Зони на карті: клас у SVG -> назва зони
ZONE_CLS={'cls-4':'Полісся','cls-3':'Лісостеп','cls-2':'Степ (північ)','cls-1':'Степ (південь)','cls-5':'Карпати'}
GREY='#d6d9d4'
def zone_map(colors):
  src=open(os.path.join(ICDIR,'zony.svg')).read()
  r1=lambda d: re.sub(r'(\d*\.\d)\d+',r'\1',d)
  out=[]
  for tag,a in re.findall(r'<(path|polygon)([^>]*)/>',src):
    c=re.search(r'class="([^"]*)"',a).group(1)
    geo=re.search(r'\s(d|points)="([^"]*)"',a)
    out.append(f'<{tag} fill="{colors.get(ZONE_CLS[c],GREY)}" {geo.group(1)}="{geo.group(2)}"/>')
  return f'<svg viewBox="0 0 124.48 83.84" role="img" aria-label="Карта рекомендованих зон вирощування" style="width:100%;height:auto;display:block" stroke="#fff" stroke-width=".22" stroke-linejoin="round">'+''.join(out)+'</svg>'
def harvest(h,color): return f'<svg aria-hidden="true" viewBox="0 0 64.47 22.79" style="height:{h}px;width:auto;color:{color};vertical-align:middle"><use href="#mais-harvest"/></svg>'
SPRITE={}
def icon(name,h=28,color='currentColor',mr=8,keep=False):
  key=name+('-c' if keep else '')
  if key not in SPRITE:
    raw=_icon_raw(name,keep)
    if not raw: return ''
    vb=re.search(r'viewBox="([^"]+)"',raw).group(1); inner=raw[raw.index('>')+1:raw.rindex('</svg>')]
    SPRITE[key]=(vb,inner)
  vb=SPRITE[key][0]
  return f'<svg aria-hidden="true" viewBox="{vb}" style="height:{h}px;width:auto;vertical-align:middle;margin-right:{mr}px;color:{color}"><use href="#mi-{key}"/></svg>'
def _icon_raw(name,keep=False):
  h,mr,color=0,0,'currentColor'
  f=os.path.join(ICDIR,name+'.svg')
  if not os.path.exists(f): return ''
  s=open(f).read()
  rules={}
  for sel,body in re.findall(r'([^{}]+)\{([^}]*)\}',(re.search(r'<style>(.*?)</style>',s,re.S) or [None,''])[1] if re.search(r'<style>(.*?)</style>',s,re.S) else ''):
    props=dict((k.strip(),v.strip()) for k,v in (x.split(':',1) for x in body.split(';') if ':' in x))
    for c in sel.split(','):
      rules.setdefault(c.strip().lstrip('.'),{}).update(props)
  s=re.sub(r'<\?xml.*?\?>','',s,flags=re.S); s=re.sub(r'<defs>.*?</defs>','',s,flags=re.S)
  def cls(m):
    out=''
    for c in m.group(1).split():
      pr=rules.get(c,{})
      fill=pr.get('fill','currentColor') if keep else 'currentColor'
      out=f' fill="{fill}"'+(f' fill-rule="{pr["fill-rule"]}"' if 'fill-rule' in pr else '')
    return out
  s=re.sub(r'\sclass="([^"]*)"',cls,s); s=re.sub(r'\s(id|data-name)="[^"]*"','',s)
  s=re.sub(r'<svg','<svg aria-hidden="true" style="height:%dpx;width:auto;vertical-align:middle;margin-right:%dpx;color:%s"'%(h,mr,color),s,count=1)
  s=re.sub(r'>\s+<','><',s).strip()
  if len(s)>8000:
    ps=re.findall(r'<path((?:\s(?:fill|fill-rule)="[^"]*")*)\sd="([^"]+)"/>',s)
    groups={}
    for a,d in ps: groups.setdefault(a,[]).append(d)
    head=s[:s.index('>')+1]
    s=head+''.join(f'<path{a} d="{"".join(ds)}"/>' for a,ds in groups.items())+'</svg>'
  return s
G='#0b3b29'; G2='#14513a'; LI='#c4d40f'; Y='#f2c200'; R='#e30613'; T='#1d2b22'
HF="font-family:'Arial Black','Montserrat',Arial,sans-serif;font-weight:900;font-style:italic"
line_top=f'<div style="height:6px;background:{LI};margin-right:90px;border-radius:0 3px 3px 0"></div>'
def line_bottom(): return f'<div style="display:flex;align-items:center;margin-top:18px"><span style="width:50px;height:6px;background:{R}"></span><span style="flex:1;height:6px;background:{LI}"></span><span style="width:22px;height:22px;border-radius:50%;background:{Y};margin-left:-4px"></span><span style="width:25%"></span></div>'
circle=f'<div style="position:absolute;top:-60px;right:-60px;width:150px;height:150px;border-radius:50%;background:{Y}"></div>'
def panel(inner,pad='22px 22px 24px'): return f'<div style="position:relative;overflow:hidden;background:{G};color:#fff;border-radius:18px;margin:20px 0 28px">{circle}{line_top}<div style="position:relative;padding:{pad}">{inner}</div></div>'
def h3(t,ic=''): return f'<h3 style="{HF};color:{G};font-size:24px;margin:34px 0 4px">{icon(ic,30,G,10) if ic else ""}{t}</h3><div style="display:flex;align-items:center;margin-bottom:14px"><span style="width:40px;height:5px;background:{R}"></span><span style="width:120px;height:5px;background:{LI}"></span><span style="width:12px;height:12px;border-radius:50%;background:{Y};margin-left:-2px"></span></div>'
row=lambda items: '<div style="display:flex;flex-wrap:wrap;gap:12px">'+''.join(items)+'</div>'
B=[]
def stat(v,u,l,ic=''): return f'<div style="flex:1 1 115px;border:2px solid rgba(255,255,255,.25);border-radius:14px;padding:12px 10px;text-align:center;display:flex;flex-direction:column;justify-content:flex-end">'+(f'<div style="line-height:0;margin-bottom:6px">{icon(ic,22,LI,0)}</div>' if ic else '')+f'<div style="{HF};font-size:clamp(22px,6vw,30px);color:{Y};line-height:1.1;white-space:nowrap">{v}<span style="font-size:14px"> {u}</span></div><div style="font-size:13px;color:#dfe9e2;margin-top:4px">{l}</div></div>'
hero=(f'<div style="font-size:14px;letter-spacing:2px;text-transform:uppercase;color:{LI};font-weight:700;padding-right:90px">Новинка · середньоранній гібрид</div>'
 f'<h2 style="{HF};color:#fff;font-size:clamp(34px,9vw,44px);line-height:1.05;margin:6px 0 10px">ДМС Епос</h2>'
 f'<p style="color:#e8f0ea;font-size:16px;margin:0 0 18px;max-width:520px">Холодостійкий гібрид кукурудзи для раннього посіву в Лісостепу та Поліссі. Насіння проростає вже за +8–10 °C, міцне стебло й максимальна стійкість до сажки зберігають урожай до збирання.</p>'
 + row([stat('210','','ФАО'),stat('14,1','т/га','потенціал','vrozhainist'),stat('+8°','C','проростання','kholod'),stat('100–108','дн.','вегетація')]) + line_bottom())
B.append(panel(hero))
B.append(f'<p><strong>ДМС Епос</strong> — новий середньоранній гібрид кукурудзи селекції компанії «Маїс». Його головна сила — стартова холодостійкість: сівбу можна починати в ранні строки й не втрачати вологу.</p>')
B.append(h3('Кому підходить'))
def who(i,t,d):
  ii=icon(i[1:],24,LI,0) if i.startswith('@') else i
  return f'<div style="flex:1 1 160px;background:#f3f6ee;border-radius:16px 40px 16px 16px;padding:16px;border-top:5px solid {LI}"><div style="width:44px;height:44px;border-radius:50%;background:{G};text-align:center;line-height:44px;font-size:22px">{ii}</div><div style="{HF};color:{G};font-size:17px;margin:10px 0 4px">{t}</div><div style="font-size:14px;color:#444">{d}</div></div>'
B.append(row([who('🌲','Лісостеп і Полісся','Найкращі результати там, де весна холодна й нестабільна.'),who('@startovyi_rist','Ранній посів','Сходи не бояться холоду — сійте раніше й зберігайте вологу.'),who('🌾','Менше витрат на сушіння','Тип рослини «сухий лист» швидко віддає вологу.')]))
B.append(h3('Стійкість'))
def bar(name,n,lbl,ic=''):
  seg=''.join(f'<span style="display:inline-block;width:18%;height:12px;margin-right:2%;border-radius:6px;background:{Y if k<n else "#dfe6d9"}"></span>' for k in range(5))
  return f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;padding:9px 0;border-bottom:1px solid #e6ece2"><div style="flex:0 0 285px;font-size:15px;color:{T};display:flex;align-items:center"><span style="display:inline-block;width:54px;flex:0 0 54px;line-height:0">{''.join(icon(x,22,G,2) for x in ic.split('+')) if ic else ''}</span>{name}</div><div style="flex:1 1 160px;line-height:0">{seg}</div><div style="flex:0 0 100px;font-size:13px;font-weight:700;color:{G2}">{lbl}</div></div>'
B.append('<div>'+''.join([bar('Холодостійкість',5,'Максимальна','kholod'),bar('Вилягання',5,'Максимальна','vyliahannia'),bar('Пухирчаста та летюча сажка',5,'Максимальна','sazhka+pylna_sazhka'),bar('Посуха та спека',4,'Висока','posukha+speka'),bar('Кукурудзяний метелик',4,'Висока','metelyk')])+'</div>')
B.append(h3('Вегетація та густота за зонами'))
def zone(n,v,g,rec):
  bg,fc,nc,sub=(G,'#fff',Y,'#cfdcd3') if rec else ('#f1f2f0','#6b6f6a','#6b6f6a','#8a8e89')
  badge=f'<div style="display:inline-block;background:{LI};color:{G};font-size:12px;font-weight:700;border-radius:10px;padding:2px 10px;margin-bottom:6px">рекомендовано</div>' if rec else f'<div style="display:inline-block;background:{GREY};color:#555;font-size:12px;font-weight:700;border-radius:10px;padding:2px 10px;margin-bottom:6px">не рекомендовано</div>'
  return f'<div style="flex:1 1 150px;background:{bg};border:2px solid {G if rec else GREY};border-radius:16px 40px 16px 16px;padding:14px;text-align:center">{badge}<div style="{HF};font-size:22px;color:{fc}">{n}</div><div style="margin-top:8px;font-size:13px;color:{sub}">Вегетація</div><div style="{HF};font-size:22px;color:{nc}">{v} днів</div><div style="margin-top:8px;font-size:13px;color:{sub}">Густота перед збиранням</div><div style="{HF};font-size:19px;color:{nc}">{g}</div><div style="font-size:12px;color:{sub}">тис. рослин/га</div></div>'
ZC={'Полісся':G2,'Лісостеп':LI}
leg=''.join(f'<div style="display:flex;align-items:center;gap:8px;margin:6px 0;font-size:15px;color:{T}"><span style="width:18px;height:18px;border-radius:5px;background:{c}"></span>{n}</div>' for n,c in [('Полісся — рекомендовано',G2),('Лісостеп — рекомендовано',LI),('Степ — не рекомендовано',GREY)])
B.append(f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:16px 24px;margin:8px 0 20px"><div style="flex:1 1 320px;max-width:460px">{zone_map(ZC)}</div><div style="flex:1 1 180px"><div style="{HF};color:{G};font-size:17px;margin-bottom:6px">Де сіяти ДМС Епос</div>{leg}</div></div>')
B.append(row([zone('Степ',100,'50–55',False),zone('Лісостеп',105,'70–80',True),zone('Полісся',108,'80–90',True)]))
B.append(combo_symbol()+f'<h3 style="{HF};color:{G};font-size:24px;margin:34px 0 4px;display:flex;flex-wrap:wrap;align-items:flex-end;gap:6px 14px"><span>Урожайність у господарствах</span>{harvest(46,"#006633")}</h3><div style="display:flex;align-items:center;margin-bottom:14px"><span style="width:40px;height:5px;background:{R}"></span><span style="width:120px;height:5px;background:{LI}"></span><span style="width:12px;height:12px;border-radius:50%;background:{Y};margin-left:-2px"></span></div>')
def yb(n,v,pot=False):
  w=round(float(v.replace(',','.'))/14.1*100)
  c=f'repeating-linear-gradient(45deg,{LI},{LI} 6px,#dbe77a 6px,#dbe77a 12px)' if pot else Y
  return f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;margin:8px 0"><div style="flex:0 0 260px;font-size:14px;color:{T}">{n}</div><div style="flex:1 1 200px;background:#e9efe4;border-radius:13px;height:26px;position:relative"><div style="width:{w}%;height:26px;background:{c};border-radius:13px"></div><span style="position:absolute;left:10px;top:3px;font-size:14px;font-weight:700;color:{G}">{v} т/га</span></div></div>'
B.append('<p style="font-size:13px;color:#666;margin:0 0 6px">За вологості зерна 14%</p><div>'+''.join([yb('Генетичний потенціал','14,1',True),yb('м. Вінниця (Вінницька обл.)','13,0'),yb('м. Мена (Чернігівська обл.)','12,37'),yb('с. Репужинці (Чернівецька обл.)','11,0'),yb('смт Катеринопіль (Черкаська обл.)','8,0')])+'</div>')
B.append(h3('Характеристики гібрида'))
RI={'Рядів зерен у качані':'riadnist','Тип зерна':'zub','Мінімальна температура проростання':'kholod'}
rows=[('Група стиглості','Середньорання'),('ФАО','210'),('Потенціал урожайності','14,1 т/га'),('Тип зерна','Зубоподібне'),('Рядів зерен у качані','12–14'),('Тип рослини під час збирання','«Сухий лист»'),('Мінімальна температура проростання','+8–10 °C')]
B.append('<table style="width:100%;border-collapse:collapse"><tbody>'+''.join(f'<tr style="background:{"#f3f6ee" if i%2==0 else "#fff"}"><th scope="row" style="text-align:left;padding:10px 12px;color:{G};border-left:4px solid {LI if i%2==0 else Y}"><span style="display:inline-block;width:34px;line-height:0;vertical-align:middle">{icon(RI[a],a=="Рядів зерен у качані" and 26 or 20,G,0,keep=(a in ("Рядів зерен у качані","Тип зерна"))) if a in RI else ''}</span>{a}</th><td style="padding:10px 12px">{b}</td></tr>' for i,(a,b) in enumerate(rows))+'</tbody></table>')
B.append(f'<div style="background:{G};border-radius:24px 80px 24px 24px;padding:14px;margin:28px 0"><img class="size-full wp-image-12882" src="https://mais-seeds.com/wp-content/uploads/2025/12/ДМС-Епос.jpg" alt="Інфографіка гібрида кукурудзи ДМС Епос (ФАО 210): характеристики, стійкість, регіони" width="1162" height="849" loading="lazy" style="display:block;width:100%;height:auto;border:4px solid #fff;border-radius:16px 64px 16px 16px" /></div>')
cta=(f'<div style="{HF};font-size:26px;line-height:1.15;margin-bottom:8px">Хочете ДМС Епос на свої поля?</div>'
 f'<div style="font-size:15px;color:#e1ebe4;margin-bottom:16px;max-width:480px">Агроном підкаже густоту під ваш регіон, менеджер назве ціну та умови доставки.</div>'
 f'<div style="display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:14px"><div>'
 f'<a href="tel:0800302215" style="display:inline-block;background:{Y};color:{G};{HF};font-size:22px;padding:12px 24px;border-radius:30px;text-decoration:none">☎ 0 800 30-22-15</a>'
 f'<div style="font-size:13px;margin-top:8px;color:#e1ebe4">безкоштовно по Україні · <a href="tel:+380672304098" style="color:{LI}">+38 067 230 40 98</a> · <a href="/nasinnia-kukurudzy-tsina/" style="color:{LI}">ціни на насіння</a></div>'
 f'</div><div style="line-height:0">{harvest(60,LI)}</div></div>'+line_bottom())
B.append(panel(cta))
B.append(h3('Часті запитання'))
faq=[('Для яких регіонів найкраще підходить ДМС Епос?','Для Лісостепу та Полісся. Завдяки холодостійкості гібрид добре переносить прохолодну весну цих регіонів. Для Степу ДМС Епос не рекомендований — там краще обрати інший гібрид, менеджер допоможе з вибором.'),('За якої температури ґрунту можна сіяти?','Від +8–10 °C. Це дозволяє починати посівну в ранні строки.'),('Яка реальна врожайність гібрида?','Генетичний потенціал — 14,1 т/га. У господарствах за вологості 14% гібрид дав 13,0 т/га у Вінницькій області та 12,37 т/га у Чернігівській.'),('Яку густоту посіву обрати?','Густота перед збиранням: Лісостеп — 70–80 тис., Полісся — 80–90 тис. рослин/га.'),('Наскільки гібрид стійкий до хвороб і вилягання?','Стійкість до пухирчастої та летючої сажки й до вилягання — максимальна, до посухи, спеки та кукурудзяного метелика — висока.')]
B.append(''.join(f'<details style="background:#f3f6ee;border-left:5px solid {LI};border-radius:0 12px 12px 0;padding:12px 16px;margin:0 0 8px"><summary style="cursor:pointer;font-weight:700;color:{G}">{q}</summary><p style="margin:8px 0 0">{a}</p></details>' for q,a in faq))
B.append('<p>Дивіться також: <a href="/product-category/serednoranni-fao-200-299/">інші середньоранні гібриди (ФАО 200–299)</a> · <a href="/katalog-gibrydiv-kukurudzy/">весь каталог гібридів кукурудзи</a> · <a href="/technologiia-vyroshchuvannia/demonstratsijni-polya/">демонстраційні поля</a></p>')
sprite='<svg width="0" height="0" style="position:absolute" aria-hidden="true">'+''.join(f'<symbol id="mi-{k}" viewBox="{vb}">{inner}</symbol>' for k,(vb,inner) in SPRITE.items())+'</svg>'
B.insert(0,sprite)
open(sys.argv[1],'w').write('\n\n'.join(B)+'\n')
