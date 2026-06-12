from django.contrib import admin
from .models import Patient, MedicalRecord, AuditLog

admin.site.register(Patient)
admin.site.register(MedicalRecord)


# (дори админът не трябва да може да трие логовете - базово правило за сигурност!)
@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'user', 'ip_address', 'endpoint', 'method', 'status_code')
    list_filter = ('method', 'status_code')
    search_fields = ('user__username', 'ip_address', 'endpoint')
    readonly_fields = ('user', 'ip_address', 'endpoint', 'method', 'timestamp', 'status_code')

    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False
    def has_change_permission(self, request, obj=None):
        return False