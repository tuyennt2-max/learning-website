import re

from django.db import migrations, models


def convert(apps, schema_editor):
    rooms = apps.get_model("classes", "Classroom").objects.using(schema_editor.connection.alias)
    for room in rooms.exclude(schedule="").iterator():
        match = re.fullmatch(r"Thứ ([2-7](?:, (?:[2-7]|CN))*) · ((?:[01]\d|2[0-3]):[0-5]\d)", room.schedule.strip())
        if match:
            room.slots = [
                {"day": "6" if day == "CN" else str(int(day) - 2), "time": match[2]}
                for day in match[1].split(", ")
            ]
            room.save(update_fields=["slots"])


class Migration(migrations.Migration):
    dependencies = [("classes", "0001_initial")]
    operations = [
        migrations.AddField(model_name="classroom", name="slots",
                            field=models.JSONField(blank=True, default=list)),
        migrations.RunPython(convert, migrations.RunPython.noop),
    ]
