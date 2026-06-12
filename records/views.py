from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import MedicalRecord, AuditLog


def home(request):
    return render(request, 'records/home.html')


@login_required(login_url='two_factor:login')
def doctor_dashboard(request):

    my_records = MedicalRecord.objects.filter(doctor=request.user)

    current_hour = timezone.localtime().hour

    is_working_hours = 8 <= current_hour < 17

    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
    is_mobile = 'mobile' in user_agent or 'android' in user_agent or 'iphone' in user_agent

    processed_records = []
    for record in my_records:

        if record.is_confidential and (not is_working_hours or is_mobile):


            if is_mobile:
                reason = "Достъпът от мобилни устройства е забранен."
            else:
                reason = "Достъпът е блокиран извън работно време."


            processed_records.append({
                'patient_name': "СКРИТ (ABAC Политика за сигурност)",
                'diagnosis': reason,
                'treatment_notes': "Политика на нулево доверие: Изисква се сигурна работна станция.",
                'is_confidential': True,
                'blocked': True
            })


            AuditLog.objects.create(
                user=request.user,
                ip_address=request.META.get('REMOTE_ADDR'),
                endpoint=f"Опит за четене на конф. картон #{record.id}",
                method="BLOCKED",
                status_code=403
            )
        else:

            processed_records.append({
                'patient_name': f"{record.patient.first_name} {record.patient.last_name} (ЕГН: {record.patient.egn})",
                'diagnosis': record.diagnosis,
                'treatment_notes': record.treatment_notes,
                'is_confidential': record.is_confidential,
                'blocked': False
            })

    context = {
        'records': processed_records,
        'doctor_name': request.user.username,
        'is_working_hours': is_working_hours,
        'is_mobile': is_mobile  # Подаваме го към шаблона
    }
    return render(request, 'records/dashboard.html', context)