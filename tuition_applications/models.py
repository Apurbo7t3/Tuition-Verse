from django.db import models
from users.models import Teacher,Student
from multiselectfield import MultiSelectField
from django.core.validators import MinValueValidator,MaxValueValidator
from cloudinary.models import CloudinaryField



class Tuition(models.Model):
    teacher=models.ForeignKey(
        Teacher,on_delete=models.CASCADE,related_name='tuitions'
    )
    subject=models.CharField(max_length=150)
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
    description=models.CharField(max_length=200)
    class_detail=models.CharField(max_length=15,choices=CLASS_CHOICES)
    DAYS_CHOICES=(
        ("mon","Monday"),
        ("tue","Tuesday"),
        ("wed","Wednesday"),
        ("thu","Thursday"),
        ("fri","Friday"),
        ("sat","Saturday"),
        ("sun","Sunday"),
    )
    time_from=models.TimeField()
    time_to=models.TimeField()
    days_in_week=MultiSelectField(choices=DAYS_CHOICES)
    available=models.BooleanField(default=True)
    duration=models.CharField(max_length=100)
    price=models.PositiveIntegerField()
    image = CloudinaryField('tuition_images', blank=True, null=True)

    def __str__(self):
        return f'{self.teacher} Tuition class'


class Application(models.Model):
    tuition=models.ForeignKey(
        Tuition,on_delete=models.CASCADE,related_name='applications'
    )
    student=models.ForeignKey(
        Student,on_delete=models.CASCADE,related_name='applications'
    )
    is_approved=models.BooleanField(default=False)



class Review(models.Model):
    student=models.ForeignKey(
        Student,on_delete=models.CASCADE,related_name='reviews'
    )
    tuition=models.ForeignKey(
        Tuition,on_delete=models.CASCADE,related_name='reviews'
    )
    comment=models.CharField(max_length=150)
    rating=models.PositiveIntegerField(validators=[MinValueValidator(1),MaxValueValidator(5)])


    