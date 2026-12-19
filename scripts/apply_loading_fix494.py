#!/usr/bin/env python3
from pathlib import Path
import re, hashlib

ROOT=Path(".")
JAVA=ROOT/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
PATCH=ROOT/"app/src/main/assets/www/patches.js"
APP=ROOT/"app/src/main/assets/www/app.js"
if not JAVA.is_file() or not PATCH.is_file() or not APP.is_file():
    raise SystemExit("FIX494 required Android/runtime source files are missing")

s=JAVA.read_text(encoding="utf-8")
# One physical folder for every exported image, PDF and JSON backup.
helper=r'''
  private Uri writeCommonMediaFile(byte[] bytes,String filename,String mime) throws Exception {
    if(bytes==null||bytes.length==0)throw new Exception("محتوای فایل خالی است");
    String safe=(filename==null||filename.trim().isEmpty())?"گزارش":filename.trim();
    safe=safe.replaceAll("[\\\\/:*?\\"<>|]","_");
    ContentValues values=new ContentValues();
    values.put(MediaStore.Downloads.DISPLAY_NAME,safe);
    values.put(MediaStore.Downloads.MIME_TYPE,mime==null||mime.trim().isEmpty()?"application/octet-stream":mime);
    values.put(MediaStore.Downloads.RELATIVE_PATH,Environment.DIRECTORY_DOWNLOADS+"/modiriat.madan");
    values.put(MediaStore.Downloads.IS_PENDING,1);
    Uri uri=getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI,values);
    if(uri==null)throw new Exception("ساخت فایل در پوشه modiriat.madan ناموفق بود");
    try(OutputStream out=getContentResolver().openOutputStream(uri,"w")){
      if(out==null)throw new Exception("باز کردن فایل ذخیره‌سازی ناموفق بود");
      out.write(bytes);out.flush();
    }catch(Exception e){try{getContentResolver().delete(uri,null,null);}catch(Exception ignored){}throw e;}
    ContentValues done=new ContentValues();done.put(MediaStore.Downloads.IS_PENDING,0);
    if(getContentResolver().update(uri,done,null,null)<=0){
      try{getContentResolver().delete(uri,null,null);}catch(Exception ignored){}
      throw new Exception("تأیید نهایی ذخیره فایل ناموفق بود");
    }
    try(Cursor cursor=getContentResolver().query(uri,new String[]{MediaStore.Downloads.SIZE},null,null,null)){
      if(cursor==null||!cursor.moveToFirst()||cursor.getLong(0)!=bytes.length)
        throw new Exception("بررسی کامل بودن فایل ذخیره‌شده ناموفق بود");
    }
    return uri;
  }

'''
anchor="  private Uri ensureBackupFolder(Uri treeUri) throws Exception {"
if "private Uri writeCommonMediaFile(" not in s:
    if s.count(anchor)!=1: raise SystemExit("FIX494 Java helper insertion anchor missing")
    s=s.replace(anchor,helper+anchor,1)

# Images stay in the same physical Download/modiriat.madan folder and are still
# inserted through MediaStore.Images so gallery applications index them as photos.
old='''          values.put(MediaStore.Images.Media.RELATIVE_PATH,Environment.DIRECTORY_PICTURES+"/modiriat.madan");
          values.put(MediaStore.Images.Media.DATE_ADDED,System.currentTimeMillis()/1000);
          uri=activity.getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI,values);'''
new='''          values.put(MediaStore.Images.Media.RELATIVE_PATH,Environment.DIRECTORY_DOWNLOADS+"/modiriat.madan");
          values.put(MediaStore.Images.Media.DATE_ADDED,System.currentTimeMillis()/1000);
          values.put(MediaStore.Images.Media.IS_PENDING,1);
          uri=activity.getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI,values);'''
if old in s:s=s.replace(old,new,1)
elif 'Environment.DIRECTORY_DOWNLOADS+"/modiriat.madan"' not in s[s.find("private void saveJpgInternal"):s.find("@JavascriptInterface public void saveFile")]:
    raise SystemExit("FIX494 JPG MediaStore path anchor missing")
