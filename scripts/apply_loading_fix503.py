from pathlib import Path
import re

p = Path("app/src/main/java/ir/minemanagement/app/MainActivity.java")
s = p.read_text(encoding="utf-8")
start = s.find("          // FIX502: prefer the Storage Access Framework")
end = s.find("        return true;\n      }\n      @Override public void onGeolocationPermissionsShowPrompt", start)
if start < 0 or end < 0:
    raise SystemExit("FIX503: expected FIX502 file chooser block not found")
replacement = """          // FIX503: image attachments must open the phone Gallery, not the
          // generic Documents/file-manager screen. Keep SAF for non-image files
          // and multi-select, with GET_CONTENT as a compatibility fallback.
          Intent pick;
          boolean multi=params!=null&&params.getMode()==FileChooserParams.MODE_OPEN_MULTIPLE;
          if(imageOnly&&!multi){
            pick=new Intent(Intent.ACTION_PICK);
            pick.setDataAndType(MediaStore.Images.Media.EXTERNAL_CONTENT_URI,"image/*");
            pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
          }else{
            pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);
            pick.addCategory(Intent.CATEGORY_OPENABLE);
            pick.setType(mime);
            pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
            if(multi)pick.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);
          }
          startActivityForResult(pick,FILE_CHOOSER);
        }catch(Exception first){
          try{
            Intent fallback=new Intent(Intent.ACTION_GET_CONTENT);
            fallback.addCategory(Intent.CATEGORY_OPENABLE);
            fallback.setType(mime);
            fallback.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            if(params!=null&&params.getMode()==FileChooserParams.MODE_OPEN_MULTIPLE)fallback.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);
            startActivityForResult(fallback,FILE_CHOOSER);
          }catch(Exception second){
            ValueCallback<Uri[]> failed=uploadCallback;uploadCallback=null;
            if(failed!=null)try{failed.onReceiveValue(null);}catch(Exception ignored){}
            android.util.Log.e("MineFiles","gallery and document pickers failed",second);
            android.widget.Toast.makeText(MainActivity.this,"باز کردن گالری عکس ممکن نشد؛ دوباره تلاش کنید",android.widget.Toast.LENGTH_LONG).show();
          }
        }
"""
s = s[:start] + replacement + s[end:]
if 'new Intent(Intent.ACTION_PICK)' not in s or 'MediaStore.Images.Media.EXTERNAL_CONTENT_URI' not in s:
    raise SystemExit("FIX503: Gallery ACTION_PICK verification failed")
p.write_text(s, encoding="utf-8")
print("FIX503: single-image attachments open the device Gallery; other file types retain document picker.")
