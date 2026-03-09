from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer,UserSerializer as BaseUserSerializer
from users.models import User
from rest_framework import serializers
from .models import Teacher, Student

class UserCreateSerializer(BaseUserCreateSerializer):
    class Meta(BaseUserCreateSerializer.Meta):
        model=User
        fields=['first_name','last_name','username','email','role','password']


class UserSerializer(BaseUserSerializer):
    class Meta(BaseUserSerializer.Meta):
        ref_name='CustomUser'
        model=User
        fields=['first_name','last_name','username','email','role']


class TeacherProfileSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')
    email = serializers.EmailField(source='user.email')
    username = serializers.CharField(source='user.username', read_only=True)
    role = serializers.CharField(source='user.role', read_only=True)
    
    profile_picture = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = Teacher
        fields = [
            'first_name', 'last_name', 'email', 'username', 'role',
            'specialization', 'experience', 'bio', 'phone', 
            'profile_picture', 'earning'
        ]
        read_only_fields = ['earning']

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        user = instance.user
        
        if 'first_name' in user_data:
            user.first_name = user_data['first_name']
        if 'last_name' in user_data:
            user.last_name = user_data['last_name']
        if 'email' in user_data:
            user.email = user_data['email']
        user.save()

        if 'profile_picture' in validated_data:
            instance.profile_picture = validated_data.pop('profile_picture')

        return super().update(instance, validated_data)


class StudentProfileSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')
    email = serializers.EmailField(source='user.email')
    username = serializers.CharField(source='user.username', read_only=True)
    role = serializers.CharField(source='user.role', read_only=True)
    
    profile_picture = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = Student
        fields = [
            'first_name', 'last_name', 'email', 'username', 'role',
            'institution', 'class_detail', 'bio', 'phone', 'profile_picture'
        ]

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        user = instance.user
        
        if 'first_name' in user_data:
            user.first_name = user_data['first_name']
        if 'last_name' in user_data:
            user.last_name = user_data['last_name']
        if 'email' in user_data:
            user.email = user_data['email']
        user.save()

        if 'profile_picture' in validated_data:
            instance.profile_picture = validated_data.pop('profile_picture')

        return super().update(instance, validated_data)