from pathlib import Path
import hashlib,re

root=Path(".")
java=root/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
p=java.read_text(encoding="utf-8")
a=p.find("      @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams params){")
b=p.find("      @Override public void onGeolocationPermissionsShowPrompt",a)
if a<0 or b<0: raise SystemExit("FIX479: chooser anchors missing")
chooser=r'''      @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams params){
        if(uploadCallback!=null){try{uploadCallback.onReceiveValue(null);}catch(Exception ignored){}}
        uploadCallback=cb;
        boolean imageOnly=false;String mime="*/*";
        try{
          String[] accepted=params==null?new String[0]:params.getAcceptTypes();
          java.util.ArrayList<String> types=new java.util.ArrayList<>();
          if(accepted!=null)for(String raw:accepted)if(raw!=null)for(String part:raw.split(",")){
            String t=part.trim().toLowerCase(java.util.Locale.ROOT);
            if(t.matches("[a-z0-9.+-]+/[a-z0-9.+*-]+")&&!types.contains(t))types.add(t);
          }
          imageOnly=!types.isEmpty();
          for(String t:types)if(!t.startsWith("image/"))imageOnly=false;
          if(imageOnly)mime="image/*";else if(types.size()==1)mime=types.get(0);
        }catch(Exception ignored){}
        try{
          Intent pick=new Intent(Intent.ACTION_GET_CONTENT);
          pick.addCategory(Intent.CATEGORY_OPENABLE);pick.setType(mime);
          pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
          if(params!=null&&params.getMode()==FileChooserParams.MODE_OPEN_MULTIPLE)pick.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);
          startActivityForResult(pick,FILE_CHOOSER);
        }catch(Exception first){
          try{
            Intent fallback=new Intent(Intent.ACTION_OPEN_DOCUMENT);
            fallback.addCategory(Intent.CATEGORY_OPENABLE);fallback.setType(imageOnly?"image/*":mime);
            fallback.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            if(params!=null&&params.getMode()==FileChooserParams.MODE_OPEN_MULTIPLE)fallback.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);
            startActivityForResult(fallback,FILE_CHOOSER);
          }catch(Exception second){
            ValueCallback<Uri[]> failed=uploadCallback;uploadCallback=null;
            if(failed!=null)try{failed.onReceiveValue(null);}catch(Exception ignored){}
            android.widget.Toast.makeText(MainActivity.this,"باز کردن گالری یا انتخاب فایل ممکن نشد؛ دوباره تلاش کنید",android.widget.Toast.LENGTH_LONG).show();
          }
        }
        return true;
      }
'''
p=p[:a]+chooser+p[b:]
old='''    if(requestCode==FILE_CHOOSER && uploadCallback!=null){
      Uri[] result=null;
      try {
        if(resultCode==RESULT_OK && data!=null)
          result=WebChromeClient.FileChooserParams.parseResult(resultCode,data);
      } catch(Exception ignored) { result=null; }
      ValueCallback<Uri[]> cb=uploadCallback;
      uploadCallback=null;
      cb.onReceiveValue(result);
    }
'''
new='''    if(requestCode==FILE_CHOOSER && uploadCallback!=null){
      Uri[] result=null;
      try{
        if(resultCode==RESULT_OK&&data!=null){
          try{result=WebChromeClient.FileChooserParams.parseResult(resultCode,data);}catch(Exception ignored){}
          if(result==null||result.length==0){
            java.util.ArrayList<Uri> found=new java.util.ArrayList<>();
            android.content.ClipData clip=data.getClipData();
            if(clip!=null)for(int i=0;i<clip.getItemCount();i++){Uri u=clip.getItemAt(i).getUri();if(u!=null&&!found.contains(u))found.add(u);}
            Uri single=data.getData();if(single!=null&&!found.contains(single))found.add(single);
            android.os.Parcelable stream=data.getParcelableExtra(Intent.EXTRA_STREAM);
            if(stream instanceof Uri&&!found.contains((Uri)stream))found.add((Uri)stream);
            if(!found.isEmpty())result=found.toArray(new Uri[0]);
          }
          int flags=data.getFlags()&Intent.FLAG_GRANT_READ_URI_PERMISSION;
          if(flags!=0&&data.getData()!=null)try{getContentResolver().takePersistableUriPermission(data.getData(),flags);}catch(Exception ignored){}
        }
      }catch(Exception e){android.util.Log.e("MineFiles","picker result failed",e);result=null;}
      ValueCallback<Uri[]> cb=uploadCallback;uploadCallback=null;
      try{cb.onReceiveValue(result);}catch(Exception e){android.util.Log.e("MineFiles","WebView file callback failed",e);}
      if(result==null||result.length==0)android.widget.Toast.makeText(this,"فایلی انتخاب نشد؛ دوباره عکس را از گالری انتخاب کنید",android.widget.Toast.LENGTH_SHORT).show();
    }
'''
if old not in p: raise SystemExit("FIX479: activity result anchor missing")
java.write_text(p.replace(old,new,1),encoding="utf-8")

