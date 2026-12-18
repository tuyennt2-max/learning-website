from datetime import date, datetime, time, timedelta

from django.utils import timezone

from apps.attendance.history import recent_months
from apps.sessions.models import LessonSession


def arrange_day(events):
    """Use separate lanes for simultaneously scheduled lessons."""
    group = []
    ends = []
    total = 0
    for event in events:
        if ends and max(ends) <= event.start_minute:
            for member in group:
                member.lanes = len(ends)
            group, ends = [], []
        lane = next((i for i, end in enumerate(ends) if end <= event.start_minute), len(ends))
        if lane == len(ends):
            ends.append(0)
        ends[lane] = event.start_minute + max(event.minutes, 1)
        event.lane = lane
        group.append(event)
        total += event.minutes
    for member in group:
        member.lanes = len(ends)
    if any(not event.minutes for event in events):
        return "Chưa đủ giờ"
    hours, minutes = divmod(total, 60)
    return " ".join(part for part in (f"{hours} giờ" if hours else "", f"{minutes} phút" if minutes else "") if part)


def calendar_week(classes, today, offset):
    earliest = min(recent_months().values())
    min_offset = ((earliest.date() - today).days + today.weekday()) // 7
    offset = max(offset, min_offset)
    monday = today - timedelta(days=today.weekday()) + timedelta(weeks=offset)
    sunday = monday + timedelta(days=6)
    now = timezone.now()
    lessons = LessonSession.objects.filter(classroom__in=classes, starts_at__gte=earliest).select_related("classroom")
    weekly = lessons.filter(starts_at__date__range=(monday, sunday))
    events = {(s.classroom_id, s.starts_at): s for s in weekly}
    upcoming = lessons.filter(starts_at__gte=now).order_by("starts_at", "pk").first()
    for room in classes:
        for slot in room.slots:
            day = slot["day"]
            hour = time.fromisoformat(slot["time"])
            if len(day) == 1:
                weekday = int(day)
                target = monday + timedelta(days=weekday)
                next_day = today + timedelta(days=(weekday - today.weekday()) % 7)
                if next_day == today and hour < timezone.localtime(now).time():
                    next_day += timedelta(days=7)
            else:
                target = next_day = date.fromisoformat(day)
            start = timezone.make_aware(datetime.combine(next_day, hour))
            if start >= now and (upcoming is None or start < upcoming.starts_at):
                upcoming = LessonSession(classroom=room, starts_at=start)
            if upcoming and upcoming.classroom_id == room.pk and upcoming.starts_at == start:
                upcoming.end_time = slot.get("end")
            if max(monday, earliest.date()) <= target <= sunday:
                stamp = timezone.make_aware(datetime.combine(target, hour))
                event = events.setdefault((room.pk, stamp), LessonSession(classroom=room, starts_at=stamp))
                event.end_time = slot.get("end")

    sessions = sorted(events.values(), key=lambda s: (s.starts_at, s.classroom_id))
    first, last = 8, 21
    for event in sessions:
        local = timezone.localtime(event.starts_at)
        event.start_minute = local.hour * 60 + local.minute
        event.minutes = 0
        if getattr(event, "end_time", None):
            end = time.fromisoformat(event.end_time)
            event.minutes = end.hour * 60 + end.minute - event.start_minute
        first = min(first, local.hour)
        last = max(last, (event.start_minute + max(event.minutes, 1) + 59) // 60)
    for event in sessions:
        event.top = event.start_minute - first * 60

    week = []
    for i, label in enumerate(("Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "CN")):
        day = monday + timedelta(days=i)
        daily = [s for s in sessions if timezone.localdate(s.starts_at) == day]
        week.append((label, day, daily, arrange_day(daily)))
    return dict(min_offset=min_offset, week=week, monday=monday, sunday=sunday, offset=offset,
                hours=[f"{hour:02d}:00" for hour in range(first, last + 1)],
                hour_count=last - first, sessions=sessions, upcoming=upcoming)
