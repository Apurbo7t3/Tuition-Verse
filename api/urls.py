from django.urls import path, include
from rest_framework_nested import routers
from tuition_applications.views import (
    TuitionViewSet,
    ApplicationViewSet,
    ReviewViewSet,
    TeacherDashboardViewSet,
    StudentDashboardViewSet,
)
from tuition.views import ClassRoomViewSet, TaskViewSet

router = routers.DefaultRouter()
router.register("tuitions", TuitionViewSet, basename="tuitions")
router.register("teacher/dashboard", TeacherDashboardViewSet, basename="teacher-dashboard")
router.register("student/dashboard", StudentDashboardViewSet, basename="student-dashboard")

# Nested routes for tuitions
tuition_router = routers.NestedDefaultRouter(router, "tuitions", lookup="tuition")
tuition_router.register("applications", ApplicationViewSet, basename="applications")
tuition_router.register("classroom", ClassRoomViewSet, basename="classroom")
tuition_router.register("reviews", ReviewViewSet, basename="reviews")

# Nested routes for classroom tasks
classroom_router = routers.NestedDefaultRouter(tuition_router, "classroom", lookup="classroom")
classroom_router.register("tasks", TaskViewSet, basename="tasks")

urlpatterns = [
    path("", include(router.urls)),
    path("", include(tuition_router.urls)),
    path("", include(classroom_router.urls)),
    path('', include('users.urls')),
]