from django.shortcuts import render,redirect,get_object_or_404
from hospitalapp.models import Department,CustomUser,Patient,Doctor,Appointment
from django.contrib import messages
from django.db.models import Q
from django.contrib import auth
from django.utils import timezone
from django.db.models import Prefetch
from django.contrib.auth.hashers import check_password
from django.contrib.auth import authenticate,login
from django.core.mail import send_mail
from django.conf import settings
import random
import string
import os

from django.contrib.auth import get_user_model
User = get_user_model()

# Create your views here.
def home(request):
    return render(request,'home.html')

def homepage(request):
    return render(request,'homepage.html')

def login1(request):
    return render(request,'login.html')

def doctorsignup(request):
    dept=Department.objects.all()
    return render(request,'doctorsignup.html',{'department':dept})

def patientsignup(request):
    return render(request,'patientsignup.html')

def adminpage(request):
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    return render(request,'adminpage.html',{'unapproved_count':unapproved_count})

def loginpage(request):
    if request.method == 'POST':
        username=request.POST['username']
        password=request.POST['password']
        user=authenticate(username=username,password=password)

        if user is not None:
            if user.user_type=='1':
                login(request,user)
                return redirect('dept_doctor')
            elif user.user_type=='2':
                login(request,user)
                return redirect('doctor_dashboard')
            elif user.user_type=='3':
                login(request,user)
                return redirect('patient_dashboard')
        else:
            messages.info(request,'Invalid username or password')
            return redirect('login1')
        
def department(request):
    pending_count = Appointment.objects.filter(status='pending').count()
    dept=Department.objects.all()
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    return render(request,'department.html',{'dept':dept,
                                             'unapproved_count':unapproved_count,
                                             'pending_count':pending_count
                                             })

def adddept(request):
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    pending_count = Appointment.objects.filter(status='pending').count()
    return render(request,'adddept.html',{'unapproved_count':unapproved_count,
                                          'pending_count':pending_count})

def add_dept(request):
    if request.method == 'POST':
        department=request.POST['department']
        desc=request.POST['desc']
        
        if Department.objects.filter(department__iexact=department).exists():
            messages.info(request, "A department with same name already exists!")
            return redirect('adddept')

        if Department.objects.filter(desc__iexact=desc).exists():
            messages.warning(request, "A department with same description already exists!")
            return redirect('adddept')
        
        dept=Department(department=department,desc=desc)
        dept.save()
        messages.info(request,'Department Added Successfully!')
        return redirect('department')

def editdept(request,pk):
    dept=Department.objects.get(id=pk)
    pending_count = Appointment.objects.filter(status='pending').count()
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    return render(request,'edit_dept.html',{'dept':dept,
                                            'unapproved_count':unapproved_count,
                                            'pending_count':pending_count})

def edit_dept(request,pk):
    if request.method== 'POST':
        dept=Department.objects.get(id=pk)
        dept.department=request.POST['department']
        dept.desc=request.POST['desc']
        dept.save() 
        messages.info(request,'Department Updated Successfully!')
        return redirect('department')
    return render(request,'edit_dept.html')

def delete_dept(request,pk):
    dept=Department.objects.get(id=pk) 
    dept.delete()
    return redirect('department')

def patientpage(request):
    return render(request,'patientpage.html')

