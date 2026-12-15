# Розбір карток гібридів з mais-seeds.com. Вхід: texts.json (текст сторінок з /wp-json/wp/v2/product?per_page=100), вихід: site.json
import json,re
d=json.load(open('texts.json'))
num=lambda s:float(s.replace(',','.'))
Z=["Степ","Лісостеп","Полісся"]
RK=["Посуха","Спека","Пухирчаста сажка","Летюча сажка","Кукурудзяний метелик","Вилягання","Холодостійкість","Стартова швидкість","Вологовіддача","Висота рослини"]
out={}
for name,v in d.items():
    t=v['text']
    if len(t)<500 or '/hu/' in v['link']:continue
    r={'name':name.replace('ДМ Ліберті','ДМ Ліберті'),'link':v['link']}
    m=re.search(r'ФАО:? ?(\d{3})',t);r['fao']=int(m.group(1))
    m=re.search(r'[Пп]отенціал(?:ом)? (?:урожайності|врожайності)(?: до)?:? ([\d,]+) т/га',t);r['pot']=num(m.group(1)) if m else None
    m=re.search(r'Група стиглості:? (Середньо\w+|Ранньо\w+|Пізньо\w+)',t);r['grp']=m.group(1) if m else None
    m=re.search(r'Тип гібрида:? (Простий модифікований|\S+)',t);r['type']=m.group(1) if m else None
    m=re.search(r'(?:Напрям(?:ок)? використання):? (\S+)',t);r['use']=m.group(1).lower() if m else None
    m=re.search(r'Тип зерна:? (\S+)',t);r['grain']=m.group(1).lower().replace('зуб','зубоподібне').replace('зубоподібнеоподібне','зубоподібне') if m else None
    m=re.search(r'(?:Рядів зерен у качані|рядів зерен у качані:|рядів на качані) (\d+)\s*[–-]\s*(\d+)',t);r['rows']=f"{m.group(1)}-{m.group(2)}" if m else None
    m=re.search(r'«?(Сухий|Живий) лист',t);r['leaf']=m.group(1).lower() if m else None
    m=re.search(r'(?:температура проростання|температура посіву|t°C):? \+?(\d+)\s*[–-]\s*(\d+)',t);r['temp']=f"+{m.group(1)}…{m.group(2)} °C" if m else None
    # стійкість словами
    m=re.search(r'Стійкість і властивості (.*?) Вегетація та густота',t)
    if m:
        r['rate']=[[a.strip(),b] for a,b in re.findall(r'([А-ЯІЇЄҐ][^А-ЯІЇЄҐ]*?(?:\([^)]*\))?) (Максимальна|Висока|Середня|Низька|Помірна)',m.group(1))]
    veg=[];dens=[];rec=[]
    for z in Z:
        m=re.search(r'(не рекомендовано|рекомендовано)? ?'+z+r' Вегетація (?:(\d+)(?:–(\d+))? дн\w+|–) Густота перед збиранням (\d+)–(\d+)',t)
        if m:veg.append(m.group(2) and (int(m.group(2)) if not m.group(3) else f"{m.group(2)}–{m.group(3)}"));dens.append(f"{m.group(4)}-{m.group(5)}");rec.append(m.group(1)!='не рекомендовано');continue
        m=re.search(z+r'(?::| —) (\d+) дн',t);veg.append(int(m.group(1)) if m else None)
        m=re.search(z+r': (\d+)[  ]?0{3}\s*[–-]\s*(\d+)[  ]?0{3}',t) or re.search(z+r': (\d+)–(\d+) тис',t)
        dens.append(f"{m.group(1)}-{m.group(2)}" if m else "");rec.append(None)
    r['veg']=veg;r['dens']=dens;r['rec']=rec
    m=re.search(r'Кому підходить (.+?) (?:Ранній|Стабільн|Висок|Менше|Потужн|[А-ЯІЇЄ][а-яіїє]+ [а-яіїє]+ [А-ЯІЇЄ])',t)
    m=re.search(r'Рекомендовано: ([^(]+?) \(',t);r['zones']=m.group(1).strip() if m else None
    # вступ — перше речення
    i=t.find('Кому підходить');intro=t[:i] if i>0 else t[:400]
    r['intro']=re.sub(r'\s+',' ',intro).strip()
    # урожайність у господарствах з областями
    farms=re.findall(r"([А-ЯІЇЄҐ][\w'’ -]+?) · ([А-ЯІЇЄҐ]\w+) ([\d,]+) (20\d\d)",t)
    a0=t.find('Урожайність у господарствах');a1=t.find(' т/га 8 т/га',a0);sec=t[a0+27:a1] if a0>0 else ''
    allf=[];last=None
    for p,y,v in re.findall(r"(?:([А-ЯІЇЄҐ][\w'’-]+(?: [А-ЯІЇЄҐ][\w'’-]+)?) )?(20\d\d): ([\d,]+) т/га",sec):
        last=p or last;allf.append((last,y,v))
    ob={p:o for p,o,_,_ in farms}
    r['farms']=[[p,ob.get(p,""),int(y),num(v)] for p,y,v in allf]
    if not r['farms']:
        r['farms']=[[p.strip(),o,None,num(v)] for p,o,v in re.findall(r"(?:м\.|с\.|смт)?\s?([А-ЯІЇЄҐ][\w'’-]+) ?,? \(?([А-ЯІЇЄҐ]\w+) обл\.\)?:? (?:— )?([\d,]+) т/га",t)]
    m=re.search(r'Часті запитання (.*)',t);r['faq']=None
    out[r['name']]=r
json.dump(out,open('site.json','w'),ensure_ascii=False,indent=1)
for k,r in out.items():print(k,r['fao'],r['grp'],r['pot'],r['grain'],r['rows'],r['leaf'],r['temp'],r['veg'],r['dens'],r['rec'],r.get('zones'),len(r['farms']),len(r.get('rate',{})))
