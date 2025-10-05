from rest_framework import permissions
from tuition.models import ClassRoom
class IsTeacherOrStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and request.user.groups.filter(name='Teacher').exists()
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.is_staff:
            return True
        return hasattr(obj,'teacher') and obj.teacher.user == request.user
    
class IsStudentOrTeacher(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.method=='POST' and hasattr(request.user,'student_info'):
            return True
        if request.method not in ['POST',"PUT"] and hasattr(request.user,'teacher_info'):
            return True
        return False
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if hasattr(request.user,'teacher_info'):
            return obj.tuition.teacher.user == request.user
        return False
    
class ReviewPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and hasattr(request.user,'student_info')
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.is_staff:
            return True
        return hasattr(request.user,'student_info') and obj.tuition.classroom.student==getattr(request.user,'student_info',None)
    

from rest_framework import permissions

class ClassRoomPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated and (
                hasattr(request.user, 'teacher_info') or hasattr(request.user, 'student_info')
            )
        if request.method == 'POST':
            return False
        if request.method in ['PATCH', 'DELETE']:
            return hasattr(request.user, 'teacher_info')

        return False

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            teacher = getattr(request.user, 'teacher_info', None)
            student = getattr(request.user, 'student_info', None)
            return (teacher and obj.tuition.teacher == teacher) or (student and obj.student == student)
        if request.method in ['PATCH', 'DELETE']:
            teacher = getattr(request.user, 'teacher_info', None)
            return teacher and obj.tuition.teacher == teacher
        return False


class TaskPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        classroom_id = view.kwargs.get('classroom_pk')
        if not classroom_id:
            return False
        classroom = ClassRoom.objects.filter(id=classroom_id).select_related('tuition__teacher').first()
        if not classroom:
            return False
        teacher = getattr(request.user, 'teacher_info', None)
        return teacher and classroom.tuition.teacher == teacher