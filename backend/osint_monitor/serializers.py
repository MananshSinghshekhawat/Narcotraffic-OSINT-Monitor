from rest_framework import serializers
from .models import Account, Alert, Post, Case, CaseEvidence, NetworkConnection, OSINTArtifact
from authentication.serializers import UserSerializer


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = '__all__'


class AccountUpdateRiskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ['risk_score']


class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = '__all__'


class AlertSerializer(serializers.ModelSerializer):
    account = AccountSerializer(read_only=True)
    
    class Meta:
        model = Alert
        fields = '__all__'


class CaseEvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CaseEvidence
        fields = '__all__'


class CaseSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    main_account = AccountSerializer(read_only=True)
    evidence = CaseEvidenceSerializer(many=True, read_only=True)
    
    class Meta:
        model = Case
        fields = '__all__'


class NetworkConnectionSerializer(serializers.ModelSerializer):
    source_account = AccountSerializer(read_only=True)
    target_account = AccountSerializer(read_only=True)
    
    class Meta:
        model = NetworkConnection
        fields = '__all__'


class OSINTArtifactSerializer(serializers.ModelSerializer):
    class Meta:
        model = OSINTArtifact
        fields = '__all__'


class AccountDetailSerializer(serializers.ModelSerializer):
    osint_artifacts = OSINTArtifactSerializer(many=True, read_only=True)
    alerts = AlertSerializer(many=True, read_only=True)
    posts = PostSerializer(many=True, read_only=True)
    
    class Meta:
        model = Account
        fields = '__all__'