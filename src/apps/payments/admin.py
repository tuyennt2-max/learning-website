from django.contrib import admin
from core.admin import BrowseAdmin
from .models import TuitionPeriod, Payment


@admin.register(TuitionPeriod)
class TuitionPeriodAdmin(BrowseAdmin):
    label = "Kỳ học phí"
    list_display = ["id","enrollment__student__full_name","enrollment__classroom__name","starts_on","ends_on","due_on","amount"]
    search_fields = ["enrollment__student__full_name","enrollment__classroom__name"]
    list_filter = ["due_on"]
    list_select_related = ["enrollment__student","enrollment__classroom"]


@admin.register(Payment)
class PaymentAdmin(BrowseAdmin):
    label = "Thanh toán"
    list_display = ["id","period__enrollment__student__full_name","period__enrollment__classroom__name","amount","status","method","created_at"]
    search_fields = ["period__enrollment__student__full_name","reference"]
    list_filter = ["status","method"]
    list_select_related = ["period__enrollment__student","period__enrollment__classroom"]

