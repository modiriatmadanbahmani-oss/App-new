from pathlib import Path
import zipfile

ROOT=Path('.')
PATCH=r"""
/* FIX508: patch the ACTUAL driver periodic report renderer loaded from patches.js.
   app.js is loaded first; patches.js replaces its report page and PDF handler afterwards. */
(function fix508ActiveDriverPeriodPdf(){
  if(window.__FIX508_ACTIVE_DRIVER_PERIOD_PDF__)return;
  window.__FIX508_ACTIVE_DRIVER_PERIOD_PDF__=true;
  const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک')
    .replace(/[\u200c\u200f\u200e]/g,' ').replace(/\s+/g,' ').trim();
  const latin=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d))
    .replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[,٬]/g,'');
  const money=v=>{const n=Number(latin(v).replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
  const fmt=v=>Math.round(Number(v)||0).toLocaleString('fa-IR');
  const escv=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const key=v=>{const m=latin(v).replace(/[.\-]/g,'/').match(/(1[34]\d{2})\/(\d{1,2})\/(\d{1,2})/);return m?m[1]+String(+m[2]).padStart(2,'0')+String(+m[3]).padStart(2,'0'):''};
  const loadRows=k=>{try{const a=window.load('records:'+k);return Array.isArray(a)?a:[]}catch(e){return []}};
  const first=(o,keys)=>{for(const k of keys){const v=o&&o[k];if(v!==undefined&&v!==null&&String(v).trim()!=='')return v}return ''};
  const driverName=r=>clean(first(r,['نام و نام خانوادگی راننده','نام راننده','راننده','نام کامل راننده'])||
    [first(r,['نام']),first(r,['نام خانوادگی'])].filter(Boolean).join(' '));
  function contractFor(name,machine){
    const types=Array.isArray(window.machineTypes)?window.machineTypes:[];
    const matches=[];
    for(const t of types)for(const r of loadRows(t)){
      const n=driverName(r);
      if(clean(n)!==clean(name))continue;
      if(machine&&clean(t)!==clean(machine))continue;
      matches.push({type:t,row:r});
    }
    const c=matches[0];
    if(!c)return {nid:'',machine:machine||''};
    return {nid:first(c.row,['کد ملی راننده','کد ملی','شماره ملی','کدملی']),machine:c.type};
  }
  function paymentsFor(name,mine,from,to){
    const rows=[];
    const inRange=r=>{const d=key(first(r,['تاریخ','_date']));return (!from||!d||d>=from)&&(!to||!d||d<=to)};
    for(const r of loadRows('پرداخت قرارداد')){
      const who=clean(first(r,['نام شخص','شخص','دریافت کننده','دریافت‌کننده','نام راننده','راننده','طرف حساب']));
      if(who!==clean(name)||!inRange(r))continue;
      if(mine&&r['معدن']&&clean(r['معدن'])!==clean(mine))continue;
      rows.push({date:first(r,['تاریخ','_date']),kind:first(r,['نوع پرداخت'])||'پرداخت قرارداد',
        desc:first(r,['بابت','یادداشت','توضیحات','نوع پرداخت'])||'—',amount:money(r['مبلغ'])});
    }
    for(const r of loadRows('امور مالی')){
      if(first(r,['منبع'])==='ثبت پرداخت قرارداد')continue;
      const parties=['طرف حساب','دریافت کننده','دریافت‌کننده','نام شخص','راننده','نام راننده','شخص'].map(k=>clean(r[k])).filter(Boolean);
      if(!parties.includes(clean(name))||!inRange(r))continue;
      if(mine&&r['معدن']&&clean(r['معدن'])!==clean(mine))continue;
      rows.push({date:first(r,['تاریخ','_date']),kind:first(r,['نوع'])||'پرداخت',
        desc:first(r,['بابت','توضیحات','شرح','نوع'])||'—',amount:money(r['مبلغ'])});
    }
    const seen=new Set();
    return rows.filter(r=>{const k=[key(r.date),r.kind,r.desc,r.amount].join('|');if(seen.has(k))return false;seen.add(k);return true})
      .sort((a,b)=>key(a.date).localeCompare(key(b.date)));
  }
  function currentRange(){
    return {from:key(document.getElementById('dprStartDate')?.value||''),to:key(document.getElementById('dprEndDate')?.value||'')};
  }
  window.fix508PrintActiveDriverReport=function(){
    let groups=window._fix383ReportGroups;
    if(!Array.isArray(groups)||!groups.length){
      if(typeof window.buildDriverPeriodReport==='function')window.buildDriverPeriodReport();
      groups=window._fix383ReportGroups;
    }
    if(!Array.isArray(groups)||!groups.length){window.appToast?.('ابتدا نمایش گزارش را بزنید؛ گزارشی برای چاپ وجود ندارد.');return;}
    const range=currentRange();
    const byDriver=new Map();
    for(const group of groups){
      for(const r of (group.records||[])){
        const name=driverName(r)||'بدون نام';
        const k=clean(name);
        if(!byDriver.has(k))byDriver.set(k,{name,records:[],machine:group.machine||first(r,['نوع ماشین','نوع ماشین‌آلات','ماشین‌آلات']),month:group.month||''});
        const g=byDriver.get(k);g.records.push(r);
        if(!g.machine)g.machine=first(r,['نوع ماشین','نوع ماشین‌آلات','ماشین‌آلات']);
      }
    }
    const pages=[...byDriver.values()].map(g=>{
      const contract=contractFor(g.name,g.machine);
      const mine=first(g.records[0],['معدن','نام معدن','پروژه'])||'—';
      const total=g.records.reduce((s,r)=>s+money(r['مبلغ کارکرد برآوردی']),0);
      const minutes=g.records.reduce((s,r)=>s+money(first(r,['کارکرد خالص (دقیقه)','کارکرد خالص (دقیقه)','مدت کارکرد (دقیقه)'])),0);
      const pays=paymentsFor(g.name,mine,range.from,range.to);
      const paid=pays.reduce((s,p)=>s+p.amount,0);
      const detail=g.records.map(r=>'<tr><td>'+escv(first(r,['تاریخ','_date']))+'</td><td>'+escv(first(r,['شروع','ساعت شروع']))+'</td><td>'+escv(first(r,['پایان','ساعت پایان']))+'</td><td>'+escv(first(r,['کارکرد خالص','کارکرد خالص (دقیقه)']))+'</td><td>'+fmt(money(r['مبلغ کارکرد برآوردی']))+'</td></tr>').join('');
      const payRows=pays.map(p=>'<tr><td>'+escv(p.date)+'</td><td>'+escv(p.kind)+'</td><td>'+escv(p.desc)+'</td><td>'+fmt(p.amount)+'</td></tr>').join('')||'<tr><td colspan="4">در بازه انتخاب‌شده پرداختی ثبت نشده است.</td></tr>';
      return '<section class="sheet"><header><h1>گروه صنعتی و معدنی گوهر زمین ایران</h1><div>گزارش رسمی دوره‌ای کارکرد و تسویه راننده</div></header>'+
        '<h2>گزارش دوره‌ای کارکرد راننده‌ها</h2><p class="period">از تاریخ '+escv(document.getElementById('dprStartDate')?.value||'—')+' تا تاریخ '+escv(document.getElementById('dprEndDate')?.value||'—')+'</p>'+
        '<h3>مشخصات راننده و دستگاه</h3><div class="info"><p>نام راننده: <b>'+escv(g.name)+'</b></p><p>کد ملی: <b class="nid">'+escv(contract.nid||'در قرارداد ثبت نشده')+'</b></p><p>نوع ماشین‌آلات: '+escv(contract.machine||g.machine||'—')+'</p><p>معدن / پروژه: '+escv(mine)+'</p></div>'+
        '<h3>ریز کارکرد</h3><table><thead><tr><th>تاریخ</th><th>شروع</th><th>پایان</th><th>کارکرد خالص</th><th>مبلغ (تومان)</th></tr></thead><tbody>'+detail+'</tbody><tfoot><tr><td colspan="4">جمع کل کارکرد</td><td>'+fmt(total)+'</td></tr></tfoot></table>'+
        '<h3>لیست پرداخت‌ها و دریافتی‌ها</h3><table><thead><tr><th>تاریخ</th><th>نوع پرداخت</th><th>شرح / بابت</th><th>مبلغ (تومان)</th></tr></thead><tbody>'+payRows+'</tbody><tfoot><tr><td colspan="3">جمع پرداخت‌ها</td><td>'+fmt(paid)+'</td></tr></tfoot></table>'+
        '<p class="balance">مانده حساب راننده: <b>'+fmt(total-paid)+' تومان</b></p><div class="sign"><span>امضای کارفرما: ........................</span><span>امضای راننده: ........................</span></div></section>';
    }).join('');
    const html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>گزارش دوره‌ای کارکرد راننده‌ها</title><style>@page{size:A4 portrait;margin:11mm}*{box-sizing:border-box}body{font-family:Tahoma,Arial,sans-serif;direction:rtl;color:#17252d;font-size:9pt;line-height:1.55}.sheet{min-height:274mm;page-break-after:always;break-after:page}.sheet:last-child{page-break-after:auto;break-after:auto}header{background:#193b50;color:white;padding:11px;text-align:center;border-radius:7px}header h1{font-size:16pt;margin:0}header div{font-size:9pt}h2{text-align:center;font-size:14pt;margin:9px}h3{font-size:11pt;margin:10px 0 5px;border-bottom:2px solid #b5a85c;padding-bottom:3px}.period{text-align:center;background:#eef2f4;padding:6px}.info{display:grid;grid-template-columns:1fr 1fr;gap:4px}.info p{margin:0;background:#f2f4f5;padding:6px}.nid{font-size:12pt;direction:ltr;unicode-bidi:embed}table{width:100%;border-collapse:collapse;table-layout:fixed;margin:5px 0}th,td{border:1px solid #66757d;padding:5px 3px;text-align:center;overflow-wrap:anywhere;font-size:8pt}thead{background:#193b50;color:white}tfoot{font-weight:bold;background:#e8edf0}.balance{text-align:center;background:#e6eff4;padding:9px;font-size:12pt;font-weight:bold}.sign{display:flex;justify-content:space-between;margin-top:22px;border-top:1px solid #999;padding-top:10px}</style></head><body>'+pages+'</body></html>';
    if(window.MinePrint?.printHtml){window.MinePrint.printHtml(html);return;}
    const w=window.open('','_blank');if(!w){window.appToast?.('پنجره چاپ باز نشد؛ مجوز پنجره‌های بازشو را بررسی کنید.');return;}
    w.document.open();w.document.write(html);w.document.close();setTimeout(()=>{w.focus();w.print();},600);
  };
  const oldPage=window.driverWorkReportsPage;
  if(typeof oldPage==='function'&&!oldPage.__fix508){
    const wrapped=function(){
      const result=oldPage.apply(this,arguments);
      const print=document.getElementById('fix383Print');
      if(print){print.onclick=()=>window.fix508PrintActiveDriverReport();print.dataset.fix508='1';}
      return result;
    };
    wrapped.__fix508=true;window.driverWorkReportsPage=wrapped;
  }
  // Also bind after any existing report-page wrappers have finished installing their controls.
  document.addEventListener('click',function(e){
    const b=e.target&&e.target.closest?e.target.closest('#fix383Print'):null;
    if(b&&b.dataset.fix508!=='1'){b.onclick=()=>window.fix508PrintActiveDriverReport();b.dataset.fix508='1';}
  },true);
})();
"""
def patch(data):
    s=data.decode('utf-8')
    marker='FIX508: patch the ACTUAL driver periodic report renderer'
    if marker not in s:s += '\n'+PATCH+'\n'
    return s.encode('utf-8')

