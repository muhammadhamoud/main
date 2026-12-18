from django.db import migrations

# "Claude" and "AI assistant" are now "AI Agent" on the site (the model is not named). Only FAQ rows that still hold
# the seeded text change; a FAQ edited in the admin is left alone.
CHANGES = [
    ('ai', 'en', 'Which AI model answers the questions?', "Claude, made by Anthropic. ROInsight sends it your question and the figures it asks for, through Anthropic's API.", 'Does the AI Agent connect to our database?', 'No. It can only ask ROInsight for figures through five tools: performance, breakdowns, on the books, recommendations and charts. It cannot write database queries of its own.'),
    ('ai', 'en', "Can the AI see hotels I don't have access to?", 'No. Claude can only ask the platform for figures, and the platform checks every request against the properties you may open before any query runs. Your conversations are visible to you only.', "Can the AI see hotels I don't have access to?", 'No. The AI Agent can only ask the platform for figures, and the platform checks every request against the properties you may open before any query runs. Your conversations are visible to you only.'),
    ('ai', 'en', 'Are the daily recommendations made by AI?', 'No. They come from 13 fixed rules with set thresholds, so you can see exactly why each one appeared. The AI assistant can read them for you when you ask.', 'Are the daily recommendations made by AI?', 'No. They come from 13 fixed rules with set thresholds, so you can see exactly why each one appeared. The AI Agent can read them for you when you ask.'),
    ('platform-insights', 'en', 'Is this the same as the AI assistant?', 'No. Alerts and recommendations come from fixed rules that run after each daily load, so you can always see why a finding appeared. The AI assistant answers questions you type, and can read these findings for you. [See the AI assistant](/ai/).', 'Is this the same as the AI Agent?', 'No. Alerts and recommendations come from fixed rules that run after each daily load, so you can always see why a finding appeared. The AI Agent answers questions you type, and can read these findings for you. [See the AI Agent](/ai/).'),
    ('ai', 'ar', 'أي نموذج ذكاء اصطناعي يجيب عن الأسئلة؟', 'Claude من شركة Anthropic. يرسل ROInsight سؤالك والأرقام التي يطلبها النموذج عبر واجهة Anthropic البرمجية.', 'هل يتصل وكيل الذكاء الاصطناعي بقاعدة بياناتنا؟', 'لا. لا يستطيع إلا أن يطلب الأرقام من ROInsight عبر خمس أدوات: الأداء، والتقسيمات، والحجوزات المؤكدة، والتوصيات، والرسوم البيانية. ولا يستطيع كتابة استعلامات قاعدة بيانات من عنده.'),
    ('ai', 'ar', 'هل يرى الذكاء الاصطناعي فنادق لا أملك صلاحية عليها؟', 'لا. لا يستطيع Claude إلا أن يطلب الأرقام من المنصة، والمنصة تتحقق من كل طلب مقابل العقارات المسموح لك بفتحها قبل تشغيل أي استعلام. ومحادثاتك لا يراها أحد غيرك.', 'هل يرى الذكاء الاصطناعي فنادق لا أملك صلاحية عليها؟', 'لا. لا يستطيع وكيل الذكاء الاصطناعي إلا أن يطلب الأرقام من المنصة، والمنصة تتحقق من كل طلب مقابل العقارات المسموح لك بفتحها قبل تشغيل أي استعلام. ومحادثاتك لا يراها أحد غيرك.'),
    ('ai', 'ar', 'هل التوصيات اليومية من صنع الذكاء الاصطناعي؟', 'لا. هي نتاج 13 قاعدة ثابتة بحدود محددة، فترى بالضبط سبب ظهور كل واحدة. ويستطيع المساعد الذكي قراءتها لك عندما تسأل.', 'هل التوصيات اليومية من صنع الذكاء الاصطناعي؟', 'لا. هي نتاج 13 قاعدة ثابتة بحدود محددة، فترى بالضبط سبب ظهور كل واحدة. ويستطيع وكيل الذكاء الاصطناعي قراءتها لك عندما تسأل.'),
    ('platform-insights', 'ar', 'هل هذا هو نفسه المساعد الذكي؟', 'لا. التنبيهات والتوصيات تأتي من قواعد ثابتة تعمل بعد كل تحميل يومي، لذا ترى دائمًا سبب ظهور كل ملاحظة. أما المساعد الذكي فيجيب عن الأسئلة التي تكتبها، ويمكنه قراءة هذه الملاحظات نيابةً عنك. [تعرّف على المساعد الذكي](/ar/ai/).', 'هل هذا هو نفسه وكيل الذكاء الاصطناعي؟', 'لا. التنبيهات والتوصيات تأتي من قواعد ثابتة تعمل بعد كل تحميل يومي، لذا ترى دائمًا سبب ظهور كل ملاحظة. أما وكيل الذكاء الاصطناعي فيجيب عن الأسئلة التي تكتبها، ويمكنه قراءة هذه الملاحظات نيابةً عنك. [تعرّف على وكيل الذكاء الاصطناعي](/ar/ai/).'),
]


def forward(apps, schema_editor):
    Faq = apps.get_model('web', 'Faq')
    for page, lang, old_q, old_a, new_q, new_a in CHANGES:
        Faq.objects.filter(page=page, language=lang, question=old_q, answer=old_a).update(question=new_q, answer=new_a)


def backward(apps, schema_editor):
    Faq = apps.get_model('web', 'Faq')
    for page, lang, old_q, old_a, new_q, new_a in CHANGES:
        Faq.objects.filter(page=page, language=lang, question=new_q, answer=new_a).update(question=old_q, answer=old_a)


class Migration(migrations.Migration):
    dependencies = [('web', '0018_faq_ai_assistant_live')]
    operations = [migrations.RunPython(forward, backward)]
