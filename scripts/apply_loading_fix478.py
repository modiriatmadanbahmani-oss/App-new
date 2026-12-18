from pathlib import Path
import hashlib

ROOT=Path('.')
MIRRORS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']

# Android 13 photo-picker URIs are decoded by the native ContentResolver and
# delivered to WebView as compressed data URLs. This avoids FileReader failures
# on content:// URIs returned by OEM gallery providers.
JS_HELPER = r"""
window._mineNativeImageQueue=window._mineNativeImageQueue||[];
window._mineNativeImageWaiters=window._mineNativeImageWaiters||Object.create(null);
window.onMineNativeImageReady=function(name,dataUrl,size,error){
  const item={name:String(name||''),dataUrl:dataUrl||'',size:Number(size)||0,error:error||'',receivedAt:Date.now()};
  const key=item.name.toLocaleLowerCase();
  const waiters=window._mineNativeImageWaiters[key]||[];
  if(waiters.length){const cb=waiters.shift();if(!waiters.length)delete window._mineNativeImageWaiters[key];cb(item);}
  else window._mineNativeImageQueue.push(item);
};
async function mineTakeNativeImage(file,selectedCount){
  const q=window._mineNativeImageQueue||[],name=String(file&&file.name||''),key=name.toLocaleLowerCase();
  for(let i=q.length-1;i>=0;i--)if(Date.now()-Number(q[i].receivedAt||0)>120000)q.splice(i,1);
  let idx=q.findIndex(x=>String(x.name||'').toLocaleLowerCase()===key);
  if(idx<0&&q.length>0)idx=0;
  if(idx>=0)return q.splice(idx,1)[0];
  return await new Promise(resolve=>{
    let done=false;
    const finish=item=>{if(done)return;done=true;clearTimeout(timer);resolve(item||null);};
    const list=window._mineNativeImageWaiters[key]||(window._mineNativeImageWaiters[key]=[]);
    list.push(finish);
    const timer=setTimeout(()=>{
      const a=window._mineNativeImageWaiters[key]||[],i=a.indexOf(finish);
      if(i>=0)a.splice(i,1);if(!a.length)delete window._mineNativeImageWaiters[key];
      finish(null);
    },9000);
  });
}
"""

for p in MIRRORS:
    s=p.read_text(encoding='utf-8')
    start=s.find('async function fileInputsToData(form){')
    end=s.find('\nfunction buildLoadingReport(){',start)
    if start<0 or end<0: raise SystemExit(f'{p}: fileInputsToData boundaries missing')
    new=r"""
""" + JS_HELPER + r"""
async function fileInputsToData(form){
 const out=Object.fromEntries(new FormData(form));
 const selectedImageCount=[...form.querySelectorAll('input[type=file]')].filter(el=>el.files&&el.files[0]).length;
 for(const el of form.querySelectorAll('input[type=file]')){
  if(!el.files||!el.files[0])continue;
  const f=el.files[0];
  try{
   let nativeItem=null,data='';
   const looksImage=(String(f.type||'').startsWith('image/')||/\.(jpe?g|png|webp|gif|bmp|heic|heif|avif)$/i.test(String(f.name||'')));
   if(looksImage){
     nativeItem=await mineTakeNativeImage(f,selectedImageCount);
     if(nativeItem&&nativeItem.dataUrl)data=nativeItem.dataUrl;
   }
   if(!data){
     data=await new Promise((resolve,reject)=>{
       const rd=new FileReader();
       rd.onload=()=>resolve(rd.result);
       rd.onerror=()=>reject(rd.error||Error('خواندن فایل از گالری ناموفق بود'));
       rd.onabort=()=>reject(Error('خواندن فایل لغو شد'));
       rd.readAsDataURL(f);
     });
   }
   let type=(f.type||'').startsWith('image/')?f.type:(nativeItem&&nativeItem.dataUrl?'image/jpeg':'application/octet-stream');
   let size=Number(f.size||0);
   if(type.startsWith('image/')&&type!=='image/svg+xml'){
    data=await new Promise((resolve,reject)=>{
      const im=new Image();
      im.onload=()=>{
        try{
          const max=900,scale=Math.min(1,max/im.width,max/im.height),c=document.createElement('canvas');
          c.width=Math.max(1,Math.round(im.width*scale));c.height=Math.max(1,Math.round(im.height*scale));
          const ctx=c.getContext('2d');if(!ctx)return reject(Error('پردازش تصویر در گوشی پشتیبانی نمی‌شود'));
          ctx.drawImage(im,0,0,c.width,c.height);resolve(c.toDataURL('image/jpeg',.72));
        }catch(e){reject(e)}
      };
      im.onerror=()=>reject(Error('بازکردن تصویر انتخاب‌شده ناموفق بود'));
      im.src=data;
    });
    type='image/jpeg';size=Math.round(data.length*.75);
   }
   const stamp=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'}).replace(/[\/:]/g,'-').replace(/\s+/g,'_');
   out[el.name]={name:stamp+'_'+f.name,type,size,data};
  }catch(err){
   console.error('Attachment processing failed',el.name,err);
   throw Error('خواندن عکس «'+(el.name||f.name)+'» ناموفق بود: '+(err&&err.message?err.message:'فایل قابل خواندن نیست')+'؛ دوباره از گالری انتخاب کنید');
  }
 }
 return out;
}
"""
    s=s[:start]+new+s[end:]
    p.write_text(s,encoding='utf-8')

