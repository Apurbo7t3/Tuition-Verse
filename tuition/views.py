from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from rest_framework.exceptions import PermissionDenied
from tuition_applications.permissions import IsTeacherOrStudent,ClassRoomPermission,TaskPermission
from .serializers import ClassRoomSerializer,TaskSerializer
from .models import ClassRoom,Task
from tuition_applications.models import Tuition
# Create your views here.

class ClassRoomViewSet(ModelViewSet):
    permission_classes=[ClassRoomPermission]
    serializer_class= ClassRoomSerializer
    
    def get_queryset(self):
        teacher=getattr(self.request.user,'teacher_info',None)
        student=getattr(self.request.user,'student_info',None)
        tuition_id=self.kwargs.get('tuition_pk')
        tuition=Tuition.objects.filter(id=tuition_id).first()
        if not tuition:
            return ClassRoom.objects.none()
        if teacher and tuition.teacher==teacher:
            return ClassRoom.objects.filter(tuition=tuition)
        elif student:
            return ClassRoom.objects.filter(tuition=tuition, student=student)
        return ClassRoom.objects.none()


    def perform_create(self, serializer):
        raise PermissionDenied('You cannot create classroom')


    def perform_destroy(self, instance):
        teacher = getattr(self.request.user, 'teacher_info', None)
        if not teacher or instance.tuition.teacher != teacher:
            raise PermissionDenied('you cannot delete classroom')
        instance.delete()

class TaskViewSet(ModelViewSet):
    permission_classes=[TaskPermission]
    serializer_class= TaskSerializer
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Task.objects.none()
        classroom_id = self.kwargs.get('classroom_pk')
        classroom = ClassRoom.objects.filter(id=classroom_id).first()
        if not classroom:
            raise PermissionDenied('class room not found')
        student = getattr(self.request.user, 'student_info', None)
        teacher = getattr(self.request.user, 'teacher_info', None)
        if teacher and classroom.tuition.teacher == teacher:
            return Task.objects.filter(classroom=classroom)
        elif student and classroom.student == student:
            return Task.objects.filter(classroom=classroom)
        else:
            raise PermissionDenied('You cannot access to this classroom')
        
    def perform_create(self, serializer):
        classroom_id = self.kwargs.get('classroom_pk')
        classroom = ClassRoom.objects.filter(id=classroom_id).first()
        if not classroom:
            raise PermissionDenied('class room not found')
        serializer.save(classroom=classroom)
        
    