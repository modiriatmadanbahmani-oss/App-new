#!/usr/bin/env python3
from pathlib import Path
import re
root=Path('.')
paths=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
for p in paths:
    if not p.is_file(): raise SystemExit(f'Missing {p}')
    s=p.read_text(encoding='utf-8')
    if 'data-acl-access' not in s:
        lines=s.splitlines()
        idx=next((i for i,line in enumerate(lines) if 'const actionFields=MODULES.map' in line),None)
        if idx is None: raise SystemExit(f'Cannot locate engineer ACL form in {p}')
        lines.insert(idx, """    const moduleAccessFields=MODULES.map(m=>`<label class="check"><input type="checkbox" data-acl-access="${esc(m)}" ${((editing?.access)||MODULES).includes(m)?'checked':''}> اجازه دسترسی به ${esc(m)}</label>`).join('');""")
        s='\\n'.join(lines)+'\\n'
        old='${actionFields}<button class="save">'
        new='<h3>دسترسی به بخش‌های برنامه</h3><p>برای هر مهندس، بخش‌های مجاز را جداگانه انتخاب کنید. بخش انتخاب‌نشده در منوی او نمایش داده نمی‌شود.</p><div class="record">${moduleAccessFields}</div><h3>مجوز ویرایش و حذف</h3><p>ویرایش و حذف مستقل از دسترسی به بخش هستند و به‌صورت پیش‌فرض غیرفعال‌اند.</p>${actionFields}<button class="save">'
        if old not in s: raise SystemExit(f'Cannot locate ACL form insertion point in {p}')
        s=s.replace(old,new,1)
    old='record.access=editing?.access||MODULES.slice();record.accessActions={};'
    if old in s:
        s=s.replace(old,"record.access=Array.from(form.querySelectorAll('[data-acl-access]:checked')).map(c=>c.dataset.aclAccess);record.accessActions={};",1)
    if 'data-acl-access' not in s: raise SystemExit(f'Access checkbox restore failed in {p}')
    p.write_text(s,encoding='utf-8')
# Fingerprint artwork, recreated as a scalable blue/cyan scan icon based on the image supplied by the user.
svg='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#075cff"/><stop offset="1" stop-color="#00145b"/></linearGradient><linearGradient id="c" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#00ffff"/><stop offset="1" stop-color="#00aaff"/></linearGradient><filter id="g"><feGaussianBlur stdDeviation="7" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs><rect x="8" y="8" width="496" height="496" rx="76" fill="url(#b)" stroke="#00dfff" stroke-width="8"/><g fill="none" stroke="url(#c)" stroke-width="17" stroke-linecap="round" filter="url(#g)"><path d="M92 154V112Q92 82 122 82H168M344 82h46q30 0 30 30v42M92 358v42q0 30 30 30h46M344 430h46q30 0 30-30v-42"/><path d="M158 174q98-100 196 0M133 211q123-142 246 0M116 250q140-178 280 0M116 290q140-178 280 0M132 332q124-142 248 0M160 369q96-100 192 0"/><path d="M256 205c-58 0-98 45-98 104 0 48-15 76-35 99M256 244c-35 0-59 27-59 65 0 64-12 102-33 131M256 283c-13 0-22 10-22 26 0 63-8 113-23 151M256 322v43"/></g><path d="M30 256H482" stroke="#38faff" stroke-width="5" filter="url(#g)"/></svg>'''
for folder in [root/'icons',root/'WEB_VERSION/icons',root/'app/src/main/assets/www/icons']:
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'fingerprint-login.svg').write_text(svg,encoding='utf-8')
patch=r'''
/* FIX437: fingerprint icon and caption on the login screen. */
(function fix437FingerprintLoginArtwork(){
  const previous=window.showLoginForm;
  if(typeof previous!=='function'||previous.__fix437)return;
  const wrapped=function(kind){
    const result=previous.apply(this,arguments);
    const form=document.getElementById('auth');
    if(!form)return result;
    const button=Array.from(form.querySelectorAll('button')).find(b=>(b.textContent||'').includes('ورود با اثر انگشت'));
    if(button){
      button.classList.add('fingerprintLoginButton');
      button.innerHTML='<img src="icons/fingerprint-login.svg" alt="اثر انگشت" style="display:block;width:104px;height:104px;object-fit:contain;margin:0 auto 8px"><span style="display:block;text-align:center">ورود با اثر انگشت</span>';
      button.style.display='block';button.style.margin='12px auto';button.style.minWidth='180px';button.style.minHeight='150px';button.style.padding='10px 18px';
    }
    return result;
  };
  wrapped.__fix437=true;window.showLoginForm=wrapped;
})();
'''
for p in paths:
    s=p.read_text(encoding='utf-8')
    if 'FIX437: fingerprint icon and caption' not in s: p.write_text(s.rstrip()+'\n'+patch+'\n',encoding='utf-8')
for p in [root/'index.html',root/'WEB_VERSION/index.html',root/'app/src/main/assets/www/index.html']:
    if p.exists():
        s=p.read_text(encoding='utf-8')
        s=re.sub(r'(style\\.css|persist\\.js)\\?v=\\d+',r'\\1?v=443',s)
        p.write_text(s,encoding='utf-8')
for p in [root/'persist.js',root/'WEB_VERSION/persist.js',root/'app/src/main/assets/www/persist.js']:
    if p.exists():
        s=p.read_text(encoding='utf-8')
        s=re.sub(r'(app\\.js|patches\\.js|fix429-route\\.js)\\?v=\\d+',r'\\1?v=443',s)
        p.write_text(s,encoding='utf-8')
for p in [root/'sw.js',root/'WEB_VERSION/sw.js',root/'app/src/main/assets/www/sw.js']:
    if p.exists():
        s=p.read_text(encoding='utf-8')
        s=re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-v43-fix437-acl-fingerprint';",s,count=1)
        p.write_text(s,encoding='utf-8')
print('FIX437 restored per-module access controls and added fingerprint login artwork.')
