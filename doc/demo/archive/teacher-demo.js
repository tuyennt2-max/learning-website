const $ = s => document.querySelector(s);
const esc = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const names=['Nguyễn Minh Anh','Trần Gia Hân','Lê Bảo Ngọc','Phạm Tuấn Kiệt','Đỗ Thanh Tâm','Vũ Nhật Minh','Ngô Hải Yến','Lý Quốc Bảo'];
const modes=['Trực tuyến','Tại lớp'];
const statuses=['Chưa điểm danh','Có mặt','Đi muộn','Vắng'];
const fees=['Chưa đóng','Đã đóng'];
const rooms=[
 ['Toán 9A',0,'Thứ 2, 4 · 18:30',8],
 ['Toán 9B',1,'Thứ 3, 5 · 19:00',6],
 ['Toán 8A',1,'Thứ 4, 6 · 17:00',7],
 ['Ôn thi vào 10',0,'Thứ 7, CN · 08:00',5]
].map(([name,mode,schedule,size],k)=>({
 name,mode,schedule,students:names.slice(0,size).map((name,i)=>({
 account:(i+k)%names.length,name:names[(i+k)%names.length],status:i<5?1:0,score:i<4?9-i*0.5:'',note:i===0?'Trình bày rõ ràng':'',paid:i%4?1:0
 }))
}));
const tabs=['Học sinh','Điểm danh','Điểm và nhận xét','Học phí'];
const routes=['hoc-sinh','diem-danh','diem','hoc-phi'];
const paths=['M3 4h7v7H3zM14 4h7v7h-7zM3 15h7v6H3zM14 15h7v6h-7z','M3 6h18v15H3zM7 3v6m10-6v6M3 12h18','M12 3a4 4 0 1 0 .1 0M4 21a8 8 0 0 1 16 0','M3 4h18v17H3zM7 12l4 4 6-7','M4 21V11m8 10V4m8 17V8','M2 5h20v14H2zM2 10h20M6 15h4'];
paths.push('M3 5h13v14H3zM16 10l6-4v12l-6-4','M12 2l9 4v6q0 6-9 10-9-4-9-10V6zM8 12l3 3 5-6');
const icon=i=>`<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[i]}"/></svg>`;
const options=(labels,n)=>labels.map((x,i)=>`<option value="${i}" ${i===n?'selected':''}>${esc(x)}</option>`).join('');
const tag=(text,color='')=>`<span class="tag ${color}">${text}</span>`;
const roomLink=(id,t=0)=>'#'+routes[t]+'/'+id;
let id=0, tab=-1, mode=-1;
function overview(calendar){
 const students=rooms.flatMap(r=>r.students);
 const metrics=[['Lớp đang dạy',rooms.length],['Lượt ghi danh',students.length],['Chưa điểm danh',students.filter(x=>!x.status).length],['Chưa đóng học phí',students.filter(x=>!x.paid).length]];
 return `<div class="metrics">${metrics.map(([label,n])=>`<article><small>${label}</small><strong>${n}</strong></article>`).join('')}</div>
 <article><div class="tools"><h2>${calendar?'Lịch dạy hằng tuần':'Danh sách lớp'}</h2>
 <div class="controls"><select aria-label="Hình thức học" id="mode">${options(['Mọi hình thức',...modes],mode+1)}</select><button class="primary" id="create">+ Tạo lớp</button></div></div>
 ${rooms.map((r,i)=>mode!==-1&&r.mode!==mode?'':`<div class="record">
 <i class="${['','purple','amber','blue'][i%4]}">${icon(calendar?1:0)}</i>
 <div class="name">${esc(calendar?r.schedule:r.name)}</div>
 ${tag(modes[r.mode],r.mode?'purple':'')}
 <div class="schedule">${esc(calendar?r.name:r.schedule)}</div>
 <div class="size">${r.students.length} học sinh</div>
 <a class="tag blue" href="${roomLink(i,calendar?1:0)}">${calendar?'Điểm danh':'Quản lý'} →</a></div>`).join('')}</article>`;
}
function studentRow(s,i){
 const name=esc(s.name);
 const select=(labels,value)=>`<select name="value${i}" aria-label="${tabs[tab]} · ${name}">${options(labels,value)}</select>`;
 const field=[
 tag(statuses[s.status],['amber','','blue','red'][s.status])+tag(fees[s.paid],s.paid?'':'amber'),
 select(statuses,s.status),
 `<input class="score" type="number" min="0" max="10" step="0.1" name="value${i}" aria-label="Điểm · ${name}" placeholder="/10" value="${s.score}"><input class="note" name="note${i}" aria-label="Nhận xét · ${name}" value="${esc(s.note)}" placeholder="Nhận xét riêng">`,
 select(fees,s.paid)
 ][tab];
 return `<div class="record"><i>${i+1}</i><div class="name">${name}</div>${field}</div>`;
}
function detail(){
 const r=rooms[id];
 const action=tab===0?'<button type="button" id="add">+ Thêm học sinh</button>':r.students.length?'<button class="primary">Lưu thay đổi</button>':'';
 return `<a href="#lop">← Tất cả lớp</a>
 <div class="class-heading"><div><h2>${esc(r.name)}</h2><p>${modes[r.mode]} · ${esc(r.schedule)} · ${r.students.length} học sinh</p></div>
 <select id="room" aria-label="Chuyển lớp">${options(rooms.map(x=>x.name),id)}</select></div>
 <div class="tabs">${tabs.map((x,i)=>`<a href="${roomLink(id,i)}" ${tab===i?'aria-current="page"':''}>${x}</a>`).join('')}</div>
 <article><form id="edit"><div class="between"><h2>${['Danh sách học sinh','Buổi 06 · 16/12','Bài kiểm tra 15 phút','Học phí tháng 12'][tab]}</h2>${action}</div>
 <div role="status" class="notice"></div>
 ${r.students.map(studentRow).join('')||'<p>Lớp chưa có học sinh.</p>'}</form></article>`;
}
function render(){
 const [route,key]=location.hash.slice(1).split('/');
 tab=routes.indexOf(route);
 if(Number.isInteger(Number(key))&&rooms[Number(key)])id=Number(key);
 const extra=['bai-giang','quan-tri'];
 const index=extra.includes(route)?6+extra.indexOf(route):tab>=0?tab+2:route==='lich'?1:0;
 const labels=['Quản lý lớp','Lịch dạy',...tabs,'Thư viện bài giảng','Quản trị hệ thống'];
 $('h1').textContent=labels[index];
 $('nav').innerHTML=labels.map((x,i)=>`<a href="${i===0?'#lop':i===1?'#lich':i>=6?'#'+extra[i-6]:roomLink(id,i-2)}" ${index===i?'aria-current="page"':''}>${icon(i)}${x}</a>`).join('');
 $('#page').innerHTML=index===6?library():index===7?management(key):tab<0?overview(index===1):detail();
 $('nav [aria-current]').scrollIntoView({inline:'nearest',block:'nearest'});
 window.scrollTo(0,0);
}
function createForm(room){
 const title=room?'Tạo lớp':'Thêm học sinh';
 $('#detail').innerHTML=`<h2 id="title">${title}</h2><form id="new">
 <label>${room?'Tên lớp':'Họ và tên'}<input name="label" required maxlength="50" pattern=".*\\S.*"></label>
 ${room?`<label>Hình thức<select name="mode">${options(modes,0)}</select></label><label>Lịch học<input name="schedule" required maxlength="70" placeholder="Thứ 2, 4 · 18:30"></label>`:''}
 <button class="primary">${title}</button></form>`;
 $('dialog').showModal();
 $('#new').onsubmit=e=>{
 e.preventDefault();
 const data=new FormData(e.target);
 const name=data.get('label').trim();
 $('dialog').close();
 if(room){
 rooms.push({name,mode:Number(data.get('mode')),schedule:data.get('schedule'),students:[]});
 logAction("Tạo lớp "+name);
 mode=-1;
 location.hash=roomLink(rooms.length-1);
 }else{
 rooms[id].students.push({account:accounts.push({name,active:true})-1,name,status:0,paid:0,score:'',note:''});
 render();
 }
 };
}
$('#page').onclick=e=>{
 if(['create','add'].includes(e.target.id))createForm(e.target.id==='create');
};
$('#page').onchange=e=>{
 const el=e.target;
 if(el.id==='mode'){mode=Number(el.value)-1;render()}
 if(el.id==='room')location.hash=roomLink(el.value,tab);
};
$('#page').oninput=()=>{if($('.notice'))$('.notice').textContent='Chưa lưu thay đổi'};
$('#page').onsubmit=e=>{
 e.preventDefault();
 const data=new FormData(e.target);
 rooms[id].students.forEach((s,i)=>{
 const value=data.get('value'+i);
 if(tab===1)s.status=Number(value);
 if(tab===2){s.score=value;s.note=data.get('note'+i)}
 if(tab===3)s.paid=Number(value);
 });
 logAction(tabs[tab]+' · '+rooms[id].name);
 $('.notice').textContent='Đã lưu trong phiên demo ✓';
};
const accounts=names.map(name=>({name,active:true}));
window.addEventListener('hashchange',render);
render();
