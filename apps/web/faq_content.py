"""Starting FAQs for every page, loaded by `python manage.py seed_site` (edit them afterwards in the admin).
Short, direct answers in Markdown. Keys are Faq.page values. A page with no FAQs in the visitor's language shows none.

Report-area pages also get questions built from the catalogue (apps/web/views.py, report_area)."""

FAQS = {
    'en': {
        'ai': [
            ('Is our data used to train the AI?', 'No. Your data is used to answer your question and nothing else. It does not train the AI model, ours or anyone else\'s.'),
            ('Does the AI Agent connect to our database?', 'No. It can only ask ROInsight for figures through five tools: performance, breakdowns, on the books, recommendations and charts. It cannot write database queries of its own.'),
            ('Can the AI see hotels I don\'t have access to?', 'No. The AI Agent can only ask the platform for figures, and the platform checks every request against the properties you may open before any query runs. Your conversations are visible to you only.'),
            ('Does it send guest details to the AI?', 'No. The tools return totals: room nights, revenue, rates and percentages. Guest names and reservation details are never sent.'),
            ('How fresh are the answers?', 'As fresh as your data. Each property loads once a day from the PMS, so answers cover everything up to the last business date loaded.'),
            ('How long does an answer take?', 'Usually 10 to 60 seconds, depending on how much data the question needs. Answers that appear as they are written are planned.'),
            ('Is there a limit on questions?', 'Each user has a daily question limit, so costs stay predictable. We set it with you.'),
            ('Are the daily recommendations made by AI?', 'No. They come from 13 fixed rules with set thresholds, so you can see exactly why each one appeared. The AI Agent can read them for you when you ask.'),
        ],
        'platform-presentations': [
            ('Which slides can I add?', 'The dashboard top cards, the open recommendations, and the key figures and top breakdowns of each report group your property subscribes to.'),
            ('Can I download the deck?', 'Yes. The same deck downloads as a PowerPoint file on a plain white template, with native charts you can edit and slide numbers.'),
            ('Does each person have their own deck?', 'Yes. Your deck is saved for you and opens as you left it. Download the PowerPoint to share it.'),
        ],
        'platform-meetings': [
            ('Who can read and edit the minutes?', 'Everyone who can open the property. Only the person who wrote an entry, or an Owner or Admin, can delete it.'),
            ('Can an action belong to someone without an account?', 'Yes. Type their name as the person responsible. Notifications go to people with an account.'),
            ('How do reminders work?', 'A daily check sends a notification in the platform the day before a deadline, on the day, and once when an item is overdue.'),
        ],
        'platform-strategy': [
            ('Is progress measured against our figures automatically?', 'No. The team sets the status and progress, and writes the target in its own words.'),
            ('Can we see every hotel\'s strategies together?', 'Yes. With a portfolio or cluster selected, the list shows each hotel\'s strategies with a property column.'),
            ('How do strategies connect to the meetings?', 'They sit in the same place as the minutes and activities, with the same segment, channel and account tags.'),
        ],
        'home': [
            ('Do you work with my PMS?', 'Yes. ROInsight works with any hotel PMS that can send a daily export, including Oracle OPERA V5 and OPERA Cloud. Tell us yours and we will confirm on the call.'),
            ('How long does it take to connect?', 'One day. We set up the daily export with your team, load the first file the same day, and your reports open the next day.'),
            ('Do you collect guest personal data?', 'No. No names, e-mails, phone numbers, addresses or card details. [See exactly what we collect](/data-we-collect/).'),
            ('Is it only for hotels?', 'No. Restaurants and F&B outlets work too, on their own or next to your hotel data.'),
            ('What if it is not right for us?', 'Every plan comes with a 30-day money-back guarantee.'),
        ],
        'platform': [
            ('Is everything in one login?', 'Yes. Dashboard, reports, forecast, mappings, data health and users are in one app, on any device.'),
            ('Do we need to install anything?', 'No. ROInsight runs in the browser. You can also add it to a phone or desktop like an app.'),
            ('Can we add our own reports?', 'Yes. We build report groups for your team and subscribe them to the properties that need them.'),
        ],
        'platform-insights': [
            ('Where do the alerts and recommendations come from?', 'From your own data. After each daily load, ROInsight checks 13 questions against your bookings, pace, segments, forecast and budget, and lists what it finds, highest impact first.'),
            ('Is this the same as the AI Agent?', 'No. Alerts and recommendations come from fixed rules that run after each daily load, so you can always see why a finding appeared. The AI Agent answers questions you type, and can read these findings for you. [See the AI Agent](/ai/).'),
            ('Can we act on a finding and close it?', 'Yes. Mark a finding done or dismiss it. If the same situation comes back on a later day, it is recognised as the same finding.'),
        ],
        'platform-dashboard': [
            ('How fresh are the numbers?', 'Each property loads once a day after the night audit, so yesterday is in before your first meeting.'),
            ('What does like for like mean?', 'Only properties with data for the whole period count in a comparison. One late property never flatters or drags the total.'),
            ('Can I pick my own dates?', 'Yes. Any period, compared with budget, forecast and last year.'),
        ],
        'platform-bi-reporting': [
            ('How many reports are there?', '143 reports in 27 areas, from the executive overview to cancellations. [Browse the catalogue](/reports/).'),
            ('Do viewers need a separate BI licence?', 'No. Reports open inside ROInsight. Viewers sign in to ROInsight only.'),
            ('Who sees which report?', 'A property subscribes to report groups. Its users see those reports, filtered to the properties they are given.'),
        ],
        'platform-ai-forecasting': [
            ('How does the AI forecast work?', 'Machine-learning models learn from your booking history, pace, cancellations and events. They are retrained every day and forecast every night of the year ahead.'),
            ('How accurate is it?', 'Each model is tested on your own past months, and the accuracy is shown next to the forecast, so you know when to trust it.'),
            ('Can we override it?', 'Yes. Keep your own forecast versions. The one you put in force feeds the dashboard.'),
        ],
        'platform-code-mappings': [
            ('Why map codes?', 'Every property names its markets, sources and rates differently. One standard is what makes a portfolio comparable.'),
            ('Which standard do you use?', 'Short standard codes based on USALI, the same for every property.'),
            ('What happens when a new code appears?', 'It shows up straight away, flagged to map. Nothing is lost while it waits.'),
        ],
        'platform-data-health': [
            ('What if a day is missing?', 'It is flagged on the data page and on the dashboard. Ask for it again in one click.'),
            ('Can a file be counted twice?', 'No. A file loaded twice never counts twice.'),
        ],
        'platform-users-access': [
            ('Which roles are there?', 'Owner, Admin, Manager, Operator and Viewer. Owner and Admin change settings; the others view.'),
            ('Can someone see only some properties?', 'Yes. Everyone sees only the properties they are given.'),
        ],
        'reports': [
            ('Do we get all 143 reports?', 'You pick the report areas you need. Any area can be added to any plan.'),
            ('Why do some areas say "PMS +"?', 'Those areas also need data from another system, such as your finance system or a benchmark subscription.'),
            ('Can you build a report we need?', 'Yes. Tell us the question and we build the report.'),
        ],
        'solutions': [
            ('Which solution fits us?', 'The platform is the same for everyone. What changes is the reports you start with. We suggest them in the demo.'),
        ],
        'solutions-hotels': [
            ('Is it worth it for a single hotel?', 'Yes. Plans start at one property, and you pay only for the report areas you use.'),
            ('Will it replace our spreadsheets?', 'The daily ones, yes: pace, pickup, forecast and budget tracking are ready every day.'),
        ],
        'solutions-hotel-groups': [
            ('Can we compare hotels on different PMSs?', 'Yes. Every property is mapped to the same standard codes, whatever its PMS.'),
            ('Can we group hotels by region or brand?', 'Yes. Clusters and portfolios match how you run the business.'),
        ],
        'solutions-owners': [
            ('Can owners see only their own hotels?', 'Yes. Owners get read-only access to their own properties only.'),
            ('Can we send the owner pack as it is?', 'Yes. The Owner Monthly Pack is built to be sent without rework.'),
        ],
        'solutions-restaurants': [
            ('Does it work for standalone restaurants?', 'Yes. Restaurants connect through their POS and get the same dashboards and reports.'),
            ('Which restaurant data do you use?', 'Covers, checks and revenue by outlet, meal period and item group. No guest personal data.'),
        ],
        'integrations': [
            ('Which PMS do you support?', 'Any hotel PMS that can send a daily export, including Oracle OPERA V5 and OPERA Cloud.'),
            ('Is it really one day?', 'Yes. We set up the export and load the first file on day one, and your reports open on day two. History can follow later.'),
            ('Do you install anything on our servers?', 'No. We read the export. Nothing is installed and nothing is written back.'),
            ('We use a system you do not list.', 'Tell us. If it can export data, we can connect it.'),
        ],
        'pricing': [
            ('Which plans do you offer?', 'Starter, Essentials and Enterprise. They are a starting point: add any report area or data feed to any plan.'),
            ('How does the money-back guarantee work?', 'If you are not happy in the first 30 days, tell us and you get your money back.'),
            ('Are we locked into a plan?', 'No. Add or remove report areas as your needs change.'),
            ('How is the price worked out?', 'Starter and Essentials have a set price. Enterprise is quoted on the properties, data feeds and report areas you need.'),
        ],
        'data': [
            ('Do you collect guest personal data?', 'No names, e-mails, phone numbers, addresses, passport numbers, card details or dates of birth. Guests appear only as internal profile numbers.'),
            ('Why do you need country and nationality?', 'For source-market and mix reports. They are never linked to a name.'),
            ('Can we remove fields from the export?', 'Yes. The export is defined field by field. Remove anything before go-live.'),
            ('Who owns the data?', 'You do. It is never sold or shared.'),
        ],
        'security': [
            ('Do you connect to our PMS database?', 'No. We only read the file your PMS exports to a secure SFTP folder.'),
            ('Who can see our properties?', 'Only the users you give access to, for the properties you choose.'),
            ('Is the data encrypted in transit?', 'Yes. Files arrive over SFTP and the app is served over HTTPS only.'),
        ],
        'about': [
            ('Are you a BI company?', 'We are a hospitality data company. We judge our work by whether your numbers arrive on time, in one place, ready for the next decision.'),
            ('Who is ROInsight for?', 'Hotels, groups, owners and restaurants. One property or an enterprise.'),
        ],
        'careers': [
            ('Can I apply if no role fits me?', 'Yes. Send an open application from the careers page and tell us what you would like to work on.'),
            ('Which résumé files can I upload?', 'PDF or Word (.doc, .docx), up to 5 MB.'),
            ('Who can see my résumé?', 'Only the people who handle hiring at ROInsight. It is stored privately and never published on the site.'),
        ],
        'demo': [
            ('What happens in the demo?', 'A 30-minute call: the dashboard and reports with sample data, then your questions.'),
            ('Is there any obligation?', 'None. If it is not a fit, we will say so.'),
        ],
        'contact': [
            ('Can we partner with you?', 'Yes. Consultancies, management companies and system vendors: write to us.'),
        ],
    },
    'ar': {
        'ai': [
            ('هل تُستخدم بياناتنا لتدريب الذكاء الاصطناعي؟', 'لا. تُستخدم بياناتك للإجابة عن سؤالك فقط، ولا تُستخدم في تدريب أي نموذج ذكاء اصطناعي، لا نموذجنا ولا غيره.'),
            ('هل يتصل وكيل الذكاء الاصطناعي بقاعدة بياناتنا؟', 'لا. لا يستطيع إلا أن يطلب الأرقام من ROInsight عبر خمس أدوات: الأداء، والتقسيمات، والحجوزات المؤكدة، والتوصيات، والرسوم البيانية. ولا يستطيع كتابة استعلامات قاعدة بيانات من عنده.'),
            ('هل يرى الذكاء الاصطناعي فنادق لا أملك صلاحية عليها؟', 'لا. لا يستطيع وكيل الذكاء الاصطناعي إلا أن يطلب الأرقام من المنصة، والمنصة تتحقق من كل طلب مقابل العقارات المسموح لك بفتحها قبل تشغيل أي استعلام. ومحادثاتك لا يراها أحد غيرك.'),
            ('هل تُرسل بيانات الضيوف إلى الذكاء الاصطناعي؟', 'لا. الأدوات تعيد مجاميع فقط: الليالي الفندقية والإيرادات والأسعار والنسب. أسماء الضيوف وتفاصيل الحجوزات لا تُرسل أبدًا.'),
            ('ما مدى حداثة الإجابات؟', 'بحداثة بياناتك. كل عقار يُحمَّل مرة يوميًا من نظام إدارة العقار، فتغطي الإجابات كل شيء حتى آخر تاريخ عمل محمَّل.'),
            ('كم تستغرق الإجابة؟', 'عادةً من 10 إلى 60 ثانية، حسب حجم البيانات التي يحتاجها السؤال. ونعمل على إجابات تظهر أثناء كتابتها.'),
            ('هل هناك حد لعدد الأسئلة؟', 'لكل مستخدم حد يومي للأسئلة، لتبقى التكلفة متوقعة. نحدده معك.'),
            ('هل التوصيات اليومية من صنع الذكاء الاصطناعي؟', 'لا. هي نتاج 13 قاعدة ثابتة بحدود محددة، فترى بالضبط سبب ظهور كل واحدة. ويستطيع وكيل الذكاء الاصطناعي قراءتها لك عندما تسأل.'),
        ],
        'platform-presentations': [
            ('ما الشرائح التي يمكنني إضافتها؟', 'البطاقات الرئيسية في لوحة المؤشرات، والتوصيات المفتوحة، والأرقام الأساسية وأهم التقسيمات لكل مجموعة تقارير يشترك فيها عقارك.'),
            ('هل يمكنني تنزيل العرض؟', 'نعم. يُنزَّل العرض نفسه ملفَّ PowerPoint بقالب أبيض بسيط، مع رسوم بيانية أصلية قابلة للتعديل وأرقام للشرائح.'),
            ('هل لكل شخص عرضه الخاص؟', 'نعم. يُحفظ عرضك لك ويفتح كما تركته. نزّل ملف PowerPoint لمشاركته.'),
        ],
        'platform-meetings': [
            ('من يستطيع قراءة المحاضر وتعديلها؟', 'كل من يستطيع فتح العقار. ولا يحذف السجل إلا من كتبه أو مستخدم بدور مالك أو مسؤول.'),
            ('هل يمكن إسناد إجراء إلى شخص بلا حساب؟', 'نعم. اكتب اسمه بوصفه المسؤول. تصل الإشعارات إلى من لديهم حساب.'),
            ('كيف تعمل التذكيرات؟', 'فحص يومي يرسل إشعارًا داخل المنصة قبل الموعد النهائي بيوم، وفي يومه، ومرة واحدة عند التأخر.'),
        ],
        'platform-strategy': [
            ('هل يُقاس التقدّم مقابل أرقامنا تلقائيًا؟', 'لا. يحدد الفريق الحالة ونسبة التقدّم، ويكتب الهدف بكلماته.'),
            ('هل نرى استراتيجيات كل الفنادق معًا؟', 'نعم. عند اختيار محفظة أو مجموعة، تعرض القائمة استراتيجيات كل فندق مع عمود للعقار.'),
            ('كيف ترتبط الاستراتيجيات بالاجتماعات؟', 'هي في المكان نفسه مع المحاضر والأنشطة، وتحمل وسوم الشرائح والقنوات والحسابات نفسها.'),
        ],
        'platform-insights': [
            ('من أين تأتي التنبيهات والتوصيات؟', 'من بياناتك أنت. بعد كل تحميل يومي، يطرح ROInsight ثلاثة عشر سؤالًا على حجوزاتك ووتيرتها وشرائحك وتوقعاتك وميزانيتك، ويعرض ما يجده مرتّبًا من الأعلى أثرًا.'),
            ('هل هذا هو نفسه وكيل الذكاء الاصطناعي؟', 'لا. التنبيهات والتوصيات تأتي من قواعد ثابتة تعمل بعد كل تحميل يومي، لذا ترى دائمًا سبب ظهور كل ملاحظة. أما وكيل الذكاء الاصطناعي فيجيب عن الأسئلة التي تكتبها، ويمكنه قراءة هذه الملاحظات نيابةً عنك. [تعرّف على وكيل الذكاء الاصطناعي](/ar/ai/).'),
            ('هل يمكننا التعامل مع ملاحظة وإغلاقها؟', 'نعم. علّم الملاحظة كمنجزة أو تجاهلها. وإذا عاد الوضع نفسه في يوم لاحق، فإنه يُعرف بوصفه الملاحظة نفسها.'),
        ],
        'home': [
            ('هل تعملون مع نظام إدارة الفندق لدينا؟', 'نعم. يعمل ROInsight مع أي نظام إدارة فنادق (PMS) يمكنه إرسال تصدير يومي، بما في ذلك Oracle OPERA V5 وOPERA Cloud. أخبرنا بنظامك وسنؤكد ذلك في المكالمة.'),
            ('كم يستغرق الربط؟', 'يومًا واحدًا. نجهّز التصدير اليومي مع فريقك ونحمّل أول ملف في اليوم نفسه، وتفتح تقاريرك في اليوم التالي.'),
            ('هل تجمعون بيانات شخصية عن النزلاء؟', 'لا. لا أسماء ولا بريد إلكتروني ولا أرقام هواتف ولا عناوين ولا بيانات بطاقات. [اطّلع على ما نجمعه بالضبط](/ar/data-we-collect/).'),
            ('هل هو للفنادق فقط؟', 'لا. المطاعم ومنافذ الأطعمة والمشروبات تعمل أيضًا، وحدها أو إلى جانب بيانات الفندق.'),
            ('ماذا لو لم يناسبنا؟', 'كل خطة تأتي مع ضمان استرداد المال خلال 30 يومًا.'),
        ],
        'integrations': [
            ('ما أنظمة إدارة الفنادق المدعومة؟', 'أي نظام PMS يمكنه إرسال تصدير يومي، بما في ذلك Oracle OPERA V5 وOPERA Cloud.'),
            ('هل هو يوم واحد فعلًا؟', 'نعم. نجهّز التصدير ونحمّل أول ملف في اليوم الأول، وتفتح التقارير في اليوم الثاني. ويمكن تحميل البيانات السابقة لاحقًا.'),
            ('هل تثبّتون أي شيء على خوادمنا؟', 'لا. نقرأ التصدير فقط. لا يُثبَّت شيء ولا يُكتب أي شيء.'),
        ],
        'pricing': [
            ('ما الخطط المتاحة؟', 'Starter وEssentials وEnterprise. هي نقطة بداية: أضف أي مجال تقارير أو مصدر بيانات إلى أي خطة.'),
            ('كيف يعمل ضمان استرداد المال؟', 'إذا لم تكن راضيًا خلال أول 30 يومًا، أخبرنا وتستعيد أموالك.'),
            ('هل نحن مقيّدون بخطة؟', 'لا. أضف مجالات التقارير أو أزلها حسب احتياجك.'),
            ('كيف يُحتسب السعر؟', 'لخطتَي Starter وEssentials سعر محدد. أما Enterprise فيُسعَّر حسب العقارات ومصادر البيانات ومجالات التقارير التي تحتاجها.'),
        ],
        'data': [
            ('هل تجمعون بيانات شخصية عن النزلاء؟', 'لا أسماء ولا بريد إلكتروني ولا أرقام هواتف ولا عناوين ولا أرقام جوازات ولا بيانات بطاقات ولا تواريخ ميلاد. يظهر النزلاء كأرقام ملفات داخلية فقط.'),
            ('لماذا تحتاجون الدولة والجنسية؟', 'لتقارير الأسواق المصدّرة ومزيج الأعمال. ولا تُربط أبدًا باسم.'),
            ('من يملك البيانات؟', 'أنتم. لا تُباع ولا تُشارك أبدًا.'),
        ],
        'security': [
            ('هل تتصلون بقاعدة بيانات نظام إدارة الفندق لدينا؟', 'لا. نقرأ فقط الملف الذي يصدّره نظامكم إلى مجلد SFTP آمن.'),
            ('من يمكنه رؤية فنادقنا؟', 'المستخدمون الذين تمنحونهم الصلاحية فقط، وللفنادق التي تختارونها.'),
        ],
        'careers': [
            ('هل يمكنني التقديم إن لم تناسبني أي وظيفة؟', 'نعم. أرسل طلبًا مفتوحًا من صفحة الوظائف وأخبرنا بما تودّ العمل عليه.'),
            ('ما ملفات السيرة الذاتية التي يمكنني رفعها؟', 'PDF أو Word \u200f(.doc و\u200e.docx)، بحجم أقصاه 5 ميغابايت.'),
            ('من يمكنه الاطلاع على سيرتي الذاتية؟', 'فقط المسؤولون عن التوظيف في ROInsight. تُحفظ بشكل خاص ولا تُنشر على الموقع أبدًا.'),
        ],
        'demo': [
            ('ماذا يحدث في العرض؟', 'مكالمة مدتها 30 دقيقة: لوحة المتابعة والتقارير ببيانات تجريبية، ثم أسئلتكم.'),
            ('هل هناك أي التزام؟', 'لا. وإذا لم يكن مناسبًا لكم فسنخبركم بذلك.'),
        ],
    },
    'fr': {
        'home': [
            ('Fonctionnez-vous avec notre PMS ?', 'Oui. ROInsight fonctionne avec tout PMS hôtelier capable d\'envoyer un export quotidien, y compris Oracle OPERA V5 et OPERA Cloud. Dites-nous lequel vous utilisez, nous confirmerons pendant l\'appel.'),
            ('Combien de temps pour se connecter ?', 'Une journée. Nous mettons en place l\'export avec votre équipe le matin, chargeons le premier fichier l\'après-midi, et vos rapports s\'ouvrent le lendemain matin.'),
            ('Collectez-vous des données personnelles des clients ?', 'Non. Aucun nom, e-mail, téléphone, adresse ni donnée de carte. [Voir exactement ce que nous collectons](/fr/data-we-collect/).'),
            ('Est-ce uniquement pour les hôtels ?', 'Non. Les restaurants et points de vente F&B fonctionnent aussi, seuls ou avec vos données hôtelières.'),
            ('Et si ce n\'est pas fait pour nous ?', 'Chaque formule est accompagnée d\'une garantie satisfait ou remboursé de 30 jours.'),
        ],
        'integrations': [
            ('Quels PMS prenez-vous en charge ?', 'Tout PMS hôtelier capable d\'envoyer un export quotidien, y compris Oracle OPERA V5 et OPERA Cloud.'),
            ('Une journée, vraiment ?', 'Oui. L\'export le matin, le premier fichier l\'après-midi, les rapports le lendemain matin. L\'historique peut suivre ensuite.'),
            ('Installez-vous quelque chose chez nous ?', 'Non. Nous lisons l\'export. Rien n\'est installé et rien n\'est écrit.'),
        ],
        'pricing': [
            ('Quelles formules proposez-vous ?', 'Starter, Essentials et Enterprise. C\'est un point de départ : ajoutez tout domaine de rapports ou flux de données à n\'importe quelle formule.'),
            ('Comment fonctionne la garantie ?', 'Si vous n\'êtes pas satisfait pendant les 30 premiers jours, dites-le-nous et vous êtes remboursé.'),
            ('Sommes-nous bloqués dans une formule ?', 'Non. Ajoutez ou retirez des domaines de rapports selon vos besoins.'),
            ('Comment le prix est-il calculé ?', 'Starter et Essentials ont un prix fixe. Enterprise fait l\'objet d\'un devis selon les établissements, les flux de données et les domaines de rapports dont vous avez besoin.'),
        ],
        'data': [
            ('Collectez-vous des données personnelles des clients ?', 'Aucun nom, e-mail, téléphone, adresse, numéro de passeport, donnée de carte ni date de naissance. Les clients n\'apparaissent que sous forme de numéros de profil internes.'),
            ('Pourquoi le pays et la nationalité ?', 'Pour les rapports de marchés émetteurs et de mix. Ils ne sont jamais liés à un nom.'),
            ('À qui appartiennent les données ?', 'À vous. Elles ne sont jamais vendues ni partagées.'),
        ],
        'security': [
            ('Vous connectez-vous à la base de notre PMS ?', 'Non. Nous lisons uniquement le fichier que votre PMS exporte vers un dossier SFTP sécurisé.'),
            ('Qui peut voir nos établissements ?', 'Uniquement les utilisateurs que vous autorisez, pour les établissements choisis.'),
        ],
        'careers': [
            ('Puis-je postuler si aucun poste ne me correspond ?', 'Oui. Envoyez une candidature spontanée depuis la page carrières et dites-nous sur quoi vous aimeriez travailler.'),
            ('Quels fichiers de CV puis-je envoyer ?', "PDF ou Word (.doc, .docx), jusqu'à 5 Mo."),
            ('Qui peut voir mon CV ?', "Seules les personnes chargées du recrutement chez ROInsight. Il est stocké en privé et n'est jamais publié sur le site."),
        ],
        'demo': [
            ('Que se passe-t-il pendant la démo ?', 'Un appel de 30 minutes : tableau de bord et rapports sur des données d\'exemple, puis vos questions.'),
            ('Y a-t-il un engagement ?', 'Aucun. Si ce n\'est pas adapté, nous vous le dirons.'),
        ],
    },
}

