import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import os

class AnomalyDetector:
    def __init__(self):
        self.model = IsolationForest(
            contamination=0.1,  # Expect 10% of data to be anomalies
            random_state=42,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_columns = ['temperature', 'vibration', 'pressure', 'current']
        
    def prepare_features(self, data):
        """Prepare features for training or prediction"""
        if isinstance(data, list):
            df = pd.DataFrame(data)
        else:
            df = data.copy()
        
        # Select only numeric features
        features = df[self.feature_columns].values
        return features
    
    def train(self, training_data):
        """Train the anomaly detection model"""
        features = self.prepare_features(training_data)
        
        # Scale the features
        features_scaled = self.scaler.fit_transform(features)
        
        # Train the model
        self.model.fit(features_scaled)
        self.is_trained = True
        
        return True
    
    def predict(self, data):
        """Predict anomalies in the data"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        features = self.prepare_features(data)
        features_scaled = self.scaler.transform(features)
        
        # Get predictions (-1 for anomaly, 1 for normal)
        predictions = self.model.predict(features_scaled)
        
        # Get anomaly scores (lower scores indicate more anomalous)
        scores = self.model.decision_function(features_scaled)
        
        # Convert to boolean (True for anomaly)
        is_anomaly = predictions == -1
        
        # Normalize scores to 0-1 range (higher scores indicate more anomalous)
        normalized_scores = (scores.max() - scores) / (scores.max() - scores.min())
        
        return is_anomaly, normalized_scores
    
    def predict_single(self, data_point):
        """Predict anomaly for a single data point"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Convert single data point to the expected format
        features = np.array([[
            data_point['temperature'],
            data_point['vibration'],
            data_point['pressure'],
            data_point['current']
        ]])
        
        features_scaled = self.scaler.transform(features)
        
        prediction = self.model.predict(features_scaled)[0]
        score = self.model.decision_function(features_scaled)[0]
        
        is_anomaly = prediction == -1
        
        # Normalize score (this is a simplified normalization)
        # In a real application, you'd want to store the training score range
        normalized_score = max(0, min(1, (0.5 - score) / 1.0))
        
        return is_anomaly, normalized_score
    
    def save_model(self, filepath):
        """Save the trained model and scaler"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns
        }
        
        joblib.dump(model_data, filepath)
        return True
    
    def load_model(self, filepath):
        """Load a pre-trained model and scaler"""
        if not os.path.exists(filepath):
            return False
        
        try:
            model_data = joblib.load(filepath)
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_columns = model_data['feature_columns']
            self.is_trained = True
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False

