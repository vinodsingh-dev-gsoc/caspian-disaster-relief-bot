import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
import joblib
import os

def train_and_save_model(data_path="data/emergency_dataset.csv", model_path="models/urgency_model.pkl"):
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    # We will train two models or just output a combined prediction. 
    # Let's combine urgency_level and category into a single target for simplicity,
    # or train two separate models. Here, we'll train one model for urgency 
    # and one for category, then package them together.
    
    X = df['text']
    y_urgency = df['urgency_level']
    y_category = df['category']
    
    print("Training Urgency Classifier (Random Forest)...")
    urgency_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', lowercase=True)),
        ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
    ])
    urgency_pipeline.fit(X, y_urgency)
    
    print("Training Category Classifier (Random Forest)...")
    category_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', lowercase=True)),
        ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
    ])
    category_pipeline.fit(X, y_category)
    
    # Ensure models directory exists
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    
    # Save both models in a dictionary
    models = {
        'urgency_model': urgency_pipeline,
        'category_model': category_pipeline
    }
    
    joblib.dump(models, model_path)
    print(f"Models saved successfully to {model_path}!")

if __name__ == "__main__":
    train_and_save_model()
