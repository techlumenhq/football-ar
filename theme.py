BASE='https://livekooraofficial.com'
CSS='''<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap" rel="stylesheet"><meta name="theme-color" content="#070b09"><link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/img/icon-180.png"><link rel="icon" type="image/png" href="/img/icon-192.png"><style>
:root{--bg:#070b09;--card:#111b15;--card2:#16231b;--line:#1f3026;--g:#22d36b;--g2:#0fb35a;--t:#f1f7f3;--m:#8ea396;--red:#ff4d5e;--gold:#ffc83d;--r:16px}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(900px 420px at 85% -80px,rgba(34,211,107,.14),transparent 70%),var(--bg);color:var(--t);font-family:'Cairo','Noto Sans Arabic',Tahoma,Arial,sans-serif;line-height:1.9;min-height:100vh}
a{color:var(--g);text-decoration:none}a:hover{text-decoration:underline}
.top{position:sticky;top:0;z-index:20;background:rgba(7,11,9,.85);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.top div{max-width:860px;margin:auto;padding:10px 16px;display:flex;align-items:center;gap:14px}
.logo{font-weight:900;font-size:20px;color:var(--t)}.logo b{color:var(--g)}.logo:hover{text-decoration:none}
.top nav{margin-inline-start:auto;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
.top nav a{padding:6px 11px;border-radius:999px;font-size:13.5px;color:var(--m);white-space:nowrap}
.top nav a:hover,.top nav a.on{color:var(--t);background:var(--card2);text-decoration:none}
main{max-width:860px;margin:auto;padding:18px 16px 30px}
h1{font-size:clamp(24px,4.5vw,34px);line-height:1.3;margin:6px 0 10px;font-weight:900}
h2{font-size:19px;margin:30px 0 10px;display:flex;align-items:center;gap:9px}h2:before{content:"";width:4px;height:18px;border-radius:4px;background:linear-gradient(var(--g),var(--g2))}
h3{margin:0 0 4px;font-size:17px}
p{margin:10px 0}.m{color:var(--m);font-size:13px}
.card,.row{background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:var(--r);padding:12px 16px;margin:10px 0}
.row{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:10px 14px;margin:8px 0}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:var(--r);background:var(--card);margin:10px 0}
table{border-collapse:collapse;width:100%;font-size:14px;min-width:560px;line-height:1.5}
th{color:var(--m);font-weight:600;font-size:12px;padding:10px 8px;border-bottom:1px solid var(--line);text-align:center;white-space:nowrap}
td{padding:9px 8px;border-bottom:1px solid #162319;text-align:center;font-variant-numeric:tabular-nums}
span.sc{display:inline-flex;gap:6px;direction:rtl;font-weight:800;font-variant-numeric:tabular-nums}span.sc i{font-style:normal;color:var(--m)}
tr:last-child td{border-bottom:0}
td.tm,th.tm{text-align:right;white-space:nowrap}
td.tm a{color:var(--t);font-weight:700;display:inline-flex;align-items:center;gap:8px}
td.tm img{width:22px;height:22px;object-fit:contain}
td.pts{font-weight:900;color:var(--g)}
td.pos{color:var(--m);width:34px}
tr.z1 td.pos{box-shadow:inset -3px 0 var(--g)}tr.zd td.pos{box-shadow:inset -3px 0 var(--red)}
.f{display:inline-flex;gap:3px;direction:ltr}.f i{width:16px;height:16px;border-radius:5px;font-style:normal;font-size:10px;line-height:16px;font-weight:800;color:#04130a}
.f .W{background:var(--g)}.f .D{background:#8ea396}.f .L{background:var(--red);color:#fff}
.hint{background:rgba(34,211,107,.08);border:1px solid rgba(34,211,107,.25);border-radius:var(--r);padding:12px 16px;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px}
.grid a{display:flex;align-items:center;gap:9px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 12px;color:var(--t);font-weight:700;font-size:14px}
.grid a img{width:26px;height:26px;object-fit:contain}.grid a:hover{border-color:#2f4a3a;text-decoration:none}
footer{max-width:860px;margin:auto;padding:14px 16px 40px;color:var(--m);font-size:12px;line-height:1.9;border-top:1px solid var(--line)}
.logo{white-space:nowrap}bdi.ap{direction:ltr;unicode-bidi:isolate}
@media(max-width:560px){.top div{flex-wrap:wrap;gap:2px 8px;padding:8px 14px}.top nav{width:100%;margin:0}.top nav a{padding:5px 9px;font-size:12.5px}.logo{font-size:18px}}

.pill{display:inline-block;padding:3px 12px;border-radius:999px;font-size:12px;font-weight:800;background:var(--card2);border:1px solid var(--line);color:var(--m)}
.pill.live{background:rgba(34,211,107,.15);color:var(--g);border-color:rgba(34,211,107,.4)}
.pill.post{background:rgba(255,77,94,.12);color:var(--red);border-color:rgba(255,77,94,.35)}
.mhero{display:flex;align-items:center;justify-content:space-between;gap:10px;background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:var(--r);padding:18px 16px;margin:12px 0;text-align:center}
.mhero .side{flex:1;display:flex;flex-direction:column;align-items:center;gap:8px;font-weight:800;font-size:15px;line-height:1.4}
.mhero .side img{width:56px;height:56px;object-fit:contain}
.mhero .mid{flex:1.2;display:flex;flex-direction:column;align-items:center;gap:6px}
.thero{justify-content:flex-start;text-align:right;gap:16px}
.thero>img{width:64px;height:64px;object-fit:contain}
.bigsc{font-size:34px;font-weight:900;font-variant-numeric:tabular-nums;line-height:1.1}
.chips{display:flex;flex-wrap:wrap;gap:7px;margin:10px 0}
.chips span{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:12.5px;color:var(--m)}
.chips b{color:var(--t);font-variant-numeric:tabular-nums}
.lg{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--m);margin:4px 0 0}
.lg i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-inline-end:5px}
@media(max-width:640px){.hx{display:none}table{min-width:0;font-size:12.5px}th,td{padding:8px 5px}.mhero{padding:14px 10px}.mhero .side img{width:44px;height:44px}.mhero .side{font-size:13.5px}.bigsc{font-size:27px}}
.tag{display:inline-block;background:var(--g);color:#04130a;font-weight:800;font-size:12px;padding:3px 12px;border-radius:999px;width:fit-content}
.tag2{background:var(--gold);color:#3a2c00}
.nmeta{color:var(--m);font-size:12.5px}
.hcard{position:relative;border-radius:20px;overflow:hidden;border:1px solid var(--line);margin:14px 0;display:block;color:var(--t)}
.hcard img{width:100%;height:clamp(260px,48vw,430px);object-fit:cover;display:block}
.hcard .ov{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,10,7,0) 30%,rgba(4,10,7,.94) 82%);display:flex;flex-direction:column;justify-content:flex-end;padding:18px 20px}
.hcard .ov h2{margin:8px 0 4px;font-size:clamp(19px,4vw,26px);line-height:1.45;font-weight:900;color:#fff;display:block}
.hcard .ov h2:before{display:none}
.hcard .ov .nmeta{color:#c6d6cc}
.hcard:hover{text-decoration:none}
.ncard{display:flex;gap:14px;background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:18px;padding:14px;margin:10px 0;align-items:center;color:var(--t)}
.ncard:hover{text-decoration:none;border-color:#2b4636}
.ncard .tx{flex:1;min-width:0}
.ncard .cat{color:var(--g);font-size:12.5px;font-weight:700}
.ncard h3{margin:4px 0 6px;font-size:16.5px;line-height:1.55;font-weight:800;color:var(--t)}
.ncard>img{width:118px;height:96px;object-fit:cover;border-radius:12px;flex-shrink:0}
@media(max-width:560px){.ncard>img{width:96px;height:82px}.ncard h3{font-size:15px}}
figure.hero{margin:16px 0}figure.hero figcaption{margin-top:6px;font-size:12px}</style>'''
def header(on=''):
    items=[('','المباريات','index'),('live/','المباشر','live'),('tomorrow/','الغد','tomorrow'),('news/','الأخبار','news'),('standings/','الترتيب','standings'),('scorers/','الهدافون','scorers'),('teams/','الأندية','teams'),('articles.html','مقالات','articles'),('about.html','من نحن','about'),('contact.html','اتصل بنا','contact')]
    return '<header class="top"><div><a class="logo" href="%s/">⚽ لايف <b>كورة</b></a><nav>'%BASE+''.join('<a href="%s/%s"%s>%s</a>'%(BASE,h,' class="on"' if k==on else '',t) for h,t,k in items)+'</nav></div></header>'
FOOT='<script>if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("/sw.js").catch(()=>{}))</script><footer>📢 تابعنا على تيليغرام: <a href="https://t.me/livekooraofficial">t.me/livekooraofficial</a> · مباريات اليوم كل صباح<br><a href="%s/privacy.html">سياسة الخصوصية</a> · <a href="%s/terms.html">شروط الاستخدام</a><br>كل الأوقات بتوقيت غرينتش (GMT). النتائج قد تتأخر بضع دقائق عن البث. أماكن المشاهدة هي القنوات الرسمية فقط. Football data provided by the Football-Data.org API.</footer>'%(BASE,BASE)
