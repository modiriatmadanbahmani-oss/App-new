from pathlib import Path
import hashlib, re
root=Path('.')
files=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
for p in files:
 s=p.read_text(encoding='utf-8')
 # Remove a malformed signature block accidentally injected into the generic reportPrint().
 # The generic printer already has its own footer; signatures belong only to the A4 driver statement.
 s, _fix443_removed = re.subn(
  r"html\+=fix163ReportFooter\(\)\+'<h2>۵\. تأیید و امضا</h2>[\s\S]*?</div></body></html>';",
  "html+=fix163ReportFooter()+'</body></html>';",
  s, count=1
 )
 # Repair the pre-existing multiline HTML fragment: a single-quoted JS string
 # cannot contain raw line breaks. This fragment belongs to the A4 driver print.
 _bad_start="html+=fix163ReportFooter()+'<h2>۵. تأیید و امضا</h2>\\n"
 _good_start="html+=fix163ReportFooter()+\`<h2>۵. تأیید و امضا</h2>\\n"
 if _bad_start in s:
  s=s.replace(_bad_start,_good_start,1)
  _bad_end="        </div></body></html>';if(window.MinePrint?.printHtml)"
  _good_end="        </div></body></html>\`;if(window.MinePrint?.printHtml)"
  if _bad_end not in s: raise SystemExit(f'FIX443 signature HTML closing anchor missing in {p}')
  s=s.replace(_bad_end,_good_end,1)
 bad='/* FIX440: corrected driver period dates and A4 statement fields */'
 if bad in s:
  a=s.find(bad); b=s.find('window.fix383PrintReport=function(){',a)
  if b>=0:s=s[:a]+s[b:]
 if 'const fa440=' in s:
  p.write_text(s,encoding='utf-8'); continue
 def rep(old,new,label):
  nonlocal_dummy=None
  global s
  if old not in s: raise SystemExit(f'{label} anchor missing in {p}')
  s=s.replace(old,new,1)
 rep("""    $('dprStartDate').value=mt?`${mt[1]}/${mt[2]}/01`:today;
    $('dprEndDate').value=today;
    if(typeof fix163Calendar==='function'){fix163Calendar($('dprStartDate'));fix163Calendar($('dprEndDate'));}
""","""    const fa440=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
    $('dprStartDate').value=fa440(mt?`${mt[1]}/${mt[2]}/01`:today);
    $('dprEndDate').value=fa440(today);
    if(typeof fix163Calendar==='function'){fix163Calendar($('dprStartDate'));fix163Calendar($('dprEndDate'));}
    for(const el of [$('dprStartDate'),$('dprEndDate')])if(el&&!el.dataset.fix440FaDigits){el.dataset.fix440FaDigits='1';const normalize=()=>{el.value=fa440(el.value)};['input','change','blur'].forEach(ev=>el.addEventListener(ev,normalize));setTimeout(normalize,0);}
""",'Jalali date fields')
 rep("""      const rate=num(first(contract,['مبلغ توافق ساعت کار','مبلغ توافقی ساعت کار','مبلغ توافقی ساعتی','مبلغ توافقی ساعت','مبلغ توافق','مبلغ قرارداد','مبلغ توافقی']));
      const unit=first(contract,['نوع توافق (ساعتی / تناژ / سرویس)','نوع توافق'])||firstRecord['نوع توافق']||'ساعتی';
""","""      const rate=num(first(contract,['مبلغ توافقی هر ساعت (تومان)','مبلغ توافق ساعت کار','مبلغ توافقی ساعت کار','مبلغ توافقی ساعتی','مبلغ توافقی ساعتی (تومان)','مبلغ توافقی ساعت','مبلغ توافق','مبلغ قرارداد','مبلغ توافقی ماهانه','مبلغ توافقی روزانه','مبلغ توافقی']));
      const unit=first(contract,['نوع توافق (ساعتی / تناژ / سرویس)','نوع توافق','نوع توافق مالی','نوع توافق (ماهانه / روزانه / ساعتی)'])||(first(contract,['مبلغ توافقی هر ساعت (تومان)','مبلغ توافق ساعت کار','مبلغ توافقی ساعت کار'])?'ساعتی':'—');
""",'Contract agreement and rate')
 rep("""      const machineLabel=machine||g.machine||contractMatch?.type||'ماشین‌آلات';
      const rangeLabel=`از تاریخ ${start||records[0]?.['تاریخ']||'—'} تا تاریخ ${end||records[records.length-1]?.['تاریخ']||'—'}`;
""","""      const machineRaw=machine||g.machine||contractMatch?.type||'ماشین‌آلات';
      const machineLabel=/^بیل مکانیکی اجاره.?ای$/.test(clean(machineRaw))?'بیل مکانیکی اجاره‌ای همراه با اپراتور':machineRaw;
      const nationalId=first(contract,['کد ملی راننده','کد ملی'])||first(firstRecord,['کد ملی راننده','کد ملی'])||'—';
      const rangeLabel=`از تاریخ ${start||records[0]?.['تاریخ']||'—'} تا تاریخ ${end||records[records.length-1]?.['تاریخ']||'—'}`;
""",'Machine title and national ID')
 rep("""      return `<section class="statement">
        <header><h1>سامانه مدیریت هوشمند معادن</h1><div class="brand">گروه معدنی گوهر زمین ایران</div><div>صورت‌حساب کارکرد ${esc(machineLabel)} | ${esc(g.month||'')}</div><div>${esc(rangeLabel)}</div></header>
        <h2>۱. مشخصات پروژه</h2>
        <div class="info project-info"><span>معدن / پروژه: ${esc(project)}</span><span>کارفرمایان: ${esc(employers.join('، '))}</span><span>تاریخ شروع پروژه / قرارداد: ${esc(first(contract,['تاریخ شروع به کار','تاریخ شروع','تاریخ قرارداد'])||'—')}</span><span>شرح فعالیت پروژه: کارکرد ${esc(machineLabel)} در بازه ${esc(rangeLabel)}</span></div>
        <h2>۲. مشخصات راننده بیل</h2>
        <div class="info driver-info"><span>نام و نام خانوادگی راننده: آقای ${esc(name)}</span><span>نوع ماشین‌آلات: ${esc(machineLabel)}</span></div>
        <h2>۳. گزارش کارکرد و هزینه</h2>
        <div class="info">مجموع ساعات کارکرد: ${esc(totalHours)}</div>
        <div class="info">نوع توافق: ${esc(unit)} | نرخ توافقی هر ساعت: ${fa(rate)} تومان</div>
""","""      return `<section class="statement">
        <header><div class="brand">گروه صنعتی و معدنی گوهر زمین ایران</div><div>صورت‌حساب کارکرد ${esc(machineLabel)} | ${esc(g.month||'')}</div><div>${esc(rangeLabel)}</div></header>
        <h2>۱. مشخصات پروژه</h2>
        <div class="info project-info"><span>معدن / پروژه: ${esc(project)}</span><span>کارفرمایان: ${esc(employers.join('، '))}</span><span>شرح فعالیت پروژه: کارکرد ${esc(machineLabel)} در بازه ${esc(rangeLabel)}</span></div>
        <h2>۲. مشخصات راننده بیل</h2>
        <div class="info driver-info"><span>نام و نام خانوادگی راننده: آقای ${esc(name)}</span><span>کد ملی راننده: ${esc(nationalId)}</span><span>نوع ماشین‌آلات: ${esc(machineLabel)}</span></div>
        <h2>۳. گزارش کارکرد و هزینه</h2>
        <div class="info">مجموع ساعات کارکرد: ${esc(totalHours)}</div>
        <div class="info">نوع توافق: ${esc(unit)} | نرخ توافقی${unit==='ساعتی'?' هر ساعت':unit==='روزانه'?' روزانه':unit==='ماهانه'?' ماهانه':''}: ${fa(rate)} تومان</div>
""",'A4 report content')
 rep(""".brand{font-size:12pt;font-weight:bold;margin:-1mm 0 2mm;color:#f5e6b4}""",""".brand{font-size:15pt;font-weight:bold;margin:0 0 2mm;color:#f5e6b4}""",'Organization heading style')
 rep("""footer{position:absolute;bottom:8mm;left:10mm;right:10mm;text-align:center;color:#65717b;font-size:8pt}""","""footer{position:absolute;bottom:5mm;left:10mm;right:10mm;text-align:center;color:#65717b;font-size:6.5pt}""",'Footer style')
 rep("""<footer>تاریخ تنظیم صورت‌حساب: ${esc(new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}))}</footer>""","""<footer>سامانه مدیریت هوشمند معادن · تاریخ تنظیم صورت‌حساب: ${esc(new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}))}</footer>""",'Footer title')

 p.write_text(s,encoding='utf-8')
hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
if len(set(hashes))!=1: raise SystemExit('FIX440 runtime mirrors differ')
print('FIX440 applied to all three patches.js mirrors.')


# FIX441 report layout override
# Apply the user's final requested report layout after the base FIX440 transformation.
from pathlib import Path as _Fix441Path
import hashlib as _Fix441Hash
_fix441_files=[_Fix441Path('patches.js'),_Fix441Path('WEB_VERSION/patches.js'),_Fix441Path('app/src/main/assets/www/patches.js')]
for _fix441_p in _fix441_files:
    _fix441_s=_fix441_p.read_text(encoding='utf-8')
    _fix441_repls=[
      ('<header><div class="brand">گروه صنعتی و معدنی گوهر زمین ایران</div><div>صورت‌حساب کارکرد ${esc(machineLabel)} | ${esc(g.month||\'\')}</div><div>${esc(rangeLabel)}</div></header>',
       '<header><div class="brand">سامانه هوشمند مدیریت معادن</div></header>'),
      ('<span>شرح فعالیت پروژه: کارکرد ${esc(machineLabel)} در بازه ${esc(rangeLabel)}</span>',
       '<span>شرح فعالیت پروژه: خاک‌برداری و پیکورزنی سنگ</span>'),
      ('<div class="info">مجموع ساعات کارکرد: ${esc(totalHours)}</div>\n        <div class="info">نوع توافق: ${esc(unit)} | نرخ توافقی${unit===\'ساعتی\'?\' هر ساعت\':unit===\'روزانه\'?\' روزانه\':unit===\'ماهانه\'?\' ماهانه\':\'\'}: ${fa(rate)} تومان</div>',
       '<div class="info">شرح کارکرد ${esc(rangeLabel)}</div>\n        <div class="info">کل ساعات کارکرد: ${esc(totalHours)}</div>\n        <div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'),
      ('<footer>سامانه مدیریت هوشمند معادن · تاریخ تنظیم صورت‌حساب: ${esc(new Date().toLocaleDateString(\'fa-IR\',{timeZone:\'Asia/Tehran\'}))}</footer>',''),
      ('<title>صورت‌حساب کارکرد راننده</title>','<title>گزارش کارکرد راننده</title>'),
      ('header{height:27mm;background:#19364f;color:#fff;border-radius:4mm;text-align:center;padding:5mm 3mm;margin-bottom:6mm}',
       'header{height:20mm;background:#19364f;color:#fff;border-radius:4mm;text-align:center;padding:4mm 3mm;margin-bottom:6mm}'),
      ('.brand{font-size:15pt;font-weight:bold;margin:0 0 2mm;color:#f5e6b4}',
       '.brand{font-size:17pt;font-weight:bold;margin:0;color:#f5e6b4}')
    ]
    for _fix441_old,_fix441_new in _fix441_repls:
        if _fix441_old in _fix441_s:
            _fix441_s=_fix441_s.replace(_fix441_old,_fix441_new,1)
        elif _fix441_new not in _fix441_s and _fix441_old.startswith('<header>'):
            import re as _fix441_re
            _fix441_s,n=_fix441_re.subn(r'<header>.*?</header>',_fix441_new,_fix441_s,count=1,flags=_fix441_re.S)
            if n!=1: raise SystemExit(f'FIX441 could not locate report header in {_fix441_p}')
    _fix441_p.write_text(_fix441_s,encoding='utf-8')
