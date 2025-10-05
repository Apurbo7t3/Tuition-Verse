from django.db import models
from tuition_applications.models import Tuition
from users.models import Student


class ClassRoom(models.Model):
    tuition=models.OneToOneField(
        Tuition,on_delete=models.CASCADE,related_name='classroom'
    )
    student=models.ForeignKey(
        Student,on_delete=models.CASCADE,related_name='classrooms'
    )


class Task(models.Model):
    classroom=models.ForeignKey(
        ClassRoom,on_delete=models.CASCADE,related_name='tasks'
    )
    title=models.CharField(max_length=100)
    description=models.CharField(max_length=200)
    STATUS=(
        ('Pending','PENDING'),
        ('Done','DONE'),
        ('Failed','FAILED'),
    )
    status=models.CharField(max_length=15,choices=STATUS,default='Pending')


