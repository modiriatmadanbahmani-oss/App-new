from pathlib import Path
import zipfile, tempfile, shutil, re, hashlib

ROOT=Path('.')
zip_path=ROOT/'Modiriat_Madan_FIX430_ReleaseReady.zip'
if not zip_path.exists():
    raise SystemExit('source ZIP not found')
PATCH=r"""
/* FIX506: complete driver periodic work statement with identity and finance ledger */
(function(){
 const _fix506Esc=v=>typeof esc==='function'?esc(String(v??'')):String(v??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const _fix506Digits=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/\D/g,'');
 const _fix506Money=v=>{let n=Number(String(v??0).replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 const _fix506Name=v=>String(v??'').replace(/\s+/g,' ').trim().toLocaleLowerCase('fa-IR');
 const _fix506Date=v=>{let s=String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[.\-]/g,'/');let m=s.match(/(\d{4})\/(\d{1,2})\/(\d{1,2})/);return m?m[1]+String(m[2]).padStart(2,'0')+String(m[3]).padStart(2,'0'):''};
 const _fix506DriverRecords=()=>{let out=[];for(const t of (typeof machineTypes!=='undefined'?machineTypes:[])){for(const r of load('records:'+t)){let name=r['نام و نام خانوادگی راننده']||[r['نام راننده'],r['نام خانوادگی راننده']||r['نام راننده خانوادگی']].filter(Boolean).join(' ');if(name)out.push({name:String(name).trim(),nid:r['کد ملی راننده']||r['کد ملی']||'',mine:r['معدن']||'',machine:t,record:r})}}return out};
 const _fix506Finance=(name,mine,from,to)=>{
   const key=_fix506Name(name), rows=[];
   const inRange=x=>{let d=_fix506Date(x['تاریخ']||x._date||'');return(!from||!d||d>=from)&&(!to||!d||d<=to)};
   for(const x of load('records:پرداخت قرارداد')){
     const who=x['نام شخص']||x['شخص']||x['دریافت کننده']||'';
     if(_fix506Name(who)===key&&(!mine||!x['معدن']||x['معدن']===mine)&&inRange(x))
       rows.push({date:x['تاریخ']||x._date||'',kind:x['نوع پرداخت']||'پرداخت قرارداد',desc:x['بابت']||x['یادداشت']||x['نوع پرداخت']||'',amount:_fix506Money(x['مبلغ']),source:'پرداخت قرارداد'});
   }
   for(const x of load('records:امور مالی')){
     if(x['منبع']==='ثبت پرداخت قرارداد')continue;
     const parties=[x['طرف حساب'],x['دریافت کننده'],x['نام شخص'],x['راننده'],x['شخص']].filter(Boolean).map(_fix506Name);
     if(!parties.includes(key)||(mine&&x['معدن']&&x['معدن']!==mine)||!inRange(x))continue;
     const kind=String(x['نوع']||'پرداخت'),desc=String(x['بابت']||x['توضیحات']||kind);
     rows.push({date:x['تاریخ']||x._date||'',kind,desc,amount:_fix506Money(x['مبلغ']),source:'امور مالی'});
   }
   const seen=new Set();return rows.filter(x=>{let k=[x.date,x.kind,x.desc,x.amount].join('|');if(seen.has(k))return false;seen.add(k);return true}).sort((a,b)=>_fix506Date(a.date).localeCompare(_fix506Date(b.date)));
 };
 window.driverWorkReportsPage=function(){
   view.innerHTML=`<div class="page"><button class="back" onclick="driverWorkPage()">بازگشت</button><h2>گزارش دوره‌ای کارکرد راننده‌ها</h2><label>از تاریخ شمسی</label><input id="dwReportFrom" type="date"><label>تا تاریخ شمسی</label><input id="dwReportTo" type="date"><label>انتخاب راننده</label><select id="dwReportDriver"><option value="">همه رانندگان</option>${sharedDriverDirectory().map(d=>'<option value="'+_fix506Esc(d.name)+'">'+_fix506Esc(d.name)+'</option>').join('')}</select><div class="list"><button type="button" onclick="buildDriverReport()">نمایش گزارش</button><button type="button" onclick="buildDriverReport();if(window._driverPeriodStatement)reportPrint()">چاپ / PDF A4</button></div><div id="dwReportRows"></div></div>`;
   window._reportName='گزارش دوره‌ای کارکرد راننده‌ها';window._reportData=[];window._filteredReport=[];window._driverPeriodStatement=null;
 };
 window.buildDriverReport=function(){
   const all=load('records:کارکرد راننده‌ها'),from=driverCalendarJalaliKey(dwReportFrom.value),to=driverCalendarJalaliKey(dwReportTo.value),selected=dwReportDriver.value||'';
   if(from&&to&&from>to){appToast('تاریخ شروع نباید بعد از تاریخ پایان باشد');return}
   const records=all.filter(r=>{let d=_fix506Date(r['تاریخ']||r._date||''),n=_fix506Name(r['نام راننده']||r['نام و نام خانوادگی راننده']);return(!selected||n===_fix506Name(selected))&&(!from||!d||d>=from)&&(!to||!d||d<=to)});
   const grouped=new Map();
   for(const r of records){const name=String(r['نام راننده']||r['نام و نام خانوادگی راننده']||'بدون نام').trim(),key=_fix506Name(name);if(!grouped.has(key))grouped.set(key,{name,mine:r['معدن']||'',works:[],total:0,minutes:0});let g=grouped.get(key);g.works.push(r);g.total+=_fix506Money(r['مبلغ کارکرد برآوردی']);g.minutes+=Number(r['کارکرد خالص (دقیقه)'])||0;if(!g.mine)g.mine=r['معدن']||''}
   const contracts=_fix506DriverRecords();
   const reports=[...grouped.values()].map(g=>{const c=contracts.find(x=>_fix506Name(x.name)===_fix506Name(g.name)&&(!g.mine||!x.mine||x.mine===g.mine))||contracts.find(x=>_fix506Name(x.name)===_fix506Name(g.name));const payments=_fix506Finance(g.name,g.mine,from,to);const paid=payments.reduce((a,x)=>a+x.amount,0);return {...g,nid:c?c.nid:'',machine:c?c.machine:'',payments,paid,balance:g.total-paid}});
   window._driverPeriodStatement={reports,from:dwReportFrom.value,to:dwReportTo.value};window._reportName='گزارش دوره‌ای کارکرد راننده‌ها';window._reportData=reports;window._filteredReport=reports;
   dwReportRows.innerHTML=reports.map(g=>`<div class="record"><b>${_fix506Esc(g.name)}</b><p>کد ملی: ${_fix506Esc(g.nid||'در قرارداد ثبت نشده')} | معدن: ${_fix506Esc(g.mine||'—')}</p><p>جمع کارکرد: ${g.total.toLocaleString('fa-IR')} تومان | پرداخت‌ها: ${g.paid.toLocaleString('fa-IR')} تومان | مانده: ${g.balance.toLocaleString('fa-IR')} تومان</p><p>تعداد ثبت کارکرد: ${g.works.length}</p></div>`).join('')||'<p>برای این بازه گزارشی ثبت نشده است.';
 };
 const _fix506OriginalPrint=window.reportPrint;
 window.reportPrint=function(){
   const statement=window._driverPeriodStatement;if(!statement||!statement.reports)return _fix506OriginalPrint();
   const escv=_fix506Esc,fmt=n=>Number(n||0).toLocaleString('fa-IR');
   const pages=statement.reports.map(g=>{
     const rows=g.payments.map(p=>`<tr><td>${escv(p.date||'—')}</td><td>${escv(p.kind)}</td><td>${escv(p.desc||'—')}</td><td>${fmt(p.amount)}</td></tr>`).join('');
     const totalMinutes=g.minutes||0,worked=Math.floor(totalMinutes/60)+' ساعت و '+(totalMinutes%60)+' دقیقه';
     return `<section class="sheet"><header><h2>گروه صنعتی و معدنی گوهر زمین ایران</h2><div>سامانه هوشمند مدیریت معادن</div></header><h3>گزارش دوره‌ای کارکرد راننده‌ها</h3><div class="period">از تاریخ: ${escv(statement.from||'ابتدای دوره')} &nbsp;&nbsp; تا تاریخ: ${escv(statement.to||'پایان دوره')}</div><h4>۱. مشخصات پروژه</h4><p>معدن / پروژه: ${escv(g.mine||'—')} &nbsp; | &nbsp; نوع ماشین: ${escv(g.machine||'—')}</p><h4>۲. مشخصات راننده</h4><p>نام و نام خانوادگی: ${escv(g.name)}</p><p>کد ملی: <strong class="nid">${escv(g.nid||'در قرارداد ثبت نشده')}</strong></p><h4>۳. گزارش کارکرد و هزینه</h4><p>تعداد روزهای ثبت‌شده: ${fmt(g.works.length)}</p><p>مجموع کارکرد خالص: ${escv(worked)}</p><p class="total">مبلغ کل کارکرد: ${fmt(g.total)} تومان</p><h4>۴. لیست پرداخت‌ها و دریافتی‌ها (بر اساس امور مالی)</h4><table><thead><tr><th>تاریخ</th><th>نوع پرداخت</th><th>شرح پرداخت / بابت</th><th>مبلغ (تومان)</th></tr></thead><tbody>${rows||'<tr><td colspan="4">در بازه انتخاب‌شده پرداختی در امور مالی ثبت نشده است.</td></tr>'}</tbody><tfoot><tr><td colspan="3">جمع پرداخت‌ها و مساعده‌ها</td><td>${fmt(g.paid)} تومان</td></tr></tfoot></table><div class="balance">مانده طلب راننده ${escv(g.name)}<strong>${fmt(g.balance)} تومان</strong></div><div class="signatures"><span>امضای کارفرما: ........................</span><span>امضای راننده: ........................</span></div></section>`;
   }).join('');
   const w=window.open('','_blank');if(!w){appToast('پنجره چاپ باز نشد؛ مجوز پنجره‌های بازشو را فعال کنید.');return}
   w.document.write(`<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>گزارش دوره‌ای کارکرد راننده‌ها</title><style>@page{size:A4 portrait;margin:12mm}*{box-sizing:border-box}body{font-family:Tahoma,Arial,sans-serif;direction:rtl;color:#263238;font-size:10pt;line-height:1.7}.sheet{page-break-after:always;break-after:page;min-height:270mm}.sheet:last-child{page-break-after:auto;break-after:auto}header{background:#193b50;color:#f5f0d7;border-radius:12px;padding:12px;text-align:center;margin-bottom:12px}header h2{margin:0;font-size:17pt}header div{font-size:10pt}h3{text-align:center;margin:10px 0}h4{margin:12px 0 5px;border-bottom:3px solid #b5a85c;padding-bottom:4px}p{margin:4px 0;background:#f0f3f6;border-radius:6px;padding:5px 8px}.period{text-align:center;margin:8px}.nid{font-size:12pt;letter-spacing:1px;direction:ltr;unicode-bidi:embed}.total{font-weight:bold;text-align:center;background:#e4eff5;font-size:13pt;padding:9px}table{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:8px}th,td{border:1px solid #77838a;padding:6px 4px;text-align:center;overflow-wrap:anywhere}thead{background:#193b50;color:white}tfoot{font-weight:bold;background:#f4f1e5}.balance{margin-top:14px;background:#193b50;color:white;border-radius:10px;text-align:center;padding:12px;font-size:12pt}.balance strong{display:block;font-size:17pt}.signatures{display:flex;justify-content:space-between;margin-top:24px;padding-top:12px;border-top:2px solid #b5a85c}</style></head><body>${pages}</body></html>`);
   w.document.close();w.onload=()=>w.print();
 };
})();
"""
def patch_runtime(data):
    text=data.decode('utf-8')
    if 'FIX506: complete driver periodic work statement' not in text:
        text += '\\n'+PATCH+'\\n'
    return text.encode('utf-8')

