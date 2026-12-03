from datetime import date

from django.db import migrations


def _resequence_model(apps, model_name, field_name, category):
    model = apps.get_model("students", model_name)
    records = list(model.objects.order_by("pk").values_list("pk", field_name))
    reserved_ids = {identifier for _, identifier in records if identifier}
    temporary_ids = {}
    temporary_number = 1

    for pk, _ in records:
        while f"TMP-{temporary_number}" in reserved_ids:
            temporary_number += 1
        temporary_id = f"TMP-{temporary_number}"
        temporary_number += 1
        reserved_ids.add(temporary_id)
        temporary_ids[pk] = temporary_id

    for pk, temporary_id in temporary_ids.items():
        model.objects.filter(pk=pk).update(**{field_name: temporary_id})

    prefix = f"{date.today():%y}-{category}-"
    for sequence, (pk, _) in enumerate(records, start=1):
        identifier = f"{prefix}{sequence:04d}"
        model.objects.filter(pk=pk).update(**{field_name: identifier})


def resequence_record_ids(apps, schema_editor):
    _resequence_model(apps, "Student", "student_id", "SC")
    _resequence_model(apps, "Teacher", "teacher_id", "TC")


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0002_teacher_student_email_student_middle_name_and_more"),
    ]

    operations = [
        migrations.RunPython(resequence_record_ids, migrations.RunPython.noop),
    ]