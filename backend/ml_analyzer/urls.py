from django.urls import path
from . import views

urlpatterns = [
    path('classify/', views.classify_content, name='classify_content'),
    path('history/', views.get_classification_history, name='get_classification_history'),
    path('detail/<str:content_id>/', views.get_classification_detail, name='get_classification_detail'),
]