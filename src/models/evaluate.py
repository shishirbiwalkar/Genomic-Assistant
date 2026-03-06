"""
Model evaluation utilities
"""

import pandas as pd
import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix,
    classification_report
)
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def evaluate_model(y_true, y_pred, y_proba=None, labels=None):
    """
    Evaluate model performance
    
    Parameters:
    -----------
    y_true : array-like
        True labels
    y_pred : array-like
        Predicted labels
    y_proba : array-like, optional
        Predicted probabilities
    labels : list, optional
        Label names
    
    Returns:
    --------
    dict : Dictionary with evaluation metrics
    """
    metrics = {}
    
    # Classification metrics
    metrics['accuracy'] = accuracy_score(y_true, y_pred)
    metrics['precision'] = precision_score(y_true, y_pred, average='weighted', zero_division=0)
    metrics['recall'] = recall_score(y_true, y_pred, average='weighted', zero_division=0)
    metrics['f1'] = f1_score(y_true, y_pred, average='weighted', zero_division=0)
    
    # ROC AUC (if probabilities available)
    if y_proba is not None and len(np.unique(y_true)) == 2:
        try:
            metrics['roc_auc'] = roc_auc_score(y_true, y_proba[:, 1])
        except:
            metrics['roc_auc'] = None
    
    # PR AUC
    if y_proba is not None and len(np.unique(y_true)) == 2:
        try:
            metrics['pr_auc'] = average_precision_score(y_true, y_proba[:, 1])
        except:
            metrics['pr_auc'] = None
    
    # Confusion matrix
    if labels is None:
        labels = sorted(np.unique(np.concatenate([y_true, y_pred])))
    metrics['confusion_matrix'] = confusion_matrix(y_true, y_pred, labels=labels)
    metrics['confusion_matrix_labels'] = labels
    
    return metrics


def print_evaluation_report(metrics, dataset_name=''):
    """
    Print evaluation report
    
    Parameters:
    -----------
    metrics : dict
        Evaluation metrics dictionary
    dataset_name : str
        Name of dataset (e.g., 'Train', 'Validation', 'Test')
    """
    print("\n" + "=" * 60)
    if dataset_name:
        print(f"Evaluation Results - {dataset_name}")
    else:
        print("Evaluation Results")
    print("=" * 60)
    print(f"Accuracy:  {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall:    {metrics['recall']:.4f}")
    print(f"F1 Score:  {metrics['f1']:.4f}")
    
    if metrics.get('roc_auc') is not None:
        print(f"ROC AUC:   {metrics['roc_auc']:.4f}")
    if metrics.get('pr_auc') is not None:
        print(f"PR AUC:    {metrics['pr_auc']:.4f}")
    
    print("\nConfusion Matrix:")
    print(metrics['confusion_matrix'])
    print()


def plot_confusion_matrix(metrics, save_path=None, dataset_name=''):
    """
    Plot confusion matrix
    
    Parameters:
    -----------
    metrics : dict
        Evaluation metrics dictionary
    save_path : str, optional
        Path to save plot
    dataset_name : str
        Name of dataset
    """
    cm = metrics['confusion_matrix']
    labels = metrics['confusion_matrix_labels']
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=labels, yticklabels=labels)
    plt.title(f'Confusion Matrix - {dataset_name}' if dataset_name else 'Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    
    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Confusion matrix saved to: {save_path}")
    else:
        plt.show()
    
    plt.close()


def plot_roc_curve(y_true, y_proba, save_path=None, dataset_name=''):
    """
    Plot ROC curve
    
    Parameters:
    -----------
    y_true : array-like
        True labels
    y_proba : array-like
        Predicted probabilities
    save_path : str, optional
        Path to save plot
    dataset_name : str
        Name of dataset
    """
    from sklearn.metrics import roc_curve
    
    fpr, tpr, _ = roc_curve(y_true, y_proba[:, 1])
    roc_auc = roc_auc_score(y_true, y_proba[:, 1])
    
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, label=f'ROC curve (AUC = {roc_auc:.4f})')
    plt.plot([0, 1], [0, 1], 'k--', label='Random')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title(f'ROC Curve - {dataset_name}' if dataset_name else 'ROC Curve')
    plt.legend(loc="lower right")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"ROC curve saved to: {save_path}")
    else:
        plt.show()
    
    plt.close()


def plot_feature_importance(classifier, top_n=20, save_path=None):
    """
    Plot feature importance
    
    Parameters:
    -----------
    classifier : VariantPathogenicityClassifier
        Trained classifier
    top_n : int
        Number of top features to show
    save_path : str, optional
        Path to save plot
    """
    if classifier.feature_importances_ is None:
        print("Feature importances not available")
        return
    
    # Sort features by importance
    features = list(classifier.feature_importances_.keys())
    importances = list(classifier.feature_importances_.values())
    
    sorted_idx = np.argsort(importances)[::-1][:top_n]
    
    top_features = [features[i] for i in sorted_idx]
    top_importances = [importances[i] for i in sorted_idx]
    
    plt.figure(figsize=(10, 8))
    plt.barh(range(len(top_features)), top_importances)
    plt.yticks(range(len(top_features)), top_features)
    plt.xlabel('Feature Importance')
    plt.title(f'Top {top_n} Feature Importances')
    plt.gca().invert_yaxis()
    plt.tight_layout()
    
    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Feature importance plot saved to: {save_path}")
    else:
        plt.show()
    
    plt.close()