_fix441_hashes=[_Fix441Hash.sha256(_fix441_p.read_bytes()).hexdigest() for _fix441_p in _fix441_files]
if len(set(_fix441_hashes))!=1:
    raise SystemExit('FIX441 Android/web/root patches.js mirrors differ')
print('FIX441 requested header, project description, work summary order and footer removal applied.')



# FIX444: patch the LAST active A4 driver printer definition, not an earlier shadowed copy.
from pathlib import Path as _Fix444Path
import hashlib as _Fix444Hash
_fix444_files=[_Fix444Path('patches.js'),_Fix444Path('WEB_VERSION/patches.js'),_Fix444Path('app/src/main/assets/www/patches.js')]
for _fix444_p in _fix444_files:
    _fix444_s=_fix444_p.read_text(encoding='utf-8')
    _fix444_start=_fix444_s.rfind('window.fix383PrintReport=function(){')
    if _fix444_start<0:
        raise SystemExit(f'FIX444 active driver printer not found in {_fix444_p}')
    _fix444_end=_fix444_s.find('  // Deliberately do not wrap or replace window.fix383SaveJpg.',_fix444_start)
    if _fix444_end<0:
        raise SystemExit(f'FIX444 active driver printer end marker not found in {_fix444_p}')
    _fix444_block=_fix444_s[_fix444_start:_fix444_end]
    _fix444_repls=[
      ('<header><div class="brand">سامانه هوشمند مدیریت معادن</div></header>',
       '<header><div class="brand">گروه صنعتی و معدنی گوهر زمین ایران</div><div class="subbrand">سامانه هوشمند مدیریت معادن</div></header>'),
      ('<span>شرح فعالیت پروژه: خاک‌برداری و پیکورزنی سنگ</span>',
       '<span>شرح فعالیت پروژه: خاک‌برداری و پیکورزنی سنگ</span><span>بازه فعالیت پروژه: ${esc(rangeLabel)}</span>'),
      ('<div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>',
       '<div class="info">نوع توافق: ${esc(unit)}</div><div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'),
      ('''        <h2>۵. تایید و امضا</h2>
        <div class="signatures"><div>کارفرما: مهندس داداشی<i></i>امضا</div><div>کارفرما: مهندس نوری<i></i>امضا</div><div>کارفرما: مهندس بهمنی<i></i>امضا</div><div>راننده بیل: آقای ${esc(name)}<i></i>امضا</div></div>
        
      <h2>۵. تأیید و امضا</h2><div class="signature-grid"><div class="signature-box"><strong>امضای راننده</strong><div class="signature-space"></div><span>نام و تاریخ: ....................</span></div><div class="signature-box"><strong>امضای کارفرما</strong><div class="signature-space"></div><span>نام و تاریخ: ....................</span></div></div></section>''',
       '''        <h2>۵. تأیید و امضا</h2>
        <div class="signature-grid"><div class="signature-box"><strong>امضای راننده</strong><div class="signature-space"></div></div><div class="signature-box"><strong>امضای کارفرما</strong><div class="signature-space"></div></div></div></section>''')
    ]
    for _old,_new in _fix444_repls:
        if _old in _fix444_block:
            _fix444_block=_fix444_block.replace(_old,_new,1)
        elif _new in _fix444_block:
            pass
        elif 'مبلغ توافقی هر ساعت کارکرد:' in _old and 'مبلغ توافقی هر ساعت کارکرد:' not in _fix444_block:
            # FIX446 already moved the hourly amount into driver details and removed it from the work section.
            pass
        else:
            raise SystemExit(f'FIX444 expected active printer fragment missing in {_fix444_p}: {_old[:90]}')
    _fix444_s=_fix444_s[:_fix444_start]+_fix444_block+_fix444_s[_fix444_end:]
    _fix444_p.write_text(_fix444_s,encoding='utf-8')
_fix444_hashes=[_Fix444Hash.sha256(p.read_bytes()).hexdigest() for p in _fix444_files]
if len(set(_fix444_hashes))!=1:
    raise SystemExit('FIX444 Android/web/root patches.js mirrors differ')
print('FIX444 applied to the active A4 driver printer: two-line header, project dates, agreement type, and only two signatures.')