PLANS = [
    {'slug': 'starter', 'order': 10, 'name': 'Starter', 'tagline': 'For a single property getting started.',
     'name_ar': 'Starter', 'tagline_ar': 'لعقار واحد يبدأ رحلته.', 
     'tagline_fr': 'Pour un établissement qui démarre.',
     'features': 'Performance dashboard\nExecutive overview and booking pace reports\nDaily refresh from your PMS\nStandard code mappings\nData health monitoring',
     'features_ar': 'لوحة متابعة الأداء\nتقارير النظرة التنفيذية ووتيرة الحجوزات\nتحديث يومي من نظام إدارة الفندق\nربط الرموز الموحّدة\nمراقبة سلامة البيانات',
     'features_fr': 'Tableau de bord de performance\nRapports de synthèse et de rythme de réservation\nMise à jour quotidienne depuis votre PMS\nMapping des codes standard\nSuivi de la qualité des données'},
    {'slug': 'essentials', 'order': 20, 'highlighted': True, 'name': 'Essentials', 'tagline': 'For hotels and small groups who want the full picture.',
     'tagline_ar': 'للفنادق والمجموعات الصغيرة التي تريد الصورة الكاملة.', 
     'tagline_fr': 'Pour les hôtels et petits groupes qui veulent une vue complète.',
     'features': 'Everything in Starter\nAI and machine learning forecast\nBudget and forecast versions\nAll report areas that run on PMS data\nPortfolio and cluster comparison',
     'features_ar': 'كل ما في Starter\nتوقّعات بالذكاء الاصطناعي والتعلّم الآلي\nالميزانية ونسخ التوقّعات\nكل مجالات التقارير المعتمدة على بيانات نظام إدارة الفندق\nمقارنة المحافظ والمجموعات',
     'features_fr': 'Tout Starter\nPrévisions par IA et machine learning\nBudget et versions de prévision\nTous les domaines de rapports basés sur le PMS\nComparaison de portefeuilles et de clusters'},
    {'slug': 'enterprise', 'order': 30, 'pricing': 'quote', 'name': 'Enterprise', 'tagline': 'For groups, owners and multi-brand portfolios.',
     'price_note': 'Talk to us', 'tagline_ar': 'للمجموعات والملاك والمحافظ متعددة العلامات.', 'price_note_ar': 'تواصل معنا',
     'tagline_fr': 'Pour les groupes, propriétaires et portefeuilles multi-marques.', 'price_note_fr': 'Parlons-en',
     'features': 'Everything in Essentials\nExtra data feeds: POS, finance, payroll, benchmark\nCustom report groups\nOwner and asset reporting\nOnboarding with your team',
     'features_ar': 'كل ما في Essentials\nمصادر بيانات إضافية: نقاط البيع، المالية، الرواتب، المقارنة المعيارية\nمجموعات تقارير مخصّصة\nتقارير الملاك والأصول\nإعداد مع فريقك',
     'features_fr': 'Tout Essentials\nFlux supplémentaires : POS, finance, paie, benchmark\nGroupes de rapports sur mesure\nReporting propriétaires et actifs\nMise en route avec votre équipe'},
]
