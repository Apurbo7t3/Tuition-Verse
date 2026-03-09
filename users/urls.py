from django.urls import path
from .views import TeacherProfileView, StudentProfileView

urlpatterns = [
    path('teacher/profile/', TeacherProfileView.as_view(), name='teacher-profile'),
    path('student/profile/', StudentProfileView.as_view(), name='student-profile'),
]