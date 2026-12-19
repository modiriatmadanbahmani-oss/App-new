from pathlib import Path
import zipfile

ROOT=Path('.')
PATCH=r"""
/* FIX507: route driver periodic PDF button to a dedicated A4 print renderer */
(function(){
  const escv=v=>typeof esc==='function'?esc(String(v??'')):String(v??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const fmt=v=>Number(v||0).toLocaleString('fa-IR');
  window.printDriverPeriodStatement=function(){
    const st=window._driverPeriodStatement;
    if(!st||!Array.isArray(st.reports)){appToast('ابتدا نمایش گزارش را بزنید.');return;}
    const pages=st.reports.map(g=>{
      const payments=Array.isArray(g.payments)?g.payments:[];
      const rows=payments.map(p=>'<tr><td>'+escv(p.date||'—')+'</td><td>'+escv(p.kind||'پرداخت')+'</td><td>'+escv(p.desc||'—')+'</td><td>'+fmt(p.amount)+'</td></tr>').join('');
      const mins=Number(g.minutes||0),duration=Math.floor(mins/60)+' ساعت و '+(mins%60)+' دقیقه';
      return '<section class="sheet"><header><h2>گروه صنعتی و معدنی گوهر زمین ایران</h2><div>گزارش رسمی کارکرد و تسویه راننده</div></header>'+
      '<h3>گزارش دوره‌ای کارکرد راننده‌ها</h3><p class="period">از تاریخ: '+escv(st.from||'—')+'　 تا تاریخ: '+escv(st.to||'—')+'</p>'+
      '<h4>مشخصات راننده و دستگاه</h4><p>نام راننده: <b>'+escv(g.name)+'</b></p><p>کد ملی: <b class="nid">'+escv(g.nid||'در قرارداد ثبت نشده')+'</b></p><p>معدن: '+escv(g.mine||'—')+'　 |　 نوع ماشین: '+escv(g.machine||'—')+'</p>'+
      '<h4>خلاصه کارکرد</h4><p>تعداد ثبت کارکرد: '+fmt((g.works||[]).length)+'　 |　 کارکرد خالص: '+escv(duration)+'</p><p class="total">جمع مبلغ کارکرد: '+fmt(g.total)+' تومان</p>'+
      '<h4>ریز پرداخت‌ها و دریافتی‌ها</h4><table><thead><tr><th>تاریخ</th><th>نوع</th><th>شرح / بابت</th><th>مبلغ (تومان)</th></tr></thead><tbody>'+(rows||'<tr><td colspan="4">پرداختی ثبت نشده است</td></tr>')+'</tbody><tfoot><tr><td colspan="3">جمع پرداخت‌ها</td><td>'+fmt(g.paid)+'</td></tr></tfoot></table>'+
      '<p class="balance">مانده حساب راننده: <b>'+fmt(g.balance)+' تومان</b></p><div class="sign"><span>امضای کارفرما: ....................</span><span>امضای راننده: ....................</span></div></section>';
    }).join('');
    const w=window.open('','_blank');
    if(!w){appToast('پنجره چاپ باز نشد؛ اجازه بازشدن پنجره را فعال کنید.');return;}
    w.document.open();w.document.write('<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>گزارش دوره‌ای کارکرد راننده‌ها</title><style>@page{size:A4;margin:12mm}*{box-sizing:border-box}body{font-family:Tahoma,Arial,sans-serif;direction:rtl;color:#263238;font-size:10pt;line-height:1.7}.sheet{min-height:270mm;page-break-after:always;break-after:page}.sheet:last-child{page-break-after:auto}header{background:#193b50;color:#fff;padding:13px;text-align:center;border-radius:8px}header h2{margin:0;font-size:17pt}h3{text-align:center;margin:12px}h4{margin:13px 0 5px;border-bottom:2px solid #b5a85c;padding-bottom:4px}p{margin:5px 0;padding:6px;background:#f1f3f5;border-radius:5px}.period{text-align:center}.nid{font-size:13pt;letter-spacing:1px;direction:ltr;unicode-bidi:embed}.total,.balance{text-align:center;font-size:13pt;font-weight:bold;background:#e6eff4;padding:10px}table{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:8px}th,td{border:1px solid #66757d;padding:7px 4px;text-align:center;overflow-wrap:anywhere}thead{background:#193b50;color:#fff}tfoot{font-weight:bold;background:#eee}.sign{display:flex;justify-content:space-between;margin-top:30px;padding-top:10px;border-top:1px solid #999}</style></head><body>'+pages+'</body></html>');w.document.close();w.onload=function(){w.focus();w.print();};
  };
  window.driverWorkReportsPage=function(){
    view.innerHTML='<div class="page"><button class="back" onclick="driverWorkPage()">بازگشت</button><h2>گزارش دوره‌ای کارکرد راننده‌ها</h2><label>از تاریخ شمسی</label><input id="dwReportFrom" type="date"><label>تا تاریخ شمسی</label><input id="dwReportTo" type="date"><label>انتخاب راننده</label><select id="dwReportDriver"><option value="">همه رانندگان</option>'+sharedDriverDirectory().map(d=>'<option value="'+escv(d.name)+'">'+escv(d.name)+'</option>').join('')+'</select><div class="list"><button type="button" onclick="buildDriverReport()">نمایش گزارش</button><button type="button" onclick="buildDriverReport();window.printDriverPeriodStatement()">چاپ / PDF A4</button></div><div id="dwReportRows"></div></div>';
    window._reportName='گزارش دوره‌ای کارکرد راننده‌ها';window._reportData=[];window._filteredReport=[];window._driverPeriodStatement=null;
  };
})();
"""
def patch(data):
    s=data.decode('utf-8')
    if 'FIX507: route driver periodic PDF button' not in s:
        s += '\n'+PATCH+'\n'
    return s.encode('utf-8')
candidates=[Path('app.js'),Path('app/app.js'),Path('WEB_VERSION/app.js'),Path('app/src/main/assets/www/app.js')]
present=[p for p in candidates if p.is_file()]
if len(present)>=3:
    for p in present:p.write_bytes(patch(p.read_bytes()))
    print('FIX507 patched runtime mirrors:',*[str(p) for p in present])
else:
    archives=list(ROOT.glob('*.zip'))
    if not archives:raise SystemExit('No source archive found')
    archive=next((p for p in archives if 'FIX431' in p.name),archives[0])
    with zipfile.ZipFile(archive) as z: files={n:z.read(n) for n in z.namelist()}
    targets=[n for n in files if n.endswith('/assets/www/app.js') or n=='assets/www/app.js' or n in ('app.js','app/app.js','WEB_VERSION/app.js')]
    if len(targets)<3:raise SystemExit('Expected synchronized app.js runtime copies; found '+repr(targets))
    for n in targets:files[n]=patch(files[n])
    tmp=archive.with_suffix('.fix507.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in files.items():z.writestr(n,b)
    tmp.replace(archive)
    print('FIX507 patched archive:',archive,'targets:',targets)
