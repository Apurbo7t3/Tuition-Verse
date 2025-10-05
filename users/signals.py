from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import Group
from .models import User,Teacher,Student


@receiver(post_save, sender=User)
def user_creation_signal(sender,instance,created,**kwargs):
    if created:
        if instance.role == 'teacher':
            group,creat=Group.objects.get_or_create(name='Teacher')
            instance.groups.add(group)
            Teacher.objects.create(user=instance)
        if instance.role == 'student':
            group,creat=Group.objects.get_or_create(name='Student')
            instance.groups.add(group)
            Student.objects.create(user=instance)