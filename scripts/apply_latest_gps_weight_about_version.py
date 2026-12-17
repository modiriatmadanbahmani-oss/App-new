from pathlib import Path
import hashlib

root=Path(".")
targets=[root/"app.js",root/"WEB_VERSION/app.js",root/"app/src/main/assets/www/app.js"]
src=targets[0]
s=src.read_text(encoding="utf-8")

# About screen: show installed Android package version (obtained from native bridge).
old='function aboutPage(){view.innerHTML=`<div class="page aboutPage"><button class="back" onclick="renderHome()">بازگشت</button><div class="aboutFrame"><div class="aboutHeading">سامانه هوشمند مدیریت معادن</div><img class="aboutPortrait" src="icons/about-engineer.png" alt="مهندس بهمنی و سامانه مدیریت معادن"><div class="aboutCredit"><div>طراحی و توسعه نرم‌افزار توسط</div><strong>مهندس محسن بهمنی</strong><div class="aboutDate">آذر ۱۴۰۵</div><a class="aboutPhone" href="tel:09192426409">۰۹۱۹۲۴۲۶۴۰۹</a></div><div class="aboutCopyright">این برنامه دارای حق نشر است و حق ثبت آن برای اینجانب محفوظ است.<br>کپی‌برداری و تکثیر، پیگرد قانونی دارد.</div></div></div>`}'
new='function aboutPage(){let appVersion="نسخه نصب‌شده";try{if(window.MinePrint&&typeof MinePrint.getAppVersion==="function")appVersion=MinePrint.getAppVersion()}catch(e){}view.innerHTML=`<div class="page aboutPage"><button class="back" onclick="renderHome()">بازگشت</button><div class="aboutFrame"><div class="aboutHeading">سامانه هوشمند مدیریت معادن</div><img class="aboutPortrait" src="icons/about-engineer.png" alt="مهندس بهمنی و سامانه مدیریت معادن"><div class="aboutCredit"><div>طراحی و توسعه نرم‌افزار توسط</div><strong>مهندس محسن بهمنی</strong><div class="aboutDate">آذر ۱۴۰۵</div><div class="aboutVersion">نسخه برنامه نصب‌شده: <b>${esc(appVersion)}</b></div><a class="aboutPhone" href="tel:09192426409">۰۹۱۹۲۴۲۶۴۰۹</a></div><div class="aboutCopyright">این برنامه دارای حق نشر است و حق ثبت آن برای اینجانب محفوظ است.<br>کپی‌برداری و تکثیر، پیگرد قانونی دارد.</div></div></div>`}'
if old not in s: raise SystemExit("aboutPage anchor not found in current latest source")
s=s.replace(old,new,1)

# Explicit GPS coordinate labels in the A4 loading report and requested sent-cargo weight caption.
s=s.replace("['مختصات محل بارگیری',[val('عرض جغرافیایی GPS'),val('طول جغرافیایی GPS')].filter(Boolean).join(' ، ')]",
"['GPS عرض جغرافیایی (Latitude)',val('عرض جغرافیایی GPS')],['GPS طول جغرافیایی (Longitude)',val('طول جغرافیایی GPS')]",1)
s=s.replace("['وزن خالص بار',val('وزن بار','وزن خالص')]", "['وزن بار ارسالی',val('وزن بار','وزن خالص')]",1)
# Same exact label in the A4 summary weights table.
s=s.replace("['وزن خالص بار',val('وزن بار','وزن خالص')]", "['وزن بار ارسالی',val('وزن بار','وزن خالص')]",1)

for p in targets: p.write_text(s,encoding="utf-8")

java=root/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
j=java.read_text(encoding="utf-8")
needle='@JavascriptInterface public void printHtml(String html){'
if needle not in j: raise SystemExit("PrintBridge insertion anchor missing")
if "getAppVersion()" not in j:
 j=j.replace(needle,'@JavascriptInterface public String getAppVersion(){try{return activity.getPackageManager().getPackageInfo(activity.getPackageName(),0).versionName;}catch(Exception e){return "نامشخص";}}\n    '+needle,1)
 java.write_text(j,encoding="utf-8")

# Add a visible build/version entry to About screen CSS without disturbing existing styles.
css=root/"style.css"; c=css.read_text(encoding="utf-8")
if ".aboutVersion" not in c:c += "\n.aboutVersion{margin:8px 0;color:#315a46;font-size:14px;text-align:center}\n"
css.write_text(c,encoding="utf-8")
for p in [root/"WEB_VERSION/style.css",root/"app/src/main/assets/www/style.css"]:p.write_text(c,encoding="utf-8")

names=["app.js","patches.js","persist.js","index.html","style.css","sw.js"]
for name in names:
 paths=[root/name,root/"WEB_VERSION"/name,root/"app/src/main/assets/www"/name]
 if any(not p.is_file() for p in paths):raise SystemExit("Missing runtime mirror "+name)
 if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})!=1:raise SystemExit("Mirror mismatch "+name)
print("Latest-source update: About shows installed app version; A4 loading report has separate GPS latitude/longitude and caption وزن بار ارسالی; mirrors verified.")
