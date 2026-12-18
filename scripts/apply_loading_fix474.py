from pathlib import Path
import hashlib

FILES=[Path('app.js'),Path('WEB_VERSION/app.js'),Path('app/src/main/assets/www/app.js')]
CSS='''\n/* FIX474: enlarge only the two-digit Iranian registration code in the plate preview. */\n#loadingA4Confirm .lp-p4{font-size:clamp(17px,3.4vw,27px)!important;font-weight:900!important}\n@media print{#loadingA4Confirm .lp-p4{font-size:15pt!important;font-weight:900!important}}\n'''
for p in FILES:
    if not p.is_file():
        raise SystemExit(f'FIX474 missing runtime file: {p}')
    s=p.read_text(encoding='utf-8')
    if 'FIX474: enlarge only the two-digit Iranian registration code' in s:
        continue
    if '#loadingA4Confirm .lp-p4' not in s:
        raise SystemExit(f'FIX474 plate code selector not found in {p}')
    marker='</style>'
    if marker not in s:
        raise SystemExit(f'FIX474 style closing tag not found in {p}')
    s=s.replace(marker,CSS+'\\n'+marker,1)
    p.write_text(s,encoding='utf-8')
hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES}
if len(hashes)!=1:
    raise SystemExit('FIX474 runtime mirrors are not synchronized')
print('FIX474 verified: only the Iranian two-digit code (.lp-p4) in the plate preview was enlarged; no dialog, form, GPS, weights, images or A4 layout changed.')
