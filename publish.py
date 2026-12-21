from pathlib import Path
import shutil,json,math,re,xml.etree.ElementTree as ET
from urllib.parse import quote
from html import escape
base='https://sodey101-blip.github.io/dom-dvor-39/'
out=Path('_site');out.mkdir(exist_ok=True)
def read(n):return Path(n).read_text(encoding='utf-8')
def write(n,t):(out/n).write_text(t,encoding='utf-8')
def rows(n):return [x.split('|') for x in read(n+'.txt').splitlines() if x]
def dump(x):return json.dumps(x,ensure_ascii=False)
def fmt(x):return ('%.2f'%x).rstrip('0').rstrip('.').replace('.',',')
def ceil(x):return math.ceil(x-1e-8)
def a(f,t):return f'<a href="{f}">{t}</a>'
def links(items):return '<div class="directory">'+''.join(items)+'</div>'
def card(f,t,s):return f'<a class="card" href="{f}"><b>↗</b><h3>{t}</h3><p>{s}</p></a>'
services=rows('services');homes=rows('homes');places=rows('places');faq=rows('answers')
assert len(services)==20 and len(homes)==9 and len(places)==22 and len(faq)==len(set(q for q,r in faq))==200
for f in Path('.').iterdir():
 if f.suffix in ['.js','.css','.webp','.csv','.md']:shutil.copyfile(f,out/f.name)
template=read('index.html')
header=template[template.index('<header>'):template.index('<main>')]
footer=template[template.index('<footer>'):template.index('</footer>')+9]
nav=[('services.html','Услуги'),('projects.html','Проекты'),('cities.html','Города'),('faq.html','Вопросы')]
top=''.join(a(f,t) for f,t in nav)
header=header.replace('<a href="index.html#guides">Памятки</a>',top)
footer=footer.replace('</footer>','<span>'+a('sources.html','Источники и методика')+'</span></footer>')
sty='<link rel="stylesheet" href="region.css">'
js='<script defer src="region.js?v=2"></script>'
database=json.loads(read('knowledge.json'));catalog=[];allpages=[]
for f in Path('.').glob('*.html'):
 h=read(f.name)
 h=h[:h.index('<header>')]+header+h[h.index('<main>'):h.index('<footer>')]+footer+h[h.index('</footer>')+9:]
 if f.name=='index.html':
  h=h.replace('<section id="guides">',links([a('projects.html','9 концепций домов ↗'),a('services.html','20 услуг и 500 расчётов'),a('cities.html','Калининград и область'),a('faq.html','200 ответов')])+'<section id="guides">')
 h=h.replace('</head>',sty+'</head>').replace('</body>',js+'</body>')
 write(f.name,h);allpages.append(f.name)