def patientregister(request):
    if request.method== 'POST':
        firstname=request.POST['fname']
        lastname=request.POST['lname']
        username=request.POST['username']
        age=request.POST['age']
        dob=request.POST['dob']
        gender=request.POST['gender']
        mobile=request.POST['mobile']
        email=request.POST['email']
        address=request.POST['address']
        adhar=request.POST['adhar']
        bloodgroup=request.POST['bloodgroup']
        medical=request.POST['medical']
        allergy=request.POST['allergy']
        img=request.FILES.get('file')
        user_type=request.POST['text']

        if CustomUser.objects.filter(username=username).exists():
            messages.success(request,'Username already exists!!')
            return redirect('patientsignup')
        
       
        if CustomUser.objects.filter(email=email).exists():
            messages.success(request,'Email already exists!!!')
            return redirect('patientsignup')
        
        if not email.endswith('.com'):
            messages.success(request,'Invalid email')
            return redirect('patientsignup')
        
        password= str(random.randint(100000,999999))

        
        user=CustomUser.objects.create_user(
            username=username,
            first_name=firstname,
            last_name=lastname,
            email=email,
            user_type=user_type,
            password=password
        )
        user.save()

       
        patient=Patient(
            user=user,
            age=age,
            dob=dob,
            gender=gender,
            mobile=mobile,
            address=address,
            adhar=adhar,
            bloodgroup=bloodgroup,
            medical=medical,
            allergy=allergy,
            img=img
        )
        patient.save()
        pid=username +''.join(random.choices(string.digits,k=3)) #patient id
        patient.patient_id= pid

        patient.save(update_fields=['patient_id'])

        messages.success(request,'Registration successfull !!')

        # pid=username +''.join(random.choices(string.digits,k=3))
        # patient.patient_id= pid

        # password= str(random.randint(100000,999999))

        subject='Registration successfull'
        message= f"Welcome {firstname} , to our SRM Hospital.\n\nYou have successfully registered.\n\nUsername: {username}\nPassword: {password}\n\nAnd also your patientID is {pid}"
        

        send_mail(subject,message,settings.EMAIL_HOST_USER,
            [user.email]

        )
        return redirect('login1')
    return render(request,'patientsignup,html')

def doctorregister(request):
    if request.method=='POST':
        firstname=request.POST['fname']
        lastname=request.POST['lname']
        username=request.POST['username']
        email=request.POST['email']
        mobile=request.POST['mobile']
        gender=request.POST['gender']
        dob=request.POST['dob']
        qualification=request.POST['qualification']
        experience=request.POST['experience']
        license=request.POST['license']
        address=request.POST['address']
        age=request.POST['age']
        img=request.FILES.get('file')
        user_type=request.POST['text']
        sel=request.POST['sel']
        print(sel)
        dept=Department.objects.get(id=sel)
        print(dept)

       
        if CustomUser.objects.filter(username=username).exists():
            messages.success(request,'Username already exists!!')
            return redirect('doctorsignup')
        
       
        if CustomUser.objects.filter(email=email).exists():
            messages.success(request,'Email already exists!!') 
            return redirect('doctorsignup')
        
        if not email.endswith('.com'):
            messages.success(request,'Invalid email!!')
            return redirect('doctorsignup')
        
        
        user=CustomUser.objects.create_user(
            username=username,
            first_name=firstname,
            last_name=lastname,
            email=email,
            user_type=user_type
        )
        user.save()

        doctor=Doctor(
            user=user,
            mobile=mobile,
            gender=gender,
            dob=dob,
            qualification=qualification,
            experience=experience,
            age=age,
            license=license,
            address=address,
            img=img,
            department=dept
        )
        doctor.save()
        messages.success(request,'Registration successfull!! Please wait for admin approval')
        return redirect('doctorsignup')
    return render(request,'doctorsignup.html')

def apprv_dissapprv(request):
    #users=CustomUser.objects.filter(Q(user_type="2"))
    pending_count = Appointment.objects.filter(status='pending').count()
    doctors = Doctor.objects.select_related('user', 'department').all()
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    # count=unapproved_count
    # print(count)
    return render(request,'appr_dissaprv.html',{'unapproved_count':unapproved_count,
                                                'doctors':doctors,
                                                'pending_count':pending_count})