java=ROOT/'app/src/main/java/ir/minemanagement/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
for imp in ['import android.graphics.Bitmap;','import android.graphics.BitmapFactory;','import android.graphics.ImageDecoder;','import java.io.ByteArrayOutputStream;','import java.io.InputStream;']:
    if imp not in j:
        anchor='import android.webkit.*;'
        if anchor not in j: raise SystemExit('Java import anchor missing')
        j=j.replace(anchor,anchor+'\n'+imp,1)

method=r"""
  private String pickedImageName(Uri uri){
    String name=uri==null?"image.jpg":uri.getLastPathSegment();
    if(uri!=null){
      try(Cursor c=getContentResolver().query(uri,null,null,null,null)){
        if(c!=null&&c.moveToFirst()){
          int col=c.getColumnIndex(OpenableColumns.DISPLAY_NAME);
          if(col>=0){String n=c.getString(col);if(n!=null&&!n.trim().isEmpty())name=n;}
        }
      }catch(Exception ignored){}
    }
    return name==null?"image.jpg":name;
  }
  private Bitmap decodePickedBitmap(Uri uri) throws Exception {
    if(Build.VERSION.SDK_INT>=28){
      ImageDecoder.Source source=ImageDecoder.createSource(getContentResolver(),uri);
      return ImageDecoder.decodeBitmap(source,(decoder,info,src)->{
        int w=info.getSize().getWidth(),h=info.getSize().getHeight();
        float scale=Math.min(1f,1200f/(float)Math.max(w,h));
        decoder.setTargetSize(Math.max(1,Math.round(w*scale)),Math.max(1,Math.round(h*scale)));
        decoder.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
      });
    }
    BitmapFactory.Options bounds=new BitmapFactory.Options();bounds.inJustDecodeBounds=true;
    try(InputStream in=getContentResolver().openInputStream(uri)){if(in==null)throw new Exception("image-open-failed");BitmapFactory.decodeStream(in,null,bounds);}
    if(bounds.outWidth<=0||bounds.outHeight<=0)throw new Exception("image-decode-failed");
    int sample=1;while(Math.max(bounds.outWidth/sample,bounds.outHeight/sample)>1200)sample*=2;
    BitmapFactory.Options opts=new BitmapFactory.Options();opts.inSampleSize=sample;
    try(InputStream in=getContentResolver().openInputStream(uri)){if(in==null)throw new Exception("image-reopen-failed");Bitmap b=BitmapFactory.decodeStream(in,null,opts);if(b==null)throw new Exception("image-decode-failed");return b;}
  }
  private void cachePickedImages(Uri[] uris){
    if(uris==null||uris.length==0)return;
    new Thread(()->{
      for(Uri uri:uris){
        if(uri==null)continue;
        String name=pickedImageName(uri);
        try{
          String mime=getContentResolver().getType(uri);
          if(mime!=null&&!mime.toLowerCase(java.util.Locale.ROOT).startsWith("image/"))continue;
          Bitmap bitmap=decodePickedBitmap(uri);
          ByteArrayOutputStream bytesOut=new ByteArrayOutputStream();
          if(!bitmap.compress(Bitmap.CompressFormat.JPEG,76,bytesOut))throw new Exception("jpeg-encode-failed");
          bitmap.recycle();
          byte[] bytes=bytesOut.toByteArray();
          String dataUrl="data:image/jpeg;base64,"+Base64.encodeToString(bytes,Base64.NO_WRAP);
          final String js="window.onMineNativeImageReady&&window.onMineNativeImageReady("+org.json.JSONObject.quote(name)+","+org.json.JSONObject.quote(dataUrl)+","+bytes.length+",null);";
          runOnUiThread(()->{if(web!=null)web.evaluateJavascript(js,null);});
        }catch(Exception e){
          android.util.Log.e("MineFiles","native image read failed: "+name,e);
          final String error=e.getMessage()==null?"image-read-failed":e.getMessage();
          final String js="window.onMineNativeImageReady&&window.onMineNativeImageReady("+org.json.JSONObject.quote(name)+",null,0,"+org.json.JSONObject.quote(error)+");";
          runOnUiThread(()->{if(web!=null)web.evaluateJavascript(js,null);});
        }
      }
    },"MineImageReader").start();
  }
"""
anchor='  @Override protected void onActivityResult(int requestCode,int resultCode,Intent data){'
if j.count(anchor)!=1: raise SystemExit('onActivityResult anchor count mismatch')
if 'private void cachePickedImages(Uri[] uris)' not in j:
    j=j.replace(anchor,method+'\n'+anchor,1)

