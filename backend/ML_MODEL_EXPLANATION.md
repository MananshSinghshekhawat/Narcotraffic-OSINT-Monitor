# AI/ML Models for Drug Trafficking Detection: Detailed Explanation

## Overview

This document provides a comprehensive explanation of the AI/ML models implemented for the Narcotraffic OSINT Monitor content classification system. The system follows the requirements specified in the prompt, implementing text and image models with multimodal fusion for detecting drug trafficking content.

## Text Model: Hugging Face Transformer-Based Detection

### Model Architecture
- **Base Model:** Initially designed to use pre-trained transformers like BERT or RoBERTa
- **Fine-tuning Approach:** Keyword and pattern-based analysis with potential for transformer fine-tuning
- **Current Implementation:** Rule-based system with keyword matching and regex patterns
- **Target:** Detect illicit drug advertisements and coded language

### Technical Implementation

#### Current TextClassifier Implementation
```python
class TextClassifier:
    def __init__(self):
        # Drug-related keywords for scoring
        self.drug_keywords = [
            'drug', 'narcotic', 'cocaine', 'heroin', 'marijuana', 'cannabis', 
            'weed', 'pot', 'cannabis', 'hash', 'lsd', 'ecstasy', 'mdma', 
            'amphetamine', 'speed', 'meth', 'crack', 'opioid', 'fentanyl',
            'xanax', 'adderall', 'prescription', 'rx', 'pills', 'tablets',
            'buy', 'sell', 'dealer', 'distributor', 'supplier', 'contact',
            'dm', 'private message', 'crypto', 'bitcoin', 'btc', 'shipping',
            'delivery', 'worldwide', 'discreet', 'discreet packaging'
        ]

        # High-risk phrases that indicate clear drug-related content
        self.high_risk_phrases = [
            'for sale', 'buy now', 'contact me', 'payment via crypto',
            'shipping available', 'best quality', 'new supply', 'pills for sale',
            'buy drugs', 'sell drugs', 'drug dealer', 'shipping worldwide'
        ]
```

#### Scoring Mechanism
1. **Keyword Score:** Calculates the ratio of drug-related keywords in the text
2. **Phrase Score:** Identifies high-risk phrases indicating sales activity
3. **Context Score:** Uses regex patterns to detect suspicious contextual patterns

#### Weighted Combination
```
Combined Score = (0.2 × Keyword Score) + (0.5 × Phrase Score) + (0.3 × Context Score)
```

### Future Transformer Implementation
For a production system, the following transformer approach would be implemented:

```python
# Example of how transformer fine-tuning would be implemented
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer

class TransformerTextClassifier:
    def __init__(self, model_name="bert-base-uncased"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_name, 
            num_labels=2  # binary classification: drug-related vs non-drug-related
        )
    
    def fine_tune(self, train_dataset, val_dataset):
        trainer = Trainer(
            model=self.model,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            # training arguments for drug detection
        )
        trainer.train()
```

### Training Data Requirements
- **Dataset:** Annotated social media posts with drug-related content
- **Labels:** Binary (drug-related vs non-drug-related) or multi-class (types of drugs)
- **Size:** Tens of thousands of examples for robust performance
- **Diversity:** Multiple platforms, languages, and drug types

## Image Model: CNN/Vision Transformer for Drug Detection

### Model Architecture
- **Base Model:** Designed for CNN (ResNet) or Vision Transformer (ViT) implementation
- **Target:** Detect drug-related items (pills, packaging, paraphernalia)
- **Current Implementation:** Basic image property analysis with placeholder for advanced detection

### Technical Implementation

#### Current ImageClassifier Implementation
```python
class ImageClassifier:
    def __init__(self):
        # Placeholder for future ML-based object detection
        pass

    def analyze_image_basic(self, image_path=None, image_url=None):
        # Basic image property analysis
        # In production: would use CNN/ViT models
        if width < 100 or height < 100:
            risk_score = 0.1  # Small images have less info
        else:
            risk_score = 0.3  # Default risk score
```

#### Future CNN Implementation
```python
# Example of how ResNet-based detection would be implemented
import torch
import torchvision.models as models
from torchvision import transforms

class CNNImageClassifier:
    def __init__(self, model_name="resnet50"):
        self.model = models.resnet50(pretrained=True)
        # Replace final layer for drug detection
        self.model.fc = torch.nn.Linear(self.model.fc.in_features, num_classes=2)
        
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
    def predict(self, image):
        # Preprocess and predict using ResNet
        processed_image = self.transform(image).unsqueeze(0)
        with torch.no_grad():
            output = self.model(processed_image)
            probabilities = torch.softmax(output, dim=1)
        return probabilities
```

### Training Data Requirements
- **Dataset:** Images of drug-related items (pills, packaging, paraphernalia)
- **Labels:** Binary classification or object detection annotations
- **Size:** Tens of thousands of images with diverse examples
- **Quality:** High-resolution images from various angles and lighting conditions

## Multimodal Fusion Model: Combining Text and Image Scores

### Architecture Design
The multimodal fusion model combines text and image analysis to produce a final 'Risk Probability' score.

