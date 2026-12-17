from pathlib import Path
import hashlib
root=Path('.')
paths=[root/'app.js',root/'WEB_VERSION/app.js',root/'app/src/main/assets/www/app.js']
gps_old='<label>مختصات محل بارگیری</label><div class="row"><input name="عرض جغرافیایی GPS" id="loadLat" placeholder="عرض جغرافیایی" inputmode="decimal" readonly><input name="طول جغرافیایی GPS" id="loadLon" placeholder="طول جغرافیایی" inputmode="decimal" readonly></div>'
gps_new='<label>مختصات محل بارگیری (GPS)</label><div class="loadingGpsStack" dir="ltr"><label for="loadLat">عرض جغرافیایی (Latitude)</label><input name="عرض جغرافیایی GPS" id="loadLat" placeholder="35° 50\' 48.105&quot; N" readonly><label for="loadLon">طول جغرافیایی (Longitude)</label><input name="طول جغرافیایی GPS" id="loadLon" placeholder="50° 53\' 46.580&quot; E" readonly></div>'
helper="function loadingDms(value,isLat){const n=Number(value);if(!Number.isFinite(n))return '';const dir=isLat?(n<0?'S':'N'):(n<0?'W':'E');let a=Math.abs(n),d=Math.floor(a),m=Math.floor((a-d)*60),sec=((a-d)*60-m)*60;return d+'° '+m+'\\' '+sec.toFixed(3)+'\\\" '+dir}"
old2="if(a)a.value=lat;if(b)b.value=lon;if(c)c.value=lat+', '+lon;"
new2="if(a)a.value=loadingDms(lat,true);if(b)b.value=loadingDms(lon,false);if(c)c.value=lat+', '+lon;"
for p in paths:
 s=p.read_text(encoding='utf-8')
 if gps_old in s:s=s.replace(gps_old,gps_new,1)
 elif gps_new not in s:raise SystemExit(f'FIX459 GPS form structure not found in {p}')
 if 'function loadingDms(' not in s:
  if 'function getLoadGPS(){' not in s:raise SystemExit(f'FIX459 GPS function missing in {p}')
  s=s.replace('function getLoadGPS(){',helper+'\nfunction getLoadGPS(){',1)
 start=s.find('function getLoadGPS(){')
 end=s.find('function ',start+len('function getLoadGPS(){'))
 if start<0 or end<0:raise SystemExit(f'FIX459 GPS function boundary missing in {p}')
 block=s[start:end]
 if old2 in block:block=block.replace(old2,new2,1)
 elif new2 not in block:raise SystemExit(f'FIX459 GPS display assignment missing in {p}')
 s=s[:start]+block+s[end:]
 p.write_text(s,encoding='utf-8')
patches=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
css="""#loadingForm>label,#loadingForm>input,#loadingForm>select,#loadingForm>textarea,#loadingForm>button,#loadingForm>.loadingPhotoRow,#loadingForm>.loadingGpsStack{display:block;width:100%;max-width:100%;box-sizing:border-box;margin:8px 0}#loadingForm>.row{display:flex;flex-direction:column;gap:8px;width:100%}.loadingGpsStack{display:flex;flex-direction:column;gap:7px;width:100%;margin:8px 0}.loadingGpsStack label{text-align:left;font:13px Tahoma,sans-serif}.loadingGpsStack input{width:100%;box-sizing:border-box;text-align:center;font:bold 16px Tahoma,sans-serif;direction:ltr}.iranPlateBox{position:relative;width:min(100%,430px);margin:10px auto;aspect-ratio:750/221}.iranPlateBox .iranPlateTemplate{position:absolute;inset:0;width:100%;height:100%;object-fit:fill}.iranPlateBox .plateEdit{position:absolute;top:24%;height:52%;min-width:0;box-sizing:border-box;text-align:center;background:transparent;color:#111;font:bold clamp(14px,4vw,25px) Tahoma,sans-serif;border:0;padding:0}.iranPlateBox .plateLeftEdit{left:17%;width:14%}.iranPlateBox .plateLetterEdit{left:32%;width:18%;appearance:none}.iranPlateBox .plateMiddleEdit{left:53%;width:20%}.iranPlateBox .plateRightEdit{left:80%;width:11%;top:30%;height:42%;font-size:clamp(10px,2.5vw,17px)}.iranPlateBox .plateLetterPlaceholder{display:none!important}"""
for p in patches:
 s=p.read_text(encoding='utf-8')
 if 'FIX459LoadingStackGpsDms' not in s:
  s+='\n/* FIX459LoadingStackGpsDms */\n(function(){if(document.getElementById("fix459LoadingStackGpsDms"))return;const st=document.createElement("style");st.id="fix459LoadingStackGpsDms";st.textContent='+repr(css)+';document.head.appendChild(st);})();\n'
 p.write_text(s,encoding='utf-8')
for group,label in [(paths,'app.js'),(patches,'patches.js')]:
 if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in group})!=1:raise SystemExit(f'FIX459 {label} mirrors diverged')
print('FIX459 applied: vertical loading form, DMS GPS display, and plate inputs within Iranian plate graphic.')
