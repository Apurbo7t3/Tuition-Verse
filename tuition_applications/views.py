from rest_framework import serializers
from django.shortcuts import get_object_or_404
from rest_framework.viewsets import ModelViewSet
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Avg, Count, Prefetch

from .serializers import TuitionSerializer, ApplicationSerializer, ReviewSerializer
from .models import Tuition, Application, Review
from .permissions import IsTeacherOrStudent, IsStudentOrTeacher, ReviewPermission
from .filters import tuitionFilter
from .paginations import DefaultPagination


class TuitionViewSet(ModelViewSet):
    serializer_class = TuitionSerializer
    queryset = Tuition.objects.all()
    permission_classes = [IsTeacherOrStudent]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['subject', 'description', 'class_detail']
    ordering_fields = ['price', 'avg_rating', 'review_count']
    filterset_class = tuitionFilter
    pagination_class = DefaultPagination

    def get_queryset(self):
        # CRITICAL: Check for Swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Tuition.objects.none()
            
        return Tuition.objects.annotate(
            avg_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        ).prefetch_related(
            Prefetch('reviews', queryset=Review.objects.select_related('student__user'))
        )

    def perform_create(self, serializer):
        if not hasattr(self.request.user, 'teacher_info'):
            raise PermissionDenied('Only teachers can create tuitions')
        serializer.save(teacher=self.request.user.teacher_info)