# Connect the native gallery-save result to the exact waiter used by the final preview.
p=java.read_text(encoding="utf-8")
old_notify='''    final String js="if(window.onMineJpgSaveResult){window.onMineJpgSaveResult("+id+","+success+","+msg+");}";'''
new_notify='''    final String js="if(window.onLoadingPreviewJpgSaved){window.onLoadingPreviewJpgSaved("+id+","+success+","+msg+");}if(window.onMineJpgSaveResult){window.onMineJpgSaveResult("+id+","+success+","+msg+");}";'''
if old_notify not in p:
  if "onLoadingPreviewJpgSaved" not in p: raise SystemExit("FIX479: native JPG callback anchor missing")
else:
  p=p.replace(old_notify,new_notify,1)
  java.write_text(p,encoding="utf-8")

# Use safe multi-pass compression for the two loading photos before localStorage.
patches=root/"app/src/main/assets/www/patches.js"
p=patches.read_text(encoding="utf-8")
a=p.find("  const oldReader=window.fileInputsToData;")
b=p.find("\n  bindActiveLoadingForm();",a)
if a<0 or b<0: raise SystemExit("FIX479: active file reader anchors missing")
reader=r'''  const oldReader=window.fileInputsToData;
  window.fileInputsToData=async function(form){
    const out=Object.fromEntries(new FormData(form));
    for(const el of form.querySelectorAll('input[type=file]')){
      if(!el.files||!el.files.length)continue;
      const f=el.files[0];let data='',type=f.type||'application/octet-stream',name=f.name||'attachment';
      try{
        data=await new Promise((resolve,reject)=>{
          const rd=new FileReader();
          rd.onload=()=>typeof rd.result==='string'&&rd.result.startsWith('data:')?resolve(rd.result):reject(new Error('empty-read'));
          rd.onerror=()=>reject(rd.error||new Error('file-read'));rd.onabort=()=>reject(new Error('file-abort'));
          try{rd.readAsDataURL(f)}catch(err){reject(err)}
        });
      }catch(readErr){
        if(typeof f.arrayBuffer==='function')try{
          const bytes=new Uint8Array(await f.arrayBuffer());if(!bytes.length)throw new Error('empty-file');
          let bin='';for(let i=0;i<bytes.length;i+=0x4000)bin+=String.fromCharCode(...bytes.subarray(i,Math.min(i+0x4000,bytes.length)));
          data='data:'+type+';base64,'+btoa(bin);
        }catch(_){}
      }
      if(!data)throw new Error('خواندن عکس «'+(el.name||'پیوست')+'» از گالری ناموفق بود؛ دوباره انتخاب کنید');
      const isImage=type.startsWith('image/')||/\.(jpe?g|png|webp|heic|heif|bmp)$/i.test(name);
      if(isImage)try{
        const im=new Image();
        await new Promise((resolve,reject)=>{im.onload=resolve;im.onerror=()=>reject(new Error('image-decode'));im.src=data});
        if(!im.naturalWidth||!im.naturalHeight)throw new Error('image-dimensions');
        let compressed='';
        for(const [max,quality] of [[1400,.72],[1050,.62],[800,.52]]){
          const scale=Math.min(1,max/im.naturalWidth,max/im.naturalHeight);
          const c=document.createElement('canvas');c.width=Math.max(1,Math.round(im.naturalWidth*scale));c.height=Math.max(1,Math.round(im.naturalHeight*scale));
          const ctx=c.getContext('2d');if(!ctx)throw new Error('canvas-context');
          ctx.fillStyle='#fff';ctx.fillRect(0,0,c.width,c.height);ctx.drawImage(im,0,0,c.width,c.height);
          compressed=c.toDataURL('image/jpeg',quality);if(compressed&&compressed.length<950000)break;
        }
        if(compressed&&compressed.length>100){data=compressed;type='image/jpeg';name=name.replace(/\.[^.]+$/,'')+'.jpg';}
      }catch(decodeErr){
        console.warn('FIX479 image conversion failed',decodeErr);
        if(data.length>1100000)throw new Error('حجم یا قالب عکس «'+name+'» قابل آماده‌سازی نیست؛ لطفاً عکس را به JPG تبدیل و دوباره انتخاب کنید');
      }
      if(data.length>1200000)throw new Error('حجم عکس «'+name+'» هنوز زیاد است؛ لطفاً عکس کوچک‌تری انتخاب کنید');
      const stamp=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'}).replace(/[\/:]/g,'-').replace(/\s+/g,'_');
      out[el.name]={name:stamp+'_'+name,type,size:Math.round(data.length*0.75),data};
    }
    return out;
  };
'''
p=p[:a]+reader+p[b:]
patches.write_text(p,encoding="utf-8")

