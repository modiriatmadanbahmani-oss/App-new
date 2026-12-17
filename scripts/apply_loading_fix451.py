from pathlib import Path
import hashlib
root=Path('.')
apps=[root/'app.js',root/'WEB_VERSION/app.js',root/'app/src/main/assets/www/app.js']
patches=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
for p in apps:
 s=p.read_text(encoding='utf-8')
 s=s.replace('id="loadLat" placeholder="عرض جغرافیایی" readonly','id="loadLat" placeholder="عرض جغرافیایی"')
 s=s.replace('id="loadLon" placeholder="طول جغرافیایی" readonly','id="loadLon" placeholder="طول جغرافیایی"')
 p.write_text(s,encoding='utf-8')
plate_old='<label>شماره پلاک کامل</label><input name="plate" value="@@{esc337(p?.plate||\\'\\')}">'.replace('@@','$')
plate_new='''<label>شماره پلاک</label><div class="fix451DriverPlate" dir="ltr"><img src="images/iran-plate-template.webp" alt="پلاک ایران"><input class="plateSingleInput" name="plate" type="text" inputmode="text" autocomplete="off" maxlength="24" aria-label="شماره پلاک" value="@@{esc337(p?.plate||[p?.plateLeft,p?.plateLetter,p?.plateMiddle,p?.plateRight].filter(Boolean).join(' '))}"></div>'''.replace('@@','$')
for p in patches:
 s=p.read_text(encoding='utf-8')
 if plate_old in s:s=s.replace(plate_old,plate_new,1)
 elif plate_new not in s:raise SystemExit(f'FIX451 driver plate form anchor missing: {p}')
 new="const f=document.getElementById('fix337DriverForm');if(f){const syncPlate=()=>{const v=[f.elements.plateLeft.value.trim(),f.elements.plateLetter.value,f.elements.plateMiddle.value.trim(),f.elements.plateRight.value.trim()].filter(Boolean).join(' ');f.elements.plate.value=v;};['plateLeft','plateLetter','plateMiddle','plateRight'].forEach(n=>{f.elements[n].addEventListener('input',syncPlate);f.elements[n].addEventListener('change',syncPlate)});syncPlate();f.addEventListener('submit',e=>{"
 if old in s:s=s.replace(old,new,1)
 elif new not in s:raise SystemExit(f'FIX451 driver plate sync anchor missing: {p}')
 old2="const plateText=String(d.get('plate')||'').trim(),parts=window.parseIranPlateFix339?window.parseIranPlateFix339(plateText):[];all[key337(name)]={...(all[key337(name)]||{}),name,phone:String(d.get('phone')||'').trim(),vehicle:String(d.get('vehicle')||'').trim(),plate:plateText,plateLeft:parts[0]||'',plateLetter:parts[1]||'',plateMiddle:parts[2]||'',plateRight:parts[3]||''};"
 new2="const plateText=String(d.get('plate')||'').trim(),parts=window.parseIranPlateFix339?window.parseIranPlateFix339(plateText):[];all[key337(name)]={...(all[key337(name)]||{}),name,phone:String(d.get('phone')||'').trim(),vehicle:String(d.get('vehicle')||'').trim(),plate:plateText,plateLeft:parts[0]||'',plateLetter:parts[1]||'',plateMiddle:parts[2]||'',plateRight:parts[3]||''};" new2="const plateText=String(d.get('plate')||'').trim(),parts=[String(d.get('plateLeft')||'').trim(),String(d.get('plateLetter')||''),String(d.get('plateMiddle')||'').trim(),String(d.get('plateRight')||'').trim()];all[key337(name)]={...(all[key337(name)]||{}),name,phone:String(d.get('phone')||'').trim(),vehicle:String(d.get('vehicle')||'').trim(),plate:plateText,plateLeft:parts[0],plateLetter:parts[1],plateMiddle:parts[2],plateRight:parts[3]};"
 if old2 in s:s=s.replace(old2,new2,1)
 elif new2 not in s:raise SystemExit(f'FIX451 driver plate save anchor missing: {p}')
 plate_css="/* FIX463: single plate input, no helper text or segmented controls */\\n(function(){if(document.getElementById('fix451DriverPlateCss'))return;const st=document.createElement('style');st.id='fix451DriverPlateCss';st.textContent='.fix451DriverPlate{position:relative;display:block;width:min(100%,430px);aspect-ratio:750/221;margin:10px auto;overflow:hidden}.fix451DriverPlate img{position:absolute;inset:0;display:block;width:100%;height:100%;object-fit:fill;pointer-events:none}.fix451DriverPlate .plateSingleInput{position:absolute!important;z-index:2;left:20%!important;top:15%!important;width:77%!important;height:70%!important;box-sizing:border-box!important;margin:0!important;padding:0 5px!important;border:0!important;border-radius:0!important;outline:0!important;box-shadow:none!important;background:transparent!important;color:#111!important;text-align:center!important;direction:rtl!important;font:bold clamp(13px,3.8vw,23px) Tahoma,sans-serif!important;min-width:0!important;max-width:none!important}.fix451DriverPlate .plateSingleInput::placeholder{color:transparent!important}.fix451DriverPlate+input[type=hidden]{display:none!important}';document.head.appendChild(st);})();\\n"
 s+='\\n'+plate_css
 old3="const rows=records().filter(r=>{const d=dateKey(r['تاریخ']||r._date);return(!dn||driver(r)===dn)&&(!ds||clean(r['مقصد بارگیری'])===ds)&&(!from||(!!d&&d>=from))&&(!to||(!!d&&d<=to))});"
 card_old='return `'+ '<article class="f348-sheet">' 
 card_new='return `'+ '<article class="f348-sheet" data-record-index="${r.__loadingIndex??-1}">' 
 if card_old in s:s=s.replace(card_old,card_new,1)
 elif card_new not in s:raise SystemExit(f'FIX451 report card identity anchor missing: {p}')

 new3="const allRows=records();allRows.forEach((r,i)=>Object.defineProperty(r,'__loadingIndex',{value:i,enumerable:false}));const rows=allRows.filter(r=>{const d=dateKey(r['تاریخ']||r._date);return(!dn||driver(r)===dn)&&(!ds||clean(r['مقصد بارگیری'])===ds)&&(!from||(!!d&&d>=from))&&(!to||(!!d&&d<=to))});"
 if old3 in s:s=s.replace(old3,new3,1)
 elif new3 not in s:raise SystemExit(f'FIX451 report filtered rows anchor missing: {p}')
 anchor="    const style=document.createElement('style');style.id='f348ReportCss';"
 insert="    if(role==='مدیریت'||(window.mineCanEditRecords&&window.mineCanEditRecords())){view.querySelectorAll('.f348-sheet').forEach(sheet=>{const idx=Number(sheet.dataset.recordIndex),row=rows.find(r=>r.__loadingIndex===idx);if(!row)return;const b=document.createElement('button');b.type='button';b.className='f348-edit-loading';b.textContent='ویرایش بارگیری';b.addEventListener('click',()=>window.loadingPage(idx));sheet.insertBefore(b,sheet.firstChild);});}\n    const style=document.createElement('style');style.id='f348ReportCss';"
 edit_action="    if(role==='مدیریت'||(window.mineCanEditRecords&&window.mineCanEditRecords())){view.querySelectorAll('.f348-sheet').forEach(sheet=>{const idx=Number(sheet.dataset.recordIndex),row=rows.find(r=>r.__loadingIndex===idx);if(!row)return;const b=document.createElement('button');b.type='button';b.className='f348-edit-loading';b.textContent='ویرایش بارگیری';b.addEventListener('click',()=>window.loadingPage(idx));sheet.insertBefore(b,sheet.firstChild);});}\\n"
 while edit_action in s:s=s.replace(edit_action,'',1)
 if anchor in s:s=s.replace(anchor,insert,1)
 else:raise SystemExit(f'FIX451 report edit button insertion anchor missing: {p}')
 legacy_edit="    if(role==='مدیریت'||(window.mineCanEditRecords&&window.mineCanEditRecords())){view.querySelectorAll('.f348-sheet').forEach((sheet,i)=>{const row=rows[i];if(!row)return;const b=document.createElement('button');b.type='button';b.className='f348-edit-loading';b.textContent='ویرایش بارگیری';b.addEventListener('click',()=>window.loadingPage(Number(row.__loadingIndex)));sheet.appendChild(b);});}\n"
 if legacy_edit in s:s=s.replace(legacy_edit,'',1)

 if 'f348-edit-loading' in s and 'f348-edit-loading{display:block' not in s:s=s.replace(".f348-sheet{width:210mm;height:297mm;",".f348-edit-loading{display:block;margin:8px auto;padding:9px 18px;border:0;border-radius:7px;background:#d9e7df;color:#173329;font: bold 10pt Tahoma}.f348-sheet{width:210mm;height:297mm;",1)
 p.write_text(s,encoding='utf-8')
for group,label in [(apps,'app.js'),(patches,'patches.js')]:
 hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in group]
 if len(set(hashes))!=1:raise SystemExit(f'FIX451 {label} runtime copies are not identical: {hashes}')
print('FIX451 applied: visual Iranian plate, loading record edit actions, editable GPS.')