old='''          try(android.database.Cursor cursor=activity.getContentResolver().query(uri,
              new String[]{MediaStore.Images.Media.SIZE},null,null,null)){
            if(cursor==null||!cursor.moveToFirst()||cursor.getLong(0)<=0)
              throw new Exception("تأیید ثبت تصویر در گالری ناموفق بود");
          }
          notifyJpgSaveResult(requestId,true,"تصویر در پوشه Pictures/modiriat.madan ذخیره شد");'''
new='''          ContentValues published=new ContentValues();
          published.put(MediaStore.Images.Media.IS_PENDING,0);
          if(activity.getContentResolver().update(uri,published,null,null)<=0)
            throw new Exception("نهایی‌سازی تصویر در گالری ناموفق بود");
          try(android.database.Cursor cursor=activity.getContentResolver().query(uri,
              new String[]{MediaStore.Images.Media.SIZE},null,null,null)){
            if(cursor==null||!cursor.moveToFirst()||cursor.getLong(0)!=bytes.length)
              throw new Exception("تأیید ثبت کامل تصویر در گالری ناموفق بود");
          }
          notifyJpgSaveResult(requestId,true,"تصویر در Download/modiriat.madan ذخیره شد");'''
if old in s:s=s.replace(old,new,1)
elif 'MediaStore.Images.Media.IS_PENDING,0' not in s:
    raise SystemExit("FIX494 JPG publish/verify anchor missing")

# Save JSON backups without a second folder picker: all outputs use the same folder.
start=s.find("    @JavascriptInterface public void saveBackup(String text,String filename){")
end=s.find("    @JavascriptInterface public void shareText(",start)
if start<0 or end<0: raise SystemExit("FIX494 saveBackup method anchors missing")
backup=r'''    @JavascriptInterface public void saveBackup(String text,String filename){
      activity.runOnUiThread(()->{
        try{
          if(text==null||text.trim().isEmpty())throw new Exception("backup-empty");
          Uri uri=writeCommonMediaFile(text.getBytes(java.nio.charset.StandardCharsets.UTF_8),filename,"application/json");
          android.widget.Toast.makeText(activity,"پشتیبان در Download/modiriat.madan ذخیره شد",android.widget.Toast.LENGTH_LONG).show();
        }catch(Exception e){
          android.util.Log.e("MineBackup","save backup failed",e);
          android.widget.Toast.makeText(activity,"ذخیره پشتیبان ناموفق بود: "+(e.getMessage()==null?"":e.getMessage()),android.widget.Toast.LENGTH_LONG).show();
        }
      });
    }
'''
s=s[:start]+backup+s[end:]

# saveText and saveFile also use the common folder.
start=s.find("    @JavascriptInterface public void saveText(String text,String filename){")
end=s.find("    @JavascriptInterface public void saveJpg(",start)
if start<0 or end<0: raise SystemExit("FIX494 saveText method anchors missing")
save_text=r'''    @JavascriptInterface public void saveText(String text,String filename){activity.runOnUiThread(()->{
      try{
        Uri uri=writeCommonMediaFile((text==null?"":text).getBytes(java.nio.charset.StandardCharsets.UTF_8),filename,"application/json");
        android.widget.Toast.makeText(activity,"فایل در Download/modiriat.madan ذخیره شد",android.widget.Toast.LENGTH_LONG).show();
      }catch(Exception e){android.util.Log.e("MineFiles","save text failed",e);android.widget.Toast.makeText(activity,"ذخیره فایل ناموفق بود: "+(e.getMessage()==null?"":e.getMessage()),android.widget.Toast.LENGTH_LONG).show();}
    });}
'''
s=s[:start]+save_text+s[end:]
start=s.find("    @JavascriptInterface public void saveFile(String base64,String filename,String mime){")
end=s.find("\n  }\n  private Uri ensureBackupFolder",start)
if start<0 or end<0: raise SystemExit("FIX494 saveFile method/class boundary missing")
save_file=r'''    @JavascriptInterface public void saveFile(String base64,String filename,String mime){activity.runOnUiThread(()->{
      try{
        if(base64==null||base64.trim().isEmpty())throw new Exception("محتوای فایل خالی است");
        byte[] bytes=Base64.decode(base64,Base64.DEFAULT);
        Uri uri=writeCommonMediaFile(bytes,filename,mime);
        android.widget.Toast.makeText(activity,"فایل در Download/modiriat.madan ذخیره شد",android.widget.Toast.LENGTH_LONG).show();
      }catch(Exception e){android.util.Log.e("MineFiles","save file failed",e);android.widget.Toast.makeText(activity,"ذخیره فایل گزارش ناموفق بود: "+(e.getMessage()==null?"":e.getMessage()),android.widget.Toast.LENGTH_LONG).show();}
    });}
'''
s=s[:start]+save_file+s[end:]