# FIX445: keep agreement type with driver/contract details so the work summary has the exact requested order.
from pathlib import Path as _Fix445Path
import hashlib as _Fix445Hash
_fix445_files=[_Fix445Path('patches.js'),_Fix445Path('WEB_VERSION/patches.js'),_Fix445Path('app/src/main/assets/www/patches.js')]
for _fix445_p in _fix445_files:
    _fix445_s=_fix445_p.read_text(encoding='utf-8')
    _fix445_start=_fix445_s.rfind('window.fix383PrintReport=function(){')
    _fix445_end=_fix445_s.find('  // Deliberately do not wrap or replace window.fix383SaveJpg.',_fix445_start)
    if _fix445_start<0 or _fix445_end<0: raise SystemExit(f'FIX445 active A4 printer missing in {_fix445_p}')
    _fix445_block=_fix445_s[_fix445_start:_fix445_end]
    _fix445_old='<span>نوع ماشین‌آلات: ${esc(machineLabel)}</span></div>'
    _fix445_new='<span>نوع ماشین‌آلات: ${esc(machineLabel)}</span><span>نوع توافق: ${esc(unit)}</span></div>'
    if _fix445_old in _fix445_block:
        _fix445_block=_fix445_block.replace(_fix445_old,_fix445_new,1)
    elif _fix445_new not in _fix445_block and 'مبلغ هر ساعت کار:' not in _fix445_block:
        raise SystemExit(f'FIX445 driver details anchor missing in {_fix445_p}')
    # A later FIX446 revision may already have the final combined agreement/rate label.
    _fix445_old2='<div class="info">نوع توافق: ${esc(unit)}</div><div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'
    _fix445_new2='<div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'
    if _fix445_old2 in _fix445_block:
        _fix445_block=_fix445_block.replace(_fix445_old2,_fix445_new2,1)
    elif _fix445_new2 not in _fix445_block and 'مبلغ توافقی هر ساعت کارکرد:' in _fix445_block:
        raise SystemExit(f'FIX445 work summary anchor missing in {_fix445_p}')
    # If the row is absent, FIX446 already removed it from the work section as requested.
    _fix445_s=_fix445_s[:_fix445_start]+_fix445_block+_fix445_s[_fix445_end:]
    _fix445_p.write_text(_fix445_s,encoding='utf-8')
if len({_Fix445Hash.sha256(p.read_bytes()).hexdigest() for p in _fix445_files})!=1:
    raise SystemExit('FIX445 runtime mirrors differ')
print('FIX445 moved agreement type into driver details and preserved exact work summary order.')


