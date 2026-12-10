# Generates static content pages (About, Contact, Privacy, Terms, articles) from one template.
import json,os
REPO='https://github.com/techlumenhq/football-ar'
BASE='https://livekooraofficial.com'
NAV=[('index.html','المباريات'),('articles.html','مقالات'),('about.html','من نحن'),('contact.html','اتصل بنا'),('privacy.html','سياسة الخصوصية'),('terms.html','شروط الاستخدام')]
CSS="""<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap" rel="stylesheet"><style>:root{--bg:#0e1511;--card:#17211a;--line:#26352b;--g:#2ecc71;--t:#eef5f0;--m:#93a79a}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font-family:'Cairo',Tahoma,Arial,sans-serif;line-height:1.9}
nav{display:flex;flex-wrap:wrap;gap:6px 16px;padding:12px 16px;max-width:760px;margin:auto;border-bottom:1px solid var(--line)}nav a{color:var(--m);text-decoration:none;font-size:14px}nav a.on,nav a:hover{color:var(--g)}
main{max-width:760px;margin:auto;padding:16px}h1{font-size:26px}h2{color:var(--g);font-size:19px;margin-top:28px}a{color:var(--g)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:10px 0}.card h3{margin:0 0 4px}.m{color:var(--m);font-size:13px}
footer{max-width:760px;margin:auto;padding:16px;color:var(--m);font-size:12px;border-top:1px solid var(--line)}</style>"""
GATAG='<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5666061164447231" crossorigin="anonymous"></script><script async src="https://www.googletagmanager.com/gtag/js?id=G-DTBRQ130KP"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("consent","default",{analytics_storage:"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",region:["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"]});gtag("js",new Date());gtag("config","G-DTBRQ130KP")</script>'
CONSENT='''<div id="lk-consent" style="display:none;position:fixed;bottom:0;right:0;left:0;z-index:50;background:#17211a;border-top:1px solid #26352b;padding:12px 16px;font-size:13px;color:#eef5f0;text-align:center;line-height:1.8">نستعمل ملفات تعريف الارتباط وإعلانات Google AdSense. يمكنك الموافقة على الإعلانات المخصصة أو رفضها. <button id="lk-ok" style="background:#2ecc71;border:0;border-radius:999px;padding:6px 16px;font:inherit;font-weight:800;cursor:pointer">موافق</button> <button id="lk-no" style="background:transparent;border:1px solid #26352b;color:#eef5f0;border-radius:999px;padding:6px 16px;font:inherit;cursor:pointer">رفض</button> <a href="privacy.html" style="color:#2ecc71">سياسة الخصوصية</a></div><script>(function(){try{if(localStorage.getItem('lk-consent'))return;var b=document.getElementById('lk-consent');if(!b)return;b.style.display='block';var set=function(v){try{localStorage.setItem('lk-consent',v)}catch(e){}if(window.gtag)gtag('consent','update',{analytics_storage:v==='yes'?'granted':'denied',ad_storage:v==='yes'?'granted':'denied',ad_user_data:v==='yes'?'granted':'denied',ad_personalization:v==='yes'?'granted':'denied'});b.style.display='none'};document.getElementById('lk-ok').onclick=function(){set('yes')};document.getElementById('lk-no').onclick=function(){set('no')}}catch(e){}})();</script>'''
def page(fn,title,body,desc=''):
    nav=''.join(f'<a href="{h}" class="{"on" if h==fn else ""}">{t}</a>' for h,t in NAV)
    open(fn,'w',encoding='utf-8').write(f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">{GATAG}<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | لايف كورة (Livekoora)</title><meta name="description" content="{desc or title}"><link rel="canonical" href="{BASE}/{fn}"><meta property="og:type" content="website"><meta property="og:locale" content="ar_MA"><meta property="og:site_name" content="لايف كورة"><meta property="og:title" content="{title} | لايف كورة"><meta property="og:description" content="{desc or title}"><meta property="og:url" content="{BASE}/{fn}"><meta property="og:image" content="{BASE}/img/og.png"><meta name="twitter:card" content="summary_large_image">{CSS}</head><body><nav>{nav}</nav><main>{body}</main><footer>📢 تابعنا على تيليغرام: <a href="https://t.me/livekooraofficial">t.me/livekooraofficial</a> · مباريات اليوم كل صباح<br>Football data provided by the Football-Data.org API.</footer>{CONSENT}</body></html>''')
ARTS=[
('legal-watch-morocco','أين تشاهد كرة القدم قانونيا في المغرب؟','دليل القنوات الرسمية للدوري المغربي والدوريات الأوروبية وكأس العالم.',
'''<p>مشاهدة المباريات عبر مواقع البث المقرصن مشكلة قانونية، وغالبا ما تأتي مع إعلانات مزعجة وبرامج خبيثة وجودة متقطعة. الخبر الجيد أن أغلب المباريات الكبرى لها ناقل رسمي واضح، وبعضها مجاني.</p>
<h2>الدوري المغربي (البطولة الاحترافية إنوي)</h2><p>تنقل القناة الرياضية التابعة للشركة الوطنية للإذاعة والتلفزة (SNRT) مباريات البطولة، وهي قناة مجانية على الأرضي والأقمار الصناعية، ولها بث عبر تطبيق وموقع SNRT داخل المغرب.</p>
<h2>الدوري الإنجليزي والإسباني والفرنسي ودوري الأبطال</h2><p>أعلنت beIN SPORTS أن مباريات الدوري الإنجليزي الممتاز والليغا والدوري الفرنسي ومسابقات الاتحاد الأوروبي (دوري الأبطال والدوري الأوروبي) ستعرض حصريا على شبكتها في منطقة الشرق الأوسط وشمال أفريقيا لموسم 2026-2027. تحتاج إلى اشتراك في القنوات أو في تطبيقها.</p>
<h2>الدوري الألماني</h2><p>وقعت رابطة البوندسليغا اتفاقا مع مجموعة MBC لبث المباريات في المنطقة، ويظهر جزء منها على MBC Action ومنصة شاهد. قد تتغير التفاصيل من موسم لآخر.</p>
<h2>نصيحة قبل الاشتراك</h2><p>تأكد من الناقل داخل بلدك قبل الدفع، لأن الحقوق تختلف من بلد لآخر. نحدث هذا الموقع بحسب الإعلانات الرسمية للناقلين، لكن الجدول النهائي دائما عند مزود الخدمة.</p>'''),
('how-to-read-standings','كيف تقرأ جدول الترتيب ونتائج المباريات؟','شرح بسيط للنقاط وفارق الأهداف وقواعد كسر التعادل.',
'''<p>في أغلب الدوريات يحصل الفريق على 3 نقاط للفوز ونقطة للتعادل وصفر للخسارة. يتصدر الجدول الفريق الأكثر نقاطا.</p>
<h2>فارق الأهداف</h2><p>عندما تتساوى فرق في النقاط يفصل بينها غالبا فارق الأهداف، أي الأهداف المسجلة ناقص الأهداف المستقبلة. بعض الدوريات تعتمد المواجهات المباشرة أولا، مثل الليغا.</p>
<h2>النتيجة النهائية والنتيجة الحية</h2><p>في هذا الموقع، النتيجة بجانب كلمة مباشر قد تتأخر بضع دقائق، لأننا نستعمل مزود بيانات مجاني. للنتيجة اللحظية الدقيقة استعمل القناة الناقلة أو تطبيقها الرسمي.</p>
<h2>التوقيت</h2><p>كل الأوقات في الموقع بتوقيت غرينتش (GMT)، وبجانبها أوقات المغرب والسعودية ومصر والجزائر والإمارات.</p>'''),
('champions-league-format','كيف تعمل مرحلة الدوري في دوري أبطال أوروبا؟','الصيغة الحالية بالدوري الموحد وأدوار الملحق وما يعنيه ذلك للمتابعين.',
'''<p>منذ موسم 2024-2025 تخلت البطولة عن مرحلة المجموعات التقليدية، وصارت فرق المسابقة في جدول واحد يلعب فيه كل فريق عددا محددا من المباريات ضد خصوم مختلفين.</p>
<h2>من يتأهل؟</h2><p>الفرق الأفضل في الجدول تتأهل مباشرة إلى دور الستة عشر، والفرق التي تليها تلعب ملحقا على مباراتين لتكمل البقية. الفرق الأضعف تخرج من المسابقة.</p>
<h2>لماذا يهم المتابع؟</h2><p>كل مباراة تؤثر على الترتيب العام، وحتى فريق يلعب ضد خصم ضعيف قد يحتاج إلى الأهداف لتحسين فارقه. لذلك تبقى المباريات الأخيرة في الجدول مهمة جدا.</p><p>تنقل المسابقة في منطقتنا beIN SPORTS حسب الاتفاق المعلن مع الاتحاد الأوروبي.</p>'''),
('botola-guide','دليل سريع للبطولة الاحترافية المغربية','نظرة على البطولة وأبرز أنديتها وأين تتابعها.',
'''<p>البطولة الاحترافية إنوي هي دوري الدرجة الأولى في المغرب، وتنظمها الجامعة الملكية المغربية لكرة القدم. من أبرز أنديتها الوداد والرجاء والجيش الملكي ونهضة بركان.</p>
<h2>أين تشاهدها؟</h2><p>تنقل القناة الرياضية معظم المباريات بشكل مجاني، ويمكنك مراجعة برنامج القناة على موقع SNRT.</p>
<h2>ملاحظة عن بياناتنا</h2><p>مزودو البيانات المجانية لا يغطون الدوري المغربي دائما، لذلك قد تظهر نتائجه عندنا متأخرة أو غير متوفرة. نعمل على تحسين ذلك.</p>'''),
]
for slug,t,d,b in ARTS: page(slug+'.html',t,f'<h1>{t}</h1><p class="m">{d}</p>{b}<p><a href="articles.html">كل المقالات</a></p>',d)
page('articles.html','مقالات','<h1>مقالات</h1>'+''.join(f'<div class="card"><h3><a href="{s}.html">{t}</a></h3><div class="m">{d}</div></div>' for s,t,d,b in ARTS)+'<div id="previews"></div><script src="previews.js"></script>')
page('about.html','من نحن','''<h1>من نحن</h1><p>"لايف كورة" (Livekoora) موقع عربي بسيط يعرض جدول المباريات والنتائج بتوقيت غرينتش (GMT)، ويدلك على القناة الرسمية التي تنقل كل مسابقة. الاسم لا يعني أننا نبث مباريات: نحن لا نعرض فيديو ولا نقدم أي بث، والنتائج قد تتأخر بضع دقائق.</p>
<h2>ماذا نفعل؟</h2><p>نجمع جدول المباريات والنتائج من مزود بيانات مرخص، ونكتب مقالات تشرح كيف تتابع كرة القدم بطريقة قانونية.</p>
<h2>ما لا نفعله</h2><p>لا نعرض ولا نضع روابط لأي بث مقرصن أو غير مرخص. أماكن المشاهدة المذكورة هي القنوات والمنصات الرسمية حسب الإعلانات المنشورة.</p>
<h2>مصدر البيانات</h2><p>Football data provided by the Football-Data.org API. قد تتأخر النتائج بعدة دقائق.</p>
<h2>التصحيحات</h2><p>إذا وجدت خطأ في توقيت أو قناة، راسلنا عبر <a href="contact.html">صفحة الاتصال</a> وسنصححه.</p>''')
page('contact.html','اتصل بنا',f'''<h1>اتصل بنا</h1><p>لإرسال تصحيح أو اقتراح أو استفسار، افتح موضوعا جديدا على صفحة المشروع:</p>
<p><a href="{REPO}/issues/new">{REPO}/issues</a></p><p class="m">نقرأ الرسائل ونرد عليها في أقرب وقت ممكن.</p>''')
page('privacy.html','سياسة الخصوصية','''<h1>سياسة الخصوصية</h1><p class="m">آخر تحديث: 10 ديسمبر 2026</p>
<h2>ما الذي نجمعه؟</h2><p>الموقع لا يطلب تسجيلا ولا يجمع أسماء أو بريدا إلكترونيا من الزوار. قد تسجل خوادم الاستضافة بيانات تقنية عادية مثل عنوان IP ونوع المتصفح لأغراض الأمان والإحصاء.</p>
<h2>ملفات تعريف الارتباط والإعلانات</h2><p>يعرض الموقع إعلانات عبر Google AdSense (معرّف الناشر: <bdi>pub-5666061164447231</bdi>). قد تستعمل Google وشركاؤها ملفات تعريف الارتباط ومعرّفات أخرى لعرض إعلانات بحسب زياراتك السابقة لهذا الموقع ولمواقع أخرى. يمكنك التحكم في إعلانات Google المخصصة من <a href="https://myadcenter.google.com/">مركز إعلانات Google</a>، أو تعطيل إعلانات بعض الأطراف الثالثة عبر <a href="https://www.aboutads.info">aboutads.info</a>. تفاصيل استعمال Google لبيانات المواقع الشريكة في <a href="https://policies.google.com/technologies/partner-sites">هذه الصفحة</a>.</p>
<h2>الروابط الخارجية</h2><p>قد يحتوي الموقع على روابط لمواقع الناقلين الرسميين. لسنا مسؤولين عن سياسات الخصوصية فيها.</p>
<h2>التواصل</h2><p>لأي سؤال حول الخصوصية استعمل <a href="contact.html">صفحة الاتصال</a>.</p>''')
page('terms.html','شروط الاستخدام','''<h1>شروط الاستخدام</h1><p class="m">آخر تحديث: 28 نوفمبر 2026</p>
<h2>الاستعمال</h2><p>الموقع للاطلاع الشخصي على جدول المباريات والنتائج. لا يجوز نسخ محتواه بالجملة أو إعادة نشره دون إذن.</p>
<h2>دقة المعلومات</h2><p>نحاول أن تكون الأوقات والنتائج وأسماء القنوات صحيحة، لكنها تأتي من مصادر خارجية وقد تتأخر أو تتغير. لا نضمن دقتها، وننصح بمراجعة الناقل الرسمي.</p>
<h2>الحقوق</h2><p>أسماء الأندية والبطولات والشعارات ملك لأصحابها. لا نعرض بثا مباشرا ولا ننقل أي محتوى محمي.</p>
<h2>التغييرات</h2><p>قد نعدل هذه الشروط من وقت لآخر، واستمرارك في استعمال الموقع يعني قبولك بها.</p>''')
# auto previews from data.json
open('previews.js','w').write("""fetch('data.json').then(r=>r.json()).then(D=>{const up=D.matches.filter(m=>m.state==='pre').sort((a,b)=>a.date.localeCompare(b.date)).slice(0,6);if(!up.length)return;
document.getElementById('previews').innerHTML='<h2>المباريات القادمة</h2>'+up.map(m=>`<div class="card"><h3>${m.homeAr||m.home} ضد ${m.awayAr||m.away}</h3><div class="m">${m.leagueAr} · ${m.localDay} ${m.localTime} بتوقيت غرينتش (GMT)${m.tv?' · '+m.tv:''}</div></div>`).join('')});""")
