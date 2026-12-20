(()=>{
const el=id=>document.getElementById(id),p=new URLSearchParams(location.search);
if(el('city')){
const city=p.get('town');
if([...el('city').options].some(o=>o.value===city))el('city').value=city;
if(p.has('m')&&Number(p.get('m'))>0&&Number(p.get('m'))<=100000)el('area').value=Number(p.get('m')).toFixed(2);
if(p.get('mode')==='house')el('mode').value='house';
if(p.has('extra')&&Number(p.get('extra'))>=0&&Number(p.get('extra'))<100000)el('edge').value=Number(p.get('extra')).toFixed(2);
el('area').dispatchEvent(new Event('input',{bubbles:true}));
}
if(el('filter')){
const norm=x=>x.toLowerCase().replaceAll('ё','е').trim();
el('filter').oninput=()=>{let n=0;for(const t of document.querySelectorAll('details')){t.hidden=!norm(t.textContent).includes(norm(el('filter').value));if(!t.hidden)n++}
for(const g of document.querySelectorAll('.qblock'))g.hidden=!g.querySelector('details:not([hidden])');
el('count').textContent='Ответов — '+n};
}
if(el('beds')){
const apply=()=>{let n=0;for(const t of document.querySelectorAll('[data-bed]')){t.hidden=!!((el('beds').value&&el('beds').value!==t.dataset.bed)||(el('floors').value&&el('floors').value!==t.dataset.floors));if(!t.hidden)n++}el('nr').textContent=n?'Вариантов — '+n:'Нет такого сочетания. Снимите один из фильтров.'};
el('beds').onchange=el('floors').onchange=apply;apply()
}
if(location.hash.startsWith('#qa')){let q=document.getElementById(location.hash.slice(1));if(q){q.open=true;q.scrollIntoView()}}
})();
;(()=>{
const slug=location.pathname.split('/').pop(),title=document.querySelector('article h1');if(!title)return;
const home=slug.match(/^home-(\d+)\.html$/),town=/^town-\d+\.html$/.test(slug),service=slug.endsWith('-39.html');
if(!home&&!town&&!service)return;
const box=document.createElement('div');box.className='directory';
const townName=town?document.querySelector('article p').textContent.split(' · ').pop():'';
for(const k of ['plitka','dom']){
if(home&&k==='plitka')continue;
const a=document.createElement('a');
a.href='cena-'+k+'.html'+(home?'?area='+home[1]+'#compare':town?'?town='+encodeURIComponent(townName)+'#compare':'');
a.textContent=home?'Сравнить сметы на '+home[1]+' м² →':k==='plitka'?'Цена мощения':'Стоимость дома';
box.append(a);
}
title.after(box);
})();
;(()=>{
const h=document.querySelector('article h1');if(!h)return;
const k=location.pathname.split('/').pop(),m=k.match(/^home-(\d+)\.html$/);
const box=document.createElement('div');box.className='directory';
for(const [target,label] of [['audit.html','Проверить смету'],[m?'plans.html?area='+m[1]:'plans.html','Планировка дома'],['photo.html','Посчитать плитку по фото']]){
 if(target.split('?')[0]===k)continue;
 const a=document.createElement('a');a.href=target;a.textContent=label;box.append(a)
}
h.parentNode.insertBefore(box,h.nextElementSibling?.classList.contains('directory')?h.nextElementSibling.nextSibling:h.nextSibling);
})();
