const $ = s => document.querySelector(s);
const names = ['Trang chủ','Video bài giảng','Kho tài liệu','Bài tập','Điểm danh','Điểm và nhận xét'];
const routes = ['trang-chu','video','tai-lieu','bai-tap','diem-danh','ket-qua'];
const paths = [
 'M3 10 12 3l9 7v11h-7v-7h-4v7H3Z',
 'M3 4h18v16H3z M10 9l5 3-5 3Z',
 'M2 6h8l2 2h10v12H2Z',
 'M8 5H4v16h16V5h-4M8 3h8v5H8Zm0 11 3 3 5-6',
 'M3 5h18v16H3zM7 3v4m10-4v4M3 10h18M9 15l2 2 4-4',
 'M4 20V12h3v8zM11 20V8h3v12zM18 20V4h3v16z'
];
const icon = i => `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[i]}"/></svg>`;
const tag = (text,color='') => `<span class="tag ${color}">${text}</span>`;
const button = (text,action,style='') => `<button class="${style}" data-action="${action}">${text}</button>`;
const row = (i,name,description,end) => `<div class="row"><i class="${['','blue','amber','purple','','blue'][i]}">${icon(i)}</i><div><h3>${name}</h3><small>${description}</small></div>${end}</div>`;
const summary = items => '<div class="summary">'+items.map(([label,num])=>`<div><small>${label}</small><strong>${num}</strong></div>`).join('')+'</div>';
const tabs = labels => '<div class="tabs">'+labels.map((x,i)=>button(x,'filter:'+i)).join('')+'</div>';
const chapters = ['Phương trình','Hệ phương trình','Căn bậc hai'];
const lessons = [
 ['Phương trình bậc nhất','2x + 4 = 10','2x = 6','x = 3'],
 ['Phương trình tích','(x − 1)(x + 2) = 0','x − 1 = 0 hoặc x + 2 = 0','x = 1 hoặc x = −2'],
 ['Phương trình chứa ẩn ở mẫu','6 / x = 2 (x ≠ 0)','2x = 6','x = 3'],
 ['Phương pháp thế','x + y = 5 và x − y = 1','x = y + 1 nên 2y + 1 = 5','y = 2 và x = 3'],
 ['Phương pháp cộng đại số','x + y = 7 và x − y = 3','Cộng hai phương trình được 2x = 10','x = 5 và y = 2'],
 ['Bài toán tổng và hiệu','Tổng là 20, hiệu là 4','Số lớn bằng (20 + 4) / 2','Hai số là 12 và 8'],
 ['Căn bậc hai số học','√49 = ?','7² = 49 và 7 ≥ 0','√49 = 7'],
 ['Rút gọn căn thức','√72 = ?','√72 = √(36 × 2)','√72 = 6√2'],
 ['So sánh căn thức','So sánh √5 và 2','5 > 4 nên √5 > √4','√5 > 2']
];
const docs = [
 ['Đề ôn tập giữa kỳ','Đề thi','1. Giải phương trình 3x + 2 = 17.\n2. Tìm hai số có tổng 18 và hiệu 6.'],
 ['Công thức căn thức','Công thức','Với a, b ≥ 0 ta có √(ab) = √a × √b.\nVí dụ  √50 = √25 × √2 = 5√2.'],
 ['Chuyên đề hệ phương trình','Chuyên đề','Phương pháp thế\n1. Biểu diễn một ẩn theo ẩn còn lại.\n2. Thế vào phương trình thứ hai.\n3. Giải rồi thay ngược lại để tìm ẩn còn lại.'],
 ['Phiếu luyện tập số 6','Phiếu học tập','Rút gọn các biểu thức √18, √32, √98.\nGợi ý tìm thừa số chính phương trước khi đưa ra ngoài dấu căn.']
];
const quizzes = [
 ['Luyện tập căn thức','√81 bằng bao nhiêu?',['8','9','10'],1,'9² = 81 và 9 là số không âm.'],
 ['Ôn tập hệ phương trình','Nếu x + y = 8 và x − y = 2 thì x bằng bao nhiêu?',['3','4','5'],2,'Cộng hai phương trình ta có 2x = 10.'],
 ['Phương trình bậc nhất','Giải 3x = 12.',['4','6','9'],0,'Chia hai vế cho 3.']
];
const watched = new Set([0,1,2,3,4,5]);
const answers = [null,null,0];
let filter=0, page=0;
const dialog=$('dialog');
function show(title,body){
 $('#detail').innerHTML='<h2 id="title">'+title+'</h2>'+body;
 if(!dialog.open) dialog.showModal();
}
function home(){
 const count=Number(watched.has(6))+Number(answers[0]!==null)+Number(answers[1]!==null);
 $('#message').textContent=count===3?'Bạn đã hoàn thành kế hoạch tuần này!':'Bạn còn '+(3-count)+' nhiệm vụ trong tuần này. Cùng cố gắng nhé!';
 const percent=Math.round(watched.size/9*100);
 return `<div class="grid"><div class="stack">
 <article><div class="between"><h2>Kế hoạch tuần này</h2>${tag(count+'/3 hoàn thành')}</div>
 ${row(1,lessons[6][0],'Thứ hai · Xem video',button(watched.has(6)?'Xem lại':'Xem bài','lesson:6:1','primary'))}
 ${[0,1].map(i=>row(3,quizzes[i][0],['Thứ tư','Thứ sáu'][i]+' · Bài tập',button(answers[i]===null?'Làm bài':'Đã nộp ✓','quiz:'+i))).join('')}
 </article>
 <article><div class="between"><h2>Bảng xếp hạng tuần</h2>${button('Cơ cấu thưởng ↗','reward','link')}</div>
 <div class="podium">${[['Gia Hân',920,2],['Tuấn Kiệt',980,1],['Bảo Ngọc',890,3]].map(([name,points,rank])=>`<div><i>${name.split(' ').map(x=>x[0]).join('')}</i>${name}<small>${points} điểm</small><b>${rank}</b></div>`).join('')}</div>
 ${row(5,'Minh Anh (bạn)','820 điểm',tag('Hạng 5'))}</article></div>
 <article><h2>Lộ trình học tập</h2><div class="ring" style="--progress:${percent}%">${percent}%</div>
 <center>Đã xem ${watched.size}/9 bài giảng</center>
 ${chapters.map((x,i)=>{
 const n=[0,1,2].filter(j=>watched.has(i*3+j)).length;
 return `<div class="chapter"><small>Chương ${i+1}</small><div class="between"><b>${x}</b>${n}/3</div><progress aria-label="${x}" value="${n}" max="3"></progress></div>`;
 }).join('')}<br><a class="tag" href="#video">Xem bài giảng →</a></article></div>`;
}
function videos(){
 return tabs(['Tất cả',...chapters.map((_,i)=>'Chương '+(i+1))])+'<div class="stack">'+chapters.map((x,i)=>filter&&filter!==i+1?'':`<article><h2>Chương ${i+1} · ${x}</h2>${lessons.slice(i*3,i*3+3).map(([name],j)=>{
 const k=i*3+j;
 return row(1,name,'Bài '+(k+1)+' · '+(watched.has(k)?'Đã xem ✓':'Chưa xem'),button('▷ Xem thử','lesson:'+k+':1'));
 }).join('')}</article>`).join('')+'</div>';
}
function documents(){
 return tabs(['Tất cả',...docs.map(d=>d[1])])+'<article><h2>Tài liệu Toán 9A</h2>'+docs.map(([name,type],i)=>filter&&i+1!==filter?'':row(2,name,type+' · TXT',button('Xem tài liệu','doc:'+i))).join('')+'</article>';
}
function tasks(){
 const done=answers.filter(a=>a!==null).length;
 return summary([['Tổng bài tập',3],['Chưa làm',3-done],['Đã nộp',done]])+'<article><h2>Bài tập của tôi</h2>'+quizzes.map(([name],i)=>row(3,name,answers[i]===null?'Chưa làm · 1 câu hỏi':'Đã nộp',button(answers[i]===null?'Làm bài':'Xem kết quả','quiz:'+i,answers[i]===null?'primary':''))).join('')+'</article>';
}
function attendance(){
 const status=['Có mặt','Đi muộn','Vắng có phép'];
 const records=[0,1,0,2,0,0];
 return summary(status.map((x,i)=>[x,records.filter(y=>y===i).length]))+'<article><h2>Lịch sử điểm danh</h2>'+records.map((s,i)=>row(4,lessons[5-i][0],['12/10','09/10','05/10','02/10','28/09','25/09'][i]+' · '+['18:30','18:40 · muộn 10 phút','Nghỉ ốm'][s],tag(status[s],['','amber','red'][s]))).join('')+'</article>';
}
function results(){
 const data=[['Kiểm tra 15 phút',9,'Em giải hệ phương trình chính xác. Nhớ ghi đầy đủ kết luận.'],['Kiểm tra chương 1',8,'Em cần kiểm tra điều kiện xác định trước khi quy đồng.']];
 answers.forEach((a,i)=>{if(a!==null)data.push([quizzes[i][0],a===quizzes[i][3]?10:0,quizzes[i][4]])});
 return summary([['Trung bình',(data.reduce((s,d)=>s+d[1],0)/data.length).toFixed(1)],['Số bài',data.length],['Cao nhất',Math.max(...data.map(d=>d[1]))]])+'<article><h2>Điểm và nhận xét của bạn</h2>'+data.map(([name,score,note],i)=>row(5,name,(i<2?'Giáo viên · ':'Giải thích · ')+note,tag(score+'/10',score<5?'red':''))).join('')+'</article>';
}
function render(){
 $('h1').textContent=names[page];
 $('.hello').hidden=page!==0;
 $('#page').innerHTML=[home,videos,documents,tasks,attendance,results][page]();
 document.querySelectorAll('.tabs button').forEach((b,i)=>b.setAttribute('aria-pressed',i===filter));
}
function route(){
 dialog.close();
 filter=0;
 page=Math.max(0,routes.indexOf(location.hash.slice(1)));
 $('nav').innerHTML=names.map((name,i)=>`<a href="#${routes[i]}" ${page===i?'aria-current="page"':''}>${icon(i)}${name}</a>`).join('');
 render();
 $('nav [aria-current]').scrollIntoView({block:'nearest',inline:'nearest'});
 window.scrollTo(0,0);
}
document.addEventListener('click',event=>{
 const target=event.target.closest('[data-action]');
 if(!target)return;
 const [action,index,step]=target.dataset.action.split(':');
 const i=Number(index),n=Number(step);
 if(action==='filter'){filter=i;render()}
 if(action==='reward')show('Cơ cấu thưởng','<p>Chốt xếp hạng vào 20 giờ Chủ nhật hằng tuần.</p><p>Hạng 1 · Một bộ dụng cụ học tập</p><p>Hạng 2 · Một cuốn sổ tay</p><p>Hạng 3 · Một bộ bút viết</p><small>Thứ hạng và phần thưởng chỉ để minh họa.</small>');
 if(action==='doc'){
 const [name,,text]=docs[i];
 show(name,'<p>'+text.replaceAll('\n','<br>')+'</p><a class="tag" download="'+name+'.txt" href="data:text/plain;charset=utf-8,'+encodeURIComponent(text)+'">Tải xuống ↓</a>');
 }
 if(action==='lesson'){
 show(lessons[i][0],`<p>Mô phỏng video · Bước ${n}/3</p><div class="board">${lessons[i][n]}</div>${n>1?button('Quay lại','lesson:'+i+':'+(n-1)):''}${n===3?button('Hoàn thành','finish:'+i,'primary'):button('Tiếp theo →','lesson:'+i+':'+(n+1),'primary')}`);
 }
 if(action==='finish'){watched.add(i);dialog.close();render()}
 if(action==='answer'){answers[i]=n;render()}
 if(action==='quiz'||action==='answer'){
 const [name,q,opts,right,why]=quizzes[i],a=answers[i];
 show(name,'<p>'+q+'</p>'+(a===null?'<small>Chọn một đáp án để nộp bài.</small>'+opts.map((opt,j)=>button(opt,'answer:'+i+':'+j)).join(''):tag(a===right?'Chính xác · 10/10':'Chưa đúng · 0/10',a===right?'':'red')+'<p>Bạn chọn '+opts[a]+'. Đáp án đúng là '+opts[right]+'.</p><p>'+why+'</p><a class="tag" href="#ket-qua">Xem bảng điểm →</a>'));
 }
});
window.addEventListener('hashchange',route);
route();
