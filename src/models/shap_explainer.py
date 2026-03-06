"""
SHAP explainability for variant pathogenicity predictions
"""

import pandas as pd
import numpy as np
import shap
import matplotlib.pyplot as plt
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')


def explain_predictions(classifier, X, n_samples=100, save_path=None):
    """
    Generate SHAP explanations for model predictions
    
    Parameters:
    -----------
    classifier : VariantPathogenicityClassifier
        Trained classifier
    X : pd.DataFrame or np.array
        Feature matrix
    n_samples : int
        Number of samples to use for SHAP (smaller = faster)
    save_path : str, optional
        Directory to save SHAP plots
    
    Returns:
    --------
    shap_values : array
        SHAP values
    """
    if classifier.model is None:
        raise ValueError("Model not trained. Train the model first.")
    
    print("Generating SHAP explanations...")
    print(f"Using {min(n_samples, len(X))} samples for SHAP computation")
    
    # Sample data if needed
    if len(X) > n_samples:
        sample_idx = np.random.choice(len(X), n_samples, replace=False)
        X_sample = X.iloc[sample_idx] if isinstance(X, pd.DataFrame) else X[sample_idx]
    else:
        X_sample = X
    
    # Create SHAP explainer
    try:
        explainer = shap.TreeExplainer(classifier.model)
        shap_values = explainer.shap_values(X_sample)
    except Exception as e:
        print(f"Error creating SHAP explainer: {e}")
        return None
    
    # Plot SHAP summary
    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Summary plot
        plt.figure(figsize=(10, 8))
        shap.summary_plot(shap_values, X_sample, show=False, plot_type="bar")
        plt.tight_layout()
        plt.savefig(f"{save_path}_summary_bar.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # Summary plot (dot)
        plt.figure(figsize=(10, 8))
        shap.summary_plot(shap_values, X_sample, show=False)
        plt.tight_layout()
        plt.savefig(f"{save_path}_summary_dot.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"SHAP plots saved to: {save_path}_*.png")
    else:
        shap.summary_plot(shap_values, X_sample)
    
    return shap_values


def explain_single_prediction(classifier, X_instance, feature_names=None, save_path=None):
    """
    Explain a single prediction
    
    Parameters:
    -----------
    classifier : VariantPathogenicityClassifier
        Trained classifier
    X_instance : pd.Series or np.array
        Single instance to explain
    feature_names : list, optional
        Feature names
    save_path : str, optional
        Path to save plot
    """
    if classifier.model is None:
        raise ValueError("Model not trained.")
    
    if feature_names is None:
        feature_names = classifier.feature_names
    
    # Create explainer
    explainer = shap.TreeExplainer(classifier.model)
    
    # Get SHAP values for this instance
    shap_values = explainer.shap_values(X_instance.reshape(1, -1) if isinstance(X_instance, np.ndarray) else X_instance.values.reshape(1, -1))
    
    # Waterfall plot
    if save_path:
        plt.figure()
        shap.waterfall_plot(explainer.expected_value, shap_values[0], X_instance, show=False)
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"SHAP explanation saved to: {save_path}")
    else:
        shap.waterfall_plot(explainer.expected_value, shap_values[0], X_instance)