def approve(request,pk):
    usr=CustomUser.objects.get(id=pk) 
    usr.status=1 
    usr.save()

    if usr.user_type=='2':
        doc=Doctor.objects.get(user=pk)
        password=str(random.randint(100000,999999))
        print(password)
        usr.set_password(password)
        usr.save()


        send_mail(
            'Admin approved',
            f'Welcome {usr.first_name} to our SRM Hospital.\n\n Here is your username and password\n\n Username:{usr.username}\n\n Password :{password}',
            settings.EMAIL_HOST_USER,
            [usr.email]
        )
        messages.info(request,f'{usr.first_name} Doctor Approved')
    return redirect('apprv_dissapprv')

def disapprove(request,pk):
    usr=CustomUser.objects.filter(id=pk).first()
    if not usr:
        messages.error(request, "User not found.")
        return redirect('apprv_dissapprv')

    if usr.user_type == '2':
        Doctor.objects.filter(user=usr).delete()
    usr.delete()
    send_mail(
        'Admin Disapproved You!!',
         'Your account has been disapproved by the admin.',
         settings.EMAIL_HOST_USER,
        [usr.email],
        fail_silently=False,
    )
    messages.info(request,f'{usr.first_name} Doctor disapproved !!')
    return redirect('apprv_dissapprv')

def adminpatientreg(request):
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    pending_count = Appointment.objects.filter(status='pending').count()
    return render(request,'admin_patientreg.html',{'unapproved_count':unapproved_count,
                                                   'pending_count':pending_count})

def admin_add_patient(request):
    if request.method== 'POST':
        firstname=request.POST['fname']
        lastname=request.POST['lname']
        username=request.POST['username']
        age=request.POST['age']
        dob=request.POST['dob']
        gender=request.POST['gender']
        mobile=request.POST['mobile']
        email=request.POST['email']
        address=request.POST['address']
        adhar=request.POST['adhar']
        bloodgroup=request.POST['bloodgroup']
        medical=request.POST['medical']
        allergy=request.POST['allergy']
        img=request.FILES.get('file')
        user_type=request.POST['text']

        
        if CustomUser.objects.filter(username=username).exists():
            messages.success(request,'Username already exists!!')
            return redirect('adminpatientreg')
        
       
        if CustomUser.objects.filter(email=email).exists():
            messages.success(request,'Email already exists!!!')
            return redirect('adminpatientreg')
        
        if not email.endswith('.com'):
            messages.success(request,'Invalid email')
            return redirect('adminpatientreg')
        
        password= str(random.randint(100000,999999))

        user=CustomUser.objects.create_user(
            username=username,
            first_name=firstname,
            last_name=lastname,
            email=email,
            user_type=user_type,
            password=password
        )
        user.save()

        patient=Patient(
            user=user,
            age=age,
            dob=dob,
            gender=gender,
            mobile=mobile,
            address=address,
            adhar=adhar,
            bloodgroup=bloodgroup,
            medical=medical,
            allergy=allergy,
            img=img
        )
        patient.save()
        pid=username +''.join(random.choices(string.digits,k=3))
        patient.patient_id= pid

        patient.save(update_fields=['patient_id'])

        messages.success(request,'Registration successfull !!')

        # pid=username +''.join(random.choices(string.digits,k=3))
        # patient.patient_id= pid

        # password= str(random.randint(100000,999999))

        subject='Registration successfull'
        message= f"Welcome {firstname} , to our SRM Hospital.\n\nYou have successfully registered.\n\nUsername: {username}\nPassword: {password}\n\nAnd also your patientID is {pid}"
        

        send_mail(subject,message,settings.EMAIL_HOST_USER,
            [user.email]

        )
        return redirect('adminpatientreg')
    return render(request,'admin_patientreg.html')

def admindoctorreg(request):
    pending_count = Appointment.objects.filter(status='pending').count()
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    dept=Department.objects.all()
    return render(request,'admin_doctorreg.html',{'department':dept,
                                                  'unapproved_count':unapproved_count,
                                                  'pending_count':pending_count})