runtime=[
 ROOT/'patches.js',
 ROOT/'app/src/main/assets/www/patches.js',
 ROOT/'src/main/assets/www/patches.js',
 ROOT/'www/patches.js'
]
present=[p for p in runtime if p.is_file()]
if present:
    patched=None
    for p in present:
        data=patch(p.read_bytes())
        p.write_bytes(data)
        if p.name=='patches.js':patched=data
    # The release audit requires the root, web and Android runtime mirrors to be byte-identical.
    if patched is None:patched=patch(present[0].read_bytes())
    for p in [ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']:
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(patched)
    print('FIX508 patched and synchronized runtime mirrors:', *[str(p) for p in [ROOT/'patches.js', ROOT/'WEB_VERSION/patches.js', ROOT/'app/src/main/assets/www/patches.js']])
else:
    archives=list(ROOT.glob('*.zip'))
    if not archives:raise SystemExit('No source archive found')
    archive=next((p for p in archives if 'FIX431' in p.name),archives[0])
    with zipfile.ZipFile(archive) as z:files={n:z.read(n) for n in z.namelist()}
    targets=[n for n in files if n.endswith('/patches.js') or n=='patches.js']
    if not targets:raise SystemExit('Active patches.js not found in '+str(archive))
    for n in targets:files[n]=patch(files[n])
    tmp=archive.with_suffix('.fix508.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in files.items():z.writestr(n,b)
    tmp.replace(archive)
    print('FIX508 patched archive:',archive,'targets:',targets)
