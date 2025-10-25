from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import User

# Create your models here.
class CustomUser(AbstractUser):
    user_type=models.CharField(default=1,max_length=200)
    status=models.IntegerField(default=0)

class Department(models.Model):
    department=models.CharField(max_length=255,null=True)
    desc=models.CharField(max_length=255,null=True)

class Doctor(models.Model):
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,null=True)
    department=models.ForeignKey(Department,on_delete=models.CASCADE,null=True)
    mobile=models.CharField(max_length=255,null=True)
    gender=models.CharField(max_length=255,null=True)
    dob=models.DateField(null=True)
    qualification=models.CharField(max_length=255,null=True)
    experience=models.CharField(max_length=255,null=True)
    license=models.CharField(max_length=255,null=True)
    img=models.ImageField(blank=True,upload_to="image/",null=True)
    age=models.IntegerField()
    address=models.CharField(max_length=255,null=True)

class Patient(models.Model):
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,null=True)
    age=models.IntegerField()
    dob=models.DateField(null=True)
    gender=models.CharField(max_length=255,null=True)
    mobile=models.CharField(max_length=255,null=True)
    address=models.CharField(max_length=255,null=True)
    adhar=models.IntegerField()
    bloodgroup=models.CharField(max_length=255,null=True)
    medical=models.CharField(max_length=255,null=True)
    allergy=models.CharField(max_length=255,null=True)
    img=models.ImageField(blank=True,upload_to="image/",null=True)
    patient_id=models.CharField(max_length=255,null=True)

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('disapproved', 'Disapproved'),
        ('consulted', 'Consulted'),
        ('not_consulted', 'Not Consulted'),
    ]
    doctor=models.ForeignKey(Doctor,on_delete=models.CASCADE,null=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE,null=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE,null=True) 
    date = models.DateField(null=True)
    time = models.TimeField(null=True)
    reason = models.CharField(max_length=255,null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    token_id = models.CharField(max_length=20, null=True, blank=True, unique=True)