def admin_add_doctor(request):
    if request.method== 'POST':
        firstname=request.POST['fname']
        lastname=request.POST['lname']
        username=request.POST['username']
        email=request.POST['email']
        mobile=request.POST['mobile']
        gender=request.POST['gender']
        dob=request.POST['dob']
        qualification=request.POST['qualification']
        experience=request.POST['experience']
        license=request.POST['license']
        address=request.POST['address']
        age=request.POST['age']
        img=request.FILES.get('file')
        user_type=request.POST['text']
        sel=request.POST['sel']
        print(sel)
        dept=Department.objects.get(id=sel)
        print(dept)

        
        if CustomUser.objects.filter(username=username).exists():
            messages.success(request,'Username already exists!!')
            return redirect('admindoctorreg')
        
        
        if CustomUser.objects.filter(email=email).exists():
            messages.success(request,'Email already exists!!') 
            return redirect('admindoctorreg')
        
        if not email.endswith('.com'):
            messages.success(request,'Invalid email!!')
            return redirect('admindoctorreg')
        
        password= str(random.randint(100000,999999))
        
        user=CustomUser.objects.create_user(
            username=username,
            first_name=firstname,
            last_name=lastname,
            email=email,
            password=password,
            user_type=user_type
        )
        user.status = 1
        user.save()

        doctor=Doctor(
            user=user,
            mobile=mobile,
            gender=gender,
            dob=dob,
            qualification=qualification,
            experience=experience,
            age=age,
            license=license,
            address=address,
            img=img,
            department=dept
        )
        doctor.save()

        messages.success(request,'Registration successfull !!')
        subject='Registration successfull'
        message= f"Welcome {firstname} Doctor , to our SRM Hospital.\n\nYou have successfully registered.\n\nUsername: {username}\nPassword: {password}."
        

        send_mail(subject,message,settings.EMAIL_HOST_USER,
            [user.email]

        )
        return redirect('admindoctorreg')
    return render(request,'admin_doctorreg.html')

def doctorpage(request):
    doctor=Doctor.objects.select_related('user').all()
    appointment_count = Appointment.objects.filter(doctor=doctor).count()
    return render(request,'doctorpage.html',{'doctor':doctor,
                                             'appointment_count': appointment_count})

def admin_viewpatient(request):
    pending_count = Appointment.objects.filter(status='pending').count()
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    patients = Patient.objects.select_related('user').all()
    return render(request, 'admin_viewpatient.html', {'patients': patients,
                                                      'unapproved_count':unapproved_count,
                                                      'pending_count':pending_count})

def admin_viewdoctor(request):
    pending_count = Appointment.objects.filter(status='pending').count()
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    doctors = Doctor.objects.select_related('user', 'department')\
                .filter(user__status=1)
    # doctors=Doctor.objects.all()
    department=Department.objects.all()
    return render(request, 'admin_viewdoctor.html',
                   {'doctors': doctors,
                    'department':department,
                    'unapproved_count':unapproved_count,
                    'pending_count':pending_count})

def delete_patient(request,pk):
    patient = get_object_or_404(Patient, pk=pk)
    user = patient.user 
    patient.delete()
    user.delete()
    return redirect('admin_viewpatient')

def delete_doctor(request,pk):
    doctor= get_object_or_404(Doctor, pk=pk)
    user=doctor.user
    doctor.delete()
    user.delete()
    return redirect('admin_viewdoctor')

def dept_doctor(request):
    
    pending_count = Appointment.objects.filter(status='pending').count()
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    departments = Department.objects.prefetch_related(
        Prefetch(
            'doctor_set',
            queryset=Doctor.objects.filter(user__status=1),
            to_attr='approved_doctors'
        )
    )
    return render(request, 'dept_doctor.html', {
        'departments': departments,
        'unapproved_count':unapproved_count,
        'pending_count':pending_count
    })

def booking(request):
    patient=Patient.objects.get(user=request.user)
    departments=Department.objects.all()
    selected_dept = request.GET.get('department')
    doctors = (
        Doctor.objects.filter(
            department_id=selected_dept,
            user__status=1  
        )
        if selected_dept else Doctor.objects.none()
    )

    return render(request, 'booking_appointment.html', {
        'patient': patient,
        'departments': departments,
        'doctors': doctors,
        'selected_dept': selected_dept,
    })

