from django.shortcuts import render, redirect



def landing_page(request):
    return render(request, 'call_app/landing.html')

def register_patient(request):
    if request.method == 'POST':
        data = request.POST
        if data.get('password') == data.get('confirm_password'):
            # simple error handling omitted for brevity, ensure username is unique
            if not User.objects.filter(username=data.get('username')).exists():
                user = User.objects.create_user(
                    username=data.get('username'),
                    password=data.get('password'),
                    first_name=data.get('first_name', ''),
                    last_name=data.get('last_name', '')
                )
                Patient.objects.create(
                    user=user,
                    phone=data.get('phone', ''),
                    address=data.get('address', '')
                )
                login(request, user)
                return redirect('patient_dashboard')
            else:
                return render(request, 'call_app/register.html', {'error': 'Username taken'})
        else:
            return render(request, 'call_app/register.html', {'error': 'Passwords do not match'})
    return render(request, 'call_app/register.html')

def login_view(request):
    if request.method == 'POST':
        data = request.POST
        user = authenticate(request, username=data.get('username'), password=data.get('password'))
        if user is not None:
            login(request, user)
            if hasattr(user, 'doctor'):
                return redirect('admin_dashboard')
            return redirect('patient_dashboard')
        else:
            return render(request, 'call_app/login.html', {'error': 'Invalid credentials'})
    return render(request, 'call_app/login.html')

def logout_view(request):
    logout(request)
    return redirect('landing_page')

def patient_dashboard(request):
    patient = getattr(request.user, 'patient', None)
    if not patient:
        return redirect('admin_dashboard')
    payments = patient.payments.all()
    return render(request, 'call_app/patient_dashboard.html', {'patient': patient, 'payments': payments})

def admin_dashboard(request):
    if not hasattr(request.user, 'doctor'):
        return redirect('patient_dashboard')
        
    if request.method == 'POST':
        action = request.POST.get('action')
        patient_id = request.POST.get('patient_id')
        try:
            patient = Patient.objects.get(id=patient_id)
            if action == 'update_status':
                patient.status = request.POST.get('status')
                patient.save()
            elif action == 'create_bill':
                amount = request.POST.get('amount')
                desc = request.POST.get('description')
                if amount and desc:
                    Payment.objects.create(patient=patient, amount=amount, description=desc)
        except Patient.DoesNotExist:
            pass
        return redirect('admin_dashboard')

    patients = Patient.objects.all().prefetch_related('payments')
    return render(request, 'call_app/admin_dashboard.html', {'patients': patients})

def payment_page(request, bill_id):
    patient = getattr(request.user, 'patient', None)
    if not patient:
        return redirect('landing_page')
    try:
        payment = Payment.objects.get(id=bill_id, patient=patient)
    except Payment.DoesNotExist:
        return redirect('patient_dashboard')
        
    if request.method == 'POST':
        # Mock successful payment
        payment.is_paid = True
        payment.save()
        return redirect('patient_dashboard')
        
    return render(request, 'call_app/payment.html', {'payment': payment})


def video_call(request):
    return render(request, 'call_app/index.html')
