"""
Main feature extraction module
Orchestrates extraction of all features for variant pathogenicity prediction
"""

import sys
import argparse
import yaml
import pandas as pd
from pathlib import Path

from src.features.conservation_scores import extract_conservation_scores
from src.features.population_frequencies import extract_population_features
from src.features.variant_type_features import extract_variant_type_features
from src.utils.helpers import ensure_dir


def extract_all_features(variants_df, config):
    """
    Extract all features for variant pathogenicity prediction
    
    Parameters:
    -----------
    variants_df : pd.DataFrame
        DataFrame with variant data
    config : dict
        Configuration dictionary with feature extraction settings
    
    Returns:
    --------
    pd.DataFrame : DataFrame with all extracted features
    """
    df = variants_df.copy()
    
    features_config = config.get('features', {})
    
    print("=" * 60)
    print("Feature Extraction")
    print("=" * 60)
    print()
    
    # 1. Variant type features (always included)
    print("Extracting variant type features...")
    df = extract_variant_type_features(df)
    print(f"  Added variant type features: {len([c for c in df.columns if 'variant_type' in c or 'is_' in c])} features")
    print()
    
    # 2. Population frequency features (if gnomAD data available)
    if 'population' in features_config:
        print("Extracting population frequency features...")
        df = extract_population_features(df)
        print(f"  Added population frequency features")
        print()
    
    # 3. Conservation scores (if enabled)
    conservation_config = features_config.get('conservation', {})
    if conservation_config.get('phylop', False) or conservation_config.get('phastcons', False):
        print("Extracting conservation scores...")
        phylop_file = config.get('data', {}).get('phylop_bigwig', None)
        phastcons_file = config.get('data', {}).get('phastcons_bigwig', None)
        
        df = extract_conservation_scores(
            df,
            phylop_file=phylop_file if conservation_config.get('phylop') else None,
            phastcons_file=phastcons_file if conservation_config.get('phastcons') else None
        )
        print()
    
    # Summary
    print("=" * 60)
    print("Feature Extraction Complete")
    print("=" * 60)
    print(f"Total features: {len(df.columns)}")
    print(f"Total variants: {len(df)}")
    print()
    
    return df


def main():
    parser = argparse.ArgumentParser(description='Extract features for variant pathogenicity prediction')
    parser.add_argument('--input', required=True, help='Input variants file (.csv or .parquet)')
    parser.add_argument('--output', required=True, help='Output file with features (.csv or .parquet)')
    parser.add_argument('--config', default='config/model_config.yaml',
                       help='Configuration file (default: config/model_config.yaml)')
    
    args = parser.parse_args()
    
    # Load configuration
    with open(args.config, 'r') as f:
        config = yaml.safe_load(f)
    
    # Load variants
    print(f"Loading variants from: {args.input}")
    if args.input.endswith('.parquet'):
        df = pd.read_parquet(args.input)
    else:
        df = pd.read_csv(args.input)
    
    print(f"Loaded {len(df):,} variants with {len(df.columns)} columns")
    print()
    
    # Extract features
    df_features = extract_all_features(df, config)
    
    # Save
    ensure_dir(Path(args.output).parent)
    if args.output.endswith('.parquet'):
        df_features.to_parquet(args.output, index=False, compression='snappy')
    else:
        df_features.to_csv(args.output, index=False)
    
    print(f"Saved features to: {args.output}")
    print(f"Final feature count: {len(df_features.columns)}")


if __name__ == "__main__":
    main()