def doc_booking(request):
    if request.method == 'POST':
        patient_id = request.POST.get('patient_id')
        doctor_id = request.POST.get('doctor')
        dept_id = request.POST.get('department')
        date = request.POST.get('date')
        time = request.POST.get('time')
        reason = request.POST.get('reason')

        if not all([patient_id, doctor_id, date, time, reason, dept_id]):
            messages.success(request, "Please complete all fields.")
            return redirect('booking')
        
        try:
            doctor = Doctor.objects.get(id=doctor_id)
            patient = Patient.objects.get(patient_id=patient_id)
            department = Department.objects.get(id=dept_id)
        except (Doctor.DoesNotExist, Patient.DoesNotExist, Department.DoesNotExist):
             messages.success(request, "Invalid data provided.")
             return redirect('booking')
        
         
        already_booked = Appointment.objects.filter(
            doctor=doctor,
            patient=patient,
            date=date
        ).exists()

        if already_booked:
            messages.success(request, "You have already booked an appointment with this doctor on this date.")
            return redirect('booking')

        
        existing_count = Appointment.objects.filter(doctor=doctor, date=date).count() #count total booking for this doct on that date
        if existing_count >= 5:
            messages.success(request, "Slots are full for this doctor on the selected date — please pick another date.")
        else:
             
             Appointment.objects.create(
                doctor=doctor,
                patient=patient,
                department=department,
                date=date,
                time=time,
                reason=reason,
                
            )
             messages.success(request, "Appointment booked successfully!")

        return redirect('booking')
    
    patients = Patient.objects.filter(user=request.user)
    departments = Department.objects.all()
    selected_dept = request.GET.get('department')
    doctors = Doctor.objects.filter(department_id=selected_dept) if selected_dept else []

    return render(request, 'booking_appointment.html', {
        'patients': patients,
        'departments': departments,
        'doctors': doctors,
        'selected_dept': selected_dept,
    })

def adminviewappoint(request):
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count() #doctor unapprvd counts
    appointments = Appointment.objects.all()
    appt_count = appointments.count()
    pending_count = Appointment.objects.filter(status='pending').count() # count of pending aapt
    return render(request,'adminviewappointment.html',
                  {'appointments':appointments,
                    'appt_count': appt_count,
                    'pending_count': pending_count,
                    'unapproved_count':unapproved_count})

def admin_patientdetails(request):
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    pending_count = Appointment.objects.filter(status='pending').count()
    return render(request,'admin_patientdetails.html',{'unapproved_count':unapproved_count,
                                                       'pending_count':pending_count})

def patient_details(request,pk):
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    pending_count = Appointment.objects.filter(status='pending').count()
    patient=Patient.objects.get(id=pk)
    return render(request,'admin_patientdetails.html',{'patient':patient,
                                                       'unapproved_count':unapproved_count,
                                                       'pending_count':pending_count})

def admin_app_v(request,pk):
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    pending_count = Appointment.objects.filter(status='pending').count()
    patient=Patient.objects.get(id=pk)
    return render(request,'admin_app_viewpatient.html',{'patient':patient,
                                                       'unapproved_count':unapproved_count,
                                                       'pending_count':pending_count})

def admin_approve_appointment(request,pk):
    try:
        appt =Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
        messages.error(request,'Appointment not found')
        return redirect('adminviewappoint')
    appt.status ='approved'

    
    
    chars = string.ascii_uppercase + string.digits  
    token = ''.join(random.choices(chars, k=6))
    while Appointment.objects.filter(token_id=token).exists(): 
        token = ''.join(random.choices(chars, k=6))

    appt.token_id = token
    appt.save()
    

    subject='Apppointment approved!!'
    message=(
        f'Dear {appt.patient.user.first_name},\n\n'
        f'Your Appointment is confirmed on {appt.date} at time {appt.time} with Dr.{appt.doctor.user.first_name}\n\n'
        f'Token ID: {token}\n\n'
        f'Please bring this token for checking.\n\n'
        f'Thank you!'
    )
    send_mail(subject,message,settings.EMAIL_HOST_USER,
            [appt.patient.user.email]
            )
    messages.success(request,'Appoint approved and sent their email message')
    return redirect('adminviewappoint')

