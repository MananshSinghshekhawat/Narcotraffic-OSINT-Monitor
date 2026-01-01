"""
Training script for the Narcotraffic OSINT Monitor ML models
This script trains both text and image models using the generated dummy dataset
"""
import os
import csv
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
import sqlite3
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Check if CUDA is available
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
logger.info(f"Using device: {device}")

class TextClassificationDataset(Dataset):
    """Dataset class for text classification"""
    def __init__(self, texts, labels, tokenizer, max_length=128):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.labels[idx]
        
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }

def load_data_from_csv():
    """Load the generated dataset from CSV files"""
    logger.info("Loading data from CSV files...")
    
    # Load posts data
    posts_df = pd.read_csv('dummy_posts.csv')
    
    # Prepare texts and labels
    texts = posts_df['content'].tolist()
    labels = posts_df['is_high_risk'].apply(lambda x: 1 if x == 'True' else 0).tolist()  # Convert string to int
    
    logger.info(f"Loaded {len(texts)} text samples")
    logger.info(f"High-risk samples: {sum(labels)} ({sum(labels)/len(labels)*100:.1f}%)")
    
    return texts, labels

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

def train_text_model():
    """Train the text classification model"""
    logger.info("Starting text model training...")
    
    # Load data
    texts, labels = load_data_from_db()
    
    # Split data into train and validation sets
    train_texts, val_texts, train_labels, val_labels = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    
    # Initialize tokenizer and model
    model_name = "distilbert-base-uncased"  # Using a smaller, faster model for training
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name, 
        num_labels=2  # binary classification: high-risk vs normal
    )
    model.to(device)
    
    # Create datasets
    train_dataset = TextClassificationDataset(train_texts, train_labels, tokenizer)
    val_dataset = TextClassificationDataset(val_texts, val_labels, tokenizer)
    
    # Define training arguments
    training_args = TrainingArguments(
        output_dir='./text_model_output',
        num_train_epochs=3,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        warmup_steps=500,
        weight_decay=0.01,
        logging_dir='./logs',
        logging_steps=10,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        greater_is_better=True,
        report_to=None,  # Disable wandb logging
    )
    
    # Define compute metrics function
    def compute_metrics(eval_pred):
        predictions, labels = eval_pred
        predictions = np.argmax(predictions, axis=1)
        
        precision, recall, f1, _ = precision_recall_fscore_support(labels, predictions, average='weighted')
        accuracy = accuracy_score(labels, predictions)
        
        return {
            'accuracy': accuracy,
            'f1': f1,
            'precision': precision,
            'recall': recall
        }
    
    # Initialize trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        compute_metrics=compute_metrics,
    )
    
    # Train the model
    logger.info("Training the text model...")
    trainer.train()
    
    # Save the model
    model.save_pretrained('./trained_text_model')
    tokenizer.save_pretrained('./trained_text_model')
    
    logger.info("Text model training completed and saved to './trained_text_model'")
    
    # Evaluate the model
    eval_results = trainer.evaluate()
    logger.info(f"Evaluation results: {eval_results}")
    
    return model, tokenizer

def create_image_model():
    """Create and return a simple CNN model for image classification"""
    # For now, we'll create a placeholder since we don't have image data in our dummy dataset
    # In a real implementation, you would load image data and train a CNN
    logger.info("Creating placeholder for image model (no image data available in dummy dataset)")
    return None