old=r"""    if(requestCode==FILE_CHOOSER && uploadCallback!=null){
      Uri[] result=null;
      try {
        if(resultCode==RESULT_OK && data!=null)
          result=WebChromeClient.FileChooserParams.parseResult(resultCode,data);
      } catch(Exception ignored) { result=null; }
      ValueCallback<Uri[]> cb=uploadCallback;
      uploadCallback=null;
      cb.onReceiveValue(result);
    }"""
new=r"""    if(requestCode==FILE_CHOOSER && uploadCallback!=null){
      Uri[] result=null;
      try {
        if(resultCode==RESULT_OK && data!=null)
          result=WebChromeClient.FileChooserParams.parseResult(resultCode,data);
      } catch(Exception e){android.util.Log.w("MineFiles","parseResult failed; reading returned URI directly",e);}
      if((result==null||result.length==0)&&resultCode==RESULT_OK&&data!=null){
        try{
          if(data.getClipData()!=null){
            android.content.ClipData clip=data.getClipData();result=new Uri[clip.getItemCount()];
            for(int i=0;i<clip.getItemCount();i++)result[i]=clip.getItemAt(i).getUri();
          }else if(data.getData()!=null)result=new Uri[]{data.getData()};
        }catch(Exception e){android.util.Log.e("MineFiles","manual picker result failed",e);}
      }
      if(result!=null){
        for(Uri uri:result)if(uri!=null){
          try{getContentResolver().takePersistableUriPermission(uri,Intent.FLAG_GRANT_READ_URI_PERMISSION);}catch(Exception ignored){}
        }
      }
      ValueCallback<Uri[]> cb=uploadCallback;
      uploadCallback=null;
      cb.onReceiveValue(result);
      cachePickedImages(result);
    }"""
