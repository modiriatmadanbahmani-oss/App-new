from pathlib import Path
import hashlib

FILES=[Path('app.js'),Path('WEB_VERSION/app.js'),Path('app/src/main/assets/www/app.js')]
OLD="""    sel.addEventListener('change',()=>{
      if(sel.value==='__new_driver__'){
        const name=prompt('نام و نام خانوادگی راننده جدید را وارد کنید:');
        if(!name||!name.trim()){sel.value=fullCurrent||'';return;}
        const normalized=name.trim().replace(/\\s+/g,' ');saveSharedDriverProfile({name:normalized});
        const o=document.createElement('option');o.value=normalized;o.textContent=normalized;sel.insertBefore(o,add);sel.value=normalized;
      }
      if(sel.value)apply(sel.value);else{input.value='';if(hasPair)last.value='';}
    });"""
NEW="""    function showNewDriverDialog(){
      return new Promise(resolve=>{
        const overlay=document.createElement('div');overlay.className='sharedDriverDialogOverlay';
        overlay.style.cssText='position:fixed;inset:0;z-index:100500;background:rgba(0,0,0,.58);display:flex;align-items:center;justify-content:center;padding:18px;direction:rtl;font-family:Tahoma,Arial,sans-serif';
        const dialog=document.createElement('div');dialog.setAttribute('role','dialog');dialog.setAttribute('aria-modal','true');dialog.style.cssText='width:min(100%,390px);background:#fff;border-radius:14px;padding:20px;box-shadow:0 12px 40px #0005;color:#17231d';
        const title=document.createElement('div');title.textContent='ثبت راننده جدید';title.style.cssText='font-size:17px;font-weight:700;margin-bottom:14px';
        const label=document.createElement('label');label.textContent='نام و نام خانوادگی راننده';label.style.cssText='display:block;font-size:13px;margin-bottom:7px';
        const field=document.createElement('input');field.type='text';field.autocomplete='name';field.placeholder='نام و نام خانوادگی';field.style.cssText='box-sizing:border-box;width:100%;padding:12px;border:1px solid #aab8af;border-radius:9px;font:16px Tahoma,Arial,sans-serif;direction:rtl;outline-color:#198754';
        const actions=document.createElement('div');actions.style.cssText='display:flex;gap:9px;margin-top:17px';
        const cancel=document.createElement('button');cancel.type='button';cancel.textContent='لغو';cancel.style.cssText='flex:1;padding:11px;border:1px solid #9aa79f;border-radius:9px;background:#fff;font:bold 14px Tahoma';
        const ok=document.createElement('button');ok.type='button';ok.textContent='تأیید';ok.style.cssText='flex:1;padding:11px;border:0;border-radius:9px;background:#147d48;color:#fff;font:bold 14px Tahoma';
        actions.append(cancel,ok);dialog.append(title,label,field,actions);overlay.appendChild(dialog);document.body.appendChild(overlay);
        let closed=false;const finish=value=>{if(closed)return;closed=true;overlay.remove();resolve(value)};
        cancel.addEventListener('click',()=>finish(null));ok.addEventListener('click',()=>finish(field.value));
        overlay.addEventListener('click',e=>{if(e.target===overlay)finish(null)});
        field.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();finish(field.value)}if(e.key==='Escape')finish(null)});
        setTimeout(()=>field.focus(),0);
      });
    }
    sel.addEventListener('change',async()=>{
      if(sel.value==='__new_driver__'){
        sel.disabled=true;
        const name=await showNewDriverDialog();
        sel.disabled=false;
        if(!name||!name.trim()){sel.value=fullCurrent||'';return;}
        const normalized=name.trim().replace(/\\s+/g,' ');saveSharedDriverProfile({name:normalized});
        const o=document.createElement('option');o.value=normalized;o.textContent=normalized;sel.insertBefore(o,add);sel.value=normalized;
      }
      if(sel.value)apply(sel.value);else{input.value='';if(hasPair)last.value='';}
    });"""

for p in FILES:
    if not p.is_file(): raise SystemExit(f'Missing runtime file: {p}')
    s=p.read_text(encoding='utf-8')
    if 'function showNewDriverDialog()' in s: continue
    n=s.count(OLD)
    if n!=1: raise SystemExit(f'Expected exactly one driver-registration prompt block in {p}; found {n}')
    s=s.replace(OLD,NEW,1)
    p.write_text(s,encoding='utf-8')
hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES}
if len(hashes)!=1: raise SystemExit('Runtime mirrors are not synchronized')
print('FIX475 verified: only the new-driver registration prompt was replaced with an in-app dialog; other prompts and driver-save/apply behavior remain unchanged.')
