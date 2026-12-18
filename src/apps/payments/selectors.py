from django.db.models import F
from django.utils import timezone

from .models import TuitionPeriod


def has_paid_access(enrollment, day=None):
    day = day or timezone.localdate()
    return TuitionPeriod.objects.filter(
        enrollment=enrollment, enrollment__status="active",
        enrollment__classroom__is_active=True,
        starts_on__lte=day, ends_on__gte=day,
        payment__status="confirmed", payment__amount=F("amount"),
    ).exists()
