"""Add read flag to SupplierEvaluation

Auto-created migration by assistant.
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('stock_dashboard', '0006_supplier_address_supplier_contact_person_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='supplierevaluation',
            name='read',
            field=models.BooleanField(default=False),
        ),
    ]