# FIX446: final A4 driver statement corrections from the user's marked print preview.
from pathlib import Path as _Fix446Path
import hashlib as _Fix446Hash
_fix446_files=[_Fix446Path('patches.js'),_Fix446Path('WEB_VERSION/patches.js'),_Fix446Path('app/src/main/assets/www/patches.js')]
for _fix446_p in _fix446_files:
    _fix446_s=_fix446_p.read_text(encoding='utf-8')
    _fix446_start=_fix446_s.rfind('window.fix383PrintReport=function(){')
    _fix446_end=_fix446_s.find('  // Deliberately do not wrap or replace window.fix383SaveJpg.',_fix446_start)
    if _fix446_start<0 or _fix446_end<0:
        raise SystemExit(f'FIX446 active A4 printer missing in {_fix446_p}')
    _fix446_block=_fix446_s[_fix446_start:_fix446_end]

    # Remove BOTH duplicated project activity period rows. The period belongs only in work details.
    _fix446_block=_fix446_block.replace('<span>بازه فعالیت پروژه: ${esc(rangeLabel)}</span>','')
    if 'بازه فعالیت پروژه:' in _fix446_block:
        raise SystemExit(f'FIX446 duplicate project period row remains in {_fix446_p}')

    # Show the agreement and contract amount beside the driver's details, sourced from the matched contract.
    _fix446_old='<span>نوع توافق: ${esc(unit)}</span></div>'
    _fix446_new='<span>نوع توافق: ${esc(unit)} | مبلغ هر ساعت کار: ${fa(rate)} تومان</span></div>'
    if _fix446_old in _fix446_block:
        _fix446_block=_fix446_block.replace(_fix446_old,_fix446_new,1)
    elif _fix446_new not in _fix446_block:
        raise SystemExit(f'FIX446 driver agreement/rate row missing in {_fix446_p}')

    # The work section must contain only the period and total hours; remove agreement/rate repeats.
    _fix446_old='<div class="info">نوع توافق: ${esc(unit)}</div><div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'
    _fix446_new=''
    if _fix446_old in _fix446_block:
        _fix446_block=_fix446_block.replace(_fix446_old,_fix446_new,1)
    elif 'مبلغ توافقی هر ساعت کارکرد:' in _fix446_block or '<div class="info">نوع توافق:' in _fix446_block:
        raise SystemExit(f'FIX446 duplicate agreement/rate rows remain in work section in {_fix446_p}')

    # Keep recorded receipts, and provide three writable rows when fewer payments are registered.
    _fix446_old="""      const paymentRows=payments.length?payments.map(p=>`<tr><td>${esc(fa(p.amount))}</td><td>${esc(p.desc)}</td><td>${esc(p.date||'—')}</td></tr>`).join(''):'<tr><td colspan="3" class="empty">پرداختی جداگانه‌ای در سوابق این قرارداد ثبت نشده است</td></tr>';"""
    _fix446_new="""      const _fix446_receiptRows=payments.map(p=>`<tr><td>${esc(fa(p.amount))}</td><td>${esc(p.desc)}</td><td>${esc(p.date||'—')}</td></tr>`);
      while(_fix446_receiptRows.length<3)_fix446_receiptRows.push('<tr class="blank-payment"><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td></tr>');
      const paymentRows=_fix446_receiptRows.join('');"""
    if _fix446_old in _fix446_block:
        _fix446_block=_fix446_block.replace(_fix446_old,_fix446_new,1)
    elif 'const _fix446_receiptRows=' not in _fix446_block and 'const _fix448_receiptRows=' not in _fix446_block:
        raise SystemExit(f'FIX446 payment rows anchor missing in {_fix446_p}')

    # Compress the A4 layout enough to keep receipts, balance and both signature boxes on the same page.
    _fix446_css=[
      ('.statement{width:210mm;height:297mm;position:relative;margin:0 auto;padding:10mm 10mm 12mm;', '.statement{width:210mm;height:297mm;position:relative;margin:0 auto;padding:7mm 8mm 8mm;'),
      ('header{height:20mm;background:#19364f;', 'header{height:16mm;background:#19364f;'),
      ('padding:4mm 3mm;margin-bottom:6mm}', 'padding:2.5mm 3mm;margin-bottom:3mm}'),
      ('h2{font-size:12pt;margin:5mm 0 2mm;padding-bottom:2mm;', 'h2{font-size:10.5pt;margin:2.5mm 0 1mm;padding-bottom:1mm;'),
      ('.info{font-size:9.5pt;line-height:1.95;padding:2.5mm 3.2mm;margin:1.5mm 0;', '.info{font-size:8.5pt;line-height:1.45;padding:1.4mm 2.5mm;margin:.8mm 0;'),
      ('.info span{display:block;margin:0 0 1mm;', '.info span{display:block;margin:0 0 .5mm;'),
      ('.highlight{background:#e4eef6;border-radius:2mm;text-align:center;padding:3mm;margin-top:3mm;font-weight:bold;font-size:13pt}', '.highlight{background:#e4eef6;border-radius:2mm;text-align:center;padding:1.8mm;margin-top:1.5mm;font-weight:bold;font-size:11pt}'),
      ('table{width:100%;border-collapse:collapse;margin-top:2mm;font-size:9pt}', 'table{width:100%;border-collapse:collapse;margin-top:1mm;font-size:8pt}'),
      ('th{background:#19364f;color:white;padding:2.5mm}', 'th{background:#19364f;color:white;padding:1.5mm}'),
      ('td{padding:2.3mm;border-bottom:1px solid #d7dce1;text-align:center}', 'td{padding:1.2mm;border-bottom:1px solid #d7dce1;text-align:center}'),
      ('.empty{padding:4mm}', '.empty{padding:2mm}.blank-payment td{height:6mm}'),
      ('.paid{text-align:center;background:#f4f1e5;padding:2.5mm;margin-top:2mm;', '.paid{text-align:center;background:#f4f1e5;padding:1.5mm;margin-top:1mm;'),
      ('.balance{background:#19364f;color:white;border-radius:3mm;text-align:center;padding:3mm;margin-top:2mm}', '.balance{background:#19364f;color:white;border-radius:3mm;text-align:center;padding:1.8mm;margin-top:1mm}'),
      ('.balance b{display:block;font-size:11pt}', '.balance b{display:block;font-size:9.5pt}'),
      ('.balance strong{display:block;font-size:17pt;margin-top:1mm}', '.balance strong{display:block;font-size:14pt;margin-top:.5mm}'),
      ('.signature-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:5mm;margin-top:3mm;', '.signature-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:4mm;margin-top:1.5mm;'),
      ('.signature-box{border:1px solid #9aa5ad;border-radius:2mm;padding:2mm;text-align:center;min-height:24mm;', '.signature-box{border:1px solid #9aa5ad;border-radius:2mm;padding:1.5mm;text-align:center;min-height:19mm;'),
      ('.signature-space{height:13mm}', '.signature-space{height:10mm}'),
      ('header div{font-size:11pt}', 'header div{font-size:10pt}')
    ]
    for _old,_new in _fix446_css:
        if _old in _fix446_block:
            _fix446_block=_fix446_block.replace(_old,_new,1)
        elif _new not in _fix446_block and not (_old.startswith('header{height:20mm') and 'header{height:25mm;background:#19364f;' in _fix446_block) and not (_old.startswith('.empty{padding:4mm') and '.empty{padding:2mm}' in _fix446_block) and not (_old.startswith('.signature-box{') and '.signature-box{' in _fix446_block and 'min-height:23mm' in _fix446_block):
            raise SystemExit(f'FIX446 A4 compact-layout CSS anchor missing in {_fix446_p}: {_old[:70]}')

    _fix446_s=_fix446_s[:_fix446_start]+_fix446_block+_fix446_s[_fix446_end:]
    _fix446_p.write_text(_fix446_s,encoding='utf-8')
if len({_Fix446Hash.sha256(p.read_bytes()).hexdigest() for p in _fix446_files})!=1:
    raise SystemExit('FIX446 Android/web/root patches.js mirrors differ')
print('FIX446 final A4 corrections applied and all three runtime copies match.')


