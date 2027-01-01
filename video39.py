"""Reusable video catalogue for Dom i Dvor 39. All media is local, original and reviewable."""
import json
import shutil
import re
from pathlib import Path
from html import escape

VIDEO_INDEX = 'video.html'
VIDEO_DATE = '2027-01-01'
VIDEO_NS = 'http://www.google.com/schemas/sitemap-video/1.1'
VIDEO_CSS = """<style>
.video39-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;max-width:900px}
.video39-card{display:flex;flex-direction:column;gap:12px;background:#fff;border:1px solid #cfd7c9;padding:14px;text-decoration:none}
.video39-card img{width:100%;aspect-ratio:9/12;object-fit:cover;object-position:center 58%;background:#e8ebe2}
.video39-card h2{font-size:clamp(22px,3vw,30px);margin:0}.video39-card p{margin:0}
.video39-card small{color:#51644f}.video39-play{display:grid;grid-template-columns:minmax(0,385px) minmax(0,1fr);gap:24px;align-items:start;margin:20px 0}
.video39-play video{display:block;width:100%;aspect-ratio:9/16;background:#17281e;border-radius:12px;object-fit:contain}
.video39-play figure{margin:0}.video39-play figcaption{font-size:13px;color:#536153;margin-top:8px}
.video39-play h2{margin-top:10px}.video39-check li{margin:8px 0}
@media(max-width:680px){.video39-grid{grid-template-columns:1fr}.video39-play{grid-template-columns:1fr}.video39-play figure{max-width:400px;margin-inline:auto}.video39-card img{aspect-ratio:16/10}}
</style>"""

