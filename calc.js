const $=id=>document.getElementById(id),num=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:2}),mode=$('mode');
let ready='';
function update(){
 const paving=mode.value==='yard';
 $('extras').hidden=!paving;
 $('level').hidden=paving;
 const a=+$('area').value,b=+$('sum').value,c=paving?+$('edge').value:0,d=paving?+$('reserve').value:0,h=paving?+$('border').value:0;
 const ok=[...document.querySelectorAll('input')].filter(i=>!i.closest('[hidden]')).every(i=>i.checkValidity())&&a>0;
 const amount=b*a+c*h;
 $('total').textContent=!ok?'Проверьте значения':(paving?'Плитка '+num(Math.ceil(a*(100+d)-1e-8)/100)+' м²':'Дом '+num(a)+' м²')+(b?' · '+num(amount)+' ₽':'');
 const note=paving?'Плитка с запасом '+d+'% — '+num(Math.ceil(a*(100+d)-1e-8)/100)+' м². Бордюр — '+num(c)+' м.':'Комплектация — '+$('stage').value+'.';
 ready=ok?['Прошу подготовить смету. '+mode.selectedOptions[0].text+'.',$('city').value+', '+num(a)+' м².',note,b?'Мой ориентир по ставке '+num(b)+' ₽/м²'+(c&&h?' и '+num(h)+' ₽/м бордюра':'')+' — '+num(amount)+' ₽.':'Прошу указать цены за единицу.',paving?'Выделите отдельно подготовку основания, мощение, подрезку, бордюр, водоотвод, доставку и вывоз грунта.':'Разделите проект, фундамент, стены, кровлю, окна, инженерные сети, отделку и подключения.','Покажите отдельно материалы, работы, исключения и сроки.'].join('\n'):'';
 $('draft').value=ready;
 $('save').disabled=$('copy').disabled=!ok;$('msg').textContent='';
}
document.querySelector('#calc').addEventListener('input',ev=>{if(ev.target.id!=="draft")update();else mail()});
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('draft').value);$('msg').textContent='Текст скопирован'}catch{$('draft').select();$('msg').textContent='Текст выделен для копирования'}};
$('save').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF'+$('draft').value],{type:'text/plain;charset=utf-8'}));a.download='smeta-39.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
function mail(){ $("mail").href="mailto:sodey84@mail.ru?subject="+encodeURIComponent("Расчёт • "+$("city").value)+"&body="+encodeURIComponent($("draft").value);$("mail").hidden=!ready; }
document.querySelector("#calc").addEventListener("input",ev=>{if(ev.target.id==="draft")return;mail()});
update();
mail();
