from django.db import models
from django.contrib.auth.models import User


class Patient(models.Model):
    first_name = models.CharField(max_length=50, verbose_name="Име")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    egn = models.CharField(max_length=10, unique=True, verbose_name="ЕГН")
    date_of_birth = models.DateField(verbose_name="Дата на раждане")

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.egn})"


class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='records', verbose_name="Пациент")
    # Тук правим връзка с лекаря (потребителя), създал картона
    doctor = models.ForeignKey(User, on_delete=models.RESTRICT, verbose_name="Лекуващ лекар")
    diagnosis = models.CharField(max_length=200, verbose_name="Диагноза")
    treatment_notes = models.TextField(verbose_name="Бележки по лечението")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Създаден на")


    is_confidential = models.BooleanField(default=True, verbose_name="Строго конфиденциално")

    def __str__(self):
        return f"Картон: {self.patient.last_name} - {self.diagnosis}"

class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Потребител")
    ip_address = models.GenericIPAddressField(verbose_name="IP Адрес", null=True, blank=True)
    endpoint = models.CharField(max_length=255, verbose_name="Достъпен URL")
    method = models.CharField(max_length=10, verbose_name="HTTP Метод (GET/POST)")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Време на заявката")
    status_code = models.IntegerField(verbose_name="HTTP Статус код", null=True, blank=True)

    class Meta:
        verbose_name = "Одит лог"
        verbose_name_plural = "Одит логове"
        ordering = ['-timestamp']

    def __str__(self):
        user_display = self.user.username if self.user else "Анонимен"
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')} | {user_display} | {self.endpoint}"