# FIX447: invalidate the old service-worker cache. Previous APK/web builds kept v442 URLs
# and a cache key that ignored query strings, so devices could continue printing stale JS.
from pathlib import Path as _Fix447Path
import hashlib as _Fix447Hash, re as _Fix447Re
_fix447_roots=[_Fix447Path('.'),_Fix447Path('WEB_VERSION'),_Fix447Path('app/src/main/assets/www')]
for _fix447_root in _fix447_roots:
    _fix447_persist=_fix447_root/'persist.js'
    _fix447_sw=_fix447_root/'sw.js'
    _fix447_index=_fix447_root/'index.html'
    for _p in (_fix447_persist,_fix447_sw,_fix447_index):
        if not _p.is_file(): raise SystemExit(f'FIX447 missing runtime file: {_p}')
    _ps=_fix447_persist.read_text(encoding='utf-8')
    _ps,n=_Fix447Re.subn(r"(add\('app\.js\?v=)\d+('\)\.then\(\(\)=>add\('patches\.js\?v=)\d+('\)\)\.then\(\(\)=>add\('fix429-route\.js\?v=)\d+('\))",r'\g<1>447\g<2>447\g<3>447\g<4>',_ps,count=1)
    if n!=1:
        if all(x in _ps for x in ["app.js?v=447","patches.js?v=447","fix429-route.js?v=447"]): pass
        else: raise SystemExit(f'FIX447 could not bump dynamic script URLs in {_fix447_persist}')
    _fix447_persist.write_text(_ps,encoding='utf-8')
    _ss=_fix447_sw.read_text(encoding='utf-8')
    _ss,n=_Fix447Re.subn(r"const CACHE='[^']+';", "const CACHE='mineapp-v44-fix447-a4-driver-report';", _ss,count=1)
    if n!=1 and "mineapp-v44-fix447-a4-driver-report" not in _ss:
        raise SystemExit(f'FIX447 could not rotate service worker cache in {_fix447_sw}')
    _fix447_sw.write_text(_ss,encoding='utf-8')
    _is=_fix447_index.read_text(encoding='utf-8')
    _is=_is.replace('style.css?v=442','style.css?v=447').replace('persist.js?v=442','persist.js?v=447')
    _fix447_index.write_text(_is,encoding='utf-8')
_fix447_mirrors=['app.js','patches.js','persist.js','index.html','style.css','sw.js']
for _name in _fix447_mirrors:
    _paths=[_Fix447Path(_name),_Fix447Path('WEB_VERSION')/_name,_Fix447Path('app/src/main/assets/www')/_name]
    if not all(p.is_file() for p in _paths): raise SystemExit(f'FIX447 missing mirror for {_name}')
    if len({_Fix447Hash.sha256(p.read_bytes()).hexdigest() for p in _paths})!=1:
        raise SystemExit(f'FIX447 runtime mirrors differ for {_name}')
print('FIX447 bumped service-worker cache and runtime asset URLs to v447 to prevent stale report code.')


# FIX448: correct the clipped two-line A4 header and make receipt rows genuinely writable.
from pathlib import Path as _Fix448Path
import hashlib as _Fix448Hash, re as _Fix448Re
_fix448_files=[_Fix448Path('patches.js'),_Fix448Path('WEB_VERSION/patches.js'),_Fix448Path('app/src/main/assets/www/patches.js')]
for _fix448_p in _fix448_files:
    _fix448_s=_fix448_p.read_text(encoding='utf-8')
    _fix448_start=_fix448_s.rfind('window.fix383PrintReport=function(){')
    _fix448_end=_fix448_s.find('  // Deliberately do not wrap or replace window.fix383SaveJpg.',_fix448_start)
    if _fix448_start<0 or _fix448_end<0:
        raise SystemExit(f'FIX448 active A4 printer missing in {_fix448_p}')
    _fix448_block=_fix448_s[_fix448_start:_fix448_end]
    _fix448_pattern=r"const _fix446_receiptRows=payments\.map\(p=>.*?const paymentRows=_fix446_receiptRows\.join\(''\);"
    _fix448_replacement="""const _fix448_receiptRows=payments.map(p=>'<tr><td>'+esc(fa(p.amount))+'</td><td>'+esc(p.desc)+'</td><td>'+esc(p.date||'—')+'</td></tr>');
      while(_fix448_receiptRows.length<5)_fix448_receiptRows.push('<tr class="blank-payment"><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td></tr>');
      const paymentRows=_fix448_receiptRows.join('');"""
    _fix448_block,_fix448_n=_Fix448Re.subn(_fix448_pattern,lambda m:_fix448_replacement,_fix448_block,count=1,flags=_Fix448Re.S)
    if _fix448_n!=1 and 'const _fix448_receiptRows=' not in _fix448_block:
        raise SystemExit(f'FIX448 payment-row generator missing in {_fix448_p}')
    _fix448_block=_fix448_block.replace('header{height:16mm;background:#19364f;','header{height:25mm;background:#19364f;',1)
    if 'header{height:25mm;background:#19364f;' not in _fix448_block:
        raise SystemExit(f'FIX448 header height anchor missing in {_fix448_p}')
    if '.subbrand{' not in _fix448_block:
        _fix448_block=_fix448_block.replace('.brand{font-size:17pt;font-weight:bold;margin:0;color:#f5e6b4}',
          '.brand{font-size:15pt;font-weight:bold;margin:0;color:#f5e6b4}.subbrand{font-size:10pt;font-weight:600;color:#fff;margin-top:2mm;line-height:1.3}',1)
    _fix448_block=_fix448_block.replace('.blank-payment td{height:6mm}', '.blank-payment td{height:8mm;border-bottom:1px solid #aeb8c1;background:#fff}',1)
    if '.blank-payment td{height:8mm;border-bottom:1px solid #aeb8c1;background:#fff}' not in _fix448_block:
        raise SystemExit(f'FIX448 blank payment row style anchor missing in {_fix448_p}')
    _fix448_block=_fix448_block.replace('.signature-box{border:1px solid #9aa5ad;border-radius:2mm;padding:1.5mm;text-align:center;min-height:19mm;',
      '.signature-box{border:1px solid #9aa5ad;border-radius:2mm;padding:2mm;text-align:center;min-height:23mm;',1)
    _fix448_s=_fix448_s[:_fix448_start]+_fix448_block+_fix448_s[_fix448_end:]
    _fix448_p.write_text(_fix448_s,encoding='utf-8')
