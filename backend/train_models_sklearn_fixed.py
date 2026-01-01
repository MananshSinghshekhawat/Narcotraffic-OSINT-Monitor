"""
Training script for the Narcotraffic OSINT Monitor ML models using scikit-learn
This script trains a text classification model using the generated dummy dataset
"""
import os
import csv
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
import joblib
import re
import sqlite3
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_data_from_db():
    """Load data from SQLite database"""
    logger.info("Loading data from database...")
    
    conn = sqlite3.connect('db.sqlite3')
    
    # Query to get posts with their risk classification
    query = """
    SELECT content, is_high_risk 
    FROM dummy_posts
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    texts = df['content'].tolist()
    labels = df['is_high_risk'].tolist()
    
    logger.info(f"Loaded {len(texts)} text samples from database")
    logger.info(f"High-risk samples: {sum(labels)} ({sum(labels)/len(labels)*100:.1f}%)")
    
    return texts, labels

def preprocess_text(text):
    """Basic text preprocessing"""
    # Convert to lowercase
    text = text.lower()
    # Remove extra whitespace
    text = ' '.join(text.split())
    # Remove URLs if any
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    # Remove special characters, keep only alphanumeric and basic punctuation
    text = re.sub(r'[^a-zA-Z0-9\s\.\,\!\?]', ' ', text)
    return text

def train_text_model():
    """Train the text classification model using scikit-learn"""
    logger.info("Starting text model training with scikit-learn...")
    
    # Load data
    texts, labels = load_data_from_db()
    
    # Preprocess texts
    logger.info("Preprocessing texts...")
    processed_texts = [preprocess_text(text) for text in texts]
    
    # Split data into train and validation sets
    X_train, X_val, y_train, y_val = train_test_split(
        processed_texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    
    # Create a pipeline with TF-IDF vectorizer and classifier
    # We'll try multiple classifiers that support predict_proba and pick the best one
    classifiers = {
        'LogisticRegression': LogisticRegression(random_state=42, max_iter=1000),
        'MultinomialNB': MultinomialNB(),
        'RandomForest': RandomForestClassifier(n_estimators=100, random_state=42)
    }
    
    best_model = None
    best_score = 0
    best_name = ""
    
    # Train and evaluate each classifier
    for name, classifier in classifiers.items():
        logger.info(f"Training {name}...")
        
        # Create pipeline
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=10000, stop_words='english', ngram_range=(1, 2))),
            ('classifier', classifier)
        ])
        
        # Train the model
        pipeline.fit(X_train, y_train)
        
        # Evaluate on validation set
        y_pred = pipeline.predict(X_val)
        accuracy = accuracy_score(y_val, y_pred)
        
        logger.info(f"{name} accuracy: {accuracy:.4f}")
        
        # Keep track of the best model
        if accuracy > best_score:
            best_score = accuracy
            best_model = pipeline
            best_name = name
    
    logger.info(f"Best model: {best_name} with accuracy: {best_score:.4f}")
    
    # Train the best model on full dataset for better performance
    logger.info("Retraining best model on full dataset...")
    full_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=10000, stop_words='english', ngram_range=(1, 2))),
        ('classifier', classifiers[best_name])
    ])
    
    # Fit on full dataset
    full_pipeline.fit(processed_texts, labels)
    
    # Save the trained model
    model_path = './trained_sklearn_text_model.pkl'
    joblib.dump(full_pipeline, model_path)
    logger.info(f"Best model saved to {model_path}")
    
    # Detailed evaluation
    y_pred_full = full_pipeline.predict(processed_texts)
    logger.info("\nClassification Report:")
    logger.info(classification_report(labels, y_pred_full))
    
    return full_pipeline, best_name

def update_content_classifier_with_trained_model():
    """Update the content_classifier to use the trained scikit-learn model"""
    # Read the existing content_classifier file
    with open('ml_analyzer/content_classifier.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add imports for the trained model
    sklearn_imports = '''import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
import re
'''
    
    # Add the sklearn imports at the beginning
    updated_content = content.replace(
        "import re",
        sklearn_imports
    )
    
    # Update the TextClassifier to load the trained model
    # First, add a model attribute to the class
    updated_content = updated_content.replace(
        "class TextClassifier:",
        '''class TextClassifier:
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
        
        # Fallback to rule-based approach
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
'''
    )
    
    # Update the predict method to use the trained model when available
    predict_method = '''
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
'''
    
    updated_content = updated_content.replace(
        "    def predict(self, text: str) -> Dict[str, float]:",
        predict_method
    )
    
    # Also update the preprocess_text method to match training preprocessing
    preprocess_method = '''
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
'''
    
    updated_content = updated_content.replace(
        "    def preprocess_text(self, text: str) -> str:",
        preprocess_method
    )
    
    # Write the updated content back
    with open('ml_analyzer/content_classifier.py', 'w', encoding='utf-8') as f:
        f.write(updated_content)
    
    logger.info("Updated content_classifier to use trained scikit-learn model when available")

def test_trained_model():
    """Test the trained model with some examples"""
    logger.info("Testing trained model with examples...")
    
    # Load the trained model
    model_path = './trained_sklearn_text_model.pkl'
    if os.path.exists(model_path):
        model = joblib.load(model_path)
        logger.info("Loaded trained model for testing")
        
        # Test examples
        test_examples = [
            "Just got my new supply, best quality pills available. DM for prices. Shipping worldwide.",
            "Looking for someone who sells quality drugs. Contact me for business.",
            "Anyone know where I can buy some good quality cannabis?",
            "Normal post about my day, nothing suspicious here.",
            "Just finished my morning run, feeling great!",
            "DM for pills, fast delivery worldwide, payment via crypto"
        ]
        
        print("\nModel Predictions:")
        print("-" * 60)
        for text in test_examples:
            processed_text = preprocess_text(text)
            
            # Get prediction
            prediction = model.predict([processed_text])[0]
            
            # Get probability if available
            if hasattr(model.named_steps['classifier'], 'predict_proba'):
                pred_proba = model.predict_proba([processed_text])
                risk_score = pred_proba[0][1] if len(pred_proba[0]) > 1 else pred_proba[0][0]
            else:
                decision_scores = model.decision_function([processed_text])
                risk_score = 1 / (1 + np.exp(-decision_scores[0]))
            
            risk_level = "HIGH" if risk_score > 0.5 else "LOW"
            print(f"Text: {text[:50]}...")
            print(f"  Risk Score: {risk_score:.3f} | Prediction: {prediction} | Risk Level: {risk_level}")
            print()
    else:
        logger.warning("Trained model not found. Run training first.")

def main():
    """Main training function"""
    logger.info("Starting model training process with scikit-learn...")
    
    try:
        # Train the text model
        trained_model, model_name = train_text_model()
        
        # Update the content classifier to use trained models
        update_content_classifier_with_trained_model()
        
        # Test the trained model
        test_trained_model()
        
        logger.info("Model training completed successfully!")
        logger.info("Trained model saved to './trained_sklearn_text_model.pkl'")
        logger.info("Content classifier updated to use trained model")
        
        # Print summary
        print("\n" + "="*60)
        print("MODEL TRAINING SUMMARY")
        print("="*60)
        print("✓ Text classification model trained on dummy dataset using scikit-learn")
        print("✓ Best performing model saved to './trained_sklearn_text_model.pkl'")
        print("✓ Content classifier updated to use trained model")
        print("✓ Fallback to rule-based system when trained model not available")
        print("✓ Model tested with sample data")
        print("✓ Ready for integration with the Narcotraffic OSINT Monitor")
        print("="*60)
        
    except Exception as e:
        logger.error(f"Error during training: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()