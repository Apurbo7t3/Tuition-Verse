from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from rest_framework.exceptions import PermissionDenied
from .serializers import TuitionSerializer,ApplicationSerializer,ReviewSerializer
from .models import Tuition,Application,Review
from .permissions import IsTeacherOrStudent,IsStudentOrTeacher,ReviewPermission
from .filters import tuitionFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter,OrderingFilter
# Create your views here.




class TuitionViewSet(ModelViewSet):
    serializer_class= TuitionSerializer
    queryset=Tuition.objects.all()
    permission_classes=[IsTeacherOrStudent]
    filter_backends=[DjangoFilterBackend,SearchFilter,OrderingFilter]
    search_fields=['subject','description','class']
    ordering_fields=['price']
    filterset_class=tuitionFilter

    """
    Only aunthenticated Teacher can Create new tuition
    """
    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user.teacher_info)


class ApplicationViewSet(ModelViewSet):
    serializer_class=ApplicationSerializer
    permission_classes=[IsStudentOrTeacher]

    
    def get_queryset(self):

        """
        Teacher will get all the application of specific tuition,
        and student can only see there applications
        """

        teacher=getattr(self.request.user,'teacher_info',None)
        student=getattr(self.request.user,'student_info',None)
        tuition_id=self.kwargs.get('tuition_pk')
        tuition= Tuition.objects.get(id=tuition_id)
        if teacher and tuition.teacher==teacher:
            return Application.objects.filter(tuition=tuition)
        
        if student:
            return Application.objects.filter(student=student)
        
        return Application.objects.none()

    def perform_create(self, serializer):

        """
        only student  can apply to tuition,
        and student can noe change anything
        """
        tuition_id = self.kwargs.get("tuition_pk")
        tuition = Tuition.objects.get(id=tuition_id)

        student=getattr(self.request.user,"student_info",None)
        if not student:
            raise PermissionDenied('Only students can apply for tuition')
        if Application.objects.filter(tuition=tuition, student=student).exists():
            raise PermissionDenied('You have already applied for this tuitio"')
        serializer.save(tuition=tuition, student=student)

    
    def perform_update(self, serializer):
        """ only the teacher of that tuition can uupdate application status"""
        teacher = getattr(self.request.user,'teacher_info',None)
        if not teacher:
            raise PermissionDenied('Only teachers can approve or update applications')
        serializer.save()  

    
    def perform_destroy(self, instance):
        """only teacher can delete any application""" 
        teacher = getattr(self.request.user,'teacher_info',None)
        if not teacher:
            raise PermissionDenied('Only teachers can delete applications')
        instance.delete()

    



class ReviewViewSet(ModelViewSet):
    serializer_class=ReviewSerializer
    permission_classes=[ReviewPermission]
    def get_queryset(self):
        tuition_id=self.kwargs.get('tuition_pk')
        tuition=Tuition.objects.filter(id=tuition_id).first()
        if not tuition:
            raise PermissionDenied('Not found')
        return Review.objects.filter(tuition=tuition)
    
    def perform_create(self, serializer):
        """Only the student of the tuition can post review """
        tuition_id=self.kwargs.get('tuition_pk')
        tuition=Tuition.objects.filter(id=tuition_id).first()
        if not tuition:
            raise PermissionDenied('Not found')
        student=getattr(self.request.user,'student_info',None)
        if not student:
            raise PermissionDenied('You cannot post review')
        serializer.save(tuition=tuition,student=student)

    def perform_update(self, serializer):
        """ only the student of that tuition can update review"""
        student = getattr(self.request.user,'student_info',None)
        if not student:
            raise PermissionDenied('you dont have permission')
        serializer.save()  

    
    def perform_destroy(self, instance):
        """only student owns the review can delete""" 
        student = getattr(self.request.user,'student_info',None)
        if not student:
            raise PermissionDenied('you dont have permission')
        instance.delete()


    