def page(f,t,d,body,kind='Article',extra=None):
 assert f not in allpages
 allpages.append(f)
 obj={'@context':'https://schema.org','@type':kind,'url':base+f,'name':t,'description':d,'inLanguage':'ru','spatialCoverage':{'@type':'AdministrativeArea','name':'Калининградская область'}}
 if kind=='Article':obj.update(headline=t,author={'@type':'Organization','name':'Дом и Двор 39'})
 if extra:obj.update(extra)
 write(f,f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(t)} | Дом и Двор 39</title><meta name="description" content="{escape(d)}"><link rel="canonical" href="{base+f}"><link rel="stylesheet" href="style.css">{sty}<script type="application/ld+json">{dump(obj)}</script></head><body>{header}<main><article><div class="k">Калининградская область · Дом и Двор 39</div><h1>{t}</h1><p>{d}</p>{body}</article></main>{footer}{js}</body></html>''')
def cta(desc):
 return '<div class="row"><a class="btn" href="mailto:sodey84@mail.ru?subject='+quote('Запрос сметы · Дом и Двор 39')+'&amp;body='+quote('Евгений, здравствуйте! Прошу уточнить состав работ, сроки и стоимость. '+desc+' Населённый пункт и детали участка — ')+'">Запросить смету ↗</a>'+a('tel:+79114558717','Евгений · +7 911 455-87-17')+'</div>'
def question(i):
 q,r=faq[i];return f'<details id="qa{i+1}"><summary>{q}</summary><p>{r}</p></details>'
def calculate(i,x,y):
 s=x*y;p=2*(x+y);m=fmt
 if i==0:return f'{m(s)} м²',f'С запасом 7% нужно {m(s*1.07)} м². При условной упаковке по 1,2 м² берём {ceil(s*1.07/1.2)} шт. Это {m(ceil(s*1.07/1.2)*1.2)} м² с округлением.',f'Если увеличить запас до 10%, потребуется {ceil(s*1.1/1.2)} упаковок. Для сравнения используйте фактическую фасовку.'
 if i==1:return f'{m(s)} м²',f'Два продольных края по {m(x)} м дают {m(2*x)} м. Для закрытых торцов добавьте {m(2*y)} м.',f'Расширение на 20 см добавит {m(x*.2)} м². Новая площадь — {m(s+x*.2)} м², длина боковых сторон сохранится.'
 if i==2:return f'{m(s)} м²',f'Если въезд открыт по стороне {m(y)} м, остальные три кромки составят 2 × {m(x)} + {m(y)} = {m(2*x+y)} м.',f'Расширение въезда вместе с площадкой на 0,5 м увеличит покрытие до {m(s+x*.5)} м² и добавит полметра к задней кромке.'
 if i==3:return f'{m(p)} пог. м',f'Две стороны по {m(x)} м и две по {m(y)} м. При длине изделия 0,5 м без зазоров получается {m(2*p)} элементов.',f'При открытом проходе 1,5 м останется {m(p-1.5)} м, или {m(p*2-3)} полуметровых элементов до учёта углов.'
 if i==4:return f'{m(s)} м²',f'Сторона {m(x)} м вдоль стены вычитается из периметра {m(p)} м. Наружные края — {m(p-x)} м.',f'Если повернуть площадку к стене стороной {m(y)} м, внешняя кромка составит {m(p-y)} м при той же площади.'
 if i==5:return f'{m(s)} м² разборки',f'При сохранении 80% плитки повторно уложат {m(.8*s)} м². До запаса потребуется докупить {m(s*.2)} м².',f'Если сохраняется 65%, покупка вырастет до {m(.35*s)} м². Разница — {m(.15*s)} м².'
 if i==6:return f'{m(s-3)} м²',f'Из {m(s)} м² вычитаем клумбу 2 × 1,5 м. К внешней линии {m(p)} м прибавляем ещё 7 м внутренней кромки.',f'Две раздельные клумбы 1 × 1,5 м займут те же 3 м², но потребуют 10 м обрамления. Общий край — {m(p+10)} м.'
 if i==7:return f'{m(x)} м лотка',f'При линейном сборе по одной стороне длина равна {m(x)} м. Площадь прямоугольника — {m(s)} м². Слой осадков 10 мм даёт на неё {m(s*10)} л воды до потерь.',f'Если в ту же точку поступает сток ещё с 20 м², объём при тех же осадках — {m((s+20)*10)} л. Это объём за событие, не расход в секунду.'
 if i==8:return f'{m(p+4)} м²',f'Для полосы 1 м внешний прямоугольник {m(x+2)} × {m(y+2)} м. Вычитаем дом {m(s)} м². Внешняя кромка — {m(p+8)} м.',f'Для полосы 0,8 м площадь составит {m((x+1.6)*(y+1.6)-s)} м² с четырьмя углами. Размеры условные.'
 if i==9:
  X,Y=round(x*100),round(y*100)
  def lattice(w,h):return f'{X//w} × {Y//h} = {(X//w)*(Y//h)} полных модулей, остатки вдоль осей {X%w} и {Y%h} см.'
  return f'{m(s)} м²', 'Сетка 20 × 10 см с учётом шва. '+lattice(20,10),'После поворота на 90° шаг 10 × 20 см. '+lattice(10,20)
 if i==10:return f'{m(s)} м² внутри контура',f'Две комнаты по 11 м² и общая зона 22 м² оставляют {m(s-44)} м² на перегородки, вход, санузел, технику и проходы.',f'При третьей комнате 10 м² останется {m(s-54)} м². '+('Такой остаток слишком мал для уверенного выбора без перепланировки.' if s<73 else 'Сопоставьте остаток с поэтажной ведомостью вспомогательных зон.')
 if i==11:return f'{m(s*2)} м² до вычетов',f'Каждый уровень занимает {m(s)} м². Если отдельно зарезервировать по 6 м² на лестничную зону на каждом уровне, остаётся {m(s*2-12)} м² до перегородок.',f'При дополнительном проёме второго света 12 м² вне лестницы остаток — {m(s*2-24)} м².'
 if i==12:return f'{m(2*s)} м² скатов',f'Удваиваем площадь одного ската {m(s)} м². Карнизы вместе — {m(2*x)} м, конёк — {m(x)} м, четыре торцевых края — {m(4*y)} м.',f'Если оба ската длиннее по наклонной на 20 см, суммарная площадь возрастёт на {m(.4*x)} м² до {m(2*s+.4*x)} м².'
 if i==13:return f'{m(p*3-15)} м² фасада',f'Периметр {m(p)} м умножаем на условную высоту 3 м. Из {m(p*3)} м² вычитаем 6 окон по 2 м² и дверь 3 м².',f'Если заменить два окна по 2 м² на витраж 7 м², останется {m(p*3-18)} м² без откосов и фронтонов.'
 if i==14:return f'{ceil(s*1.08/2.2)} пачек',f'К чистой площади {m(s)} м² добавляем 8% на раскрой. Требуется {m(s*1.08)} м². Делим на условные 2,2 м² в пачке и округляем вверх.',f'При фасовке 1,8 м² нужно {ceil(s*1.08/1.8)} пачек. Периметр под плинтус за вычетом двери 0,9 м — {m(p-.9)} м.'
 if i==15:return f'{m(p*2.7-4)} м² стен',f'Периметр {m(p)} м при высоте 2,7 м даёт {m(p*2.7)} м². Вычитаем дверь 0,9 × 2 м и окно 2,2 м².',f'При двух слоях и условной укрывистости 10 м²/л на слой расход без запаса — {m((p*2.7-4)*.2)} л. Уточните паспорт материала.'
 if i==16:return f'{m(s)} м² потолка',f'Прямоугольный периметр — {m(p)} м. Дополнительная прямая линия профиля вдоль стороны {m(x)} м даст всего {m(p+x)} м.',f'При двух параллельных внутренних линиях полной длины общая длина составит {m(p+2*x)} м. Светильники считаются поштучно.'
 if i==17:return f'{m(s)} м² по плану',f'Если поставщик считает по внешним габаритам, условная разница ставок 1 000 ₽/м² означает {m(s*1000)} ₽ на весь контур при равном составе.',f'При внутреннем отступе по 30 см с каждой стороны прямоугольник внутри — {m((x-.6)*(y-.6))} м² до перегородок. Проверьте базу ставки. Это пример геометрии.'
 if i==18:return f'{m(s)} м² для сравнения',f'Допустим, в первом варианте отсутствуют работы на 150 000 ₽. Это эквивалентно {m(150000/s)} ₽/м² поверх его ставки.',f'Если второй вариант дороже на 1 500 ₽/м², разница до поправки — {m(1500*s)} ₽. После добавления работ первый вариант '+(('дороже на ' if 150000>s*1500 else 'дешевле на ')+m(abs(150000-s*1500))+' ₽.' if s*1500!=150000 else 'равен второму.')
 return f'{m(s)} м² + {m(x*2)} м²',f'Один уровень и открытая терраса глубиной 2 м вдоль стороны {m(x)} м вместе занимают {m(s+x*2)} м². Бюджет считайте по двум ставкам.',f'При глубине 3 м на террасу придётся {m(x*3)} м², а на весь прямоугольник — {m(s+x*3)} м². Закрытая часть без изменений.'
serv='';qq='<label>Поиск по вопросам и ответам<input type="search" placeholder="Попробуйте «ворота» или «окна»" id="filter"></label><p role="status" id="count">Ответов — 200</p>';cases=[];faqdata=[]
def slugcase(k,x,y):return (k+'-'+fmt(x)+'x'+fmt(y)).replace(',','_')+'.html'
for i,(k,t,sub,xx,yy,prep,tip) in enumerate(services):
 main=k+'-39.html'
 mode='yard' if i<10 else 'house'
 serv+=card(main,t,sub)
 qs=''.join(question(j) for j in range(i*10,i*10+10))
 qq+=f'<section class="qblock"><h2>{a(main,t)}</h2>{qs}</section>'
 for j in range(i*10,i*10+10):
  q,r=faq[j];faqdata.append(dict(question=q,answer=r,topic=t,url=base+'faq.html#qa'+str(j+1)))
 pick=[]
 for u,x in enumerate(map(float,xx.split(','))):
  for v,y in enumerate(map(float,yy.split(','))):
   fname=slugcase(k,x,y);dim=f'{fmt(x)} × {fmt(y)} м';title=t+' '+dim
   result,how,compare=calculate(i,x,y)
   pick.append(a(fname,dim))
   units=['стороны двора','длина и ширина дорожки','глубина и ширина въезда','стороны прямоугольного контура','сторона у стены и глубина','стороны зоны ремонта','стороны площадки до вычета клумбы','сторона с лотком и глубина','внешние размеры дома','длина и ширина поля','внутренний прямоугольник','размеры одного уровня внутри','карниз и наклонная длина ската','габариты дома','стороны комнаты','стороны комнаты','стороны комнаты','внешние габариты','расчётный прямоугольник','закрытая часть дома'][i]
   detail=f'{sub}. Размеры {dim} — {units}.'
   action=f'<div class="panel"><small>Расчётный пример · {dim}</small><div class="metric">{result}</div><p>{how}</p><h3>Если изменить условие</h3><p>{compare}</p></div>'
   if i in (0,1,2,4,6,8,9,10,11,17,18,19):
    value={6:x*y-3,8:2*(x+y)+4,11:2*x*y}.get(i,x*y)
    border={1:x*2,2:2*x+y,4:x+2*y,6:2*(x+y)+7,8:2*(x+y)+8}.get(i,0)
    action+='<p>'+a('index.html?mode='+mode+'&amp;m='+str(round(value,3))+'&amp;extra='+str(border)+'#calc','Подставить площадь в калькулятор →')+'</p>'
   step=i*10+(u*5+v)%10
   other=slugcase(k,x,float(yy.split(',')[(v+1)%5]))
   body=a(main,'← Все размеры · '+t)+'<p></p>'+action+f'<h2>Какие данные нужны</h2><p>{prep}</p><p>{tip}</p>'+question(step)+'<p>Учебный расчёт для Калининграда и области. Проверьте исходные размеры на участке. Цены, если указаны, условные.</p>'+cta(title)+links([a(other,'Сравнить другой размер'),a(main,'10 вопросов по теме'),a('smeta.csv','Шаблон сметы'),a('cities.html','Выбрать город')])
   page(fname,title+' — расчёт для Калининграда и области',detail,body)
   cases.append(dict(title=title,dimensions=units,result=result,method=how,alternative=compare,url=base+fname))
 ref=['plitka','dorozhki','parkovka','dorozhki','plitka','plitka','uchastok','voda','voda','plitka','dom','dom','smeta','komplekt','komplekt','komplekt','smeta','komplekt','komplekt','dom'][i]
 page(main,t+' в Калининграде и области',sub+'. '+prep,'<p>'+tip+'</p>'+cta(t)+'<h2>Выберите размеры</h2><p>Первое и второе числа — '+units+'. Все размеры в метрах. Значения в примерах условные.</p>'+links(pick)+'<h2>10 вопросов заказчика</h2>'+qs+links([a(ref+'.html','Подробная памятка'),a('services.html','Все услуги'),a('cities.html','Города области')]))
 if i==9:serv+='</div><h2>Дом и отделка</h2><div class="grid">'
page('services.html','Благоустройство и строительство в Калининграде','20 направлений и 500 примеров расчёта по размерам. Выберите задачу, чтобы сравнить варианты и подготовить запрос сметы.','<h2>Двор и мощение</h2><div class="grid">'+serv+'</div>','CollectionPage')
page('faq.html','200 вопросов о строительстве и благоустройстве','Редакционные ответы на типовые вопросы о смете и организации работ в Калининградской области. Это памятки для подготовки к разговору с исполнителем.',qq,'FAQPage',{'mainEntity':[{'@type':'Question','name':z['question'],'acceptedAnswer':{'@type':'Answer','text':z['answer']}} for z in faqdata]})
citycards='';towns=[]
for j,(city,loc,name,tip,k,x,y) in enumerate(places):
 i=next(i for i,z in enumerate(services) if z[0]==k)
 f='town-'+str(j+1)+'.html';citycards+=card(f,city,name)
 result,how,cmp=calculate(i,float(x),float(y))
 page(f,'Благоустройство и строительство домов в '+loc,'Памятка для подготовки сметы · '+city,f'<h2>{name}</h2><p>{tip}</p><div class="panel"><small>Пример для обсуждения · {x} × {y} м</small><h3>{services[i][1]} · {result}</h3><p>{how}</p>'+a(slugcase(k,float(x),float(y)),'Посмотреть альтернативу')+'</div><p>Укажите населённый пункт и условия подъезда. Сроки выезда и доставку уточните у Евгения. Пример не описывает выполненный объект.</p>'+cta(city+' · '+name)+links([a('index.html?town='+quote(city)+'#calc','Калькулятор · '+city),a('plitka.html','Укладка плитки'),a('projects.html','Проекты домов'),a('cities.html','Другой город')]))
 towns.append(dict(city=city,scenario=name,advice=tip,url=base+f))
page('cities.html','Города Калининградской области','Выберите город или посёлок. В каждом разделе своя задача для примера и ссылка на расчёт с выбранным местом.','<div class="grid">'+citycards+'</div>','CollectionPage')
hc='';models=[]
for i,(name,size,fl,beds,terr,style,idea,note,areas) in enumerate(homes):
 nums=list(map(int,areas.split(',')));assert sum(nums)==int(size),(name,sum(nums))
 labels=['Кухня-гостиная']+['Спальня '+str(z+1) for z in range(int(beds))]
 if len(nums)==len(labels)+3:labels+=['Кабинет']
 labels+=['Санузлы','Холлы, хранение и технические зоны']
 assert len(nums)==len(labels)
 f='home-'+str(size)+'.html'
 title=f'«{name}» · {size} м²'
 info=f'{style}. Этажей — {fl}, спален — {beds}. Терраса отдельно — {terr} м².'
 pic=f'<span role="img" aria-label="Визуализация · {style}" class="photo" style="background-position:{i%3*50}% {i//3*50}%"></span>'
 hc+=f'<a class="card" data-bed="{beds}" data-floors="{fl}" href="{f}">{pic}<small>{style}</small><h3>{title} ↗</h3>Спален — {beds} · Терраса {terr} м²</a>'
 bars=''.join(f'<div class="area"><strong>{n} м²</strong>{l}<i style="width:{100*n/max(nums)}%"></i></div>' for l,n in zip(labels,nums))
 page(f,'Проект дома '+title,info,pic+'<small>Визуализация ИИ. Концепция для обсуждения, без рабочих чертежей и привязки к участку.</small><h2>Идея планировки</h2><p>'+idea+'</p><h2>Баланс помещений · '+size+' м²</h2>'+bars+'<p>Предварительное распределение полезной площади без наружных площадок. В двухэтажных домах место лестницы учитывается в группе холлов.</p><h3>Что проверить на участке</h3><p>'+note+'</p>'+cta('Концепция '+title+'. '+info)+links([a('index.html?mode=house&amp;m='+size+'#calc','Подставить площадь'),a('komplekt.html','Выбрать комплектацию'),a('projects.html','Сравнить дома')]))
 models.append(dict(name=name,area=int(size),terrace=int(terr),floors=int(fl),bedrooms=int(beds),rooms=dict(zip(labels,nums)),concept=idea,check=note,url=base+f))
page('projects.html','Проекты домов от 64 до 192 м²','Девять авторских концепций для Калининградской области. Иллюстрации созданы ИИ. Это варианты для составления задания, не объявления о продаже и не рабочая документация.','''<div class="grid"><label>Спальни<select id="beds"><option value="">Любое количество</option><option>2</option><option>3</option><option>4</option></select></label><label>Этажи<select id="floors"><option value="">Любая этажность</option><option>1</option><option>2</option></select></label></div><p id="nr" role="status"></p><div class="grid">'''+hc+'</div>','CollectionPage')
page('sources.html','Как устроены расчёты','Дом и Двор 39 · Калининградская область','<p>В основе примеров — арифметика и геометрия прямоугольных участков. Параметры запаса, фасовки, проёмов и цены условные. Для заказа подставьте результаты измерений и спецификацию поставщика. Предложения по домам — собственные эскизные программы помещений.</p><h2>Источники тем</h2><p>Редакция ориентировалась на типовые вопросы о мощении, состав комплектаций и описание планировок в открытых предложениях. Сторонние компании не являются исполнителями этого справочника.</p>'+links([a('https://dvorik39.ru/faq','Вопросы о плитке'),a('https://artau.ru/ceny/','Комплектации домов'),a('https://kaliningrad.cian.ru/kupit-dom-dlya-postoyannogo-prozhivaniya-kaliningradskaya-oblast-zelenogradsk-malinovka-01178594/','Примеры предложений Циан')])+'<h2>Открытые данные</h2>'+links([a('knowledge.json','Справочник JSON'),a('smeta.csv','Шаблон CSV'),a('llms.txt','Указатель'),a('README.md','Памятки')]),'AboutPage')
assert len(cases)==500
database.update(examples=cases,faq=faqdata,concepts=models,places=towns)
# Keep budget links crawlable and available without client scripting.
database['estimate_tools']=[dict(name=name,url=base+f) for f,name in [('prices.html','Сравнение смет'),('cena-plitka.html','Цена мощения'),('cena-dom.html','Стоимость дома')]]
for f in allpages:
 h=(out/f).read_text(encoding='utf-8')
 model=re.fullmatch(r'home-([0-9]+)\.html',f)
 town=next((x['city'] for x in towns if x['url']==base+f),None)
 if model:
  box=links([a('cena-dom.html?area='+model[1]+'#compare','Сравнить сметы на '+model[1]+' м² →')])
 elif town or f.endswith('-39.html') or f in ('dom.html','plitka.html','komplekt.html','smeta.html','parkovka.html','dorozhki.html','projects.html','services.html'):
  query='?town='+quote(town)+'#compare' if town else ''
  box=links([a('cena-plitka.html'+query,'Цена мощения'),a('cena-dom.html'+query,'Стоимость дома')])
 else:
  continue
 write(f,h.replace('</h1>','</h1>'+box,1))
write('region.js',read('region.js').replace('const slug=location.pathname',"if(document.querySelector('article h1 + .directory'))return;const slug=location.pathname"))
write('knowledge.json',dump(database))

# Interactive guide 2026-12-21
newguide={'title': 'Сколько поддонов плитки заказать в Калининграде', 'description': 'Введите чистую площадь мощения без клумб и люков. Рассчитайте заказ целыми поддонами и сравните его с покупкой по квадратным метрам.', 'url': 'https://sodey101-blip.github.io/dom-dvor-39/poddony.html', 'text': ' Площадь покрытия, м²   Запас на подрезку, %   Площадь в поддоне, м²    \n Когда выгоднее добрать часть поддона  Условный двор 60 м² с запасом 5% требует 63 м² плитки. Четыре поддона по 14,4 м² дадут 57,6 м². Если продавец отпускает плитку рядами, запросите цену добора 5,4 м² с округлением до ряда. Пять целых поддонов дадут 72 м², то есть на 9 м² больше расчёта с запасом.  Сравните стоимость лишних 9 м² с доплатой за разбор поддона. Запросите доставку до участка с разгрузкой, условия возврата тары и массу полной палеты. Для разных цветов повторите расчёт отдельно. \n Откуда взять исходные данные  Площадь проверьте по  фотографии с масштабом  и замерам. Процент подрезки согласуйте по рисунку раскладки. 5% здесь лишь пример. Для разноформатной плитки уточните площадь полного слоя.  Взяли 14,4 м² из  карточки «Кирпич» БИМ  для примера в Калининграде, проверено 21.12.2026. Уточните фасовку выбранного артикула. В  расчёт работ  перенесите площадь покрытия без упаковочного остатка. '}
page('poddony.html','Сколько поддонов плитки заказать в Калининграде','Введите чистую площадь мощения без клумб и люков. Рассчитайте заказ целыми поддонами и сравните его с покупкой по квадратным метрам.','<style>.quick39{margin:20px 0;line-height:1.65}.quick39 label{display:block;margin:12px 0}.quick39 input,.quick39 textarea,.quick39 pre{display:block;padding:14px;width:100%;box-sizing:border-box;background:#f1f6f6;color:#143639;border:1px solid #91aba7;border-radius:10px;font:inherit;white-space:pre-wrap;overflow-wrap:anywhere}.quick39 pre{font-weight:bold;background:#d8f5df}</style><div class="quick39"><label>Площадь покрытия, м²<input id="area39" type="number" min="0.01" max="100000" step="any" value="60"></label><label>Запас на подрезку, %<input id="reserve39" type="number" min="0" max="100" step="any" value="5"></label><label>Площадь в поддоне, м²<input id="pack39" type="number" min="0.01" max="1000" step="any" value="14.4"></label><pre id="answer" aria-live="polite"></pre>\n<h2>Когда выгоднее добрать часть поддона</h2><p>Условный двор 60 м² с запасом 5% требует 63 м² плитки. Четыре поддона по 14,4 м² дадут 57,6 м². Если продавец отпускает плитку рядами, запросите цену добора 5,4 м² с округлением до ряда. Пять целых поддонов дадут 72 м², то есть на 9 м² больше расчёта с запасом.</p><p>Сравните стоимость лишних 9 м² с доплатой за разбор поддона. Запросите доставку до участка с разгрузкой, условия возврата тары и массу полной палеты. Для разных цветов повторите расчёт отдельно.</p>\n<h2>Откуда взять исходные данные</h2><p>Площадь проверьте по <a href="photo.html">фотографии с масштабом</a> и замерам. Процент подрезки согласуйте по рисунку раскладки. 5% здесь лишь пример. Для разноформатной плитки уточните площадь полного слоя.</p><p>Взяли 14,4 м² из <a href="https://bim39.ru/plitka/kirpich/">карточки «Кирпич» БИМ</a> для примера в Калининграде, проверено 21.12.2026. Уточните фасовку выбранного артикула. В <a href="index.html#calc">расчёт работ</a> перенесите площадь покрытия без упаковочного остатка.</p></div><script>(()=>{function update(){let fields=[...document.querySelectorAll(\'.quick39 input\')];let [a,r,p]=fields.map(x=>Number(x.value));let n=a*(1+r/100),k=Math.ceil(n/p-1e-10),fmt=x=>x.toLocaleString(\'ru-RU\',{maximumFractionDigits:4});document.querySelector(\'#answer\').textContent=fields.every(x=>x.value!==\'\'&&x.validity.valid)?\'С запасом — \'+fmt(n)+\' м² · Поддонов — \'+k+\' · К покупке — \'+fmt(k*p)+\' м² · Сверх запаса — \'+fmt(Math.max(0,k*p-n))+\' м²\':\'Проверьте площадь, процент и фасовку\'}document.querySelector(\'.quick39\').addEventListener(\'input\',update);update()})()</script>')
database['palletGuide']=newguide
write('knowledge.json',dump(database))
for filename in ['index.html','photo.html']:
 html=(out/filename).read_text(encoding='utf8')
 assert '</main>' in html
 write(filename,html.replace('</main>','<section style="padding:22px"><h2><a href="poddony.html">Сколько поддонов плитки заказать в Калининграде →</a></h2><p>Введите чистую площадь мощения без клумб и люков. Рассчитайте заказ целыми поддонами и сравните его с покупкой по квадратным метрам.</p></section></main>',1))
write('sitemap.xml','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+base+('' if f=='index.html' else f)+'</loc></url>' for f in allpages)+'</urlset>')
write('llms.txt',read('llms.txt')+'\n'+''.join(f'- [{t}]({base+f})\n' for f,t in nav)+'- [Данные]('+base+'knowledge.json)\n')
ET.parse(out/'sitemap.xml')
for f in allpages:
 h=(out/f).read_text()
 for link in re.findall('(?:href|src)="([^"]+)"',h):
  target=re.split('[?#]',link)[0]
  if target and ':' not in target:assert (out/target).is_file(),(f,link)
 for block in re.findall('ld\\+json">(.*?)</script>',h):json.loads(block)
print(len(allpages),'pages,',len(cases),'examples,',len(faq),'questions,',len(models),'concepts')

with (out/'llms.txt').open('a',encoding='utf8') as stream:stream.write('\n- '+newguide['title']+' '+newguide['url']+'\n')