# The workflow may expose either unpacked runtime files or a nested source archive.
runtime_candidates=[
    ROOT/'app.js',
    ROOT/'app/app.js',
    ROOT/'WEB_VERSION/app.js',
    ROOT/'app/src/main/assets/www/app.js'
]
present=[p for p in runtime_candidates if p.is_file()]
if len(present)>=3:
    for path in present: path.write_bytes(patch_runtime(path.read_bytes()))
    print('FIX506 patched runtime files:', ', '.join(str(p) for p in present))
else:
    archives=[p for p in [ROOT/'Modiriat_Madan_FIX430_ReleaseReady.zip',ROOT/'Modiriat_Madan_FIX431_APK451_RECONCILED.zip'] if p.is_file()]
    if not archives: archives=list(ROOT.glob('*.zip'))
    if not archives: raise SystemExit('No unpacked runtime files or source archive found')
    archive=archives[0]
    with zipfile.ZipFile(archive,'r') as z: files={n:z.read(n) for n in z.namelist()}
    targets=['app.js','app/app.js','WEB_VERSION/app.js','app/src/main/assets/www/app.js']
    changed=[]
    for name in targets:
        if name in files:
            files[name]=patch_runtime(files[name]); changed.append(name)
    if len(changed)<3: raise SystemExit(f'Expected at least 3 runtime mirrors in {archive}, found {changed}')
    tmp=archive.with_suffix('.fix506.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in files.items(): z.writestr(name,data)
    tmp.replace(archive)
    print('FIX506 patched archive',archive,'runtime mirrors:',', '.join(changed))
