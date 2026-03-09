from django.urls import path
from .views import initiate_payment,payment_success,payment_fail,payment_cancel,payment_history,teacher_earning

urlpatterns = [
    path('initiate/', initiate_payment),
    path('success/', payment_success),
    path('fail/', payment_fail),
    path('cancel/', payment_cancel),
    path('history/', payment_history),
    path('teacher-earning/', teacher_earning),
]