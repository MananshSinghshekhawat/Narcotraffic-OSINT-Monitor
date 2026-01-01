from django.db import models

class MLModel(models.Model):
    """
    Model to store information about ML models
    """
    name = models.CharField(max_length=255)
    description = models.TextField()
    model_type = models.CharField(max_length=100)  # 'text', 'image', 'multimodal'
    version = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} v{self.version}"


class ContentClassification(models.Model):
    """
    Model to store content classification results
    """
    content_id = models.CharField(max_length=255, unique=True)
    text_content = models.TextField(blank=True, null=True)
    image_url = models.URLField(blank=True, null=True)
    text_risk_score = models.FloatField(default=0.0)
    image_risk_score = models.FloatField(default=0.0)
    combined_risk_score = models.FloatField(default=0.0)
    risk_level = models.CharField(max_length=20)  # 'low', 'medium', 'high'
    classification_result = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Classification {self.content_id} - Risk: {self.combined_risk_score}"