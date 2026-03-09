from rest_framework import serializers
from tuition_applications.models import Tuition,Application,Review
from tuition.models import ClassRoom,Task
from payments.models import Payment
from users.models import User


class ReviewSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    class Meta:
        model=Review
        fields=['id','student','student_name','tuition','comment','rating']
        read_only_fields=['id','student','tuition']


class TuitionSerializer(serializers.ModelSerializer):
    reviews=ReviewSerializer(many=True,read_only=True)
    teacher_name = serializers.CharField(source='teacher.user.get_full_name', read_only=True)
    image = serializers.ImageField(required=False, allow_null=True)
    class Meta:
        model=Tuition
        fields=['id','subject','description','class_detail','image','time_from','time_to','days_in_week','available','duration','price','reviews','teacher_name']
        


class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model=Application
        fields=['id','tuition','student','is_approved']
        read_only_fields=['tuition','student']

    def get_fields(self):
        fields= super().get_fields()
        request=self.context.get('request')
        user=getattr(request,'user',None)
        if user and hasattr(user,'student_info'):
            fields['is_approved'].read_only = True
        if user and hasattr(user, 'teacher_info'):
            fields['is_approved'].read_only = False

        return fields



# Add after existing serializers

class TeacherApplicationSerializer(serializers.ModelSerializer):
    """Simplified application for teacher dashboard"""
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    student_username = serializers.CharField(source='student.user.username', read_only=True)
    
    class Meta:
        model = Application
        fields = ['id', 'student_name', 'student_username', 'is_approved']


class TeacherTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status']


class TeacherClassroomSerializer(serializers.ModelSerializer):
    """Classroom details for teacher dashboard"""
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    tasks = TeacherTaskSerializer(many=True, read_only=True)
    
    class Meta:
        model = ClassRoom
        fields = ['id', 'student_name', 'tasks']


class TeacherTuitionSerializer(serializers.ModelSerializer):
    """Tuition with nested applications and classroom for teacher dashboard"""
    applications = TeacherApplicationSerializer(many=True, read_only=True)
    classroom = TeacherClassroomSerializer(read_only=True)
    total_applications = serializers.IntegerField(source='applications.count', read_only=True)
    
    class Meta:
        model = Tuition
        fields = [
            'id', 'subject', 'class_detail', 'price', 'available',
            'applications', 'classroom', 'total_applications'
        ]
        read_only_fields = []


# Student dashboard serializers

class StudentTuitionInfoSerializer(serializers.ModelSerializer):
    """Basic tuition info for student dashboard"""
    teacher_name = serializers.CharField(source='teacher.user.get_full_name', read_only=True)
    
    class Meta:
        model = Tuition
        fields = ['id', 'subject', 'class_detail', 'price', 'teacher_name']


class StudentApplicationStatusSerializer(serializers.ModelSerializer):
    """Application with tuition details for student"""
    tuition = StudentTuitionInfoSerializer(read_only=True)
    
    class Meta:
        model = Application
        fields = ['id', 'tuition', 'is_approved']


class StudentTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status']


class StudentClassroomDetailSerializer(serializers.ModelSerializer):
    """Classroom with tuition and tasks for student"""
    tuition = StudentTuitionInfoSerializer(read_only=True)
    tasks = StudentTaskSerializer(many=True, read_only=True)
    teacher_name = serializers.CharField(source='tuition.teacher.user.get_full_name', read_only=True)
    
    class Meta:
        model = ClassRoom
        fields = ['id', 'tuition', 'teacher_name', 'tasks']


class StudentPaymentSerializer(serializers.ModelSerializer):
    """Payment history for student"""
    tuition_subject = serializers.CharField(source='tuition.subject', read_only=True)
    
    class Meta:
        model = Payment
        fields = ['id','tuition' ,'tuition_subject', 'amount', 'transaction_id', 'status']
        
    


