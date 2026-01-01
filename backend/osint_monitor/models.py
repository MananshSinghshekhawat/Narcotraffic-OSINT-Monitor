from django.db import models
from django.contrib.auth import get_user_model
from authentication.models import User
import re


class Account(models.Model):
    PLATFORM_CHOICES = [
        ('twitter', 'Twitter'),
        ('instagram', 'Instagram'),
        ('facebook', 'Facebook'),
        ('telegram', 'Telegram'),
        ('youtube', 'YouTube'),
        ('tiktok', 'TikTok'),
        ('other', 'Other'),
    ]
    
    username = models.CharField(max_length=100, unique=True)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    bio = models.TextField(blank=True, null=True)
    risk_score = models.IntegerField(default=0, help_text="Risk score from 0-100")
    is_suspicious = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.username} ({self.platform})"
    
    class Meta:
        ordering = ['-risk_score']


class Alert(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_review', 'In Review'),
        ('closed', 'Closed'),
    ]
    
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='alerts')
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Alert: {self.account.username} - {self.title}"
    
    class Meta:
        ordering = ['-created_at']


class Post(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='posts')
    post_id = models.CharField(max_length=200, unique=True)
    content = models.TextField()
    image_url = models.URLField(blank=True, null=True)
    platform = models.CharField(max_length=20)
    posted_at = models.DateTimeField()
    risk_score = models.IntegerField(default=0)
    is_flagged = models.BooleanField(default=False)
    FLAG_TYPE_CHOICES = [
        ('drug-related', 'Drug-related'),
        ('trafficking', 'Trafficking'),
    ]
    flag_type = models.CharField(max_length=20, choices=FLAG_TYPE_CHOICES, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Post by {self.account.username} on {self.posted_at.date()}"
    
    class Meta:
        ordering = ['-posted_at']


class Case(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('closed', 'Closed'),
        ('archived', 'Archived'),
    ]
    
    case_id = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=200)
    summary = models.TextField()
    main_account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, related_name='cases')
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_cases')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Case {self.case_id}: {self.title}"
    
    class Meta:
        ordering = ['-created_at']


class CaseEvidence(models.Model):
    EVIDENCE_TYPE_CHOICES = [
        ('post', 'Post'),
        ('message', 'Message'),
        ('image', 'Image'),
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('other', 'Other'),
    ]
    
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='evidence')
    evidence_type = models.CharField(max_length=20, choices=EVIDENCE_TYPE_CHOICES)
    description = models.TextField()
    source_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Evidence for {self.case.case_id}: {self.evidence_type}"
    
    class Meta:
        ordering = ['-created_at']


class NetworkConnection(models.Model):
    CONNECTION_TYPE_CHOICES = [
        ('follow', 'Follows'),
        ('mention', 'Mentions'),
        ('comment', 'Comments'),
        ('share', 'Shares'),
        ('message', 'Direct Message'),
        ('hashtag', 'Common Hashtag'),
        ('other', 'Other'),
    ]
    
    source_account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='outgoing_connections')
    target_account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='incoming_connections')
    connection_type = models.CharField(max_length=20, choices=CONNECTION_TYPE_CHOICES)
    strength = models.FloatField(default=1.0, help_text="Connection strength from 0.0 to 1.0")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.source_account.username} -> {self.connection_type} -> {self.target_account.username}"
    
    class Meta:
        unique_together = ('source_account', 'target_account', 'connection_type')
        ordering = ['-created_at']


class OSINTArtifact(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='osint_artifacts')
    extracted_emails = models.TextField(blank=True, help_text="Comma-separated list of extracted emails")
    extracted_phone_numbers = models.TextField(blank=True, help_text="Comma-separated list of extracted phone numbers")
    extracted_payment_handles = models.TextField(blank=True, help_text="Comma-separated list of extracted payment handles (PayPal, Venmo, etc.)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"OSINT Artifact for {self.account.username}"
    
    class Meta:
        ordering = ['-created_at']

