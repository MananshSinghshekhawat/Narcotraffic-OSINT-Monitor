from django.urls import path
from . import views

urlpatterns = [
    # Account endpoints
    path('accounts/', views.AccountListView.as_view(), name='account-list'),
    path('accounts/<int:pk>/', views.AccountDetailView.as_view(), name='account-detail'),
    path('accounts/<int:pk>/update-risk/', views.AccountUpdateRiskView.as_view(), name='account-update-risk'),
    path('accounts/<int:pk>/posts/', views.AccountPostsView.as_view(), name='account-posts'),
    
    # Alert endpoints
    path('alerts/', views.AlertListView.as_view(), name='alert-list'),
    path('alerts/create/', views.AlertCreateView.as_view(), name='alert-create'),
    path('alerts/<int:pk>/update/', views.AlertUpdateView.as_view(), name='alert-update'),
    
    # Case endpoints
    path('cases/', views.CaseListView.as_view(), name='case-list'),
    path('cases/<int:pk>/', views.CaseDetailView.as_view(), name='case-detail'),
    path('cases/create/', views.CaseCreateView.as_view(), name='case-create'),
    path('cases/<int:pk>/update/', views.CaseUpdateView.as_view(), name='case-update'),
    path('cases/create-from-alert/', views.CaseCreateFromAlertView.as_view(), name='case-create-from-alert'),
    
    # Post endpoints
    path('posts/', views.PostListView.as_view(), name='post-list'),
    path('posts/<int:pk>/', views.PostDetailView.as_view(), name='post-detail'),
    
    # Network endpoints
    path('network-connections/', views.NetworkConnectionListView.as_view(), name='network-connection-list'),
    path('network-graph/', views.NetworkGraphView.as_view(), name='network-graph'),
    
    # Dashboard stats
    path('dashboard-stats/', views.DashboardStatsView.as_view(), name='dashboard-stats'),
]