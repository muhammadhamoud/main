from django.db import migrations

# New FAQ on the AI page: customer data does not train the AI. seed_site only fills pages that have
# no FAQs, so databases already seeded get the row here (first on the page), once per language.
ROWS = [
    ('en', 'Is our data used to train the AI?',
     "No. Your data is used to answer your question and nothing else. It does not train the AI model, ours or anyone else's."),
    ('ar', 'هل تُستخدم بياناتنا لتدريب الذكاء الاصطناعي؟',
     'لا. تُستخدم بياناتك للإجابة عن سؤالك فقط، ولا تُستخدم في تدريب أي نموذج ذكاء اصطناعي، لا نموذجنا ولا غيره.'),
]


def forward(apps, schema_editor):
    Faq = apps.get_model('web', 'Faq')
    for lang, q, a in ROWS:
        page = Faq.objects.filter(page='ai', language=lang)
        if page.exists() and not page.filter(question=q).exists():
            Faq.objects.create(page='ai', language=lang, question=q, answer=a, order=0)


def backward(apps, schema_editor):
    Faq = apps.get_model('web', 'Faq')
    for lang, q, a in ROWS:
        Faq.objects.filter(page='ai', language=lang, question=q, answer=a).delete()


class Migration(migrations.Migration):
    dependencies = [('web', '0019_faq_ai_agent_wording')]
    operations = [migrations.RunPython(forward, backward)]
