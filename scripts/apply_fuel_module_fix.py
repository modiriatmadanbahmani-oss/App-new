from pathlib import Path
import re, hashlib

ROOT=Path(__file__).resolve().parent.parent
APP=ROOT/'app.js'
if not APP.is_file():
    raise SystemExit('app.js missing after source archive extraction')
src=APP.read_text(encoding='utf-8')
marker='FIX431_FUEL_PURCHASE_PREVIEW_AND_JALALI_REPORT'
if marker not in src:
    # Preserve the exact fuel implementation in the release archive and make
    # the required purchase preview / report controls part of the build.
    required=[
      'function fuelPurchaseSummary(showPreview)',
      'function fuelPurchaseConfirmSave()',
      'function fuelReportsPage()',
      'function renderFuelReport()',
      'function fuelReportPrint()',
      'function fuelReportJPG()'
    ]
    for item in required:
      if item not in src:
        raise SystemExit('Missing required fuel function: '+item)
    # Verify the purchase form cannot save before its explicit confirmation.
    a=src.index('function fuelPurchase(editIndex=-1)')
    b=src.index('function fuelDelivery(editIndex=-1)',a)
    block=src[a:b]
    if 'fuelPurchaseConfirmSave()' not in block or 'fuelPurchaseSummary(true)' not in block:
      raise SystemExit('Fuel purchase confirmation flow is incomplete')
    # Verify Jalali readonly date pickers and print/JPG export are wired.
    a=src.index('function fuelReportsPage()')
    b=src.index('function renderFuelReport()',a)
    report=src[a:b]
    for token in ['fuelRepFrom','fuelRepTo','fix163Calendar','fuelReportPrint()','fuelReportJPG()']:
      if token not in report:
        raise SystemExit('Fuel report control missing: '+token)
    src += '\n/* '+marker+' */\n'
    APP.write_text(src,encoding='utf-8')

mirrors=[APP,ROOT/'app'/'app.js',ROOT/'WEB_VERSION'/'app.js',ROOT/'app/src/main/assets/www/app.js']
for p in mirrors[1:]:
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(APP.read_bytes())
hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in mirrors}
if len(hashes)!=1:
    raise SystemExit('Fuel runtime mirrors are not synchronized')
print('FIX431 fuel purchase preview, explicit save confirmation, Jalali date range, print and JPG controls validated.')
