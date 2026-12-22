from pathlib import Path
import hashlib

ROOT=Path('.')
paths=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
for p in paths:
    if not p.is_file(): raise SystemExit(f'Missing runtime: {p}')
base=paths[0].read_text(encoding='utf-8')
anchor='<h3>ثبت‌های حضور و غیاب</h3>'
if base.count(anchor)!=1: raise SystemExit('Attendance page anchor not unique')
base=base.replace(anchor, '<div class="list"><button type="button" onclick="attendanceReportPage()">گزارش حضور و غیاب</button></div>'+anchor,1)
marker='function deleteAttendance(i){'
if base.count(marker)!=1: raise SystemExit('Attendance delete function anchor not unique')
code=r"""
function attendanceReportPage(){
 const records=load('records:حضور و غیاب'), people=[...load('records:مهندسین').map(p=>({...p,_kind:'مهندس'})),...load('records:کارمندان').map(p=>({...p,_kind:'کارمند'}))];
 const today=new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'});
 view.innerHTML=`<div class="page"><button class="back" type="button" onclick="attendancePage()">بازگشت</button><h2>گزارش حضور و غیاب</h2><label>نوع گزارش</label><select id="attKind"><option value="">تشخیص خودکار از جستجو</option><option value="کارمند">پرسنل</option><option value="مهندس">مهندس</option></select><label>جستجوی نام یا کد پرسنلی</label><input id="attSearch" placeholder="نام، نام خانوادگی یا کد پرسنلی"><label>از تاریخ</label><input id="attFrom" value=""><label>تا تاریخ</label><input id="attTo" value="${today}"><button type="button" onclick="buildAttendancePreview()">نمایش پیش‌نمایش گزارش</button><p class="muted">عنوان گزارش بر اساس نوع شخص انتخاب‌شده یا نتیجه جستجو به‌صورت خودکار تعیین می‌شود.</p></div>`;
 window._attendancePeople=people; window._attendanceRecords=records;
}
function attendanceMinutes(a,b){
 if(!a||!b||!/^\d{1,2}:\d{2}$/.test(a)||!/^\d{1,2}:\d{2}$/.test(b))return 0;
 let [ah,am]=a.split(':').map(Number),[bh,bm]=b.split(':').map(Number),d=bh*60+bm-(ah*60+am);if(d<0)d+=1440;return d;
}
function attendanceFaTime(n){return Math.floor(n/60).toLocaleString('fa-IR')+' ساعت و '+(n%60).toLocaleString('fa-IR')+' دقیقه'}
function buildAttendancePreview(){
 const people=window._attendancePeople||[], records=window._attendanceRecords||[], kind=document.getElementById('attKind').value, q=document.getElementById('attSearch').value.trim().toLocaleLowerCase('fa'), from=document.getElementById('attFrom').value.trim(),to=document.getElementById('attTo').value.trim();
 const personMap=new Map(people.map(p=>{let name=String(p['نام و نام خانوادگی']||[p['نام'],p['نام خانوادگی']].filter(Boolean).join(' ')).trim();return [name,p]}));
 let matched=records.map(r=>({r,p:personMap.get(String(r['شخص']||'').trim())})).filter(x=>x.p&&(!kind||x.p._kind===kind)&&(!q||[x.r['شخص'],x.p['کد پرسنلی'],x.p['سمت'],x.p['تخصص']].join(' ').toLocaleLowerCase('fa').includes(q))&&(!from||String(x.r['تاریخ']||'')>=from)&&(!to||String(x.r['تاریخ']||'')<=to));
 let chosenKind=kind||(matched.length&&matched.every(x=>x.p._kind==='مهندس')?'مهندس':matched.length&&matched.every(x=>x.p._kind==='کارمند')?'کارمند':'');
 let title=chosenKind==='مهندس'?'گزارش حضور و غیاب مهندس':'گزارش حضور و غیاب پرسنل';
 let total=0, rows=matched.map((x,i)=>{let mins=attendanceMinutes(x.r['ورود'],x.r['خروج']);total+=mins;return `<tr><td>${(i+1).toLocaleString('fa-IR')}</td><td>${esc(x.p['کد پرسنلی']||'—')}</td><td>${esc(x.p['سمت']||x.p['تخصص']||'—')}</td><td>${esc(x.r['شخص']||'')}</td><td>${esc(x.r['ورود']||'—')}</td><td>${esc(x.r['خروج']||'—')}</td><td>${mins?attendanceFaTime(mins):esc(x.r['وضعیت']||'—')}</td></tr>`}).join('');
 view.innerHTML=`<div class="page attendancePrintPage"><button class="back" type="button" onclick="attendanceReportPage()">بازگشت</button><button type="button" onclick="window.print()">چاپ / ذخیره PDF</button><section id="attendanceReportPaper" dir="rtl"><style>@media print{body{background:#fff!important}.attendancePrintPage{padding:0!important;margin:0!important;max-width:none!important}.attendancePrintPage>.back,.attendancePrintPage>button{display:none!important}#attendanceReportPaper{display:block!important}}#attendanceReportPaper{font-family:Tahoma,Arial,sans-serif;color:#17231e;font-size:12px;line-height:1.8}.att-head{text-align:center;border-bottom:2px solid #263f34;padding:8px 0 12px;margin-bottom:12px}.att-head h2{font-size:18px;margin:0}.att-head h3{font-size:14px;margin:4px 0}.att-dates{text-align:center;margin:10px 0}#attendanceReportPaper table{width:100%;border-collapse:collapse;table-layout:fixed}#attendanceReportPaper th,#attendanceReportPaper td{border:1px solid #7b8981;padding:6px 3px;text-align:center;overflow-wrap:anywhere}#attendanceReportPaper th{background:#e8eee9}#attendanceReportPaper .att-total{font-weight:bold;margin:12px 0}.att-signs{display:flex;gap:12px;margin-top:30px;page-break-inside:avoid}.att-signs>div{border:1px solid #89958d;min-height:90px;flex:1;text-align:center;padding:8px}@page{size:A4 portrait;margin:12mm}</style><header class="att-head"><h2>شرکت صنعتی و معدنی گوهر زمین ایران</h2><div>سامانه مدیریت هوشمند معادن</div><h3>${title}</h3></header><div class="att-dates">از تاریخ: ${esc(from||'ابتدای سوابق')} &nbsp;&nbsp; تا تاریخ: ${esc(to||'امروز')}</div><table><thead><tr><th>ردیف</th><th>کد پرسنلی</th><th>سمت</th><th>نام نام خانوادگی</th><th>ساعت ورود</th><th>ساعت خروج</th><th>محاسبه هر روز</th></tr></thead><tbody>${rows||'<tr><td colspan="7">موردی برای گزارش یافت نشد.</td></tr>'}</tbody></table><div class="att-total">جمع کل ساعات کاری: ${attendanceFaTime(total)}</div><footer class="att-signs"><div>کارفرمایان<br><br>امضاء و مهر:</div><div>${chosenKind==='مهندس'?'مهندس':'کارمند'}<br><br>نام و امضاء:</div></footer></section></div>`;
}
"""
base=base.replace(marker,code+'\n'+marker,1)
for p in paths:p.write_text(base,encoding='utf-8')
hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
if len(hashes)!=1:raise SystemExit('Runtime mirrors are not synchronized')
print('Attendance report and print preview added; runtime mirrors synchronized.')

# Trigger build with the workflow step enabled.
