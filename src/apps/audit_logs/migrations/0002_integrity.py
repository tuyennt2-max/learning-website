from django.db import migrations


def trigger(table, function, timing):
    return migrations.RunSQL(
        f"CREATE TRIGGER {function} {timing} ON {table} FOR EACH ROW EXECUTE FUNCTION {function}()",
        f"DROP TRIGGER {function} ON {table}",
    )


class Migration(migrations.Migration):
    dependencies = [
        (app, "0001_initial") for app in
        ("audit_logs", "grades", "attendance", "payments", "feedback", "lectures")
    ]
    operations = [
        migrations.RunSQL("""
            CREATE FUNCTION record_change() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                INSERT INTO audit_logs_auditlog
                    (actor_id, action, table_name, record_id, before, after, created_at)
                VALUES (NULLIF(current_setting('learning.actor_id', true), '')::bigint,
                    TG_OP, TG_TABLE_NAME, COALESCE(NEW.id, OLD.id),
                    to_jsonb(OLD), to_jsonb(NEW), statement_timestamp());
                RETURN NULL;
            END;
            $$;
        """, "DROP FUNCTION record_change()"),
        *[trigger(table, "record_change", "AFTER INSERT OR UPDATE OR DELETE")
          for table in ("grades_grade", "attendance_attendance", "payments_payment",
                        "payments_tuitionperiod")],
        migrations.RunSQL("""
            CREATE FUNCTION verify_classroom() RETURNS trigger LANGUAGE plpgsql AS $$
            DECLARE
                lesson_id bigint;
            BEGIN
                IF NEW.enrollment_id IS NULL THEN RETURN NEW; END IF;
                IF TG_TABLE_NAME = 'lectures_watchprogress' THEN
                    SELECT session_id INTO lesson_id FROM lectures_lecture WHERE id = NEW.lecture_id;
                ELSE
                    lesson_id := NEW.session_id;
                END IF;
                IF NOT EXISTS (
                    SELECT 1 FROM class_sessions_lessonsession s
                    JOIN enrollments_enrollment e ON e.classroom_id = s.classroom_id
                    WHERE s.id = lesson_id AND e.id = NEW.enrollment_id
                ) THEN
                    RAISE EXCEPTION 'Enrollment and lesson must belong to the same class'
                        USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
        """, "DROP FUNCTION verify_classroom()"),
        *[trigger(table, "verify_classroom", "BEFORE INSERT OR UPDATE")
          for table in ("grades_grade", "attendance_attendance", "feedback_feedback",
                        "lectures_watchprogress")],
        migrations.RunSQL("""
            CREATE FUNCTION preserve_owner() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF (to_jsonb(OLD)->TG_ARGV[0]) IS DISTINCT FROM (to_jsonb(NEW)->TG_ARGV[0]) THEN
                    RAISE EXCEPTION 'Cannot reassign %', TG_ARGV[0] USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
        """, "DROP FUNCTION preserve_owner()"),
        *[migrations.RunSQL(
            f"CREATE TRIGGER preserve_{field} BEFORE UPDATE OF {field} ON {table} "
            f"FOR EACH ROW EXECUTE FUNCTION preserve_owner('{field}')",
            f"DROP TRIGGER preserve_{field} ON {table}",
        ) for table, field in (
            ("class_sessions_lessonsession", "classroom_id"),
            ("enrollments_enrollment", "classroom_id"),
            ("enrollments_enrollment", "student_id"),
            ("lectures_lecture", "session_id"),
        )],
    ]
