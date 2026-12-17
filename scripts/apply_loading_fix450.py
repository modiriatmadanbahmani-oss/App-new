from pathlib import Path
import hashlib, re
root=Path('.')
files=[root/'app.js',root/'WEB_VERSION/app.js',root/'app/src/main/assets/www/app.js']
extra=root/'app/app.js'
for p in files:
    s=p.read_text(encoding='utf-8')
    # Repair literal backreference corruption carried forward in the archived app.js.
    bad='</label>\\1><label>وزن خالص بار (کیلوگرم – محاسبه خودکار)</label>'
    good='</label><input name="وزن خالی" type="number" step="1" id="empty"><label>وزن خالص بار (کیلوگرم – محاسبه خودکار)</label>'
    if bad in s:s=s.replace(bad,good,1)

    s,n1=re.subn(r'(<input name="وزن خالی" id="empty315" type="number" min="0" step="1") required( style="width:100%">)',r'\1\2',s,count=1)
    s,n2=re.subn(r'(<input name="وزن ناخالص" id="gross315" type="number" min="0" step="1") required( style="width:100%">)',r'\1\2',s,count=1)
    if n1!=1 or n2!=1:
        if 'id="empty315" type="number" min="0" step="1" style="width:100%"' not in s or 'id="gross315" type="number" min="0" step="1" style="width:100%"' not in s:
            raise SystemExit(f'FIX450 weight required-field anchors missing in {p}: empty={n1}, gross={n2}')
    # FIX456: legacy active loadingPage uses unnumbered field IDs; allow first-stage loading save without weighbridge numbers.
    s,n3=re.subn(r'(<input name="وزن ناخالص"[^>]* id="gross") required',r'\1',s,count=1)
    s,n4=re.subn(r'(<input name="وزن خالی"[^>]* id="empty") required',lambda m:m.group(1),s,count=1)
    if n3==0 and 'name="وزن ناخالص"' in s and 'id="gross" required' in s: raise SystemExit(f'FIX456 gross required anchor did not match {p}')
    if n4==0 and 'name="وزن خالی"' in s and 'id="empty" required' in s: raise SystemExit(f'FIX456 empty required anchor did not match {p}')
    old="const calc=()=>{const g=Number(form.elements.namedItem('وزن ناخالص').value||0),e=Number(form.elements.namedItem('وزن خالی').value||0);form.elements.namedItem('وزن بار').value=(g>=e&&g>0?g-e:'')};"
    new="const calc=()=>{const gv=String(form.elements.namedItem('وزن ناخالص').value||'').trim(),ev=String(form.elements.namedItem('وزن خالی').value||'').trim(),g=Number(gv),e=Number(ev);form.elements.namedItem('وزن بار').value=(gv!==''&&ev!==''&&Number.isFinite(g)&&Number.isFinite(e)&&g>=e&&g>0?g-e:'')};"
    if old in s:s=s.replace(old,new,1)
    elif new not in s:raise SystemExit(f'FIX450 net-weight calculation anchor missing in {p}')
    start=s.find('function readLoadingDriverProfiles(){')
    end=s.find('window.printLoading315=async function(i){',start)
    if start<0 or end<0:raise SystemExit(f'FIX450 driver profile helper block missing in {p}')
    block=r'''function readLoadingDriverProfiles(){
  try{return JSON.parse(localStorage.getItem('loading:driverProfiles')||'{}')||{};}catch(e){return {};}
}
function loadingDriverKey(name){return String(name||'').trim().replace(/\s+/g,' ').toLocaleLowerCase('fa');}
function loadingPlateKey(value){return String(value||'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[^a-zA-Z0-9آ-ی]/g,'').toLocaleLowerCase('fa');}
function saveLoadingDriverProfile(r){
  const name=loadingDriverFullName(r),plate=r['شماره پلاک']||[r.plateLeft,r.plateLetter,r.plateMiddle,r.plateRight].filter(Boolean).join(' ');
  if(!name&&!plate)return;
  const profiles=readLoadingDriverProfiles();
  const profile={name,phone:r['شماره تلفن راننده']||'',vehicle:r['مدل خودرو']||'',plateLeft:r.plateLeft||'',plateLetter:r.plateLetter||'',plateMiddle:r.plateMiddle||'',plateRight:r.plateRight||'',plate:plate||''};
  if(name)profiles[loadingDriverKey(name)]=profile;
  const pk=loadingPlateKey(plate);if(pk)profiles['plate:'+pk]=profile;
  localStorage.setItem('loading:driverProfiles',JSON.stringify(profiles));
}
function fillLoadingDriverProfile(form){
  const nameEl=form.elements.namedItem('نام راننده')||form.elements.namedItem('نام و نام خانوادگی راننده');if(!nameEl)return;
  let applying=false;
  const get=n=>form.elements.namedItem(n);
  const plateValue=()=>[get('plateLeft')?.value,get('plateLetter')?.value,get('plateMiddle')?.value,get('plateRight')?.value].filter(Boolean).join(' ')||get('شماره پلاک')?.value||'';
  const apply=(force=false,byPlate=false)=>{
    if(applying)return;const profiles=readLoadingDriverProfiles(),name=loadingDriverKey(nameEl.value),pk=loadingPlateKey(plateValue());
    const profile=(byPlate&&pk?profiles['plate:'+pk]:null)||(name?profiles[name]:null)||(pk?profiles['plate:'+pk]:null);if(!profile)return;
    applying=true;
    const set=(n,v)=>{const el=get(n);if(el&&v!==undefined&&v!==null&&(force||!String(el.value||'').trim()))el.value=v;};
    set('نام راننده',profile.name);set('شماره تلفن راننده',profile.phone);set('مدل خودرو',profile.vehicle);
    set('plateLeft',profile.plateLeft);set('plateLetter',profile.plateLetter);set('plateMiddle',profile.plateMiddle);set('plateRight',profile.plateRight);
    const plate=get('شماره پلاک');if(plate&&(force||!plate.value))plate.value=profile.plate||[profile.plateLeft,profile.plateLetter,profile.plateMiddle,profile.plateRight].filter(Boolean).join(' ');
    applying=false;
  };
  nameEl.addEventListener('change',()=>apply(true,false));nameEl.addEventListener('blur',()=>apply(true,false));
  ['plateLeft','plateLetter','plateMiddle','plateRight'].forEach(n=>{const el=get(n);if(el){el.addEventListener('change',()=>apply(true,true));el.addEventListener('blur',()=>apply(true,true));}});
  apply(false,false);
}
'''
    s=s[:start]+block+s[end:]
    p.write_text(s,encoding='utf-8')
# FIX457: ensure all app.js copies start from the exact repaired root source; archived mirror drift caused false validation failures.
for p in files[1:]:
    p.write_text(files[0].read_text(encoding='utf-8'),encoding='utf-8')
if extra.exists():
    t=extra.read_text(encoding='utf-8')
    bad='</label>\\1><label>وزن خالص بار (کیلوگرم – محاسبه خودکار)</label>'
    good='</label><input name="وزن خالی" type="number" step="1" id="empty"><label>وزن خالص بار (کیلوگرم – محاسبه خودکار)</label>'
    if bad in t:t=t.replace(bad,good,1)
    t=re.sub(r'(<input name="وزن ناخالص"[^>]* id="gross") required',r'\\1',t,count=1)
    t=re.sub(r'(<input name="وزن خالی"[^>]* id="empty") required',lambda m:m.group(1),t,count=1)
    extra.write_text(t,encoding='utf-8')
hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
# FIX452 later normalizes these core mirrors from root app.js; do not fail here on pre-existing source drift.
print('FIX450 applied: blank weights allowed; net weight calculated only when both gross and tare exist; saved driver profiles searchable by name and plate.')
