"""
Main script to train variant pathogenicity classifier
"""

import sys
import argparse
import yaml
import pandas as pd
import numpy as np
from pathlib import Path

from src.models.variant_classifier import VariantPathogenicityClassifier
from src.models.evaluate import (
    evaluate_model, print_evaluation_report,
    plot_confusion_matrix, plot_roc_curve, plot_feature_importance
)
from src.models.shap_explainer import explain_predictions
from src.utils.helpers import ensure_dir


def train_model(config_file):
    """
    Train variant pathogenicity classifier
    
    Parameters:
    -----------
    config_file : str
        Path to configuration YAML file
    """
    # Load configuration
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    model_config = config.get('model', {})
    data_config = config.get('data', {})
    eval_config = config.get('evaluation', {})
    output_config = config.get('output', {})
    
    print("=" * 60)
    print("Variant Pathogenicity Classifier - Training")
    print("=" * 60)
    print()
    
    # Load features
    features_file = data_config.get('features_output', 'data/features/variant_features.parquet')
    print(f"Loading features from: {features_file}")
    
    if not Path(features_file).exists():
        print(f"Error: Features file not found: {features_file}")
        print("Please run feature extraction first (Step 6)")
        sys.exit(1)
    
    df = pd.read_parquet(features_file)
    print(f"Loaded {len(df):,} variants with {len(df.columns)} columns")
    print()
    
    # Initialize classifier
    model_name = model_config.get('name', 'xgb_classifier')
    model_params = model_config.get('xgb', {}) if model_name == 'xgb_classifier' else {}
    
    print(f"Model type: {model_name}")
    print(f"Model parameters: {model_params}")
    print()
    
    classifier = VariantPathogenicityClassifier(model_type='xgb', **model_params)
    
    # Prepare features
    print("Preparing features...")
    X, y = classifier.prepare_features(df, target_col='pathogenicity_label')
    print(f"Features: {len(classifier.feature_names)}")
    print(f"Classes: {classifier.label_encoder.classes_}")
    print()
    
    # Split data
    test_size = model_config.get('test_size', 0.2)
    val_size = model_config.get('validation_size', 0.1)
    random_state = model_config.get('random_state', 42)
    
    from sklearn.model_selection import train_test_split
    
    # First split: train+val vs test
    X_trainval, X_test, y_trainval, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    
    # Second split: train vs val
    val_size_adjusted = val_size / (1 - test_size)  # Adjust for already split data
    X_train, X_val, y_train, y_val = train_test_split(
        X_trainval, y_trainval, test_size=val_size_adjusted,
        random_state=random_state, stratify=y_trainval
    )
    
    print(f"Train set: {len(X_train):,} samples")
    print(f"Validation set: {len(X_val):,} samples")
    print(f"Test set: {len(X_test):,} samples")
    print()
    
    # Train model
    print("Training model...")
    print("-" * 60)
    classifier.train(
        pd.concat([X_train, X_val]),
        np.concatenate([y_train, y_val]),
        validation_split=len(X_val) / (len(X_train) + len(X_val)),
        random_state=random_state
    )
    print()
    
    # Evaluate on all splits
    print("=" * 60)
    print("Model Evaluation")
    print("=" * 60)
    
    # Train set
    y_train_pred, y_train_proba = classifier.predict(X_train)
    train_metrics = evaluate_model(y_train, y_train_pred, y_train_proba,
                                  labels=classifier.label_encoder.classes_)
    print_evaluation_report(train_metrics, 'Train')
    
    # Validation set
    y_val_pred, y_val_proba = classifier.predict(X_val)
    val_metrics = evaluate_model(y_val, y_val_pred, y_val_proba,
                                labels=classifier.label_encoder.classes_)
    print_evaluation_report(val_metrics, 'Validation')
    
    # Test set
    y_test_pred, y_test_proba = classifier.predict(X_test)
    test_metrics = evaluate_model(y_test, y_test_pred, y_test_proba,
                                 labels=classifier.label_encoder.classes_)
    print_evaluation_report(test_metrics, 'Test')
    
    # Save model
    model_dir = output_config.get('model_dir', 'models/')
    ensure_dir(model_dir)
    classifier.save(model_dir)
    print()
    
    # Save evaluation results
    results_dir = output_config.get('results_dir', 'results/')
    ensure_dir(results_dir)
    
    # Save metrics
    metrics_df = pd.DataFrame({
        'dataset': ['train', 'validation', 'test'],
        'accuracy': [train_metrics['accuracy'], val_metrics['accuracy'], test_metrics['accuracy']],
        'precision': [train_metrics['precision'], val_metrics['precision'], test_metrics['precision']],
        'recall': [train_metrics['recall'], val_metrics['recall'], test_metrics['recall']],
        'f1': [train_metrics['f1'], val_metrics['f1'], test_metrics['f1']],
        'roc_auc': [train_metrics.get('roc_auc'), val_metrics.get('roc_auc'), test_metrics.get('roc_auc')],
        'pr_auc': [train_metrics.get('pr_auc'), val_metrics.get('pr_auc'), test_metrics.get('pr_auc')]
    })
    metrics_df.to_csv(f"{results_dir}/metrics.csv", index=False)
    print(f"Metrics saved to: {results_dir}/metrics.csv")
    
    # Generate plots
    plots_dir = output_config.get('plots_dir', 'results/plots/')
    ensure_dir(plots_dir)
    
    plot_confusion_matrix(test_metrics, f"{plots_dir}/confusion_matrix_test.png", "Test")
    plot_roc_curve(y_test, y_test_proba, f"{plots_dir}/roc_curve_test.png", "Test")
    plot_feature_importance(classifier, top_n=20, save_path=f"{plots_dir}/feature_importance.png")
    
    # SHAP explanations (if enabled)
    if eval_config.get('shap', {}).get('enabled', False):
        print()
        print("=" * 60)
        print("Generating SHAP Explanations")
        print("=" * 60)
        n_shap_samples = eval_config.get('shap', {}).get('n_samples', 100)
        explain_predictions(
            classifier, X_test,
            n_samples=n_shap_samples,
            save_path=f"{plots_dir}/shap_explanation"
        )
    
    print()
    print("=" * 60)
    print("Training Complete!")
    print("=" * 60)
    print()
    print(f"Model saved to: {model_dir}")
    print(f"Results saved to: {results_dir}")
    print(f"Plots saved to: {plots_dir}")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train variant pathogenicity classifier')
    parser.add_argument('--config', default='config/model_config.yaml',
                       help='Configuration file (default: config/model_config.yaml)')
    
    args = parser.parse_args()
    
    train_model(args.config)
