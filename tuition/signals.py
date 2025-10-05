from django.db.models.signals import post_save
from django.dispatch import receiver
from tuition_applications.models import Application
from .models import ClassRoom,Task


@receiver(post_save,sender=Application)
def classroom_creation(sender,instance,created,**kwargs):

    if instance.is_approved:
        tuition=instance.tuition
        student=instance.student
        Application.objects.filter(tuition=tuition).exclude(id=instance.id).update(is_approved=False)
        classroom,create=ClassRoom.objects.get_or_create(tuition=tuition,student=student)
        if not created and classroom.student != student:
            Task.objects.filter(classroom=classroom).delete()
            classroom.student = student
            classroom.save()