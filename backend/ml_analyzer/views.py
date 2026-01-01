from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import ContentClassification
from .content_classifier import MultimodalFusionModel
from .serializers import ClassifyContentSerializer, ContentClassificationSerializer
import json
import logging
import tempfile
import os

logger = logging.getLogger(__name__)

# Initialize the classifier globally to avoid reloading for each request
classifier = MultimodalFusionModel()


@csrf_exempt
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def classify_content(request):
    """
    API endpoint to classify content for drug-related risk
    Accepts text content and/or image URL/file
    """
    serializer = ClassifyContentSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({'success': False, 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get validated data
        text_content = serializer.validated_data.get('text', '')
        image_url = serializer.validated_data.get('image_url', '')
        image_file = request.FILES.get('image', None)
        content_id = serializer.validated_data.get('content_id', '')
        
        # Temporary file to store image if uploaded
        temp_image_path = None
        
        if image_file:
            # Save uploaded image to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(image_file.name)[1]) as temp_file:
                for chunk in image_file.chunks():
                    temp_file.write(chunk)
                temp_image_path = temp_file.name
        
        # Perform classification
        result = classifier.classify(
            text=text_content,
            image_path=temp_image_path,
            image_url=image_url if not image_file else None
        )
        
        # Generate content ID if not provided
        if not content_id:
            import uuid
            content_id = str(uuid.uuid4())
        
        # Create or update content classification record
        classification, created = ContentClassification.objects.get_or_create(
            content_id=content_id,
            defaults={
                'text_content': text_content,
                'image_url': image_url,
                'text_risk_score': result['text_analysis']['combined_score'] if result['text_analysis'] else 0.0,
                'image_risk_score': result['image_analysis']['risk_score'] if result['image_analysis'] else 0.0,
                'combined_risk_score': result['combined_risk_score'],
                'risk_level': result['risk_level'],
                'classification_result': result
            }
        )
        
        # Clean up temporary file if it was created
        if temp_image_path and os.path.exists(temp_image_path):
            os.unlink(temp_image_path)
        
        # Return classification result
        return Response({
            'success': True,
            'content_id': content_id,
            'result': result
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        # Clean up temporary file in case of error
        if temp_image_path and os.path.exists(temp_image_path):
            os.unlink(temp_image_path)
        
        logger.error(f"Error in classify_content: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_classification_history(request):
    """
    API endpoint to get classification history
    """
    try:
        # Get query parameters for filtering
        limit = int(request.query_params.get('limit', 10))
        risk_level = request.query_params.get('risk_level', None)
        
        # Build query
        queryset = ContentClassification.objects.all().order_by('-created_at')
        
        if risk_level:
            queryset = queryset.filter(risk_level=risk_level)
        
        # Limit results
        classifications = queryset[:limit]
        
        results = []
        for classification in classifications:
            results.append({
                'content_id': classification.content_id,
                'text_content': classification.text_content,
                'image_url': classification.image_url,
                'text_risk_score': classification.text_risk_score,
                'image_risk_score': classification.image_risk_score,
                'combined_risk_score': classification.combined_risk_score,
                'risk_level': classification.risk_level,
                'created_at': classification.created_at.isoformat(),
            })
        
        return Response({
            'success': True,
            'count': len(results),
            'classifications': results
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in get_classification_history: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_classification_detail(request, content_id):
    """
    API endpoint to get details of a specific classification
    """
    try:
        classification = ContentClassification.objects.get(content_id=content_id)
        
        return Response({
            'success': True,
            'classification': {
                'content_id': classification.content_id,
                'text_content': classification.text_content,
                'image_url': classification.image_url,
                'text_risk_score': classification.text_risk_score,
                'image_risk_score': classification.image_risk_score,
                'combined_risk_score': classification.combined_risk_score,
                'risk_level': classification.risk_level,
                'classification_result': classification.classification_result,
                'created_at': classification.created_at.isoformat(),
            }
        }, status=status.HTTP_200_OK)
        
    except ContentClassification.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Classification not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error in get_classification_detail: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)