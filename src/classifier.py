import os
import logging
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.pipeline import Pipeline
from src.utils import load_config

class Classifier:
    def __init__(self):
        self.config = load_config()
        self.categories = self.config.get('categories', {})
        self.model_path = "model.joblib"
        self.model = self._load_or_create_model()

    def _load_or_create_model(self):
        if os.path.exists(self.model_path) and self.config.get('classification', {}).get('use_local_ml', True):
            try:
                return joblib.load(self.model_path)
            except Exception as e:
                logging.error(f"Failed to load model: {e}")
        
        # Create a simple pipeline if no model exists
        return Pipeline([
            ('tfidf', TfidfVectorizer()),
            ('clf', SGDClassifier(loss='hinge', penalty='l2', alpha=1e-3, random_state=42, max_iter=5, tol=None)),
        ])

    def predict(self, filepath, text_content):
        """Predicts the category of a file based on content and metadata."""
        filename = os.path.basename(filepath).lower()
        _, ext = os.path.splitext(filename)

        # 1. Keyword Matching (Fastest & High Priority)
        for cat, rules in self.categories.items():
            # Check extensions
            if 'extensions' in rules:
                if ext in rules['extensions']:
                    return cat
            
            # Check keywords in filename or content
            if 'keywords' in rules:
                for keyword in rules['keywords']:
                    if keyword.lower() in filename or keyword.lower() in text_content.lower():
                        return cat

        # 2. Local ML Model
        if self.config.get('classification', {}).get('use_local_ml', True) and text_content.strip():
            try:
                # Only predict if model is fitted (has classes)
                if hasattr(self.model['clf'], 'classes_'):
                    prediction = self.model.predict([text_content])[0]
                    return prediction
            except Exception as e:
                logging.warning(f"ML prediction failed: {e}")

        # 3. LLM Classification (Placeholder)
        if self.config.get('classification', {}).get('use_llm', False):
            # TODO: Implement LLM call here
            pass

        return "others"

    def train_model(self, data, labels):
        """Train the local model with new data."""
        try:
            self.model.fit(data, labels)
            joblib.dump(self.model, self.model_path)
            logging.info("Local model trained and saved.")
        except Exception as e:
            logging.error(f"Failed to train model: {e}")
