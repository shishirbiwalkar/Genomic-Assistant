"""
Script to make predictions using trained model
"""

import sys
import argparse
import pandas as pd
from pathlib import Path

from src.models.variant_classifier import VariantPathogenicityClassifier


def predict_variants(model_dir, input_file, output_file):
    """
    Predict pathogenicity for new variants
    
    Parameters:
    -----------
    model_dir : str
        Directory containing trained model
    input_file : str
        Input variants file (.csv or .parquet)
    output_file : str
        Output file with predictions
    """
    # Load model
    print(f"Loading model from: {model_dir}")
    classifier = VariantPathogenicityClassifier()
    classifier.load(model_dir)
    print()
    
    # Load variants
    print(f"Loading variants from: {input_file}")
    if input_file.endswith('.parquet'):
        df = pd.read_parquet(input_file)
    else:
        df = pd.read_csv(input_file)
    print(f"Loaded {len(df):,} variants")
    print()
    
    # Prepare features
    print("Preparing features...")
    X, _ = classifier.prepare_features(df, target_col='pathogenicity_label' if 'pathogenicity_label' in df.columns else None)
    print()
    
    # Make predictions
    print("Making predictions...")
    predictions, probabilities = classifier.predict(X)
    
    # Decode predictions
    predicted_labels = classifier.label_encoder.inverse_transform(predictions)
    
    # Create results DataFrame
    results_df = df.copy()
    results_df['predicted_pathogenicity'] = predicted_labels
    results_df['predicted_prob_pathogenic'] = probabilities[:, 1] if probabilities.shape[1] > 1 else probabilities[:, 0]
    results_df['predicted_prob_benign'] = probabilities[:, 0]
    
    # Save results
    if output_file.endswith('.parquet'):
        results_df.to_parquet(output_file, index=False, compression='snappy')
    else:
        results_df.to_csv(output_file, index=False)
    
    print(f"Predictions saved to: {output_file}")
    print()
    print("Prediction summary:")
    print(results_df['predicted_pathogenicity'].value_counts())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Predict variant pathogenicity')
    parser.add_argument('--model', required=True, help='Path to trained model directory')
    parser.add_argument('--input', required=True, help='Input variants file (.csv or .parquet)')
    parser.add_argument('--output', required=True, help='Output file with predictions')
    
    args = parser.parse_args()
    
    predict_variants(args.model, args.input, args.output)
