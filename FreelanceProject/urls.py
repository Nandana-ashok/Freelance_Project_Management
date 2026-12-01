"""
URL configuration for FreelanceProject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from freelance import views
from rest_framework_simplejwt.views import TokenObtainPairView,TokenRefreshView


urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/',views.SignupView.as_view()),

    path('users/',views.UserListRetrieveDeleteView.as_view()),
    path('users/<int:pk>/',views.UserListRetrieveDeleteView.as_view()),

    path('projects/',views.ProjectCreateListView.as_view()),
    path('projects/<int:pk>/',views.ProjectRetrieveUpdateDeleteView.as_view()),

    path('projects/<int:id>/members/',views.ProjectMemberListCreateDeleteView.as_view()),
    path('projects/<int:id>/members/<int:member_id>/',views.ProjectMemberListCreateDeleteView.as_view()),
    
    path('jwt_login/',TokenObtainPairView.as_view()),
    path('jwt_refresh/',TokenRefreshView.as_view()),
    path('jwt_logout/',views.JWT_Logout.as_view()),
    
    path('requests/',views.ProjectRequestCreateListView.as_view()),
    path('requests/<int:id>/status/',views.ProjectRequestUpdateView.as_view()),
    path('requests/<int:id>/cancel/',views.ProjectRequestDeleteView.as_view()),

    path('projects/tasks/',views.TaskListCreateView.as_view()),
    path('projects/tasks/<int:id>/',views.TaskRetreivalUpdateDeleteView.as_view()),
    path('projects/tasks/<int:id>/status/',views.TaskStatusUpdateView.as_view())
    
]
