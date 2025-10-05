from rest_framework import serializers
from .models import ClassRoom,Task

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status']


class ClassRoomSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = ClassRoom
        fields = ['id','tuition','student','tasks']
        