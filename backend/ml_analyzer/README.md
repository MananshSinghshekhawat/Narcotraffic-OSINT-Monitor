# AI/ML Content Classification System for Drug Trafficking Detection

## Overview

This module implements a content classification service for detecting drug trafficking-related content. It uses a multimodal approach combining text and image analysis to identify potentially illegal drug-related activities on social media platforms and other online sources.

## Architecture

### Text Classification Model
- **Approach**: Keyword-based analysis with pattern matching
- **Features**:
  - Drug-related keyword detection
  - High-risk phrase identification
  - Context pattern analysis
  - Weighted scoring system

### Image Classification Model
- **Approach**: Placeholder with basic image properties analysis
- **Features**:
  - Basic image dimension and format analysis
  - Placeholder for future ML-based object detection
  - URL and file path support

### Multimodal Fusion
- Combines text and image scores using weighted averaging
- Default weights: 70% text, 30% image
- Risk level categorization (low, medium, high)

## Implementation Details

### TextClassifier
The text classifier uses three different scoring methods:

1. **Keyword Score**: Detects presence of drug-related terms
2. **Phrase Score**: Identifies high-risk phrases indicating sales
3. **Context Score**: Uses regex patterns to detect suspicious contexts

Combined score = (0.2 × keyword_score) + (0.5 × phrase_score) + (0.3 × context_score)

### ImageClassifier
Currently uses basic image properties as a placeholder. In a production environment, this would be replaced with:
- CNN models (e.g., ResNet, EfficientNet)
- Object detection models (e.g., YOLO, Faster R-CNN)
- Pre-trained models fine-tuned on drug-related imagery

### Risk Level Categorization
- High Risk: Combined score ≥ 0.7
- Medium Risk: Combined score ≥ 0.4
- Low Risk: Combined score < 0.4

## API Endpoints

### POST /api/ml/classify/
Classifies content for drug-related risk

**Request Body:**
```json
{
  "text": "Optional text content to analyze",
  "image_url": "Optional URL to image",
  "image": "Optional image file upload",
  "content_id": "Optional unique identifier"
}
```

**Response:**
```json
{
  "success": true,
  "content_id": "Unique identifier",
  "result": {
    "text_analysis": {
      "keyword_score": 0.8,
      "phrase_score": 0.9,
      "context_score": 0.7,
      "combined_score": 0.83,
      "confidence": 0.83
    },
    "image_analysis": {
      "raw_score": 0.3,
      "risk_score": 0.3,
      "confidence": 0.5
    },
    "combined_risk_score": 0.71,
    "risk_level": "high",
    "confidence": 0.83
  }
}
```

### GET /api/ml/history/
Retrieves classification history with optional filtering

### GET /api/ml/detail/{content_id}/
Retrieves detailed results for a specific content classification

## Training Pipeline

The `TrainingPipeline` class provides a framework for developing more sophisticated ML models:

1. **Data Preparation**: Load and preprocess annotated datasets
2. **Text Model Training**: Fine-tune transformer models (BERT, RoBERTa) for drug detection
3. **Image Model Training**: Train CNN models (ResNet, Vision Transformer) for drug-related item detection

## Future Enhancements

### Text Model Improvements
- Fine-tune pre-trained transformers (BERT, RoBERTa) on drug detection datasets
- Implement named entity recognition for identifying specific drug types
- Add sentiment analysis to detect promotional language
- Include multilingual support for international drug trafficking detection

### Image Model Improvements
- Implement object detection models trained on drug-related items
- Add image classification for pills, packaging, and paraphernalia
- Include OCR for text detection in images
- Add image similarity detection to identify known drug-related content

### Advanced Fusion Techniques
- Attention mechanisms to weight modalities based on content type
- Ensemble methods combining multiple models
- Uncertainty quantification for risk assessment

## Training Process for Real Implementation

To train models using an annotated dataset:

1. **Prepare Training Data**:
   - Collect social media posts with text and images
   - Annotate with drug-related risk labels
   - Split into training, validation, and test sets

2. **Text Model Training**:
   - Fine-tune a transformer model (e.g., BERT) on the annotated text data
   - Use cross-validation to optimize hyperparameters
   - Evaluate using precision, recall, and F1-score

3. **Image Model Training**:
   - Train a CNN (e.g., ResNet) on drug-related images
   - Use data augmentation to increase dataset diversity
   - Implement transfer learning from pre-trained models

4. **Multimodal Integration**:
   - Combine text and image models using attention mechanisms
   - Optimize fusion weights based on validation performance
   - Implement ensemble methods for improved accuracy

## Security and Privacy Considerations

- All API endpoints require authentication
- Content is stored with unique identifiers for tracking
- Classification results are logged for audit purposes
- Data is encrypted in transit using HTTPS

## Performance Considerations

- The current implementation uses keyword-based text analysis for speed
- Image analysis is currently basic but can be enhanced with GPU acceleration
- Caching mechanisms can be implemented for frequently analyzed content
- Asynchronous processing can be added for large-scale analysis