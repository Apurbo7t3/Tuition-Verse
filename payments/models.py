from django.db import models
from users.models import Student,Teacher
from tuition_applications.models import Tuition


class Payment(models.Model):

    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    teacher = models.ForeignKey(  
        Teacher,
        on_delete=models.CASCADE,
        related_name='payments',
        null=True,
        blank=True
    )

    tuition = models.ForeignKey(
        Tuition,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    amount = models.PositiveIntegerField()
    transaction_id = models.CharField(max_length=200, unique=True)

    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=255)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.tuition.id} - {self.status}"