# Resolve the promise used by the final-preview JPG save when Android confirms MediaStore.
handler=r"""
(function fix479PreviewGalleryCallback(){
  if(window.__fix479PreviewGalleryCallback)return;
  window.__fix479PreviewGalleryCallback=true;
  window.onLoadingPreviewJpgSaved=function(id,ok,message){
    const waiters=window._mineJpgSaveWaiters;
    const resolve=waiters&&waiters[id];
    if(typeof resolve==="function"){
      delete waiters[id];
      resolve(!!ok);
    }
  };
})();
"""
if(!p.includes("window.onLoadingPreviewJpgSaved=function"))p+="\\n"+handler;
patches.write_text(p,encoding="utf-8")
for base in [root,root/"WEB_VERSION",root/"app/src/main/assets/www"]:
  q=base/"patches.js"
  if q.exists():q.write_text(p,encoding="utf-8")
  q=base/"persist.js"
  if q.exists():
    t=q.read_text(encoding="utf-8")
    t=re.sub(r"(app\.js\?v=)\d+",r"\g<1>479",t)
    t=re.sub(r"(patches\.js\?v=)\d+",r"\g<1>479",t)
    q.write_text(t,encoding="utf-8")
  q=base/"sw.js"
  if q.exists():
    t=q.read_text(encoding="utf-8")
    t=re.sub(r"const CACHE='[^']+';","const CACHE='mineapp-fix479-photo-picker-gallery';",t,count=1)
    q.write_text(t,encoding="utf-8")
for name in ["app.js","patches.js","persist.js","sw.js"]:
  paths=[root/name,root/"WEB_VERSION"/name,root/"app/src/main/assets/www"/name]
  if all(x.exists() for x in paths) and len({hashlib.sha256(x.read_bytes()).hexdigest() for x in paths})!=1:
    raise SystemExit("FIX479 mirrors diverged: "+name)
print("FIX479: native image picker, URI/ClipData handling, and compressed loading photos applied.")
