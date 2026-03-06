"""
Main script to prepare training data
Orchestrates download, parsing, and merging of variant data
"""

import sys
import argparse
import yaml
from pathlib import Path
import pandas as pd

from src.variant.clinvar_parser import parse_clinvar_vcf
from src.variant.gnomad_parser import parse_gnomad_vcf
from src.variant.variant_merger import merge_clinvar_gnomad
from src.utils.helpers import ensure_dir


def prepare_training_data(config_file, skip_download=False, skip_parse=False):
    """
    Prepare training data from ClinVar and gnomAD
    
    Parameters:
    -----------
    config_file : str
        Path to configuration YAML file
    skip_download : bool
        Skip download step (use existing files)
    skip_parse : bool
        Skip parsing step (use existing parsed files)
    """
    # Load configuration
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    data_config = config.get('data', {})
    
    # File paths
    clinvar_raw = data_config.get('clinvar', 'data/raw/clinvar/clinvar.vcf.gz')
    gnomad_raw = data_config.get('gnomad', 'data/raw/gnomad/gnomad.vcf.gz')
    clinvar_parsed = 'data/processed/clinvar_parsed.parquet'
    gnomad_parsed = 'data/processed/gnomad_parsed.parquet'
    merged_file = 'data/processed/variants_merged.parquet'
    training_file = data_config.get('processed_output', 'data/processed/training_data.parquet')
    
    print("=" * 60)
    print("Preparing Training Data for Variant Pathogenicity Classifier")
    print("=" * 60)
    print()
    
    # Step 1: Download (if not skipped)
    if not skip_download:
        print("STEP 1: Download data")
        print("-" * 60)
        print("Please run download scripts manually:")
        print(f"  ./scripts/download_clinvar.sh --version 2024-01-15")
        print(f"  ./scripts/download_gnomad.sh --chromosomes \"1 2 3 4 5\"")
        print()
        response = input("Have you downloaded the data? (yes/no): ")
        if response.lower() != 'yes':
            print("Please download data first and run again with --skip-download")
            sys.exit(1)
        print()
    else:
        print("STEP 1: Skipping download (using existing files)")
        print()
    
    # Step 2: Parse ClinVar
    if not skip_parse:
        print("STEP 2: Parsing ClinVar data")
        print("-" * 60)
        
        if not Path(clinvar_raw).exists():
            print(f"Error: ClinVar file not found: {clinvar_raw}")
            print("Please download it first or update the path in config")
            sys.exit(1)
        
        parse_clinvar_vcf(
            clinvar_raw,
            clinvar_parsed,
            min_review_stars=0  # Can be configured
        )
        print()
    else:
        print("STEP 2: Skipping parsing (using existing parsed files)")
        print()
    
    # Step 3: Parse gnomAD
    if not skip_parse:
        print("STEP 3: Parsing gnomAD data")
        print("-" * 60)
        
        if not Path(gnomad_raw).exists():
            print(f"Warning: gnomAD file not found: {gnomad_raw}")
            print("Processing all available gnomAD files in directory...")
            gnomad_dir = Path(gnomad_raw).parent
            gnomad_files = list(gnomad_dir.glob("*.vcf.bgz")) + list(gnomad_dir.glob("*.vcf.gz"))
            if not gnomad_files:
                print("Error: No gnomAD files found")
                sys.exit(1)
            print(f"Found {len(gnomad_files)} gnomAD files")
            # For now, process first file (can be extended to process all)
            gnomad_raw = str(gnomad_files[0])
            print(f"Processing: {gnomad_raw}")
        
        parse_gnomad_vcf(
            gnomad_raw,
            gnomad_parsed,
            chromosomes=None  # Process all chromosomes
        )
        print()
    else:
        print("STEP 3: Skipping parsing (using existing parsed files)")
        print()
    
    # Step 4: Merge datasets
    print("STEP 4: Merging ClinVar and gnomAD datasets")
    print("-" * 60)
    
    if not Path(clinvar_parsed).exists():
        print(f"Error: Parsed ClinVar file not found: {clinvar_parsed}")
        sys.exit(1)
    
    if not Path(gnomad_parsed).exists():
        print(f"Warning: Parsed gnomAD file not found: {gnomad_parsed}")
        print("Creating merged dataset without gnomAD frequencies...")
        # Load ClinVar and save as training data
        df = pd.read_parquet(clinvar_parsed)
        ensure_dir(Path(training_file).parent)
        df.to_parquet(training_file, index=False, compression='snappy')
        print(f"Saved training data (ClinVar only) to: {training_file}")
        return
    
    merge_clinvar_gnomad(
        clinvar_parsed,
        gnomad_parsed,
        merged_file,
        merge_strategy='left'
    )
    print()
    
    # Step 5: Prepare final training dataset
    print("STEP 5: Preparing final training dataset")
    print("-" * 60)
    
    df = pd.read_parquet(merged_file)
    
    # Filter and clean
    print(f"Initial variants: {len(df):,}")
    
    # Remove variants with uncertain labels (if any)
    df = df[df['pathogenicity_label'].isin(['pathogenic', 'benign'])]
    print(f"After filtering uncertain: {len(df):,}")
    
    # Remove duplicates (keep first occurrence)
    df = df.drop_duplicates(subset='variant_key', keep='first')
    print(f"After removing duplicates: {len(df):,}")
    
    # Final statistics
    print("\nFinal dataset statistics:")
    print(f"  Total variants: {len(df):,}")
    print(f"  Pathogenic: {(df['pathogenicity_label'] == 'pathogenic').sum():,}")
    print(f"  Benign: {(df['pathogenicity_label'] == 'benign').sum():,}")
    print(f"  Class balance: {df['pathogenicity_label'].value_counts().to_dict()}")
    
    # Save training data
    ensure_dir(Path(training_file).parent)
    df.to_parquet(training_file, index=False, compression='snappy')
    
    print(f"\n✓ Training data saved to: {training_file}")
    print()
    print("=" * 60)
    print("Training Data Preparation Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Proceed to Step 6: Feature extraction")
    print("  2. Then Step 7: Train ML model")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Prepare training data from ClinVar and gnomAD')
    parser.add_argument('--config', default='config/model_config.yaml',
                       help='Configuration file (default: config/model_config.yaml)')
    parser.add_argument('--skip-download', action='store_true',
                       help='Skip download step (use existing files)')
    parser.add_argument('--skip-parse', action='store_true',
                       help='Skip parsing step (use existing parsed files)')
    
    args = parser.parse_args()
    
    prepare_training_data(
        args.config,
        skip_download=args.skip_download,
        skip_parse=args.skip_parse
    )
