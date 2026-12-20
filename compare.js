(()=>{
const $=id=>document.getElementById(id),form=$('compare'),p=new URLSearchParams(location.search);
if(!form)return;
const type=form.dataset.kind==='dom'?'Дом':'Мощение',rub=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2})+' ₽';
let msg='';
function update(){
const area=+$('sqm').value,valid=[...form.querySelectorAll('input')].every(e=>e.validity.valid);
let pending=0;
msg='Евгений, здравствуйте! Прошу уточнить стоимость. '+type+', '+area+' м², '+$('loc').value+'.\n';
const sums=['a','b'].map((k,j)=>{
const label=j?'Б':'А',rate=+$('rate'+k).value;let s=area*rate,n=0;
msg+='Смета '+label+' по '+rub(rate)+'/м²\n';
for(const row of form.querySelectorAll('[data-item]')){
const v=row.querySelector('.'+k).value;
if(v==='')n++;else s+=Number(v);
msg+=row.dataset.item+' — '+(v===''?'уточнить':rub(+v))+'\n';
}
pending+=n;
$('out'+k).textContent=valid?rub(s):'—';
$('miss'+k).textContent=valid?'Осталось уточнить — '+n:'';
msg+='По заполненным строкам — '+rub(s)+'\n';return s;
});
const d=Math.round((sums[0]-sums[1])*100)/100;
$('summary').textContent=!valid?'Проверьте площадь, ставки и суммы доплат.':pending?'Пока показаны только известные расходы. Уточните пропуски для сравнения.':!d?'Суммы равны. Сравните сроки и материалы.':'При равном составе работ вариант '+(d>0?'Б':'А')+' дешевле на '+rub(Math.abs(d))+'.';
msg+=$('summary').textContent+' Прошу прислать вашу смету с разбивкой материалов и работ.';
$('send').hidden=!valid;$('save39').disabled=!valid;
$('send').href='mailto:sodey84@mail.ru?subject='+encodeURIComponent('Запрос сметы · '+type)+'&body='+encodeURIComponent(msg);
}
form.addEventListener('input',update);
$('clear39').onclick=()=>{form.reset();update()};
$('save39').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF'+msg],{type:'text/plain;charset=utf-8'}));a.download='smeta-39.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
if(+p.get('area')>0&&+p.get('area')<=100000)$('sqm').value=+p.get('area');
if([...$('loc').options].some(o=>o.value===p.get('town')))$('loc').value=p.get('town');
update()
})();
