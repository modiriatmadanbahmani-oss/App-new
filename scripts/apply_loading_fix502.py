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
          // FIX502: prefer the Storage Access Framework so Android grants a
          // stable read permission to the selected gallery image.
          Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);
          pick.addCategory(Intent.CATEGORY_OPENABLE);
          pick.setType(mime);
          pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
          if(params!=null&&params.getMode()==FileChooserParams.MODE_OPEN_MULTIPLE)pick.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);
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
            android.util.Log.e("MineFiles","both document and gallery pickers failed",second);
            android.widget.Toast.makeText(MainActivity.this,"باز کردن گالری یا انتخاب فایل ممکن نشد؛ دوباره تلاش کنید",android.widget.Toast.LENGTH_LONG).show();
          }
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
