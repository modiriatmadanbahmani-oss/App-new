from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parent.parent
APP=ROOT/'app.js'
src=APP.read_text(encoding='utf-8')
src=src.replace('\\`','`')
marker='FIX431_FUEL_PURCHASE_PREVIEW_AND_JALALI_REPORT'
if marker not in src:
 payload=r"""
function fuelPurchase(editIndex=-1){
 let mines=load('mines'),a=load('records:خرید سوخت'),old=editIndex>=0?a[editIndex]:null;
 window._fuelPurchaseEditIndex=editIndex;window._fuelPurchaseEditing=!!old;window._fuelPurchasePending=null;
 view.innerHTML=\`<div class="page"><button class="back" onclick="fuelPage()">بازگشت</button><h2>ثبت خرید سوخت</h2><form id="fuelBuyForm">
 <label>معدن</label><select name="معدن" required><option value="">انتخاب معدن</option>\${mines.map(m=>\`<option>\${esc(m.title)}</option>\`).join('')}</select>
 <label>نوع سوخت</label><select name="نوع سوخت"><option>گازوئیل</option><option>بنزین</option><option>نفت</option><option>گاز</option></select>
 <label>مقدار (لیتر)</label><input name="لیتر" type="number" min=".01" step="any" required>
 <label>قیمت هر لیتر (تومان)</label><input name="قیمت هر لیتر" type="number" min="0" required>
 <label>فروشنده</label><input name="فروشنده"><label>خریدار / ثبت کننده</label><input name="خریدار">
 <label>هزینه حمل (تومان)</label><input name="هزینه حمل" type="number" min="0" value="0">
 <label>حمل به عهده</label><input name="حمل به عهده"><label>توضیحات</label><textarea name="توضیحات"></textarea>
 <div class="list"><button type="button" onclick="fuelPurchaseSummary(false)">جمع‌بندی مبالغ</button><button class="save" type="submit">پیش‌نمایش و ادامه ذخیره</button></div><div id="fuelPurchaseSummaryBox"></div></form></div>\`;
 if(old)for(const [k,v] of Object.entries(old)){let e=fuelBuyForm.elements.namedItem(k);if(e)e.value=v??''}
 fuelBuyForm.onsubmit=e=>{e.preventDefault();fuelPurchaseSummary(true)}
}
function fuelPurchaseSummary(preview){
 let f=document.getElementById('fuelBuyForm');if(!f)return;let x=Object.fromEntries(new FormData(f).entries()),lit=+x['لیتر']||0,price=+x['قیمت هر لیتر']||0,haul=+x['هزینه حمل']||0,cost=lit*price,total=cost+haul;
 if(!x['معدن']||lit<=0){appToast('معدن و مقدار سوخت را بررسی کنید');return}
 window._fuelPurchasePending={...x,'جمع کل':String(cost),'هزینه حمل':String(haul),'جمع هزینه نهایی':String(total)};
 let money=n=>Math.round(n).toLocaleString('fa-IR')+' تومان',box=document.getElementById('fuelPurchaseSummaryBox');
 box.innerHTML=\`<section class="record"><h3>\${preview?'پیش‌نمایش نهایی خرید سوخت':'جمع‌بندی مبالغ'}</h3><p>\${esc(x['معدن'])} — \${esc(x['نوع سوخت'])}</p><p>\${lit.toLocaleString('fa-IR')} لیتر × \${money(price)} = \${money(cost)}</p><p>هزینه حمل: \${money(haul)}</p><h3>جمع کل قابل پرداخت: \${money(total)}</h3>\${preview?\`<p>فروشنده: \${esc(x['فروشنده']||'—')} | خریدار: \${esc(x['خریدار']||'—')}</p><p>\${esc(x['توضیحات']||'')}</p><button type="button" onclick="fuelPurchaseConfirmSave()">تأیید و ذخیره نهایی</button><button type="button" onclick="fuelPurchaseCancelPreview()">بازگشت به فرم</button>\`:''}</section>\`;
}
function fuelPurchaseCancelPreview(){window._fuelPurchasePending=null;let b=document.getElementById('fuelPurchaseSummaryBox');if(b)b.innerHTML=''}
function fuelPurchaseConfirmSave(){
 let x=window._fuelPurchasePending;if(!x){appToast('ابتدا پیش‌نمایش را مشاهده کنید');return}let a=load('records:خرید سوخت'),i=window._fuelPurchaseEditIndex,old=window._fuelPurchaseEditing;
 x._date=old&&a[i]?a[i]._date:new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});if(old&&a[i])a[i]=x;else a.unshift(x);
 try{localStorage.setItem('records:خرید سوخت',JSON.stringify(a));window._fuelPurchasePending=null;appToast('خرید سوخت ذخیره شد');fuelPage()}catch(e){appToast('ذخیره انجام نشد')}
}
function fuelReportsPage(){
 view.innerHTML=\`<div class="page"><button class="back" onclick="fuelPage()">بازگشت</button><h2>گزارش سوخت</h2><label>معدن</label><select id="fuelRepMine"><option value="">همه معادن</option>\${load('mines').map(m=>\`<option>\${esc(m.title)}</option>\`).join('')}</select>
 <label>نوع سوخت</label><select id="fuelRepType"><option value="">همه انواع</option><option>گازوئیل</option><option>بنزین</option><option>نفت</option><option>گاز</option></select>
 <label>از تاریخ (شمسی)</label><input id="fuelRepFrom" readonly inputmode="none" placeholder="انتخاب تاریخ شمسی"><label>تا تاریخ (شمسی)</label><input id="fuelRepTo" readonly inputmode="none" placeholder="انتخاب تاریخ شمسی">
 <div class="list"><button onclick="renderFuelReport()">نمایش گزارش</button><button onclick="fuelReportPrint()">چاپ / PDF A4</button><button onclick="fuelReportJPG()">ذخیره عکس JPG</button><button onclick="fuelReportCSV()">Excel</button><button onclick="fuelReportWord()">Word</button></div><div id="fuelRepResult"></div></div>\`;
 if(typeof fix163Calendar==='function'){fix163Calendar(fuelRepFrom);fix163Calendar(fuelRepTo)}fuelRepMine.onchange=renderFuelReport;fuelRepType.onchange=renderFuelReport;renderFuelReport()
}
function renderFuelReport(){
 let mine=fuelRepMine.value,type=fuelRepType.value,from=reportDateKey(fuelRepFrom.value),to=reportDateKey(fuelRepTo.value);
 if(from&&to&&from>to){appToast('تاریخ شروع نباید بعد از پایان باشد');return}
 let dk=x=>reportDateKey(x['تاریخ']||x._date||''),filter=a=>a.filter(x=>{let k=dk(x);return(!mine||x['معدن']===mine)&&(!type||x['نوع سوخت']===type)&&(!from||(k&&k>=from))&&(!to||(k&&k<=to))});
 let p=filter(load('records:خرید سوخت')),d=filter(load('records:تحویل سوخت'));
 window._fuelReportRows=[...p.map(x=>({...x,'نوع ثبت':'خرید'})),...d.map(x=>({...x,'نوع ثبت':'تحویل / مصرف'}))].sort((a,b)=>dk(b).localeCompare(dk(a)));
 let z=window._fuelReportSummary={mine,type,from:fuelRepFrom.value,to:fuelRepTo.value,bought:p.reduce((s,x)=>s+(+x['لیتر']||0),0),used:d.reduce((s,x)=>s+(+x['لیتر']||0),0),fuelCost:p.reduce((s,x)=>s+(+x['جمع کل']||(+x['لیتر']||0)*(+x['قیمت هر لیتر']||0)),0),haul:p.reduce((s,x)=>s+(+x['هزینه حمل']||0),0)};
 let money=n=>Math.round(n).toLocaleString('fa-IR')+' تومان',box=document.getElementById('fuelRepResult');
 box.innerHTML=\`<section class="record"><h3>خلاصه گزارش سوخت</h3><p>بازه: \${esc(z.from||'ابتدای سوابق')} تا \${esc(z.to||'امروز')}</p><p>خرید: \${z.bought.toLocaleString('fa-IR')} لیتر | مصرف: \${z.used.toLocaleString('fa-IR')} لیتر | مانده: \${(z.bought-z.used).toLocaleString('fa-IR')} لیتر</p><p>بهای سوخت: \${money(z.fuelCost)} | حمل: \${money(z.haul)}</p><h3>جمع کل: \${money(z.fuelCost+z.haul)}</h3></section>
 <h3>ریز مبالغ خرید</h3>\${p.map(x=>\`<div class="record">\${esc(x['معدن'])} — \${esc(x['نوع سوخت'])}<p>\${esc(x['تاریخ']||x._date||'')} | \${esc(x['لیتر'])} لیتر</p><p>بهای سوخت: \${money(+x['جمع کل']||(+x['لیتر']||0)*(+x['قیمت هر لیتر']||0))} | حمل: \${money(+x['هزینه حمل']||0)}</p></div>\`).join('')||'<p>خریدی یافت نشد.</p>'}
 <h3>ریز تحویل / مصرف</h3>\${d.map(x=>\`<div class="record">\${esc(x['معدن'])} — \${esc(x['نوع سوخت'])}<p>\${esc(x['تاریخ']||x._date||'')} | \${esc(x['لیتر'])} لیتر | \${esc(x['راننده / تحویل گیرنده']||'')}</p></div>\`).join('')||'<p>تحویلی یافت نشد.</p>'}\`
}
function fuelReportPrint(){
 let rows=window._fuelReportRows||[],z=window._fuelReportSummary||{};if(!rows.length){appToast('گزارشی برای چاپ وجود ندارد');return}
 let money=n=>Math.round(+n||0).toLocaleString('fa-IR')+' تومان',html=\`<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>گزارش سوخت</title><style>@page{size:A4;margin:12mm}body{font:10pt Tahoma;direction:rtl}table{width:100%;border-collapse:collapse}td,th{border:1px solid #777;padding:5px;text-align:right}.sum{border:1px solid;padding:8px;margin:10px 0}</style><body><h2 style="text-align:center">سامانه مدیریت هوشمند معادن</h2><h3 style="text-align:center">گزارش سوخت</h3><p>از \${esc(z.from||'ابتدای سوابق')} تا \${esc(z.to||'امروز')}</p><div class="sum">خرید: \${z.bought} لیتر | مصرف: \${z.used} لیتر | مانده: \${z.bought-z.used} لیتر<br>بهای سوخت: \${money(z.fuelCost)} | حمل: \${money(z.haul)} | جمع کل: \${money(z.fuelCost+z.haul)}</div><table><tr><th>نوع ثبت</th><th>تاریخ</th><th>معدن</th><th>سوخت</th><th>لیتر</th><th>مبلغ</th></tr>\${rows.map(x=>\`<tr><td>\${esc(x['نوع ثبت'])}</td><td>\${esc(x['تاریخ']||x._date||'')}</td><td>\${esc(x['معدن'])}</td><td>\${esc(x['نوع سوخت'])}</td><td>\${esc(x['لیتر'])}</td><td>\${x['نوع ثبت']==='خرید'?money(+x['جمع کل']||(+x['لیتر']||0)*(+x['قیمت هر لیتر']||0)):'—'}</td></tr>\`).join('')}</table><p style="margin-top:30px">محل امضاء و تأیید مدیریت</p></body></html>\`;
 if(window.MinePrint?.printHtml){MinePrint.printHtml(html);return}let w=window.open('','_blank');if(!w){appToast('اجازه پنجره چاپ را فعال کنید');return}w.document.write(html);w.document.close();setTimeout(()=>w.print(),400)
}
function fuelReportCSV(){let rows=window._fuelReportRows||[];if(!rows.length){appToast('گزارشی برای خروجی Excel وجود ندارد');return}window._filteredReport=rows;reportCSV('گزارش سوخت')}
function fuelReportWord(){let rows=window._fuelReportRows||[],z=window._fuelReportSummary||{};downloadFile('<html lang="fa" dir="rtl"><meta charset="utf-8"><body><h2>گزارش سوخت</h2><p>از '+esc(z.from||'ابتدای سوابق')+' تا '+esc(z.to||'امروز')+'</p><table border="1">'+rows.map(x=>'<tr>'+['نوع ثبت','تاریخ','معدن','نوع سوخت','لیتر','جمع کل'].map(k=>'<td>'+esc(x[k]||x._date||'')+'</td>').join('')+'</tr>').join('')+'</table></body></html>','گزارش-سوخت.doc','application/msword')}
function fuelReportJPG(){
 let rows=window._fuelReportRows||[],z=window._fuelReportSummary||{};if(!rows.length){appToast('گزارشی برای ذخیره عکس وجود ندارد');return}
 let c=document.createElement('canvas'),ctx=c.getContext('2d');c.width=1240;c.height=1754;ctx.fillStyle='#fff';ctx.fillRect(0,0,c.width,c.height);ctx.fillStyle='#111';ctx.direction='rtl';ctx.textAlign='right';ctx.font='26px Tahoma';let y=90,lines=['سامانه مدیریت هوشمند معادن','گزارش سوخت','از '+(z.from||'ابتدای سوابق')+' تا '+(z.to||'امروز'),'مقدار خرید: '+z.bought+' لیتر | مصرف: '+z.used+' لیتر','مانده: '+(z.bought-z.used)+' لیتر','مبلغ سوخت: '+z.fuelCost+' تومان | حمل: '+z.haul+' تومان','ریز سوابق:'];
 rows.forEach((x,i)=>lines.push((i+1)+') '+x['نوع ثبت']+' | '+(x['تاریخ']||x._date||'')+' | '+(x['معدن']||'')+' | '+(x['نوع سوخت']||'')+' | '+(x['لیتر']||'')+' لیتر | '+(x['جمع کل']||'')));
 lines.forEach(t=>{if(y>1580)return;ctx.fillText(String(t).slice(0,75),1160,y);y+=42});ctx.strokeStyle='#777';ctx.strokeRect(70,1620,1100,65);ctx.textAlign='center';ctx.fillText('امضاء و تأیید مدیریت',620,1660);
 let a=document.createElement('a');a.href=c.toDataURL('image/jpeg',.92);a.download='گزارش-سوخت.jpg';a.click();appToast('تصویر گزارش سوخت آماده شد')
}
"""
 payload=payload.replace('\\`','`').replace(chr(92)+'${','${')
 src += '\n'+payload+'\n/* '+marker+' */\n'
 APP.write_text(src,encoding='utf-8')
src=src.replace(chr(92)+'${','${')
APP.write_text(src,encoding='utf-8')
mirrors=[APP,ROOT/'app'/'app.js',ROOT/'WEB_VERSION'/'app.js',ROOT/'app/src/main/assets/www/app.js']
for p in mirrors[1:]:
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(APP.read_bytes())
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in mirrors})!=1: raise SystemExit('Runtime mirrors differ')
print('FIX431 fuel module implemented and synchronized.')