if j.count(old)!=1: raise SystemExit(f'FILE_CHOOSER block count {j.count(old)}')
j=j.replace(old,new,1)
java.write_text(j,encoding='utf-8')

# Keep the preview JPG export compatible with older Android WebView canvas implementations
# and prevent a local file:// plate asset from tainting the canvas.
for p in MIRRORS:
    s=p.read_text(encoding='utf-8')
    old_round="""    const round=(x,y,w,h,rad,fill,stroke)=>{
      c.beginPath();c.roundRect(x,y,w,h,rad);
      if(fill){c.fillStyle=fill;c.fill()}
      if(stroke){c.strokeStyle=stroke;c.lineWidth=2;c.stroke()}
    };"""
    new_round="""    const round=(x,y,w,h,rad,fill,stroke)=>{
      c.beginPath();c.moveTo(x+rad,y);c.lineTo(x+w-rad,y);c.quadraticCurveTo(x+w,y,x+w,y+rad);
      c.lineTo(x+w,y+h-rad);c.quadraticCurveTo(x+w,y+h,x+w-rad,y+h);
      c.lineTo(x+rad,y+h);c.quadraticCurveTo(x,y+h,x,y+h-rad);
      c.lineTo(x,y+rad);c.quadraticCurveTo(x,y,x+rad,y);c.closePath();
      if(fill){c.fillStyle=fill;c.fill()}
      if(stroke){c.strokeStyle=stroke;c.lineWidth=2;c.stroke()}
    };"""
    if old_round not in s: raise SystemExit(f'{p}: canvas round helper not found')
    s=s.replace(old_round,new_round,1)
    old_plate="""    await drawImg(new URL('images/iran-plate-template.webp',location.href).href,plateX,plateY,plateW,plateH);
    const old=String(r['شماره پلاک']||'').trim().split(/\\s+/);
    const p=[r.plateLeft||old[0]||'',r.plateLetter||old[1]||'',r.plateMiddle||old[2]||'',r.plateRight||old[3]||''];
    c.direction='ltr';c.textAlign='center';c.fillStyle='#050505';"""
    new_plate="""    round(plateX,plateY,plateW,plateH,12,'#fff','#050505');
    c.fillStyle='#1761a5';c.fillRect(plateX+4,plateY+4,42,plateH-8);
    c.fillStyle='#fff';c.fillRect(plateX+4,plateY+4,42,plateH/3-2);
    c.fillStyle='#169b62';c.fillRect(plateX+4,plateY+plateH*2/3,42,plateH/3-6);
    c.fillStyle='#d92732';c.fillRect(plateX+4,plateY+plateH/3,42,plateH/3);
    c.strokeStyle='#050505';c.lineWidth=5;c.beginPath();c.moveTo(plateX+plateW*.80,plateY+3);c.lineTo(plateX+plateW*.80,plateY+plateH-3);c.stroke();
    c.direction='rtl';c.textAlign='center';c.fillStyle='#050505';c.font='bold 22px Tahoma';c.fillText('ایران',plateX+plateW*.90,plateY+29);
    const old=String(r['شماره پلاک']||'').trim().split(/\\s+/);
    const p=[r.plateLeft||old[0]||'',r.plateLetter||old[1]||'',r.plateMiddle||old[2]||'',r.plateRight||old[3]||''];
    c.direction='ltr';c.textAlign='center';c.fillStyle='#050505';"""
    if old_plate not in s: raise SystemExit(f'{p}: plate image draw block not found')
    s=s.replace(old_plate,new_plate,1)
    p.write_text(s,encoding='utf-8')

hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in MIRRORS}
if len(hashes)!=1: raise SystemExit('Runtime mirrors are not synchronized after FIX478')
print('FIX478 applied: native Android image decoding for picker URIs, resilient URI result handling, and safe gallery preview JPG canvas rendering.')
