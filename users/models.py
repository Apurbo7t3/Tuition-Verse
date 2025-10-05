from django.db import models
from django.contrib.auth.models import AbstractUser
from cloudinary.models import CloudinaryField
class User(AbstractUser):
    ROLE_CHOICES=(
        ('teacher','Teacher'),
        ('student','Student'),
    )
    role=models.CharField(max_length=15,choices=ROLE_CHOICES)


class Teacher(models.Model):
    user=models.OneToOneField(
        User,on_delete=models.CASCADE,related_name='teacher_info'
    )
    specialization=models.CharField(max_length=200,blank=True,null=True)
    experience=models.CharField(max_length=100,blank=True,null=True)
    bio=models.CharField(max_length=200,blank=True,null=True)
    phone=models.CharField(max_length=15,blank=True, null=True)
    profile_picture = CloudinaryField('images')
    earning=models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Teacher: {self.user.username}"



class Student(models.Model):
    CLASS_CHOICES=(      
        ("one","One"),
        ("two","Two"),
        ("three","Three"),
        ("four","Four"),
        ("five","Five"),
        ("six","Six"),
        ("seven","Seven"),
        ("eight","Eight"),
        ("nine","Nine"),
        ("ten","Ten"),
        ("eleven","Eleven"),
        ("twelve","Twelve"),
    )
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='student_info'
    )
    institution=models.CharField(max_length=100,blank=True,null=True)
    class_detail=models.CharField(max_length=15, choices=CLASS_CHOICES,blank=True,null=True)
    bio=models.CharField(max_length=200,blank=True,null=True)
    phone=models.CharField(max_length=15, blank=True, null=True)
    profile_picture=CloudinaryField('images')

    def __str__(self):
        return f"Student: {self.user.username}"
    
    