if len({_Fix448Hash.sha256(p.read_bytes()).hexdigest() for p in _fix448_files})!=1:
    raise SystemExit('FIX448 Android/web/root runtime mirrors differ')
print('FIX448 fixed clipped two-line heading and created five ruled payment rows while preserving existing payments.')


# FIX449: derive meal deductions exclusively from the selected excavator contract.
from pathlib import Path as _Fix449Path
import hashlib as _Fix449Hash
_fix449_js=[_Fix449Path('app.js'),_Fix449Path('WEB_VERSION/app.js'),_Fix449Path('app/src/main/assets/www/app.js')]
for _fix449_p in _fix449_js:
    _fix449_s=_fix449_p.read_text(encoding='utf-8')
    _fix449_s=_fix449_s.replace("'تایم صبحانه','مدت کسر صبحانه (دقیقه)','تایم ناهار','مدت کسر ناهار (دقیقه)'","'تایم صبحانه','تایم ناهار'")
    _fix449_repls=[
      ('<label>تایم صبحانه</label><input name="تایم صبحانه" type="time">','<label>ساعت صرف صبحانه</label><input name="تایم صبحانه" type="time">'),
      ('<label>هزینه صبحانه به عهده</label><select name="هزینه صبحانه به عهده">','<label>ساعت صبحانه به عهده</label><select name="هزینه صبحانه به عهده">'),
      ('<label>تایم ناهار</label><input name="تایم ناهار" type="time">','<label>ساعت صرف ناهار</label><input name="تایم ناهار" type="time">'),
      ('<label>هزینه ناهار به عهده</label><select name="هزینه ناهار به عهده">','<label>ساعت ناهار به عهده</label><select name="هزینه ناهار به عهده">')
    ]
    for _old,_new in _fix449_repls:
        if _old in _fix449_s:_fix449_s=_fix449_s.replace(_old,_new,1)
        elif _new not in _fix449_s:raise SystemExit('FIX449 contract label missing in '+str(_fix449_p))
    _old="breakfast:c['مدت کسر صبحانه (دقیقه)']??c['مدت صبحانه (دقیقه)']??c['کسر صبحانه (دقیقه)']??c['صبحانه (دقیقه)']??c['مدت صبحانه']??c['تایم صبحانه']??0,lunch:c['مدت کسر ناهار (دقیقه)']??c['مدت ناهار (دقیقه)']??c['کسر ناهار (دقیقه)']??c['ناهار (دقیقه)']??c['مدت ناهار']??c['تایم ناهار']??0"
    _new="breakfast:c['تایم صبحانه']||0,lunch:c['تایم ناهار']||0,breakfastPayer:c['هزینه صبحانه به عهده']||'',lunchPayer:c['هزینه ناهار به عهده']||''"
    if _old in _fix449_s:_fix449_s=_fix449_s.replace(_old,_new,1)
    elif _new not in _fix449_s:raise SystemExit('FIX449 contract meal mapping missing in '+str(_fix449_p))
    _old="fillDriverWorkDetails(o.dataset.unit||'',o.dataset.breakfast||0,o.dataset.lunch||0)"
    _new="fillDriverWorkDetails(o.dataset.unit||'',o.dataset.breakfast||0,o.dataset.lunch||0,drivers[workDriver.selectedIndex-1]?.breakfastPayer||'',drivers[workDriver.selectedIndex-1]?.lunchPayer||'')"
    if _old in _fix449_s:_fix449_s=_fix449_s.replace(_old,_new,1)
    elif _new not in _fix449_s:raise SystemExit('FIX449 work-form contract call missing in '+str(_fix449_p))
    _old="function fillDriverWorkDetails(unit,breakfast=0,lunch=0){"
    _new="function fillDriverWorkDetails(unit,breakfast=0,lunch=0,breakfastPayer='',lunchPayer=''){"
    if _old in _fix449_s:_fix449_s=_fix449_s.replace(_old,_new,1)
    elif _new not in _fix449_s:raise SystemExit('FIX449 work details signature missing in '+str(_fix449_p))
    _old='<label style="display:flex;align-items:center;gap:8px"><input name="کسر صبحانه اعمال شود" id="applyBreakfastDeduction" type="checkbox" value="بله" checked> کسر ساعت صبحانه از کارکرد امروز اعمال شود</label>'
    _new='<input type="hidden" name="کسر صبحانه اعمال شود" id="breakfastDeductionValue"><label style="display:flex;align-items:center;gap:8px"><input id="applyBreakfastDeduction" type="checkbox" disabled> کسر صبحانه از کارکرد (طبق قرارداد)</label>'
    if _old in _fix449_s:_fix449_s=_fix449_s.replace(_old,_new,1)
    elif _new not in _fix449_s:raise SystemExit('FIX449 breakfast control missing in '+str(_fix449_p))
    _old='<label style="display:flex;align-items:center;gap:8px"><input name="کسر ناهار اعمال شود" id="applyLunchDeduction" type="checkbox" value="بله" checked> کسر ساعت ناهار از کارکرد امروز اعمال شود</label>'
    _new='<input type="hidden" name="کسر ناهار اعمال شود" id="lunchDeductionValue"><label style="display:flex;align-items:center;gap:8px"><input id="applyLunchDeduction" type="checkbox" disabled> کسر ناهار از کارکرد (طبق قرارداد)</label>'
    if _old in _fix449_s:_fix449_s=_fix449_s.replace(_old,_new,1)
    elif _new not in _fix449_s:raise SystemExit('FIX449 lunch control missing in '+str(_fix449_p))
    _fix449_start=_fix449_s.find('function fillDriverWorkDetails(')
    _fix449_end=_fix449_s.find('function setupDailyDriverSignature',_fix449_start)
    if _fix449_start<0 or _fix449_end<0:raise SystemExit('FIX449 driver work form function boundaries missing in '+str(_fix449_p))
    _fix449_function=r'''function fillDriverWorkDetails(unit,breakfast=0,lunch=0,breakfastPayer='',lunchPayer=''){
  let details=document.getElementById('workDetails');if(!details)return;
  details.innerHTML=\`<label>تاریخ شمسی</label><input name="تاریخ" value="\${driverFaDate()}"><label>ساعت شروع کار</label><input name="شروع" type="time" required><label>کسر صبحانه (دقیقه، طبق قرارداد)</label><input name="صبحانه" id="workBreakfastMinutes" type="number" min="0" value="\${contractMinutes(breakfast)}" readonly><input type="hidden" name="کسر صبحانه اعمال شود" id="breakfastDeductionValue"><label style="display:flex;align-items:center;gap:8px"><input id="applyBreakfastDeduction" type="checkbox" disabled> کسر صبحانه از کارکرد (طبق قرارداد)</label><label>کسر ناهار (دقیقه، طبق قرارداد)</label><input name="ناهار" id="workLunchMinutes" type="number" min="0" value="\${contractMinutes(lunch)}" readonly><input type="hidden" name="کسر ناهار اعمال شود" id="lunchDeductionValue"><label style="display:flex;align-items:center;gap:8px"><input id="applyLunchDeduction" type="checkbox" disabled> کسر ناهار از کارکرد (طبق قرارداد)</label><label>توقف تعمیرات (دقیقه)</label><input name="تعمیر" type="number" min="0" value="0"><label>کسر تخلف (دقیقه)</label><input name="جریمه" type="number" min="0" value="0"><label>ساعت پایان کار</label><input name="پایان" type="time" required><label>کارکرد خالص روز (ساعت و دقیقه)</label><input name="کارکرد خالص" id="workNet" readonly><input type="hidden" name="کارکرد خالص (دقیقه)" id="workNetMinutes"><label>مبلغ کارکرد برآوردی (تومان)</label><input name="مبلغ کارکرد برآوردی" id="workPayValue" readonly><label>مرخصی / توضیحات</label><textarea name="مرخصی"></textarea><label>امضاء روزانه راننده (با لمس صفحه)</label><canvas id="dailyDriverSignature" width="900" height="240" style="width:100%;height:180px;background:#fff;border:2px solid #777;border-radius:8px;touch-action:none"></canvas><input type="hidden" name="امضاء روزانه راننده" id="dailyDriverSignatureData"><button type="button" onclick="clearDailyDriverSignature()">پاک کردن امضاء</button><label>یادداشت</label><textarea name="توضیحات"></textarea>\`;
  const deductBreakfast=breakfastPayer==='راننده',deductLunch=lunchPayer==='راننده';
  const breakfastToggle=document.getElementById('applyBreakfastDeduction'),lunchToggle=document.getElementById('applyLunchDeduction');
  if(breakfastToggle)breakfastToggle.checked=deductBreakfast;if(lunchToggle)lunchToggle.checked=deductLunch;
  const breakfastValue=document.getElementById('breakfastDeductionValue'),lunchValue=document.getElementById('lunchDeductionValue');
  if(breakfastValue)breakfastValue.value=deductBreakfast?'بله':'خیر';if(lunchValue)lunchValue.value=deductLunch?'بله':'خیر';
  setupDailyDriverSignature();
  details.querySelectorAll('input').forEach(el=>el.addEventListener('input',()=>calcWorkTime()));
}
'''
    _fix449_s=_fix449_s[:_fix449_start]+_fix449_function+_fix449_s[_fix449_end:]
    _old="(r['کسر صبحانه اعمال شود']?contractMinutes(r['صبحانه']):0)-(r['کسر ناهار اعمال شود']?contractMinutes(r['ناهار']):0)"
    _new="(r['کسر صبحانه اعمال شود']==='بله'?contractMinutes(r['صبحانه']):0)-(r['کسر ناهار اعمال شود']==='بله'?contractMinutes(r['ناهار']):0)"
    if _old in _fix449_s:_fix449_s=_fix449_s.replace(_old,_new,1)
    elif _new not in _fix449_s:raise SystemExit('FIX449 strict meal calculation missing in '+str(_fix449_p))
    _fix449_p.write_text(_fix449_s,encoding='utf-8')
if len({_Fix449Hash.sha256(p.read_bytes()).hexdigest() for p in _fix449_js})!=1:
    raise SystemExit('FIX449 root/web/android app.js copies diverged')
print('FIX449 verified: contract payer determines whether meal minutes are deducted from work time and hourly pay.')