# Persist shared PDF in the same folder before opening the Android share/print chooser.
old='''                Uri uri=FileProvider.getUriForFile(activity,activity.getPackageName()+".fileprovider",outFile);
                Intent send=new Intent(Intent.ACTION_SEND);'''
new='''                Uri uri=writeCommonMediaFile(java.nio.file.Files.readAllBytes(outFile.toPath()),safe,"application/pdf");
                Intent send=new Intent(Intent.ACTION_SEND);'''
if old in s:s=s.replace(old,new,1)
elif 'writeCommonMediaFile(java.nio.file.Files.readAllBytes' not in s:
    raise SystemExit("FIX494 sharePdf output anchor missing")
JAVA.write_text(s,encoding="utf-8")

p=PATCH.read_text(encoding="utf-8")
# Persian plate format exactly: ایران ۸۷ - ۶۷۹ ع ۱۴
helper_js=r'''
  function fix494IranPlateText(r){
    const old=String(r&&r["شماره پلاک"]||"").trim().replace(/[٠-٩]/g,d=>"٠١٢٣٤٥٦٧٨٩".indexOf(d)).replace(/[۰-۹]/g,d=>"۰۱۲۳۴۵۶۷۸۹".indexOf(d));
    const parts=old.match(/(\d{2})\s+([^\s]+)\s+(\d{3})\s+(?:ایران\s*)?(\d{2})/);
    const left=String(r&&r.plateLeft||parts&&parts[1]||"").replace(/[0-9]/g,d=>"۰۱۲۳۴۵۶۷۸۹"[+d]);
    const letter=String(r&&r.plateLetter||parts&&parts[2]||"").trim();
    const middle=String(r&&r.plateMiddle||parts&&parts[3]||"").replace(/[0-9]/g,d=>"۰۱۲۳۴۵۶۷۸۹"[+d]);
    const right=String(r&&r.plateRight||parts&&parts[4]||"").replace(/[0-9]/g,d=>"۰۱۲۳۴۵۶۷۸۹"[+d]);
    if(!left&&!letter&&!middle&&!right)return old||"ثبت نشده";
    return "ایران "+(right||"—")+" - "+(middle||"—")+" "+(letter||"—")+" "+(left||"—");
  }
'''
if "function fix494IranPlateText(" not in p:
    anchor=" function singlePdf(rs){"
    if p.count(anchor)!=1: raise SystemExit("FIX494 singlePdf insertion anchor missing")
    p=p.replace(anchor,helper_js+"\n"+anchor,1)
p=p.replace("const plate=r['شماره پلاک']||[r.plateLeft,r.plateLetter,r.plateMiddle,r.plateRight].filter(Boolean).join(' '),v=[i+1", "const plate=fix494IranPlateText(r),v=[i+1")
# Correct the same four plate segments used by the report JPG renderer.
plate_js=r'''  const plateParts=r=>{
    const digits=s=>String(s||'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
    let p=[r.plateLeft,r.plateLetter,r.plateMiddle,r.plateRight].map(clean);
    if(!p.some(Boolean)){
      const s=digits(r['شماره پلاک']||r.plate||'').replace(/ایران|IRAN/gi,' ').replace(/[ـ–—]/g,'-').replace(/\\s+/g,' ').trim();
      let m=s.match(/(?:^|\\s)(\\d{2})\\s*-\\s*(\\d{3})\\s+([^\\s\\d]+)\\s+(\\d{2})(?:$|\\s)/);
      if(m)p=[m[4],m[3],m[2],m[1]];
      else if((m=s.match(/(\\d{2})\\s+([^\\s\\d]+)\\s+(\\d{3})\\s+(\\d{2})/)))p=[m[1],m[2],m[3],m[4]];
      else if((m=s.match(/(\\d{2})\\s+(\\d{3})\\s+([^\\s\\d]+)\\s+(\\d{2})/)))p=[m[1],m[3],m[2],m[4]];
      else {const a=s.split(/\\s+/).filter(Boolean);if(a.length>=4)p=[a[0],a[1],a[2],a[3]];}
    }
    const fa=s=>String(s||'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]);
    return [fa(p[0]),p[1],fa(p[2]),fa(p[3])];
  };'''
