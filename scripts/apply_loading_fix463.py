from pathlib import Path
import hashlib

ROOT=Path('.')
FILES=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
CSS=r"""
/* FIX463: Iranian plate fields are positioned INSIDE the plate, not below it. */
.fix451DriverPlate{
 position:relative!important;display:block!important;
 width:min(100%,430px)!important;max-width:100%!important;
 aspect-ratio:750/221!important;height:auto!important;
 margin:10px auto 14px!important;padding:0!important;
 direction:ltr!important;overflow:hidden!important;box-sizing:border-box!important;
}
.fix451DriverPlate>img{
 position:absolute!important;inset:0!important;display:block!important;
 width:100%!important;height:100%!important;max-width:none!important;
 object-fit:fill!important;margin:0!important;padding:0!important;
 pointer-events:none!important;z-index:0!important;
}
.fix451DriverPlate>input,.fix451DriverPlate>select{
 position:absolute!important;z-index:1!important;display:block!important;
 top:23%!important;height:54%!important;min-width:0!important;max-width:none!important;
 margin:0!important;padding:0 1px!important;
 border:0!important;border-radius:0!important;outline-offset:1px!important;
 box-shadow:none!important;background:transparent!important;
 color:#111!important;text-align:center!important;direction:ltr!important;
 font-family:Tahoma,Arial,sans-serif!important;
 font-size:clamp(13px,3.8vw,23px)!important;font-weight:800!important;
 line-height:1.1!important;box-sizing:border-box!important;
}
.fix451DriverPlate>input[name="plateLeft"]{left:17%!important;width:14%!important}
.fix451DriverPlate>select[name="plateLetter"]{
 left:32%!important;width:18%!important;appearance:none!important;
 -webkit-appearance:none!important;text-align:center!important;
}
.fix451DriverPlate>input[name="plateMiddle"]{left:53%!important;width:20%!important}
.fix451DriverPlate>input[name="plateRight"]{
 left:80%!important;width:11%!important;top:28%!important;height:44%!important;
 font-size:clamp(10px,2.7vw,16px)!important;
}
.fix451DriverPlate>input::placeholder{color:#555!important;opacity:.8!important}
.fix451DriverPlate>select:focus,.fix451DriverPlate>input:focus{
 background:rgba(255,255,255,.28)!important;outline:1px solid #47745f!important;
}
.fix451DriverPlate+input[type="hidden"]{display:none!important}
"""
for path in FILES:
    if not path.is_file():
        raise SystemExit(f'Missing runtime file: {path}')
    text=path.read_text(encoding='utf-8')
    marker='/* FIX463: Iranian plate fields are positioned INSIDE the plate, not below it. */'
    if marker not in text:
        text += '\\n(function fix463IranianPlateOverlay(){\\n'
        text += ' if(document.getElementById("fix463IranianPlateOverlayCss"))return;\\n'
        text += ' const st=document.createElement("style");st.id="fix463IranianPlateOverlayCss";\\n'
        text += ' st.textContent='+repr(CSS)+';document.head.appendChild(st);\\n'
        text += '})();\\n'
    path.write_text(text,encoding='utf-8')
hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES]
if len(set(hashes))!=1:
    raise SystemExit(f'Runtime mirrors differ after FIX463: {hashes}')
print('FIX463 applied: four plate segments are overlaid on the Iranian plate image; no separate rows below it.')
