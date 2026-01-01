import re
from typing import Dict, List, Tuple, Optional
import requests
from io import BytesIO
from PIL import Image
import logging
import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
import numpy as np

logger = logging.getLogger(__name__)


class TextClassifier:
    """
    Text classifier using a trained model with fallback to keyword-based analysis for drug-related content detection
    """
    def __init__(self):
        # Try to load the trained model
        self.trained_model = None
        model_path = './trained_sklearn_text_model.pkl'
        if os.path.exists(model_path):
            try:
                self.trained_model = joblib.load(model_path)
                logger.info("Loaded trained scikit-learn text classification model")
            except Exception as e:
                logger.warning(f"Could not load trained model: {e}")
                self.trained_model = None
        
        # Fallback to rule-based approach if trained model not loaded
        if self.trained_model is None:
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

    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text for classification (matching training preprocessing)
        """
        # Convert to lowercase
        text = text.lower()
        # Remove extra whitespace
        text = ' '.join(text.split())
        # Remove URLs if any
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        # Remove special characters, keep only alphanumeric and basic punctuation
        text = re.sub(r'[^a-zA-Z0-9\s\.\,\!\?]', ' ', text)
        return text

    def calculate_keyword_score(self, text: str) -> float:
        """
        Calculate a score based on drug-related keywords
        """
        text_lower = text.lower()
        keyword_count = sum(1 for keyword in self.drug_keywords if keyword in text_lower)
        total_keywords = len(self.drug_keywords)
        return min(keyword_count / max(total_keywords, 1), 1.0)

    def calculate_phrase_score(self, text: str) -> float:
        """
        Calculate a score based on high-risk phrases
        """
        text_lower = text.lower()
        phrase_count = sum(1 for phrase in self.high_risk_phrases if phrase in text_lower)
        total_phrases = len(self.high_risk_phrases)
        return min(phrase_count / max(total_phrases, 1), 1.0)

    def calculate_context_score(self, text: str) -> float:
        """
        Calculate a score based on context patterns
        """
        # Look for patterns like 'X for sale', 'contact for X', etc.
        patterns = [
            r'\b(drug|pills|weed|cannabis|cocaine|heroin)\s+for\s+sale\b',
            r'\b(contact|dm|message)\s+\w+\s+(for|about)\s+(drugs|pills)\b',
            r'\b(crypto|bitcoin|btc)\s+(payment|payments|pay)\b',
            r'\b(quality|best|premium)\s+(drugs|pills|weed)\b',
            r'\b(shipping|delivery|worldwide)\s+(available|world)\b'
        ]
        
        matches = 0
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                matches += 1
        
        # Normalize based on number of patterns
        return min(matches / len(patterns), 1.0)



    def predict(self, text: str) -> Dict[str, float]:
        """
        Predict the risk score for the given text
        Uses trained model if available, otherwise falls back to rule-based approach
        """
        if self.trained_model is not None:
            # Use trained scikit-learn model
            try:
                # Preprocess text the same way as during training
                processed_text = self.preprocess_text(text)
                
                # Get prediction probability if available, otherwise use decision function
                if hasattr(self.trained_model.named_steps['classifier'], 'predict_proba'):
                    # For models that support predict_proba (LogisticRegression, MultinomialNB, RandomForest)
                    pred_proba = self.trained_model.predict_proba([processed_text])
                    # Assuming binary classification where index 1 is the positive class (high-risk)
                    risk_score = pred_proba[0][1] if len(pred_proba[0]) > 1 else pred_proba[0][0]
                else:
                    # For models that don't support predict_proba
                    decision_scores = self.trained_model.decision_function([processed_text])
                    # Convert to probability using sigmoid function
                    risk_score = 1 / (1 + np.exp(-decision_scores[0]))
                
                # Get the class prediction
                prediction = self.trained_model.predict([processed_text])[0]
                
                return {
                    'trained_model_score': float(risk_score),
                    'predicted_class': int(prediction),
                    'combined_score': float(risk_score),
                    'confidence': float(risk_score)  # Use probability as confidence
                }
            except Exception as e:
                logger.warning(f"Error using trained model: {e}, falling back to rule-based")
        
        # Fall back to rule-based approach
        processed_text = self.preprocess_text(text)
        
        # Calculate different types of scores
        keyword_score = self.calculate_keyword_score(processed_text)
        phrase_score = self.calculate_phrase_score(processed_text)
        context_score = self.calculate_context_score(processed_text)
        
        # Combine scores with different weights
        # Context patterns are weighted higher as they're more indicative of actual sales
        combined_score = (0.2 * keyword_score) + (0.5 * phrase_score) + (0.3 * context_score)
        
        return {
            'keyword_score': keyword_score,
            'phrase_score': phrase_score,
            'context_score': context_score,
            'combined_score': min(combined_score, 1.0),
            'confidence': combined_score  # In this simplified version, score = confidence
        }


class ImageClassifier:
    """
    Image classifier using basic computer vision techniques for drug-related item detection
    """
    def __init__(self):
        # For now, this is a placeholder that uses basic techniques
        # In a real implementation, this would use ML models
        pass

    def load_image_from_url(self, url: str) -> Image.Image:
        """
        Load an image from a URL
        """
        response = requests.get(url)
        response.raise_for_status()
        return Image.open(BytesIO(response.content))

    def analyze_image_basic(self, image_path: str = None, image_url: str = None) -> Dict[str, float]:
        """
        Basic image analysis using PIL - this is a placeholder
        In a real implementation, you'd use ML models for object detection
        """
        try:
            if image_path:
                image = Image.open(image_path)
            elif image_url:
                image = self.load_image_from_url(image_url)
            else:
                raise ValueError("Either image_path or image_url must be provided")
            
            # Get basic image properties
            width, height = image.size
            mode = image.mode
            
            # Placeholder: Calculate a basic score based on image properties
            # In a real implementation, you'd use ML models to detect drug-related items
            
            # For now, we'll just return a low score
            # In a real implementation, you'd run the image through a CNN model
            # that's been trained to detect drug-related items
            
            # Placeholder logic
            # If the image is very small, it might be a thumbnail with little info
            if width < 100 or height < 100:
                risk_score = 0.1
            else:
                risk_score = 0.3  # Default risk score
            
            return {
                'raw_score': risk_score,
                'risk_score': risk_score,
                'confidence': 0.5,  # Placeholder confidence
                'image_properties': {
                    'width': width,
                    'height': height,
                    'mode': modevn
                }
            }
        
        except Exception as e:
            logger.error(f"Error analyzing image: {str(e)}")
            return {
                'raw_score': 0.0,
                'risk_score': 0.0,
                'confidence': 0.0,
                'error': str(e)
            }

    def predict(self, image_path: str = None, image_url: str = None) -> Dict[str, float]:
        """
        Predict the risk score for the given image
        """
        return self.analyze_image_basic(image_path, image_url)

class MultimodalFusionModel:
    """
    Multimodal fusion model that combines text and image scores
    """
    def __init__(self, text_weight: float = 0.7, image_weight: float = 0.3):
        """
        Initialize the fusion model
        """
        self.text_classifier = TextClassifier()
        self.image_classifier = ImageClassifier()
        self.text_weight = text_weight
        self.image_weight = image_weight
        
        # Ensure weights sum to 1
        total_weight = text_weight + image_weight
        self.text_weight /= total_weight
        self.image_weight /= total_weight

    def classify(self, text: str = None, image_path: str = None, image_url: str = None) -> Dict[str, any]:
        """
        Classify content using both text and image inputs
        """
        result = {
            'text_analysis': None,
            'image_analysis': None,
            'combined_risk_score': 0.0,
            'risk_level': 'low',
            'confidence': 0.0
        }
        
        text_score = 0.0
        image_score = 0.0
        
        # Analyze text if provided
        if text:
            text_result = self.text_classifier.predict(text)
            result['text_analysis'] = text_result
            text_score = text_result['combined_score']
        
        # Analyze image if provided
        if image_path or image_url:
            image_result = self.image_classifier.predict(image_path=image_path, image_url=image_url)
            result['image_analysis'] = image_result
            image_score = image_result['risk_score']
        
        # Combine scores using weighted average
        combined_score = (self.text_weight * text_score) + (self.image_weight * image_score)
        result['combined_risk_score'] = combined_score
        
        # Determine risk level
        if combined_score >= 0.7:
            result['risk_level'] = 'high'
        elif combined_score >= 0.4:
            result['risk_level'] = 'medium'
        else:
            result['risk_level'] = 'low'
        
        # Use the higher of the two confidences as overall confidence
        text_conf = result['text_analysis']['confidence'] if result['text_analysis'] else 0.0
        image_conf = result['image_analysis']['confidence'] if result['image_analysis'] else 0.0
        result['confidence'] = max(text_conf, image_conf)
        
        return result

class TrainingPipeline:
    """
    Training pipeline for developing more sophisticated models
    """
    def __init__(self):
        # This would contain the actual training pipeline
        # For now, it's a placeholder
        pass
    
    def prepare_dataset(self, data_path: str) -> Tuple[List, List]:
        """
        Prepare training dataset from annotated data
        """
        # This would load and preprocess your annotated dataset
        # For demonstration purposes, we'll return empty lists
        texts = []
        labels = []
        return texts, labels
    
    def train_text_model(self, train_texts: List[str], train_labels: List[int], 
                        val_texts: List[str], val_labels: List[int], epochs: int = 10):
        """
        Train the text classification model
        """
        # In a real implementation, you would:
        # 1. Use transformers library to fine-tune a model like BERT
        # 2. Use the training data to fine-tune for drug detection
        # 3. Save the model
        
        logger.info(f"Training text model with {len(train_texts)} samples for {epochs} epochs")
        
        # Placeholder - in reality, you'd implement the full training process
        return "trained-text-model.pth"
    
    def train_image_model(self, train_images: List[str], train_labels: List[int],
                         val_images: List[str], val_labels: List[int], epochs: int = 10):
        """
        Train the image classification model
        """
        # In a real implementation, you would:
        # 1. Use torchvision/models to create a CNN
        # 2. Fine-tune a model like ResNet for drug-related item detection
        # 3. Save the model
        
        logger.info(f"Training image model with {len(train_images)} samples for {epochs} epochs")
        
        # Placeholder - in reality, you'd implement the full training process
        return "trained-image-model.pth"


# Example usage
if __name__ == "__main__":
    # Initialize the multimodal classifier
    classifier = MultimodalFusionModel()
    
    # Example text content
    sample_text = "Just got my new supply, best quality pills available. DM for prices. Shipping worldwide."
    
    # Example classification (without image)
    result = classifier.classify(text=sample_text)
    
    print("Classification Result:")
    print(f"Text Risk Score: {result['text_analysis']['combined_score']:.3f}")
    print(f"Combined Risk Score: {result['combined_risk_score']:.3f}")
    print(f"Risk Level: {result['risk_level']}")
    print(f"Confidence: {result['confidence']:.3f}")