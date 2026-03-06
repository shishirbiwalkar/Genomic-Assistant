"""
Variant pathogenicity classifier using XGBoost
"""

import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import joblib
from pathlib import Path
import json


class VariantPathogenicityClassifier:
    """
    XGBoost classifier for variant pathogenicity prediction
    """
    
    def __init__(self, model_type='xgb', **model_params):
        """
        Initialize classifier
        
        Parameters:
        -----------
        model_type : str
            Type of model ('xgb', 'random_forest', 'lightgbm')
        **model_params : dict
            Model hyperparameters
        """
        self.model_type = model_type
        self.model_params = model_params
        self.model = None
        self.label_encoder = LabelEncoder()
        self.feature_names = None
        self.feature_importances_ = None
        
    def _create_model(self):
        """Create model instance"""
        if self.model_type == 'xgb':
            self.model = xgb.XGBClassifier(**self.model_params)
        else:
            raise ValueError(f"Unsupported model type: {self.model_type}")
    
    def prepare_features(self, df, target_col='pathogenicity_label'):
        """
        Prepare features and target from DataFrame
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame with features and target
        target_col : str
            Name of target column
        
        Returns:
        --------
        X : pd.DataFrame
            Feature matrix
        y : pd.Series
            Target vector
        """
        # Exclude non-feature columns
        exclude_cols = [
            'chromosome', 'position', 'ref_allele', 'alt_allele',
            'variant_key', 'clinical_significance', 'pathogenicity_label',
            'review_stars', 'gene_info', 'variant_type',
            'nucleotide_change', 'frequency_category', 'af_total_binned'
        ]
        
        # Get feature columns
        feature_cols = [c for c in df.columns if c not in exclude_cols]
        
        # Handle categorical columns (simple encoding)
        X = df[feature_cols].copy()
        
        # Encode categorical columns
        for col in X.select_dtypes(include=['object', 'category']).columns:
            if X[col].dtype == 'object' or X[col].dtype.name == 'category':
                # Try to convert to numeric if possible
                try:
                    X[col] = pd.to_numeric(X[col], errors='coerce')
                except:
                    # If can't convert, use label encoding
                    X[col] = X[col].astype(str)
                    le = LabelEncoder()
                    X[col] = le.fit_transform(X[col])
        
        # Fill NaN values
        X = X.fillna(0)
        
        # Extract target
        if target_col not in df.columns:
            raise ValueError(f"Target column '{target_col}' not found in DataFrame")
        
        y = self.label_encoder.fit_transform(df[target_col])
        
        self.feature_names = list(X.columns)
        
        return X, y
    
    def train(self, X, y, validation_split=0.2, random_state=42):
        """
        Train the model
        
        Parameters:
        -----------
        X : pd.DataFrame or np.array
            Feature matrix
        y : pd.Series or np.array
            Target vector
        validation_split : float
            Fraction of data to use for validation
        random_state : int
            Random seed
        """
        # Create model if not exists
        if self.model is None:
            self._create_model()
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=validation_split, random_state=random_state, stratify=y
        )
        
        print(f"Training set: {len(X_train):,} samples")
        print(f"Validation set: {len(X_val):,} samples")
        
        # Train model
        print("Training model...")
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_train, y_train), (X_val, y_val)],
            eval_metric='logloss',
            verbose=True
        )
        
        # Store feature importances
        self.feature_importances_ = dict(zip(
            self.feature_names,
            self.model.feature_importances_
        ))
        
        print("Training complete!")
        
        return X_train, X_val, y_train, y_val
    
    def predict(self, X):
        """
        Predict pathogenicity
        
        Parameters:
        -----------
        X : pd.DataFrame or np.array
            Feature matrix
        
        Returns:
        --------
        predictions : np.array
            Predicted class labels
        probabilities : np.array
            Predicted class probabilities
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        predictions = self.model.predict(X)
        probabilities = self.model.predict_proba(X)
        
        return predictions, probabilities
    
    def save(self, model_dir):
        """
        Save model and metadata
        
        Parameters:
        -----------
        model_dir : str
            Directory to save model files
        """
        model_dir = Path(model_dir)
        model_dir.mkdir(parents=True, exist_ok=True)
        
        # Save model
        model_path = model_dir / 'model.pkl'
        joblib.dump(self.model, model_path)
        
        # Save metadata
        metadata = {
            'model_type': self.model_type,
            'model_params': self.model_params,
            'feature_names': self.feature_names,
            'feature_importances': self.feature_importances_,
            'label_encoder_classes': self.label_encoder.classes_.tolist()
        }
        
        metadata_path = model_dir / 'metadata.json'
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Save label encoder
        encoder_path = model_dir / 'label_encoder.pkl'
        joblib.dump(self.label_encoder, encoder_path)
        
        print(f"Model saved to: {model_dir}")
    
    def load(self, model_dir):
        """
        Load model and metadata
        
        Parameters:
        -----------
        model_dir : str
            Directory containing model files
        """
        model_dir = Path(model_dir)
        
        # Load model
        model_path = model_dir / 'model.pkl'
        self.model = joblib.load(model_path)
        
        # Load metadata
        metadata_path = model_dir / 'metadata.json'
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        self.model_type = metadata['model_type']
        self.model_params = metadata['model_params']
        self.feature_names = metadata['feature_names']
        self.feature_importances_ = metadata['feature_importances']
        
        # Load label encoder
        encoder_path = model_dir / 'label_encoder.pkl'
        self.label_encoder = joblib.load(encoder_path)
        
        print(f"Model loaded from: {model_dir}")
