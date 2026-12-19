from pathlib import Path
import re

p = Path("app/src/main/java/ir/minemanagement/app/MainActivity.java")
s = p.read_text(encoding="utf-8")

# FIX502 may already have installed the final gallery-only picker. In that case
# this step must validate it, not try to replace an obsolete SAF block.
gallery_ready = (
    "android.provider.action.PICK_IMAGES" in s
    and "Intent.ACTION_PICK" in s
    and "MediaStore.Images.Media.EXTERNAL_CONTENT_URI" in s
)
if gallery_ready:
    print("FIX503 verified: Android photo picker/gallery is already active; no second patch needed.")
    raise SystemExit(0)

start = s.find("          // FIX502: prefer the Storage Access Framework")
end = s.find("        return true;\n      }\n      @Override public void onGeolocationPermissionsShowPrompt", start)
if start < 0 or end < 0:
    raise SystemExit("FIX503: neither the gallery picker nor the expected legacy file chooser block was found")

replacement = """          // FIX503: open the phone Gallery for image attachments.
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
"""
s = s[:start] + replacement + s[end:]
if "android.provider.action.PICK_IMAGES" not in s or "Intent.ACTION_PICK" not in s:
    raise SystemExit("FIX503: Gallery picker verification failed")
p.write_text(s, encoding="utf-8")
print("FIX503 applied: image attachments open Android Gallery/photo picker.")
