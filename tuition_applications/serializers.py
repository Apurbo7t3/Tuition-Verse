from rest_framework import serializers
from tuition_applications.models import Tuition,Application,Review
from users.models import User


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Review
        fields=['id','student','tuition','comment','rating']
        read_only_fields=['id','student','tuition']


class TuitionSerializer(serializers.ModelSerializer):
    reviews=ReviewSerializer(many=True,read_only=True)
    class Meta:
        model=Tuition
        fields=['id','subject','description','class_detail','time_from','time_to','days_in_week','available','duration','price','reviews']
        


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
        
    


