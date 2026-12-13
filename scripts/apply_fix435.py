#!/usr/bin/env python3
from pathlib import Path
import base64,zlib,re
root=Path('.')
payload=base64.b64decode((root/'scripts/fix435_engineer_patch.zlib.b64').read_text(encoding='ascii').strip())
patch=zlib.decompress(payload).decode('utf-8').strip()+"\n"
if 'FIX432: engineer personnel form' not in patch or 'FIX435: close engineer authentication' not in patch:
    raise SystemExit('FIX435 payload integrity check failed')
for p in [root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']:
    if not p.is_file(): raise SystemExit(f'Missing runtime patch file: {p}')
    s=p.read_text(encoding='utf-8')
    if 'FIX435: close engineer authentication' not in s:
        p.write_text(s.rstrip()+"\n\n"+patch,encoding='utf-8')
for p in [root/'sw.js',root/'WEB_VERSION/sw.js',root/'app/src/main/assets/www/sw.js']:
    if p.exists():
        s=p.read_text(encoding='utf-8')
        s=re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-v43-fix435-engineer-acl';",s,count=1)
        p.write_text(s,encoding='utf-8')
for p in [root/'index.html',root/'WEB_VERSION/index.html',root/'app/src/main/assets/www/index.html']:
    if p.exists():
        s=p.read_text(encoding='utf-8')
        s=re.sub(r'(style\\.css|persist\\.js)\\?v=\\d+',r'\\1?v=435',s)
        p.write_text(s,encoding='utf-8')
for p in [root/'persist.js',root/'WEB_VERSION/persist.js',root/'app/src/main/assets/www/persist.js']:
    if p.exists():
        s=p.read_text(encoding='utf-8')
        s=re.sub(r'(app\\.js|patches\\.js|fix429-route\\.js)\\?v=\\d+',r'\\1?v=435',s)
        p.write_text(s,encoding='utf-8')
print('FIX435 engineer authentication and ACL patch applied.')
