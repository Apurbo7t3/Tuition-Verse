from rest_framework import generics, permissions
from rest_framework.parsers import MultiPartParser, FormParser,JSONParser
from django.shortcuts import get_object_or_404
from .models import Teacher, Student
from .serializers import TeacherProfileSerializer, StudentProfileSerializer

class TeacherProfileView(generics.RetrieveUpdateAPIView):
    """Get and update teacher profile with user fields"""
    serializer_class = TeacherProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]


    def get_object(self):
        return get_object_or_404(Teacher, user=self.request.user)


class StudentProfileView(generics.RetrieveUpdateAPIView):
    """Get and update student profile with user fields"""
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser,JSONParser]

    def get_object(self):
        return get_object_or_404(Student, user=self.request.user)