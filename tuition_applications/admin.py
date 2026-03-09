from django.contrib import admin
from .models import Tuition, Application, Review
# Register your models here.
admin.site.register(Tuition)
admin.site.register(Application)
admin.site.register(Review)