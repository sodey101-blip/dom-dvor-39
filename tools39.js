(()=>{
'use strict';
const $=id=>document.getElementById(id),n=id=>+$(id).value,fmt=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2}),rub=x=>fmt(x)+' ₽',params=new URLSearchParams(location.search);
let text='';
function report(title,body,subject,extra='',enabled=true){
 $('answer').textContent=title;$('explain').textContent=body;
 text=['Евгений, здравствуйте! '+subject,title,body,extra].join('\n');
 $('post').href='mailto:sodey84@mail.ru?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(text);
 $('post').hidden=!enabled;$('saveTool').disabled=!enabled;
}
$('saveTool').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF'+text],{type:'text/plain;charset=utf-8'}));a.download='dom-dvor-39.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)};
if($('audit')){
 const lists=[['Демонтаж и вывоз','Основание под нагрузку','Плитка и запас','Укладка, подрезка и бордюр','Водоотвод','Доставка и разгрузка'],['Проект и фундамент','Конструкции и кровля','Окна, двери и фасад','Подключения и инженерные сети','Отделка и сантехника','Доставка и наружные работы']];
 const checklist=()=>{$('checks').innerHTML=lists[$('kind').selectedIndex].map(x=>'<label><input type="checkbox">'+x+'</label>').join('');$('same').checked=false};
 function add(){
 const line=document.createElement('fieldset');
 line.innerHTML='<label>Работа или материал<input maxlength="40" placeholder="Например, укладка, м²"></label><div class="grid"><label>Количество по смете<input type="number" min="0" max="1000000" step="any"></label><label>По вашему обмеру<input type="number" min="0" max="1000000" step="any"></label></div><label>Цена единицы, ₽<input type="number" min=".01" max="10000000" step=".01"></label><p></p><button class="secondary">Удалить позицию</button>';
 line.querySelector('button').onclick=()=>{line.remove();update()};$('lines').append(line);
 }
 function update(){
 let delta=0,lines=[],partial=false;
 for(const l of $('lines').children){
 const [a,b,c,d]=l.querySelectorAll('input'),v=[b,c,d],p=l.querySelector('p');
 p.textContent='';if(!a.value&&!v.some(x=>x.value))continue;
 if(!v.every(x=>x.value&&x.validity.valid)){p.textContent='Заполните оба количества и ставку.';partial=true;continue}
 const diff=(+b.value- +c.value)*d.value;delta+=diff;
 p.textContent=diff===0?'Объёмы совпадают':(diff>0?'По смете больше на ':'По смете меньше на ')+fmt(Math.abs(b.value-c.value))+' ед. · '+rub(Math.abs(diff));
 lines.push((a.value||'Позиция')+' — '+b.value+' / '+c.value+' × '+d.value+' ₽. '+p.textContent)
 }
 $('gap').textContent=lines.length?'Сальдо расхождений по заполненным строкам — '+rub(delta)+'. Оно не вычитается из итога автоматически.':'';
 const pending=[...$('checks').querySelectorAll('input:not(:checked)')].map(x=>x.parentNode.textContent);
 const complete=['source','extraCost','other'].every(id=>$(id).value&&$(id).validity.valid);
 const sum=n('source')+n('extraCost'),diff=Math.round((sum-n('other'))*100)/100;
 const ok=complete&&!pending.length&&$('same').checked&&!partial;
 const result=ok?diff>0?'Возможная экономия — '+rub(diff):diff<0?'Второе предложение дороже на '+rub(-diff):'Итоги совпадают':'Для сравнения уточните данные';
 const steps=[pending.length?'Проверить — '+pending.join(', '):'',!complete?'Укажите обе суммы и доплаты.':'',!$('same').checked?'Подтвердите одинаковый состав.':'',partial?'Дополните позиции.':''].filter(Boolean);
 report(result,ok?'С учётом доплат — '+rub(sum)+'. Второе предложение — '+rub(n('other'))+'. Это сравнение ваших цифр.':steps.join(' '),'Прошу проверить смету и предложить альтернативу.',[$('kind').value,$('place').value,'Итог / доплаты / альтернатива, ₽ — '+['source','extraCost','other'].map(k=>$(k).value||'?').join(' / '),...lines].join('\n'))
 }
 $('add').onclick=add;$('kind').onchange=()=>{checklist();update()};$('audit').oninput=update;checklist();add();update()
}
if($('plans')){
 const data=JSON.parse($('data39').textContent);let model,rooms,floor=1,current=0;
 if(data.some(m=>m.area===+params.get('area')))$('model').value=params.get('area');
 const sum=list=>list.reduce((s,r)=>s+r.area,0);
 function selectRoom(i){
 current=i;$('roomSize').value=rooms[i].area;$('usage').value=rooms[i].name;render()
 }
 function changeFloor(f){
 floor=f;selectRoom(rooms.findIndex(x=>x.floor===f));
 }
 function reset(){
 model=data.find(m=>m.area===n('model'));rooms=[];
 const arr=Object.entries(model.rooms);
 arr.forEach(([name,area],j)=>{
 let hall=j===arr.length-1,bath=name==='Санузлы';
 if(hall)name='Холл и техзоны';
 const room=(floor,a)=>rooms.push({floor,area:a,name,band:hall?1:bath||!j||name==='Кабинет'?0:2});
 if(model.floors===2&&(hall||bath)){room(1,Math.ceil(area/2));room(2,Math.floor(area/2))}
 else room(model.floors===2&&name.startsWith('Спальня')&&j<=3?2:1,area)
 });
 $('idea').textContent=model.concept;$('detail').href='home-'+model.area+'.html';changeFloor(1)
 }
 function render(){
 const visible=rooms.filter(x=>x.floor===floor),total=sum(visible);
 $('floors39').replaceChildren();$('room').replaceChildren();
 for(let f=1;f<=model.floors;f++){const b=document.createElement('button');b.textContent=f+' этаж · '+fmt(sum(rooms.filter(x=>x.floor===f)))+' м²';b.className=f===floor?'':'secondary';b.onclick=()=>changeFloor(f);$('floors39').append(b)}
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
 svg.setAttribute('viewBox','0 0 720 510');
 const elem=(tag,attrs,parent=svg)=>{let e=document.createElementNS(svg.namespaceURI,tag);for(const [k,v]of Object.entries(attrs))e.setAttribute(k,v);parent.append(e);return e};
 let y=8;
 for(let band=0;band<3;band++){
 const group=visible.filter(x=>x.band===band);if(!group.length)continue;
 let x=8,h=sum(group)/total*490;
 group.forEach(room=>{
 const i=rooms.indexOf(room),w=room.area/sum(group)*704;
 const opt=new Option(room.name+' · '+fmt(room.area)+' м²',i);opt.selected=i===current;$('room').add(opt);
 const g=elem('g',{tabindex:0,role:'button','aria-label':room.name+' '+room.area+' м²'});
 const picked=current===i,fill=picked?'#ffca8b':['#fffaf0','#bdd6c7','#f5e4cb'][band];
 elem('rect',{x,y,width:w,height:h,fill,stroke:'#143c33','stroke-width':4},g);
 if(band!==1&&h>35&&w>70){
 const line=band===0?y+h:y;
 elem('line',{x1:x+w*.42,x2:x+w*.58,y1:line,y2:line,stroke:fill,'stroke-width':6},g);
 const glass=band===0?y:y+h;
 elem('line',{x1:x+w*.24,x2:x+w*.76,y1:glass,y2:glass,stroke:'#6cabb1','stroke-width':6},g)
 }
 const fs=Math.min(20,h/2.5,w/Math.max(5,room.name.length*.65));
 for(const [j,v]of [room.name,fmt(room.area)+' м²'].entries()){
 elem('text',{x:x+w/2,y:y+h/2+fs*(j?1.04:-.25),'text-anchor':'middle','font-size':fs,'font-weight':j?400:700,fill:'#123a31'},g).textContent=v
 }
 g.onclick=()=>selectRoom(i);g.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();selectRoom(i)}};x+=w
 });y+=h;
 }
 $('plan').replaceChildren(svg);
 const area=sum(rooms),valid=$('roomSize').validity.valid&&$('roomSize').value;
 report(valid?model.name+' · '+fmt(area)+' м²':'Введите от 2 до 150 м² с шагом 0,5', 'Терраса отдельно — '+model.terrace+' м². '+model.check,'Прошу рассчитать дом по концепции '+model.name+'.',rooms.map(x=>x.floor+' эт. '+x.name+' — '+fmt(x.area)+' м²').join('\n'),!!valid)
 }
 $('room').onchange=()=>selectRoom(n('room'));$('roomSize').oninput=()=>{if($('roomSize').value&&$('roomSize').validity.valid)rooms[current].area=n('roomSize');render()};$('usage').oninput=()=>{rooms[current].name=$('usage').value.trim()||'Комната';render()};
 $('model').onchange=reset;$('resetPlan').onclick=reset;reset()
}
function measure(ref,poly,w,h){
 const cross=(a,b,c)=>(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
 const edges=ref.map((a,i)=>cross(a,ref[(i+1)%4],ref[(i+2)%4]));
 if(!edges.every(e=>e>80)&&!edges.every(e=>e< -80))throw Error('Отметьте четыре угла по периметру прямоугольника. Выберите более крупный ориентир.');
 // Solve the four-point image-to-ground homography with pivoting.
 const matrix=[];
 ref.forEach(({x,y},i)=>{
 const u=[0,w,w,0][i],v=[0,0,h,h][i];
 matrix.push([x,y,1,0,0,0,-u*x,-u*y,u],[0,0,0,x,y,1,-v*x,-v*y,v])
 });
 for(let i=0;i<8;i++){
 let k=i;for(let j=i+1;j<8;j++)if(Math.abs(matrix[j][i])>Math.abs(matrix[k][i]))k=j;
 [matrix[k],matrix[i]]=[matrix[i],matrix[k]];
 const scale=matrix[i][i];if(Math.abs(scale)<1e-10)throw Error('Не удалось определить масштаб. Измените точки.');
 matrix[i]=matrix[i].map(t=>t/scale);
 matrix.forEach((r,j)=>{if(j!==i)matrix[j]=r.map((t,k)=>t-r[i]*matrix[i][k])});
 }
 const [a,b,c,d,e,f,g,l]=matrix.map(r=>r[8]),den=({x,y})=>g*x+l*y+1;
 const z=den(ref[0]);
 const points=poly.map(q=>{
 const {x,y}=q,D=den(q);if(D/z<.035)throw Error('Контур выходит за область надёжного масштаба. Выберите другой ракурс.');
 return {x:(a*x+b*y+c)/D,y:(d*x+e*y+f)/D}
 });
 let twice=0,per=0;
 for(let i=0;i<points.length;i++){
 const A=points[i],B=points[(i+1)%points.length];
 twice+=A.x*B.y-A.y*B.x;per+=Math.hypot(A.x-B.x,A.y-B.y);
 if(Math.hypot(A.x-B.x,A.y-B.y)<.001)throw Error('Точки повторяются. Контур замыкается сам.');
 for(let j=i+2;j<points.length;j++){
 if(i===0&&j===points.length-1)continue;
 const C=points[j],D=points[(j+1)%points.length];
 if(['x','y'].some(k=>Math.max(A[k],B[k])<Math.min(C[k],D[k])||Math.min(A[k],B[k])>Math.max(C[k],D[k])))continue;
 if(cross(A,B,C)*cross(A,B,D)<=0&&cross(C,D,A)*cross(C,D,B)<=0)throw Error('Границы пересекаются. Исправьте порядок точек.')
 }
 }
 if(Math.abs(twice)<.01||!Number.isFinite(twice))throw Error('Уточните контур.');
 return [Math.abs(twice)/2,per]
}
if($('photo')){
 const can=$('plot'),ctx=can.getContext('2d');let points=[],photo=null,example=true,error='',serial=0;
 const round=x=>Math.ceil(x-1e-8);
 function draw(){
 const W=can.width,H=can.height;
 if(photo)ctx.drawImage(photo,0,0,W,H);else{
 ctx.fillStyle='#56735b';ctx.fillRect(0,0,W,H);ctx.fillStyle='#a4bca0';
 for(let i=0;i<W;i+=80)ctx.fillRect(i,0,40,H);
 ctx.fillStyle='#dbd1b7';ctx.fillRect(120,60,720,480);ctx.strokeStyle='#b2a990';ctx.lineWidth=2;
 for(let y=60;y<=540;y+=60)for(let x=120;x<840;x+=120)if(y<540)ctx.strokeRect(x,y,120,60);
 }
 const line=(pts,color,close,number)=>{
 if(!pts.length)return;
 ctx.lineWidth=W/190;ctx.strokeStyle=color;ctx.beginPath();pts.forEach(q=>ctx.lineTo(q.x,q.y));if(close)ctx.closePath();
 ctx.fillStyle=color+'39';if(close)ctx.fill();ctx.stroke();
 pts.forEach(({x,y},i)=>{ctx.beginPath();ctx.arc(x,y,W/(number?55:82),0,Math.PI*2);ctx.fillStyle=color;ctx.fill();ctx.lineWidth=2;ctx.strokeStyle='white';ctx.stroke();
 if(number){ctx.font='bold '+W/42+'px Arial';ctx.textAlign='center';ctx.fillStyle='#152a21';ctx.fillText(i+1,x,y+W/125)}})
 };
 const ref=points.slice(0,4),poly=points.slice(4);
 line(poly,'#076c60',poly.length>=3,false);line(ref,'#ffae46',ref.length===4,true);
 $('how39').textContent=(example?'Учебная схема. ':'Ваш снимок. ')+(ref.length<4?'Укажите угол № '+(ref.length+1)+' из 4.':'Отметьте границу мощения. Точек — '+poly.length+'. Минимум 3.');
 const warn=t=>report(t,'Фотография никуда не отправляется.','', '',false);
 if(error)return warn(error);
 if(!example&&!photo)return warn('Выберите фотографию.');
 if(![...$('photo').querySelectorAll('input[type=number]')].every(x=>x.validity.valid))return warn('Проверьте размеры, запас и упаковку.');
 if(ref.length<4)return warn('Нужны 4 угла для масштаба.');
 try{
 if(poly.length<3){measure(ref,ref,n('rw'),n('rh'));return warn('Отметьте контур участка.')}
 const [area,per]=measure(ref,poly,n('rw'),n('rh')),net=area-n('exclude');
 if(net<=0)return warn('Вычеты должны быть меньше площади участка.');
 const gross=net*(1+n('reserve39')/100),count=round(gross*1e6/(n('len')*n('wid'))),packs=round(gross/n('pack'));
 report((example?'Пример · ':'Ориентировочно · ')+fmt(net)+' м² · '+fmt(count)+' шт. · '+fmt(packs)+' уп.','Внешний контур — '+fmt(area)+' м², периметр — '+fmt(per)+' м. С запасом '+fmt(n('reserve39'))+'% нужно '+fmt(gross)+' м². При покупке целыми упаковками — '+fmt(packs*n('pack'))+' м². Штуки и упаковки рассчитаны отдельно.','Прошу уточнить расчёт мощения.','Модуль '+n('len')+' × '+n('wid')+' мм, упаковка '+n('pack')+' м².')
 }catch(e){warn(e.message)}
 }
 function demo(){
 serial++;photo=null;example=true;error='';$('file').value='';can.width=960;can.height=600;
 points=[[240,120],[720,120],[720,480],[240,480],[120,60],[840,60],[840,540],[120,540]].map(([x,y])=>({x,y}));
 for(const [k,v]of Object.entries({rw:4,rh:3,exclude:0,reserve39:7,len:200,wid:100,pack:1.2}))$(k).value=v;draw()
 }
 $('file').onchange=async()=>{
 const f=$('file').files[0];if(!f)return;
 const token=++serial;example=false;points=[];photo=null;error='Загрузка снимка…';draw();
 const url=URL.createObjectURL(f);
 try{
 const img=new Image();img.src=url;await img.decode();if(token!==serial)return;
 const scale=Math.min(1600/img.width,2000/img.height);
 can.width=Math.round(img.width*scale);can.height=Math.round(img.height*scale);photo=img;error='';$('rw').value='';$('rh').value='';$('exclude').value=0
 }catch{if(token===serial)error='Выберите доступный файл JPEG, PNG или WebP.'}finally{URL.revokeObjectURL(url);draw()}
 };
 can.onclick=e=>{if(error||points.length>120)return;const rect=can.getBoundingClientRect();points.push({x:(e.clientX-rect.left)*can.width/rect.width,y:(e.clientY-rect.top)*can.height/rect.height});draw()};
 $('photo').oninput=e=>{if(e.target.type==='number')draw()};$('back').onclick=()=>{points.pop();draw()};$('clean').onclick=()=>{points=[];draw()};$('polygon').onclick=()=>{points=points.slice(0,4);draw()};$('demo').onclick=demo;demo()
}
})();
