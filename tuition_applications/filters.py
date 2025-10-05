from django_filters.rest_framework import FilterSet
from tuition_applications.models import Tuition
class tuitionFilter(FilterSet):
    class Meta:
        model=Tuition
        fields={
            'subject':['exact'],
            'price':['lt','gt']
        }