def update_content_classifier_with_trained_model():
    """Update the content_classifier to use the trained model"""
    # Read the existing content_classifier file
    with open('ml_analyzer/content_classifier.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create an updated version that can load the trained model
    updated_content = content.replace(
        "class TextClassifier:",
        "# Import for trained model\nimport os\nfrom transformers import AutoTokenizer, AutoModelForSequenceClassification\n\nclass TextClassifier:"
    )
    
    # Add the ability to load trained model
    updated_content = updated_content.replace(
        "def __init__(self, model_name: str = \"nlptown/bert-base-multilingual-uncased-sentiment\"):",
        "def __init__(self, model_name: str = \"./trained_text_model\", use_trained_model=True):"
    )
    
    # Update the initialization to load the trained model
    init_update = '''
        # Check if trained model exists, otherwise use default
        if use_trained_model and os.path.exists(model_name):
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
            logger.info("Loaded trained text classification model")
        else:
            # Fallback to rule-based approach if trained model not available
            self.drug_keywords = [
                'drug', 'narcotic', 'cocaine', 'heroin', 'marijuana', 'cannabis', 
                'weed', 'pot', 'cannabis', 'hash', 'lsd', 'ecstasy', 'mdma', 
                'amphetamine', 'speed', 'meth', 'crack', 'opioid', 'fentanyl',
                'xanax', 'adderall', 'prescription', 'rx', 'pills', 'tablets',
                'buy', 'sell', 'dealer', 'distributor', 'supplier', 'contact',
                'dm', 'private message', 'crypto', 'bitcoin', 'btc', 'shipping',
                'delivery', 'worldwide', 'discreet', 'discreet packaging'
            ]
            self.high_risk_phrases = [
                'for sale', 'buy now', 'contact me', 'payment via crypto',
                'shipping available', 'best quality', 'new supply', 'pills for sale',
                'buy drugs', 'sell drugs', 'drug dealer', 'shipping worldwide'
            ]
            logger.info("Using rule-based text classification (trained model not found)")
    '''
    
    updated_content = updated_content.replace(
        "        self.device = torch.device(\"cuda\" if torch.cuda.is_available() else \"cpu\")",
        init_update + "\n        self.device = torch.device(\"cuda\" if torch.cuda.is_available() else \"cpu\")"
    )
    
    # Update the predict method to use the trained model when available
    predict_update = '''
    def predict(self, text: str) -> Dict[str, float]:
        """
        Predict the risk score for the given text
        Uses trained model if available, otherwise falls back to rule-based approach
        """
        if hasattr(self, 'model') and hasattr(self, 'tokenizer'):
            # Use trained transformer model
            processed_text = self.preprocess_text(text)
            
            inputs = self.tokenizer(
                processed_text,
                return_tensors="pt",
                truncation=True,
                padding=True,
                max_length=512
            ).to(self.device)
            
            self.model.eval()
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.softmax(logits, dim=-1)
                predicted_class = torch.argmax(probabilities, dim=-1).item()
                confidence = torch.max(probabilities).item()
                
                # Convert transformer output to our risk scoring system
                # Assuming class 1 is high-risk and class 0 is normal
                risk_score = float(probabilities[0][1]) if predicted_class == 1 else float(probabilities[0][0])
                
            return {
                'transformer_score': risk_score,
                'combined_score': risk_score,
                'confidence': confidence
            }
        else:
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
                'confidence': combined_score
            }
'''
    
    updated_content = updated_content.replace(
        "    def predict(self, text: str) -> Dict[str, float]:",
        predict_update
    )
    
    # Write the updated content back
    with open('ml_analyzer/content_classifier.py', 'w', encoding='utf-8') as f:
        f.write(updated_content)
    
    logger.info("Updated content_classifier to use trained model when available")

def main():
    """Main training function"""
    logger.info("Starting model training process...")
    
    try:
        # Train the text model
        text_model, tokenizer = train_text_model()
        
        # Create image model (placeholder)
        image_model = create_image_model()
        
        # Update the content classifier to use trained models
        update_content_classifier_with_trained_model()
        
        logger.info("Model training completed successfully!")
        logger.info("Trained models saved to './trained_text_model'")
        logger.info("Content classifier updated to use trained models")
        
        # Print summary
        print("\n" + "="*60)
        print("MODEL TRAINING SUMMARY")
        print("="*60)
        print("✓ Text classification model trained on dummy dataset")
        print("✓ Model saved to './trained_text_model'")
        print("✓ Content classifier updated to use trained model")
        print("✓ Fallback to rule-based system when trained model not available")
        print("✓ Ready for integration with the Narcotraffic OSINT Monitor")
        print("="*60)
        
    except Exception as e:
        logger.error(f"Error during training: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()