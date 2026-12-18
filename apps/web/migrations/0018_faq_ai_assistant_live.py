from django.db import migrations

# The insights page FAQ said AI Insights was "in development". It is built now (the AI assistant, /ai/).
# Only rows that still hold the seeded text change; a FAQ edited in the admin is left alone.
CHANGES = [
    ('platform-insights', 'en',
     ('Is this the same as AI Insights?',
      'No. Alerts and recommendations work today. AI Insights, which summarises a period in plain words and answers questions you type, is in development.'),
     ('Is this the same as the AI assistant?',
      'No. Alerts and recommendations come from fixed rules that run after each daily load, so you can always see why a finding appeared. The AI assistant answers questions you type, and can read these findings for you. [See the AI assistant](/ai/).')),
    ('platform-insights', 'ar',
     ('هل هذا هو نفسه AI Insights؟',
      'لا. التنبيهات والتوصيات تعمل اليوم. أما AI Insights، الذي يلخّص الفترة بكلمات بسيطة ويجيب عن الأسئلة التي تكتبها، فهو قيد التطوير.'),
     ('هل هذا هو نفسه المساعد الذكي؟',
      'لا. التنبيهات والتوصيات تأتي من قواعد ثابتة تعمل بعد كل تحميل يومي، لذا ترى دائمًا سبب ظهور كل ملاحظة. أما المساعد الذكي فيجيب عن الأسئلة التي تكتبها، ويمكنه قراءة هذه الملاحظات نيابةً عنك. [تعرّف على المساعد الذكي](/ar/ai/).')),
]


def forward(apps, schema_editor):
    Faq = apps.get_model('web', 'Faq')
    for page, lang, (old_q, old_a), (new_q, new_a) in CHANGES:
        Faq.objects.filter(page=page, language=lang, question=old_q, answer=old_a).update(question=new_q, answer=new_a)


def backward(apps, schema_editor):
    Faq = apps.get_model('web', 'Faq')
    for page, lang, (old_q, old_a), (new_q, new_a) in CHANGES:
        Faq.objects.filter(page=page, language=lang, question=new_q, answer=new_a).update(question=old_q, answer=old_a)


class Migration(migrations.Migration):
    dependencies = [('web', '0017_faq_ai_and_new_features')]
    operations = [migrations.RunPython(forward, backward)]