def add_videos(*, base, out, page, write, dump, database, a, card, links, cta, allpages):
    data=json.loads(Path('video-catalog.json').read_text(encoding='utf-8'))
    seen=set(); filenames=set(); records=[]; cards=[]; video_xml={}; changed={VIDEO_INDEX}
    for item in data:
        slug=item['slug']; assert re.fullmatch(r'[a-z0-9-]+',slug) and slug not in seen
        seen.add(slug)
        fn='video-'+slug+'.html'; mp4='video-'+slug+'.mp4'; thumb='video-'+slug+'.jpg'
        for asset in (mp4,thumb):
            assert asset not in filenames and Path(asset).is_file() and Path(asset).stat().st_size>0, asset
            filenames.add(asset); shutil.copyfile(asset,out/asset)
        title=item['title']; desc=item['description']; date=item['date']; seconds=item['duration_seconds']
        assert isinstance(seconds,int) and 1<=seconds<=28800
        duration_label=f'{seconds//60}:{seconds%60:02d}'
        assert all(f in allpages for f,_ in item['related'])
        assert all(f in allpages for f in item['crosslink'])
        schema={'@id':base+fn+'#video','thumbnailUrl':[base+thumb],'uploadDate':date,
            'datePublished':date,'duration':f'PT{seconds}S','contentUrl':base+mp4,
            'publisher':{'@type':'Organization','name':'Дом и Двор 39','url':base},
            'mainEntityOfPage':{'@type':'WebPage','@id':base+fn},
            'transcript':' '.join(x[1] for x in item['transcript'])}
        media=f'<div class="video39-play"><figure><video controls playsinline preload="none" width="1080" height="1920" poster="{thumb}" aria-label="{escape(title)}"><source src="{mp4}" type="video/mp4">Видео доступно в <a href="{mp4}">MP4</a>.</video><figcaption>{duration_label} · ИИ-визуализация, не съёмка построенного объекта. Изображение слоёв условное.</figcaption></figure><div><h2>Короткий ответ</h2><p>{escape(item["answer"])}</p><p><a href="{mp4}">Скачать видео MP4</a></p><p><a href="video.html">Все видео</a></p><p><a class="btn" href="{escape(item["calculator"],quote=True)}">{escape(item["calc_title"])}</a></p></div></div>'
        transcript='<h2>Текст ролика</h2><p>Расшифровка видимых встроенных субтитров, с восстановленной пунктуацией. Временные отметки ориентировочные.</p><div class="panel">'+''.join(f'<p><b>{escape(t)}</b> · {escape(line)}</p>' for t,line in item['transcript'])+'</div>'
        tips='<h2>Что проверить на своём участке</h2><ul class="video39-check">'+''.join('<li>'+escape(x)+'</li>' for x in item['checklist'])+'</ul><h2>Пример расчёта</h2><p>'+escape(item['example'])+'</p><p class="k">Условный пример, не смета и не проектное решение</p>'
        src='<h2>Дополнительные материалы</h2><ul>'+''.join(f'<li><a href="{escape(u,quote=True)}">{escape(n)}</a> · проверено {escape(date)}</li>' for u,n in item['sources'])+'</ul>'
        body=VIDEO_CSS+media+transcript+tips+cta(item['request'])+links([a(f,n) for f,n in item['related']]+[a(VIDEO_INDEX,'Все видео')])+src
        page(fn,title,desc,body,kind='VideoObject',extra=schema)
        # Stable URL, actual video content, no speculative view counts.
        video_xml[fn]=('<video:video><video:thumbnail_loc>'+escape(base+thumb)+'</video:thumbnail_loc><video:title>'+escape(title)+'</video:title><video:description>'+escape(desc)+'</video:description><video:content_loc>'+escape(base+mp4)+'</video:content_loc><video:duration>'+str(seconds)+'</video:duration><video:publication_date>'+date+'</video:publication_date><video:family_friendly>yes</video:family_friendly></video:video>')
        changed.add(fn)
        for f in item['crosslink']:
            write(f,(out/f).read_text(encoding='utf-8').replace('</main>',card(fn,title,'Видео · '+str(seconds)+' сек. '+desc)+'</main>',1))
            changed.add(f)
        cards.append(f'<a class="video39-card" href="{fn}"><img src="{thumb}" width="432" height="768" loading="lazy" decoding="async" alt="{escape(item["poster_alt"])}"><small>▶ {duration_label} · {escape(item["category"])}</small><h2>{escape(title)}</h2><p>{escape(desc)}</p><b>Смотреть видео →</b></a>')
        records.append({'title':title,'description':desc,'url':base+fn,'contentUrl':base+mp4,'thumbnailUrl':base+thumb,'duration_seconds':seconds,'uploadDate':date,'source':'ИИ-визуализация; предоставлено владельцем сайта','transcript_basis':'встроенные субтитры','transcript':item['transcript'],'answer':item['answer'],'checklist':item['checklist'],'example':item['example'],'related':[base+f for f,_ in item['related']]})
    page(VIDEO_INDEX,'Видео о строительстве и благоустройстве в Калининграде','Короткие видеопамятки «Дом и Двор 39»: ошибки при устройстве двора, отмостки, дренажа и основания. Каждая тема — отдельное видео и практический список проверок.',VIDEO_CSS+'<div class="video39-grid">'+''.join(cards)+'</div><p>Видеосцены — наглядные ИИ-визуализации, не реальные объекты и не инструкции по устройству конструкций. Для оценки конкретного участка обратитесь за расчётом.</p>'+links([a('index.html#calc','Калькулятор работ'),a('audit.html','Проверка сметы')]),kind='CollectionPage',extra={'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i+1,'url':r['url'],'name':r['title']} for i,r in enumerate(records)]}})
    for f in ('index.html','services.html'):
        write(f,(out/f).read_text(encoding='utf-8').replace('</main>',card(VIDEO_INDEX,'Видеопамятки по строительству и благоустройству',f'{len(records)} коротких видео с текстом и рекомендациями.')+'</main>',1))
        changed.add(f)
    database['videos']=records
    write('knowledge.json',dump(database))
    return video_xml,changed,records
