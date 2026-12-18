const activity=[];
function logAction(label){
 activity.unshift({label,time:new Date().toLocaleTimeString('vi-VN')});
}
function management(key){
 const history=key==='lich-su';
 const content=history?
 activity.map(a=>`<div class="record"><div class="name">${esc(a.label)}</div><small>${a.time}</small></div>`).join('')||'<p>Chưa có thay đổi trong phiên này.</p>':
 `<div class="tools"><h2>Tài khoản học sinh</h2><input id="search" type="search" aria-label="Tìm học sinh" placeholder="Tìm theo tên học sinh"></div>
 ${accounts.map((a,i)=>`<div class="record" data-user="${i}">
 <i>${i+1}</i><div class="name">${esc(a.name)}<small>${rooms.filter(r=>r.students.some(s=>s.account===i)).map(r=>esc(r.name)).join(' · ')}</small></div>
 ${tag(a.active?'Hoạt động':'Đã khóa',a.active?'':'red')}
 <button data-toggle="${i}">${a.active?'Khóa':'Mở khóa'}</button></div>`).join('')}
 <p hidden id="missing">Không tìm thấy học sinh.</p>`;
 return `<div class="class-heading"><div><h2>Ánh Duyên Dương</h2><p>Giáo viên · Quản trị viên</p></div>${tag(accounts.length+' tài khoản học sinh')}</div>
 <div class="tabs"><a href="#quan-tri" ${history?'':'aria-current="page"'}>Tài khoản</a><a href="#quan-tri/lich-su" ${history?'aria-current="page"':''}>Lịch sử thao tác</a></div>
 <article><small>Thay đổi chỉ áp dụng cho dữ liệu mẫu trong phiên này.</small><br>${content}</article>`;
}
document.addEventListener('input',e=>{
 if(e.target.id!=='search')return;
 const term=e.target.value.toLowerCase().trim();
 document.querySelectorAll('[data-user]').forEach(el=>{
 el.hidden=!accounts[el.dataset.user].name.toLowerCase().includes(term);
 });
 $('#missing').hidden=!!$('[data-user]:not([hidden])');
});
const lectures=[
 {title:'Căn bậc hai số học',chapter:'Chương 3',groups:[0,1],live:true,formula:'√49 = 7'},
 {title:'Phương pháp thế',chapter:'Chương 2',groups:[0,3],live:true,formula:'x + y = 5'},
 {title:'Phương trình tích',chapter:'Chương 1',groups:[1],live:false,formula:'(x − 1)(x + 2)'}
];
function library(){
 return `<div class="class-heading"><div><h2>${lectures.length} bài giảng</h2><p>Chọn một video để dùng cho nhiều lớp.</p></div><button class="primary" data-lecture="-1">+ Thêm bài giảng</button></div>
 <div class="library-card">${lectures.map((l,i)=>`<article>
 <div class="cover c${i%3}">${tag(l.live?'Đã xuất bản':'Bản nháp',l.live?'':'amber')}${l.formula||icon(6)}</div>
 <small>${esc(l.chapter)}</small><h2>${esc(l.title)}</h2>
 <small>${l.groups.map(g=>esc(rooms[g].name)).join(' · ')||'Chưa chọn lớp'}</small>
 <div class="between"><small>${l.file?'Video cục bộ':'Bài mẫu'}</small><button data-lecture="${i}">Chỉnh sửa →</button></div></article>`).join('')}</div>
 <br><small>Bản demo chỉ xem video trên thiết bị. Tải lại trang sẽ xóa thay đổi.</small>`;
}
function lectureForm(index){
 const item=lectures[index]||{title:'',chapter:'',groups:[]};
 $('#detail').innerHTML=`<h2 id="title">${index<0?'Thêm':'Chỉnh sửa'} bài giảng</h2>
 <form id="lecture">
 <label>Tên bài giảng<input name="title" required maxlength="120" value="${esc(item.title)}" placeholder="Ví dụ: Căn bậc hai số học"></label>
 <label>Chương<input name="chapter" required maxlength="70" value="${esc(item.chapter)}" placeholder="Chương 3"></label>
 <label>Chọn video<input type="file" name="video" accept="video/*"></label>
 <small id="filename">Chỉ xem trước trên thiết bị. Video không được gửi lên máy chủ.</small>
 <video controls hidden playsinline></video>
 <label>Đính kèm tài liệu PDF<input type="file" name="pdf" accept="application/pdf"></label>
 <small>${item.pdf?esc(item.pdf.name):''}</small>
 <fieldset><legend>Lớp được phép xem</legend>${rooms.map((r,i)=>`<label><input type="checkbox" name="groups" value="${i}" ${item.groups.includes(i)?'checked':''}>${esc(r.name)}</label>`).join('')}</fieldset>
 <p role="alert"></p><div class="controls"><button value="draft">Lưu nháp</button><button value="publish" class="primary">Xuất bản thử</button></div></form>`;
 const form=$('#lecture'), video=$('#lecture video');
 let file=item.file, url;
 function preview(){
 if(url)URL.revokeObjectURL(url);
 url=URL.createObjectURL(file);
 video.src=url;
 video.hidden=false;
 $('#filename').textContent=file.name+' · Chỉ xem trên thiết bị';
 }
 if(file)preview();
 form.elements.video.onchange=e=>{
 if(e.target.files.length){file=e.target.files[0];preview()}
 };
 $('dialog').addEventListener('close',()=>{
 video.pause();
 if(url)URL.revokeObjectURL(url);
 },{once:true});
 form.onsubmit=e=>{
 e.preventDefault();
 const data=new FormData(form);
 const groups=data.getAll('groups').map(Number);
 const live=e.submitter.value==='publish';
 const title=data.get('title').trim(),chapter=data.get('chapter').trim();
 const error=$('#lecture [role=alert]');
 if(!title||!chapter){error.textContent='Vui lòng nhập tên bài giảng và chương.';return}
 if(live&&(!groups.length||(!item.formula&&!file))){
 error.textContent='Chọn video và ít nhất một lớp trước khi xuất bản thử.';return;
 }
 const entry={...item,title,chapter,groups,live,file,pdf:form.elements.pdf.files[0]||item.pdf};
 if(index<0)lectures.unshift(entry);
 else lectures[index]=entry;
 logAction((live?'Xuất bản thử · ':'Lưu nháp · ')+title);
 $('dialog').close();
 render();
 };
 $('dialog').showModal();
}
document.addEventListener('click',e=>{
 const button=e.target.closest('button');
 if(!button)return;
 if(button.hasAttribute('data-lecture'))lectureForm(Number(button.dataset.lecture));
 if(button.hasAttribute('data-toggle')){
 const a=accounts[button.dataset.toggle];
 a.active=!a.active;
 logAction((a.active?'Mở khóa · ':'Khóa · ')+a.name);
 const search=$('#search').value;
 $('#page').innerHTML=management();
 $('#search').value=search;
 $('#search').dispatchEvent(new Event('input',{bubbles:true}));
 }
});