plate_pattern=r"  const plateParts=r=>\\{.*?\\n  \\};"
p,n=re.subn(plate_pattern,lambda _m:plate_js,p,count=1,flags=re.S)
if n!=1: raise SystemExit("FIX494 JPG plate renderer anchor missing")
# Both PDF and JPG export rows must use the exact same formatter.
if "const plate=fix494IranPlateText(r)" not in p: raise SystemExit("FIX494 report plate formatter was not connected")
# The preview PDF action must save a real PDF to the shared folder, then offer print/share.
old="""if(window.MinePrint&&typeof window.MinePrint.printHtml==='function')window.MinePrint.printHtml(html);
          else notify('چاپ PDF در این نسخه در دسترس نیست');"""
new="""if(window.MinePrint&&typeof window.MinePrint.sharePdf==='function')window.MinePrint.sharePdf(html,'گزارش-پیش-نمایش-بارگیری-'+Date.now()+'.pdf');
          else notify('ذخیره PDF در این نسخه در دسترس نیست');"""
if old in p:p=p.replace(old,new,1)
elif "window.MinePrint.sharePdf(html,'گزارش-پیش-نمایش-بارگیری-" not in p:
    raise SystemExit("FIX494 preview PDF button anchor missing")
# Make JPG payload lighter and more reliable for WebView-to-Java bridge.
p=p.replace("return canvas.toDataURL('image/jpeg',.94);","return canvas.toDataURL('image/jpeg',.82);",1)
PATCH.write_text(p,encoding="utf-8")

# Keep all packaged and web runtime mirrors byte-identical.
for name in ["app.js","patches.js","persist.js","index.html","style.css","sw.js"]:
    paths=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
    if any(not q.is_file() for q in paths):raise SystemExit("FIX494 missing runtime mirror: "+name)
    if name=="patches.js":
        data=PATCH.read_bytes()
        for q in paths:q.write_bytes(data)
    if name=="app.js":
        data=APP.read_bytes()
        for q in paths:q.write_bytes(data)
# bump cache versions and service worker so old JS cannot keep running
for q in [ROOT/"persist.js",ROOT/"WEB_VERSION/persist.js",ROOT/"app/src/main/assets/www/persist.js"]:
    t=q.read_text(encoding="utf-8")
    t=re.sub(r"(app\.js\?v=)\d+",r"\g<1>494",t)
    t=re.sub(r"(patches\.js\?v=)\d+",r"\g<1>494",t)
    q.write_text(t,encoding="utf-8")
for q in [ROOT/"sw.js",ROOT/"WEB_VERSION/sw.js",ROOT/"app/src/main/assets/www/sw.js"]:
    t=q.read_text(encoding="utf-8")
    t=re.sub(r"const CACHE='[^']+';","const CACHE='mineapp-fix494-common-folder-plate-jpg';",t,count=1)
    if "mineapp-fix494-common-folder-plate-jpg" not in t:raise SystemExit("FIX494 service worker cache anchor missing")
    q.write_text(t,encoding="utf-8")
for name in ["app.js","patches.js","persist.js","sw.js"]:
    paths=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
    if len({hashlib.sha256(q.read_bytes()).hexdigest() for q in paths})!=1:raise SystemExit("FIX494 runtime mirrors diverged: "+name)
print("FIX494 applied: JPG/PDF/backup files share Download/modiriat.madan; preview PDF saved before share; loading report plate format normalized.")