def admin_disapprove_appointment(request,pk):
    try:
        appt =Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
        messages.error(request,'Appointment not found')
        return redirect('adminviewappoint')
    
    appt.status='disapproved'
    appt.save()
    subject='Apppointment disapproved!!'
    message=(
        f'Dear {appt.patient.user.first_name},\n\n'
        f'Your Appointment is disapproved !!\n\n'
    )
    send_mail(subject,message,settings.EMAIL_HOST_USER,
            [appt.patient.user.email]
            )
    messages.success(request,'Appoint disapproved and sent their email message')
    return redirect('adminviewappoint')

def doctor_viewappointment(request):
    doctor = Doctor.objects.get(user=request.user)
    appointments = Appointment.objects.filter(
        doctor=doctor,
        status__in=['approved', 'consulted', 'not_consulted']
    ).select_related('patient')
    appointment_count = appointments.count()
    not_marked_count = appointments.filter(status='approved').count()
    return render(request, 'doctor_viewappointment.html', {'appointments': appointments,
                                                            'appointment_count': appointment_count,
                                                            'not_marked_count': not_marked_count,})

def doctor_view_patient(request):
    doctor = Doctor.objects.get(user=request.user)
    appointment_count = Appointment.objects.filter(doctor=doctor).count()
    return render(request,'doctor_view_patient.html',{'appointment_count': appointment_count})

def doct_view_patient_details(request,pk):
    patient=Patient.objects.get(id=pk)
    doctor = Doctor.objects.get(user=request.user)
    appointments=Appointment.objects.filter(doctor=doctor)
    not_marked_count = appointments.filter(status='approved').count()
    appointment_count = Appointment.objects.filter(doctor=doctor).count()
    return render(request,'doctor_view_patient.html',{'patient':patient,
                                                     'appointment_count': appointment_count,
                                                      'not_marked_count':not_marked_count })

def mark_consulted(request,pk):
    try:
        appt=Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
        messages.error(request, "Appointment not found.")
        return redirect('doctor_appointments')
    
    appt.status='consulted'
    appt.save(update_fields=['status'])
    messages.success(request, f"{appt.patient.user.first_name} marked as consulted.")
    return redirect('doctor_viewappointment')

def  mark_not_consulted(request,pk):
    try:
        appt = Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
        messages.error(request, "Appointment not found.")
        return redirect('doctor_appointments')
    
    appt.status='not_consulted'
    appt.save(update_fields=['status'])
    messages.success(request, f"{appt.patient.user.first_name} marked as not consulted.")
    return redirect('doctor_viewappointment')

def admin_appointment_list(request):
    
    pending_count = Appointment.objects.filter(status='pending').count()
    unapproved_count=CustomUser.objects.filter(user_type="2",status=0).count()
    appointments = Appointment.objects.filter(
        status__in=['approved', 'consulted', 'not_consulted']
    ).select_related('patient')
    return render(request,'admin_appointment_list.html',{'appointments':appointments,
                                                         'unapproved_count':unapproved_count,
                                                         'pending_count':pending_count})

def doct_restpass(request):
    doctor = Doctor.objects.get(user=request.user)
    approved_count = Appointment.objects.filter(
        doctor=doctor,
        status__in=['approved', 'consulted', 'not_consulted']
    ).count()
    appointments=Appointment.objects.filter(doctor=doctor)
    not_marked_count = appointments.filter(status='approved').count()
    
    return render(request,'doct_resetpass.html',{'doctor':doctor,
                                                 'appointment_count':approved_count,
                                                'not_marked_count':not_marked_count })

