from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, UpdateAPIView, DestroyAPIView
from django.shortcuts import get_object_or_404
from .models import Account, Alert, Post, Case, CaseEvidence, NetworkConnection
from .serializers import (
    AccountSerializer, 
    AlertSerializer, 
    PostSerializer, 
    CaseSerializer, 
    CaseEvidenceSerializer, 
    NetworkConnectionSerializer,
    AccountDetailSerializer,
    AccountUpdateRiskSerializer
)
from django.db.models import Q
from django.utils import timezone
from datetime import datetime, timedelta


class AccountListView(ListAPIView):
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Account.objects.all()
        
        # Filter by platform
        platform = self.request.query_params.get('platform', None)
        if platform:
            queryset = queryset.filter(platform=platform)
        
        # Filter by risk level
        risk_min = self.request.query_params.get('risk_min', None)
        risk_max = self.request.query_params.get('risk_max', None)
        if risk_min:
            queryset = queryset.filter(risk_score__gte=risk_min)
        if risk_max:
            queryset = queryset.filter(risk_score__lte=risk_max)
        
        # Search by username
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search)
            )
        
        return queryset.order_by('-risk_score')


class AccountDetailView(RetrieveAPIView):
    queryset = Account.objects.all()
    serializer_class = AccountDetailSerializer
    permission_classes = [IsAuthenticated]


class AlertListView(ListAPIView):
    serializer_class = AlertSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Alert.objects.all()
        
        # Filter by status
        status_param = self.request.query_params.get('status', None)
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        # Filter by account
        account_id = self.request.query_params.get('account_id', None)
        if account_id:
            queryset = queryset.filter(account_id=account_id)
        
        # Search by title or description
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(description__icontains=search)
            )
        
        return queryset


class AlertCreateView(CreateAPIView):
    serializer_class = AlertSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save()


class CaseListView(ListAPIView):
    serializer_class = CaseSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Case.objects.all()
        
        # Filter by status
        status_param = self.request.query_params.get('status', None)
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        # Filter by owner
        owner_id = self.request.query_params.get('owner_id', None)
        if owner_id:
            queryset = queryset.filter(owner_id=owner_id)
        
        # Filter by main account
        account_id = self.request.query_params.get('account_id', None)
        if account_id:
            queryset = queryset.filter(main_account_id=account_id)
        
        # Search by title or summary
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(summary__icontains=search)
            )
        
        return queryset


class CaseDetailView(RetrieveAPIView):
    queryset = Case.objects.all()
    serializer_class = CaseSerializer
    permission_classes = [IsAuthenticated]


class CaseCreateView(CreateAPIView):
    serializer_class = CaseSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        # Set the owner to the current user
        serializer.save(owner=self.request.user)


class CaseCreateFromAlertView(CreateAPIView):
    serializer_class = CaseSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        # Set the owner to the current user
        serializer.save(owner=self.request.user)


class CaseUpdateView(UpdateAPIView):
    queryset = Case.objects.all()
    serializer_class = CaseSerializer
    permission_classes = [IsAuthenticated]


class AlertUpdateView(UpdateAPIView):
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_update(self, serializer):
        # Additional logic can be added here
        serializer.save()


class AccountUpdateRiskView(UpdateAPIView):
    queryset = Account.objects.all()
    serializer_class = AccountUpdateRiskSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_update(self, serializer):
        # Additional logic can be added here
        serializer.save()


class PostListView(ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Post.objects.all()
        
        # Filter by account
        account_id = self.request.query_params.get('account', None)
        if account_id:
            queryset = queryset.filter(account_id=account_id)
        
        # Filter by date range
        date_from = self.request.query_params.get('date_from', None)
        date_to = self.request.query_params.get('date_to', None)
        if date_from:
            queryset = queryset.filter(posted_at__gte=date_from)
        if date_to:
            queryset = queryset.filter(posted_at__lte=date_to)
        
        return queryset.order_by('-posted_at')


class PostDetailView(RetrieveAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]


class AccountPostsView(ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        account_id = self.kwargs['pk']
        return Post.objects.filter(account_id=account_id).order_by('-posted_at')


class NetworkConnectionListView(ListAPIView):
    serializer_class = NetworkConnectionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = NetworkConnection.objects.all()
        
        # Filter by connection type
        connection_type = self.request.query_params.get('type', None)
        if connection_type:
            queryset = queryset.filter(connection_type=connection_type)
        
        # Filter by source account
        source_account_id = self.request.query_params.get('source_account', None)
        if source_account_id:
            queryset = queryset.filter(source_account_id=source_account_id)
        
        # Filter by target account
        target_account_id = self.request.query_params.get('target_account', None)
        if target_account_id:
            queryset = queryset.filter(target_account_id=target_account_id)
        
        return queryset


class NetworkGraphView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Returns network data in a format suitable for visualization
        """
        # Get filters
        risk_min = request.query_params.get('risk_min', 0)
        risk_max = request.query_params.get('risk_max', 100)
        platform = request.query_params.get('platform', None)
        days = request.query_params.get('days', 30)  # Default to last 30 days
        
        # Get accounts based on filters
        accounts = Account.objects.filter(
            risk_score__gte=risk_min,
            risk_score__lte=risk_max
        )
        
        if platform:
            accounts = accounts.filter(platform=platform)
        
        # Get connections within the time frame
        date_limit = timezone.now() - timedelta(days=int(days))
        connections = NetworkConnection.objects.filter(
            created_at__gte=date_limit
        )
        
        # Apply account filters to connections
        account_ids = [acc.id for acc in accounts]
        connections = connections.filter(
            source_account_id__in=account_ids,
            target_account_id__in=account_ids
        )
        
        # Prepare data for network visualization
        nodes = []
        edges = []
        
        # Add accounts as nodes
        for account in accounts:
            node = {
                'id': account.id,
                'label': account.username,
                'platform': account.platform,
                'risk_score': account.risk_score,
                'group': 'account',
            }
            nodes.append(node)
        
        # Add connections as edges
        for connection in connections:
            edge = {
                'from': connection.source_account_id,
                'to': connection.target_account_id,
                'label': connection.connection_type,
                'strength': connection.strength,
                'type': connection.connection_type,
            }
            edges.append(edge)
        
        return Response({
            'nodes': nodes,
            'edges': edges,
        })


# Additional views for specific functionality
class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Returns dashboard statistics
        """
        # Total monitored posts (today)
        today = timezone.now().date()
        posts_today = Post.objects.filter(
            posted_at__date=today
        ).count()
        
        # Total monitored posts (7 days)
        seven_days_ago = timezone.now() - timedelta(days=7)
        posts_7_days = Post.objects.filter(
            posted_at__gte=seven_days_ago
        ).count()
        
        # High-risk accounts (risk score >= 70)
        high_risk_accounts = Account.objects.filter(
            risk_score__gte=70
        ).count()
        
        # New cases created (today)
        cases_today = Case.objects.filter(
            created_at__date=today
        ).count()
        
        # Recent alerts
        recent_alerts = Alert.objects.filter(
            created_at__gte=seven_days_ago
        ).count()
        
        return Response({
            'total_monitored_posts_today': posts_today,
            'total_monitored_posts_7_days': posts_7_days,
            'high_risk_accounts': high_risk_accounts,
            'new_cases_created': cases_today,
            'recent_alerts': recent_alerts,
        })