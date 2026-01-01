from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.SignupView.as_view(), name='signup'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('user/', views.UserDetailView.as_view(), name='user-detail'),
    path('admin-only/', views.AdminOnlyView.as_view(), name='admin-only'),
    path('analyst-only/', views.AnalystOnlyView.as_view(), name='analyst-only'),
    # JWT token endpoints are defined in main urls.py
]