class ApplicationViewSet(ModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [IsStudentOrTeacher]

    def get_queryset(self):
        # CRITICAL: Check for Swagger schema generation FIRST
        if getattr(self, 'swagger_fake_view', False):
            return Application.objects.none()

        teacher = getattr(self.request.user, 'teacher_info', None)
        student = getattr(self.request.user, 'student_info', None)
        tuition_id = self.kwargs.get('tuition_pk')
        
        # If no tuition_id, return empty queryset
        if not tuition_id:
            return Application.objects.none()
        
        # SAFE: Use filter instead of get_object_or_404
        tuitions = Tuition.objects.filter(id=tuition_id)
        if not tuitions.exists():
            return Application.objects.none()
        
        tuition = tuitions.first()
            
        if teacher and tuition.teacher == teacher:
            return Application.objects.filter(tuition=tuition)
        
        if student:
            return Application.objects.filter(student=student)
        
        return Application.objects.none()

    def perform_create(self, serializer):
        tuition_id = self.kwargs.get("tuition_pk")
        tuition = get_object_or_404(Tuition, id=tuition_id)

        student = getattr(self.request.user, "student_info", None)
        if not student:
            raise PermissionDenied('Only students can apply for tuition')
            
        if Application.objects.filter(tuition=tuition, student=student).exists():
            raise PermissionDenied('You have already applied for this tuition')
            
        serializer.save(tuition=tuition, student=student)

    def perform_update(self, serializer):
        teacher = getattr(self.request.user, 'teacher_info', None)
        if not teacher:
            raise PermissionDenied('Only teachers can approve or update applications')
        serializer.save()

    def perform_destroy(self, instance):
        teacher = getattr(self.request.user, 'teacher_info', None)
        if not teacher:
            raise PermissionDenied('Only teachers can delete applications')
        instance.delete()


class ReviewViewSet(ModelViewSet):
    serializer_class = ReviewSerializer
    permission_classes = [ReviewPermission]

    def get_queryset(self):
        # CRITICAL: Check for Swagger schema generation FIRST
        if getattr(self, 'swagger_fake_view', False):
            return Review.objects.none()
            
        tuition_id = self.kwargs.get('tuition_pk')
        
        # If no tuition_id, return empty queryset
        if not tuition_id:
            return Review.objects.none()
        
        # SAFE: Use filter instead of get_object_or_404
        tuitions = Tuition.objects.filter(id=tuition_id)
        if not tuitions.exists():
            return Review.objects.none()
        
        tuition = tuitions.first()
            
        return Review.objects.filter(tuition=tuition)

    def perform_create(self, serializer):
        tuition_id = self.kwargs.get('tuition_pk')
        tuition = get_object_or_404(Tuition, id=tuition_id)

        student = getattr(self.request.user, 'student_info', None)
        if not student:
            raise PermissionDenied('Only students can post review')

        classroom = getattr(tuition, 'classroom', None)

        if not classroom:
            raise PermissionDenied('No student approved for this tuition')

        if classroom.student != student:
            raise PermissionDenied('You are not approved for this tuition')

        serializer.save(tuition=tuition, student=student)

    def perform_update(self, serializer):
        student = getattr(self.request.user, 'student_info', None)

        if not student or serializer.instance.student != student:
            raise PermissionDenied('You can only update your own review')

        serializer.save()

    def perform_destroy(self, instance):
        student = getattr(self.request.user, 'student_info', None)

        if not student or instance.student != student:
            raise PermissionDenied('You can only delete your own review')

        instance.delete()









# Add at the bottom of the file

from rest_framework.viewsets import GenericViewSet
from rest_framework.mixins import ListModelMixin
from rest_framework.permissions import IsAuthenticated
from django.db.models import Prefetch
from payments.models import Payment
from tuition.models import ClassRoom, Task
from tuition_applications.serializers import TeacherTuitionSerializer,StudentApplicationStatusSerializer,StudentClassroomDetailSerializer,StudentPaymentSerializer

class TeacherDashboardViewSet(ListModelMixin, GenericViewSet):
    """Dashboard for teachers: own tuitions with applications and classrooms"""
    permission_classes = [IsAuthenticated]
    serializer_class = TeacherTuitionSerializer
    
    def get_queryset(self):
        # Swagger fake view guard
        if getattr(self, 'swagger_fake_view', False):
            return Tuition.objects.none()
        
        teacher = getattr(self.request.user, 'teacher_info', None)
        if not teacher:
            return Tuition.objects.none()
        
        # Prefetch applications and classroom with tasks
        return Tuition.objects.filter(teacher=teacher).prefetch_related(
            Prefetch('applications', queryset=Application.objects.select_related('student__user')),
            Prefetch('classroom', queryset=ClassRoom.objects.select_related('student__user').prefetch_related(
                Prefetch('tasks', queryset=Task.objects.all())
            ))
        ).order_by('-id')


class StudentDashboardViewSet(ListModelMixin, GenericViewSet):
    """Dashboard for students: applications and enrolled classrooms with tasks and payments"""
    permission_classes = [IsAuthenticated]
    serializer_class = serializers.Serializer

    def get_queryset(self):
        return []
    
    def list(self, request, *args, **kwargs):
        if getattr(self, 'swagger_fake_view', False):
            return Response({})
        student = getattr(request.user, 'student_info', None)
        if not student:
            return Response({'detail': 'Not a student account.'}, status=403)
        
        # Applications
        applications = Application.objects.filter(student=student).select_related(
            'tuition__teacher__user'
        ).order_by('-id')
        app_serializer = StudentApplicationStatusSerializer(applications, many=True, context={'request': request})
        
        # Enrolled classrooms (approved tuitions)
        classrooms = ClassRoom.objects.filter(student=student).select_related(
            'tuition__teacher__user'
        ).prefetch_related(
            Prefetch('tasks', queryset=Task.objects.all())
        ).order_by('-id')
        class_serializer = StudentClassroomDetailSerializer(classrooms, many=True, context={'request': request})
        
        # Payment history
        payments = Payment.objects.filter(student=student, status='PAID').select_related('tuition').order_by('-created_at')
        payment_serializer = StudentPaymentSerializer(payments, many=True, context={'request': request})
        
        return Response({
            'applications': app_serializer.data,
            'enrolled_classrooms': class_serializer.data,
            'payments': payment_serializer.data
        })