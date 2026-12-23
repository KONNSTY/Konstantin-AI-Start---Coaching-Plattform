from django.contrib import admin

from .models import ContractNotice, LessonRequest


@admin.register(LessonRequest)
class LessonRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "course", "hours", "language")
    list_filter = ("course", "language")
    readonly_fields = ("created_at",)


@admin.register(ContractNotice)
class ContractNoticeAdmin(admin.ModelAdmin):
    list_display = ("reference", "kind", "created_at", "confirmation_sent_at")
    list_filter = ("kind", "termination_type")
    readonly_fields = tuple(field.name for field in ContractNotice._meta.fields)

    def has_add_permission(self, request):
        return False
