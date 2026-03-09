from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from django.http import HttpResponseRedirect
from decouple import config
from sslcommerz_lib import SSLCOMMERZ
from django.conf import settings as main_settings
from django.db import transaction

from .models import Payment
from tuition_applications.models import Tuition
import time

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_payment(request):

    student = getattr(request.user, 'student_info', None)
    if not student:
        raise PermissionDenied("Only students can make payment")

    tuition_id = request.data.get('tuition_id')
    phone = request.data.get('phone')
    address = request.data.get('address')

    if not tuition_id or not phone or not address:
        return Response({'error': 'Missing required fields'}, status=400)

    tuition = get_object_or_404(Tuition, id=tuition_id)

    classroom = getattr(tuition, 'classroom', None)
    if not classroom or classroom.student != student:
        raise PermissionDenied("You are not approved for this tuition")

    # Prevent paying twice
    if Payment.objects.filter(
        student=student,
        tuition=tuition,
        status='PAID'
    ).exists():
        return Response({'error': 'You already paid for this tuition'}, status=400)
    
    Payment.objects.filter(
        student=student,
        tuition=tuition,
        status__in=['FAILED', 'CANCELLED']
    ).delete()

    amount = tuition.price
    teacher = tuition.teacher
    transaction_id = f"txn_{student.id}_{tuition.id}_{int(time.time())}"

    payment = Payment.objects.create(
        student=student,
        teacher=teacher,
        tuition=tuition,
        amount=amount,
        transaction_id=transaction_id,
        phone=phone,
        address=address,
        status='PENDING'
    )

    settings = {
        'store_id': config('store_id'),
        'store_pass': config('store_pass'),
        'issandbox': True
    }

    sslcz = SSLCOMMERZ(settings)

    post_body = {
        'total_amount': amount,
        'currency': "BDT",
        'tran_id': transaction_id,
        'success_url': f"{main_settings.BACKEND_URL}/payment/success/",
        'fail_url': f"{main_settings.BACKEND_URL}/payment/fail/",
        'cancel_url': f"{main_settings.BACKEND_URL}/payment/cancel/",
        'emi_option': 0,
        'cus_name': f'{request.user.first_name} {request.user.last_name}',
        'cus_email': request.user.email,
        'cus_phone': phone,
        'cus_add1': address,
        'cus_city': "Dhaka",
        'cus_country': "Bangladesh",
        'shipping_method': "NO",
        'multi_card_name': "",
        'num_of_item': 1,
        'product_name': f"Tuition #{tuition.id}",
        'product_category': "Tuition",
        'product_profile': "general"
    }

    response = sslcz.createSession(post_body)

    if response.get('status') == 'SUCCESS':
        return Response({'payment_url': response['GatewayPageURL']})

    payment.status = 'FAILED'
    payment.save()

    return Response({'error': 'Payment initialization failed'}, status=400)


@api_view(['POST'])
@transaction.atomic
def payment_success(request):

    transaction_id = request.data.get('tran_id')
    payment = get_object_or_404(Payment, transaction_id=transaction_id)

    if payment.status == 'PAID':
        return HttpResponseRedirect(f"{main_settings.FRONTEND_URL}/payment-success")

    payment.status = 'PAID'
    payment.save()

    
    teacher = payment.tuition.teacher
    teacher.earning += payment.amount
    teacher.save()

    return HttpResponseRedirect(f"{main_settings.FRONTEND_URL}/payment-success")


@api_view(['POST'])
def payment_fail(request):

    transaction_id = request.data.get('tran_id')
    payment = Payment.objects.filter(transaction_id=transaction_id).first()

    if payment:
        payment.status = 'FAILED'
        payment.save()

    return HttpResponseRedirect(f"{main_settings.FRONTEND_URL}/payment-failed")


@api_view(['POST'])
def payment_cancel(request):

    transaction_id = request.data.get('tran_id')
    payment = Payment.objects.filter(transaction_id=transaction_id).first()

    if payment:
        payment.status = 'CANCELLED'
        payment.save()

    return HttpResponseRedirect(f"{main_settings.FRONTEND_URL}/payment-cancelled")

from rest_framework.decorators import api_view
from rest_framework.permissions import IsAuthenticated


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_history(request):

    student = getattr(request.user, 'student_info', None)
    teacher = getattr(request.user, 'teacher_info', None)

    if student:
        payments = Payment.objects.filter(student=student, status='PAID')
    elif teacher:
        payments = Payment.objects.filter(
            tuition__teacher=teacher, 
            status='PAID'
        ).select_related('student', 'tuition')
    else:
        return Response({'error': 'Unauthorized'}, status=403)

    data = [
        {
            "student_name": p.student.user.get_full_name() if p.student else None,
            "tuition_id": p.tuition.id,
            "tuition_subject": p.tuition.subject,
            "amount": p.amount,
            "transaction_id": p.transaction_id,
            "status": p.status,
            "date": p.created_at,
        }
        for p in payments
    ]

    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def teacher_earning(request):

    teacher = getattr(request.user, 'teacher_info', None)
    if not teacher:
        return Response({'error': 'Only teacher can view earning'}, status=403)

    return Response({
        "total_earning": teacher.earning
    })