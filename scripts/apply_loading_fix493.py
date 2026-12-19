#!/usr/bin/env python3
from pathlib import Path
import re

p=Path("app/src/main/java/ir/minemanagement/app/MainActivity.java")
if not p.is_file():
    raise SystemExit("MainActivity.java missing; refusing partial JPG repair")
s=p.read_text(encoding="utf-8")
start=s.find("    private void saveJpgInternal(String base64,String filename,String requestId)")
end=s.find("    @JavascriptInterface public void saveFile(", start)
if start < 0 or end < 0:
    raise SystemExit("JPG native bridge anchors not found")
old=s[start:end]
new=r'''    private void saveJpgInternal(String base64,String filename,String requestId){activity.runOnUiThread(()->{
      Uri uri=null;
      try{
        if(base64==null||base64.trim().isEmpty())throw new Exception("داده تصویر خالی است");
        String encoded=base64.trim();int comma=encoded.indexOf(',');
        if(encoded.startsWith("data:")&&comma>=0)encoded=encoded.substring(comma+1);
        byte[] bytes=Base64.decode(encoded,Base64.DEFAULT);
        if(bytes.length<4||(bytes[0]&0xff)!=0xff||(bytes[1]&0xff)!=0xd8||(bytes[2]&0xff)!=0xff)
          throw new Exception("قالب تصویر JPG معتبر نیست");
        android.graphics.BitmapFactory.Options bounds=new android.graphics.BitmapFactory.Options();
        bounds.inJustDecodeBounds=true;
        android.graphics.BitmapFactory.decodeByteArray(bytes,0,bytes.length,bounds);
        if(bounds.outWidth<=0||bounds.outHeight<=0)throw new Exception("خواندن ابعاد تصویر JPG ناموفق بود");
        String safeName=(filename==null||filename.trim().isEmpty())?"گزارش-بارگیری.jpg":filename.trim();
        safeName=safeName.replaceAll("[\\\\/:*?\"<>|]","_");
        if(!safeName.toLowerCase(java.util.Locale.ROOT).endsWith(".jpg")&&!safeName.toLowerCase(java.util.Locale.ROOT).endsWith(".jpeg"))safeName+=".jpg";
        if(Build.VERSION.SDK_INT>=29){
          ContentValues values=new ContentValues();
          values.put(MediaStore.Images.Media.DISPLAY_NAME,safeName);
          values.put(MediaStore.Images.Media.MIME_TYPE,"image/jpeg");
          values.put(MediaStore.Images.Media.RELATIVE_PATH,Environment.DIRECTORY_PICTURES+"/modiriat.madan");
          values.put(MediaStore.Images.Media.DATE_ADDED,System.currentTimeMillis()/1000);
          uri=activity.getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI,values);
          if(uri==null)throw new Exception("ایجاد فایل در گالری ناموفق بود");
          try(OutputStream out=activity.getContentResolver().openOutputStream(uri,"w")){
            if(out==null)throw new Exception("باز کردن فایل گالری ناموفق بود");
            out.write(bytes);out.flush();
          }
          try(android.database.Cursor cursor=activity.getContentResolver().query(uri,
              new String[]{MediaStore.Images.Media.SIZE},null,null,null)){
            if(cursor==null||!cursor.moveToFirst()||cursor.getLong(0)<=0)
              throw new Exception("تأیید ثبت تصویر در گالری ناموفق بود");
          }
          notifyJpgSaveResult(requestId,true,"تصویر در پوشه Pictures/modiriat.madan ذخیره شد");
          android.widget.Toast.makeText(activity,"عکس پیش‌نمایش در گالری ذخیره شد",android.widget.Toast.LENGTH_LONG).show();
          return;
        }
        if(Build.VERSION.SDK_INT>=23 && activity.checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE)!=PackageManager.PERMISSION_GRANTED){
          pendingLegacyJpgBytes=bytes;pendingLegacyJpgFilename=safeName;pendingLegacyJpgRequestId=requestId;
          activity.requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE},46);return;
        }
        saveLegacyJpgNow(bytes,safeName,requestId);
      }catch(Exception e){
        if(uri!=null)try{activity.getContentResolver().delete(uri,null,null);}catch(Exception ignored){}
        android.util.Log.e("MinePrint","saveJpg failed",e);
        String detail=e.getMessage()==null?"خطای ناشناخته":e.getMessage();
        notifyJpgSaveResult(requestId,false,"ذخیره عکس ناموفق بود: "+detail);
        android.widget.Toast.makeText(activity,"ذخیره عکس ناموفق بود: "+detail,android.widget.Toast.LENGTH_LONG).show();
      }
    });}
'''
s=s[:start]+new+s[end:]
p.write_text(s,encoding="utf-8")
print("FIX493 applied: gallery JPG save writes directly to MediaStore, verifies the saved file, and returns detailed callback errors.")