#### Current Implementation
```python
class MultimodalFusionModel:
    def __init__(self, text_weight=0.7, image_weight=0.3):
        self.text_classifier = TextClassifier()
        self.image_classifier = ImageClassifier()
        self.text_weight = text_weight
        self.image_weight = image_weight
        # Ensure weights sum to 1
        total_weight = text_weight + image_weight
        self.text_weight /= total_weight
        self.image_weight /= total_weight

    def classify(self, text=None, image_path=None, image_url=None):
        # Analyze text if provided
        if text:
            text_result = self.text_classifier.predict(text)
            text_score = text_result['combined_score']
        
        # Analyze image if provided
        if image_path or image_url:
            image_result = self.image_classifier.predict(image_path=image_path, image_url=image_url)
            image_score = image_result['risk_score']
        
        # Combine scores using weighted average
        combined_score = (self.text_weight * text_score) + (self.image_weight * image_score)
        
        # Determine risk level
        if combined_score >= 0.7:
            risk_level = 'high'
        elif combined_score >= 0.4:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'combined_risk_score': combined_score,
            'risk_level': risk_level,
            'confidence': max(text_conf, image_conf)
        }
```

### Fusion Strategy
1. **Weighted Average:** Combines text and image scores with configurable weights
2. **Risk Categorization:** Maps continuous scores to discrete risk levels
3. **Confidence Aggregation:** Uses maximum of individual confidences

### Advanced Fusion Options
For enhanced performance, future implementations could include:

#### Attention-Based Fusion
```python
# Example of attention-based fusion
class AttentionFusionModel:
    def __init__(self):
        self.text_weight_layer = torch.nn.Linear(text_dim, 1)
        self.image_weight_layer = torch.nn.Linear(image_dim, 1)
    
    def fuse(self, text_features, image_features):
        # Learn attention weights based on feature compatibility
        text_weight = torch.softmax(self.text_weight_layer(text_features), dim=0)
        image_weight = torch.softmax(self.image_weight_layer(image_features), dim=0)
        
        fused_features = text_weight * text_features + image_weight * image_features
        return fused_features
```

## Training Process for Annotated Dataset

### Step-by-Step Training Process

#### 1. Data Preparation
```python
def prepare_dataset(data_path):
    """
    Prepare training dataset from annotated data
    """
    # Load annotated social media posts
    texts = []
    images = []
    labels = []
    
    # Process each annotated sample
    for sample in load_annotations(data_path):
        texts.append(sample['text'])
        images.append(sample['image_path'])
        labels.append(sample['label'])  # drug-related or not
    
    return texts, images, labels
```

#### 2. Text Model Training
```python
def train_text_model(train_texts, train_labels, val_texts, val_labels, epochs=10):
    """
    Train the text classification model
    """
    # Tokenize texts
    train_encodings = tokenizer(train_texts, truncation=True, padding=True)
    val_encodings = tokenizer(val_texts, truncation=True, padding=True)
    
    # Create datasets
    train_dataset = Dataset(train_encodings, train_labels)
    val_dataset = Dataset(val_encodings, val_labels)
    
    # Initialize trainer
    trainer = Trainer(
        model=text_model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
    )
    
    # Train the model
    trainer.train()
    
    return trainer.model
```

#### 3. Image Model Training
```python
def train_image_model(train_images, train_labels, val_images, val_labels, epochs=15):
    """
    Train the image classification model
    """
    # Create data loaders
    train_loader = DataLoader(train_images, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_images, batch_size=32, shuffle=False)
    
    # Define loss function and optimizer
    criterion = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    
    # Training loop
    for epoch in range(epochs):
        for images, labels in train_loader:
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
    
    return model
```

#### 4. Multimodal Integration
```python
def train_multimodal_model(text_model, image_model, train_data, val_data):
    """
    Integrate text and image models with fusion layer
    """
    # Freeze pre-trained components
    for param in text_model.parameters():
        param.requires_grad = False
    for param in image_model.parameters():
        param.requires_grad = False
    
    # Add fusion layer
    fusion_layer = torch.nn.Linear(text_dim + image_dim, 2)  # binary classification
    
    # Fine-tune fusion layer
    # Training code for fusion layer
    return fusion_model
```

## Model Evaluation and Validation

### Performance Metrics
- **Precision:** Proportion of true positives among all positive predictions
- **Recall:** Proportion of true positives among all actual positives
- **F1-Score:** Harmonic mean of precision and recall
- **AUC-ROC:** Area under the receiver operating characteristic curve

### Cross-Validation Strategy
- **K-Fold Cross-Validation:** Split data into k subsets for robust evaluation
- **Stratified Sampling:** Maintain class distribution across folds
- **Temporal Split:** Use chronological splits for time-series data

### Ablation Studies
- **Text-only vs. Image-only:** Evaluate individual modality contributions
- **Weight sensitivity:** Test different fusion weight combinations
- **Feature importance:** Analyze which features contribute most to predictions

## Deployment Considerations

### Model Serving
- **API Integration:** REST API endpoints for real-time classification
- **Batch Processing:** Efficient processing of large datasets
- **Caching:** Store results for frequently analyzed content

### Scalability
- **Model Parallelism:** Distribute model across multiple GPUs
- **Data Parallelism:** Process multiple inputs simultaneously
- **Model Compression:** Optimize models for faster inference

### Monitoring
- **Performance Tracking:** Monitor prediction accuracy over time
- **Drift Detection:** Identify when model performance degrades
- **A/B Testing:** Compare new model versions against current model

## Conclusion

The implemented AI/ML system provides a comprehensive framework for detecting drug trafficking content through multimodal analysis. The current implementation uses rule-based approaches with clear pathways for enhancement through advanced machine learning techniques. The architecture supports both text and image analysis with configurable fusion strategies, making it adaptable to various content types and detection requirements.

The system is designed to be extensible, allowing for the integration of more sophisticated models as they become available, while maintaining the core functionality needed for effective drug trafficking detection in OSINT monitoring applications.