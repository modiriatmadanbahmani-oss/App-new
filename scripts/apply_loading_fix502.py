from pathlib import Path
import re

p=Path("app/src/main/java/ir/minemanagement/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
pattern=re.compile(r"""        try\{
          Intent pick=new Intent\(Intent\.ACTION_GET_CONTENT\);.*?\n        \}
        return true;
      \}
      @Override public void onGeolocationPermissionsShowPrompt""", re.S)
replacement="""        try{
          // FIX503: open Android's photo picker/gallery only, never the Files app.
          Intent pick;
          if(android.os.Build.VERSION.SDK_INT>=33){
            pick=new Intent("android.provider.action.PICK_IMAGES");
          }else{
            pick=new Intent(Intent.ACTION_PICK,android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI);
          }
          pick.setType(mime!=null&&mime.startsWith("image/")?mime:"image/*");
          if(params!=null&&params.getMode()==FileChooserParams.MODE_OPEN_MULTIPLE){
            pick.putExtra("android.intent.extra.ALLOW_MULTIPLE",true);
            if(android.os.Build.VERSION.SDK_INT>=33)pick.putExtra("android.provider.extra.PICK_IMAGES_MAX",10);
          }
          pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
          startActivityForResult(pick,FILE_CHOOSER);
        }catch(Exception galleryError){
          ValueCallback<Uri[]> failed=uploadCallback;uploadCallback=null;
          if(failed!=null)try{failed.onReceiveValue(null);}catch(Exception ignored){}
          android.util.Log.e("MineFiles","Android photo picker/gallery could not be opened",galleryError);
          android.widget.Toast.makeText(MainActivity.this,"باز کردن گالری موبایل ممکن نشد؛ برنامه گالری گوشی را بررسی کنید",android.widget.Toast.LENGTH_LONG).show();
        }
        return true;
      }
      @Override public void onGeolocationPermissionsShowPrompt"""
s2,n=pattern.subn(replacement,s,count=1)
if n!=1:
    raise SystemExit(f"FIX502: expected one file chooser block, replaced {n}")
if "FIX502: prefer the Storage Access Framework" not in s2:
    raise SystemExit("FIX502 marker missing")
p.write_text(s2,encoding="utf-8")
print("FIX502: Android gallery picker now prefers ACTION_OPEN_DOCUMENT with persistable read permission; GET_CONTENT remains fallback.")
