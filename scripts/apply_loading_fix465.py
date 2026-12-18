from pathlib import Path
import hashlib

FILES=[
    Path('patches.js'),
    Path('WEB_VERSION/patches.js'),
    Path('app/src/main/assets/www/patches.js'),
]
CSS=r"""
/* FIX465: enlarge only the numeric characters inside the Iranian plate. */
.fix451DriverPlate>input[name="plateLeft"],
.fix451DriverPlate>input[name="plateMiddle"]{
  font-size:clamp(17px,5.2vw,30px)!important;
  font-weight:900!important;
}
.fix451DriverPlate>input[name="plateRight"]{
  font-size:clamp(14px,4vw,23px)!important;
  font-weight:900!important;
}
"""
MARKER='/* FIX465: enlarge only the numeric characters inside the Iranian plate. */'
for path in FILES:
    if not path.is_file():
        raise SystemExit(f'Missing runtime file: {path}')
    content=path.read_text(encoding='utf-8')
    if MARKER not in content:
        content += (
            '\\n(function fix465PlateDigitsOnly(){'
            'if(document.getElementById("fix465PlateDigitsOnly"))return;'
            'const st=document.createElement("style");'
            'st.id="fix465PlateDigitsOnly";'
            'st.textContent='+repr(CSS)+';'
            'document.head.appendChild(st);'
            '})();\\n'
        )
        path.write_text(content,encoding='utf-8')
hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES]
if len(set(hashes))!=1:
    raise SystemExit(f'Runtime mirrors differ after FIX465: {hashes}')
print('FIX465 applied: only plate number inputs enlarged; plate letter, graphic, fields and other screens unchanged.')
