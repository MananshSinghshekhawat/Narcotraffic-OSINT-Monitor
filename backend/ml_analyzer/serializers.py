from rest_framework import serializers
from .models import ContentClassification, MLModel

class MLModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModel
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class ContentClassificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentClassification
        fields = '__all__'
        read_only_fields = ('created_at',)


class ClassifyContentSerializer(serializers.Serializer):
    text = serializers.CharField(required=False, allow_blank=True)
    image_url = serializers.URLField(required=False, allow_blank=True)
    image = serializers.ImageField(required=False)
    content_id = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        # Ensure at least one of text or image is provided
        if not data.get('text') and not data.get('image_url') and not data.get('image'):
            raise serializers.ValidationError("Either text, image_url, or image must be provided")
        
        return data