def doct_reset(request):
    if request.method == 'POST':
        current_pwd=request.POST['current_password']
        pas=request.POST['new_password']
        cpas=request.POST['confirm_password']
        user=request.user.id #for get logged in user
        doc=CustomUser.objects.get(id=user) # fetch fron database

        #check entered current pass vs stored pass
        if not check_password(current_pwd,doc.password):
            messages.error(request,'Current password is incorrect!!')
            return redirect('doct_restpass')
        if pas==cpas:
            if len(pas) < 6 or not any(char.isupper() for char in pas) \
                or not any(char.isdigit() for char in pas) \
                or not any(char in '!@#$%^&*()_+=[]{}|;:,.<>?/~' for char in pas):
                messages.error(request,'Password must be at least 6 characters long and contain atleast one uppercase letter,one digit,one special character')
                return redirect('doct_restpass')
            
            else:
                doc.password=pas
                doc.set_password(pas)
                doc.save()
                messages.info(request,"password changed")
                return redirect('login1')
        else:
            messages.info(request,"New password and confirm password donot match")
            return redirect('doct_restpass')
        
def doctor_dashboard(request):
    doctor = Doctor.objects.get(user=request.user)
    appointments=Appointment.objects.filter(doctor=doctor)
    approved_count = Appointment.objects.filter(
        doctor=doctor,
        status__in=['approved', 'consulted', 'not_consulted']
    ).count()
    not_marked_count = appointments.filter(status='approved').count()
    
    
    return render(request,'doctor_dashboard.html',{'doctor':doctor,
                                                   'appointment_count':approved_count,
                                                   'not_marked_count':not_marked_count})

def doctor_viewprofile(request):
    doctor = Doctor.objects.select_related('user').get(user=request.user)
    appointments=Appointment.objects.filter(doctor=doctor)
    approved_count = Appointment.objects.filter(
        doctor=doctor,
        status__in=['approved', 'consulted', 'not_consulted']
    ).count()
    not_marked_count = appointments.filter(status='approved').count()
    
    return render(request,'doctor_viewprofile.html',{'doctor':doctor,
                                                     'appointment_count':approved_count,
                                                     'not_marked_count':not_marked_count})

def doctor_edit_profile(request):
    doctor = Doctor.objects.select_related('user').get(user=request.user)
    approved_count = Appointment.objects.filter(
        doctor=doctor,
        status__in=['approved', 'consulted', 'not_consulted']
    ).count()
    appointments=Appointment.objects.filter(doctor=doctor)
    not_marked_count = appointments.filter(status='approved').count()
    department=Department.objects.all()
    print(doctor)
    return render(request,'doctor_edit_profile.html',
                  {'doctor':doctor,
                   'department':department,
                    'appointment_count':approved_count,
                    'not_marked_count':not_marked_count})

