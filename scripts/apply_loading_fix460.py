from pathlib import Path
import hashlib
root=Path('.')
apps=[root/'app.js',root/'WEB_VERSION/app.js',root/'app/src/main/assets/www/app.js']
styles=[root/'style.css',root/'WEB_VERSION/style.css',root/'app/src/main/assets/www/style.css']
for p in apps:
 s=p.read_text(encoding='utf-8')
 s=s.replace('placeholder="35° 50\' 48.105" N"','placeholder="35° 50\' 48.105&quot; N"')
 s=s.replace('placeholder="50° 53\' 46.580" E"','placeholder="50° 53\' 46.580&quot; E"')
 # Ensure one canonical DMS helper, retaining the already-working GPS callback.
 marker='function loadingDms(value,isLat){'
 if marker in s:
  a=s.find(marker); b=s.find('function getLoadGPS(){',a)
  if b<0:raise SystemExit('FIX460 GPS callback boundary missing: '+str(p))
  helper=s[a:b]
  helper='\n'.join(dict.fromkeys(helper.splitlines()))+'\n'
  s=s[:a]+helper+s[b:]
 p.write_text(s,encoding='utf-8')
css="""/* FIX460: loading form vertical layout, GPS DMS and in-box plate entry */
#loadingForm>label,#loadingForm>input:not([type=hidden]),#loadingForm>select,#loadingForm>textarea,#loadingForm>button,#loadingForm>.loadingPhotoRow,#loadingForm>.loadingGpsStack{display:block;width:100%;max-width:100%;box-sizing:border-box;margin:8px 0}
#loadingForm>.row{display:flex;flex-direction:column;gap:8px;width:100%}
.loadingGpsStack{display:flex;flex-direction:column;gap:7px;width:100%;margin:8px 0}
.loadingGpsStack label{text-align:left;font:13px Tahoma,sans-serif}
.loadingGpsStack input{width:100%;box-sizing:border-box;text-align:center;font:bold 16px Tahoma,sans-serif;direction:ltr}
.iranPlateBox{position:relative;width:min(100%,430px);margin:10px auto;aspect-ratio:750/221}
.iranPlateBox .iranPlateTemplate{position:absolute;inset:0;width:100%;height:100%;object-fit:fill}
.iranPlateBox .plateEdit{position:absolute;top:24%;height:52%;min-width:0;box-sizing:border-box;text-align:center;background:transparent;color:#111;font:bold clamp(14px,4vw,25px) Tahoma,sans-serif;border:0;padding:0}
.iranPlateBox .plateLeftEdit{left:17%;width:14%}
.iranPlateBox .plateLetterEdit{left:32%;width:18%;appearance:none}
.iranPlateBox .plateMiddleEdit{left:53%;width:20%}
.iranPlateBox .plateRightEdit{left:80%;width:11%;top:30%;height:42%;font-size:clamp(10px,2.5vw,17px)}
.iranPlateBox .plateLetterPlaceholder{display:none!important}
"""
for p in styles:
 s=p.read_text(encoding='utf-8')
 if 'FIX460: loading form vertical layout' not in s:s+='\n'+css
 p.write_text(s,encoding='utf-8')
for group,label in [(apps,'app.js'),(styles,'style.css')]:
 if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in group})!=1:raise SystemExit('FIX460 runtime mirrors differ: '+label)
print('FIX460 applied: safe GPS DMS placeholders, vertical form layout, plate fields aligned over plate image.')