def doctor_edit(request,pk):
    department=Department.objects.all()
    doc = Doctor.objects.get(id=pk)
    user = doc.user

    if request.method == 'POST':
        new_username = request.POST['username'].strip()
        new_email = request.POST['email'].strip()

        # Check username conflict, excluding current user
        if User.objects.exclude(pk=user.pk).filter(username=new_username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('doctor_edit', pk=pk)

        # Check email conflict
        if User.objects.exclude(pk=user.pk).filter(email=new_email).exists():
            messages.error(request, 'Email already exists!')
            return redirect('doctor_edit', pk=pk)

        # Enforce .com email domain
        if not new_email.lower().endswith('.com'):
            messages.error(request, 'Email must end with .com')
            return redirect('doctor_edit', pk=pk)

        # All checks passed: update user fields
        user.first_name = request.POST['fname']
        user.last_name = request.POST['lname']
        user.username = new_username
        user.email = new_email
        user.save()

        # Update Doctor fields
        doc.address = request.POST['address']
        doc.age = request.POST['age']
        doc.dob = request.POST['dob']
        doc.qualification = request.POST['qualification']
        doc.mobile = request.POST['mobile']
        doc.license = request.POST['license']
        doc.gender = request.POST['gender']
        doc.experience = request.POST['experience']
        sel=request.POST['sel']
        dep=Department.objects.get(id=sel)
        doc.department=dep
        # doc.department = Department.objects.get(id=request.POST['sel'])

      
        new_img = request.FILES.get('file')
        if new_img:
            if doc.img and os.path.isfile(doc.img.path):
                os.remove(doc.img.path)
            doc.img = new_img

        doc.save()
        
        return redirect('doctor_viewprofile')
    return render(request,'doctor_edit_profile.html',{'doctor':doc,
                                                     'department':department })

def patient_dashboard(request):
    return render(request,'patient_dashboard.html')

def patient_reset_pass(request):
    return render(request,'patient_reset_pass.html')

def patient_reset(request):
    if request.method == 'POST':
        current_pwd=request.POST['current_password']
        pas=request.POST['new_password']
        cpas=request.POST['confirm_password']
        user=request.user.id #for get logged in user
        pat=CustomUser.objects.get(id=user) # fetch fron database

        #check entered current pass vs stored pass
        if not check_password(current_pwd,pat.password):
            messages.error(request,'Current password is incorrect!!')
            return redirect('patient_reset_pass')
        if pas==cpas:
            if len(pas) < 6 or not any(char.isupper() for char in pas) \
                or not any(char.isdigit() for char in pas) \
                or not any(char in '!@#$%^&*()_+=[]{}|;:,.<>?/~' for char in pas):
                messages.error(request,'Password must be at least 6 characters long and contain atleast one uppercase letter,one digit,one special character')
                return redirect('patient_reset_pass')
            
            else:
                pat.password=pas
                pat.set_password(pas)
                pat.save()
                messages.info(request,"password changed")
                return redirect('login1')
        else:
            messages.info(request,"New password and confirm password donot match")
            return redirect('patient_reset_pass')
        
def patient_viewprofile(request):
    patient = Patient.objects.select_related('user').get(user=request.user)
    return render(request,'patient_viewprofile.html',{'patient':patient})

def patient_editprofile(request):
    patient = Patient.objects.select_related('user').get(user=request.user)
    print(patient)
    return render(request,'patient_editprofile.html',{'patient':patient})

def patient_edit(request,pk):
    if request.method == 'POST':
        pat = Patient.objects.get(id=pk)
        user = pat.user

        # Get new form data
        username = request.POST['username']
        email = request.POST['email']

        # Check if username already exists and is not current user's username
        if CustomUser.objects.filter(username=username).exclude(id=user.id).exists():
            messages.error(request, 'Username already exists!')
            return redirect('patient_editprofile')

        # Check if email already exists and is not current user's email
        if CustomUser.objects.filter(email=email).exclude(id=user.id).exists():
            messages.error(request, 'Email already exists!')
            return redirect('patient_editprofile')

        # Check if email ends with .com
        if not email.endswith('.com'):
            messages.error(request, 'Invalid email! Email must end with .com')
            return redirect('patient_editprofile')

        # Update user fields
        user.first_name = request.POST['fname']
        user.last_name = request.POST['lname']
        user.username = username
        user.email = email
        user.save()

        # Update patient fields
        pat.address = request.POST['address']
        pat.age = request.POST['age']
        pat.dob = request.POST['dob']
        pat.gender = request.POST['gender']
        pat.adhar = request.POST['adhar']
        pat.bloodgroup = request.POST['bloodgroup']
        pat.medical = request.POST['medical']
        pat.allergy = request.POST['allergy']

        new_img = request.FILES.get('file')
        if new_img:
            if pat.img and os.path.isfile(pat.img.path):
                os.remove(pat.img.path)
            pat.img = new_img

        pat.save()
        return redirect('patient_viewprofile')
    return render(request,'patient_editprofile.html')
