"""
Merge ClinVar and gnomAD datasets
Creates unified variant dataset with labels and frequencies
"""

import sys
import argparse
import pandas as pd
from pathlib import Path
from tqdm import tqdm

from src.utils.helpers import ensure_dir


def merge_clinvar_gnomad(clinvar_file, gnomad_file, output_file, merge_strategy='left'):
    """
    Merge ClinVar and gnomAD datasets on variant coordinates
    
    Parameters:
    -----------
    clinvar_file : str
        Path to parsed ClinVar file (CSV/Parquet)
    gnomad_file : str
        Path to parsed gnomAD file (CSV/Parquet)
    output_file : str
        Output merged file path
    merge_strategy : str
        Merge strategy: 'left' (keep all ClinVar), 'inner' (only matched), 'outer' (all)
    """
    print("Loading ClinVar data...")
    
    # Load ClinVar data
    if clinvar_file.endswith('.parquet'):
        clinvar_df = pd.read_parquet(clinvar_file)
    else:
        clinvar_df = pd.read_csv(clinvar_file)
    
    print(f"  Loaded {len(clinvar_df):,} ClinVar variants")
    
    print("Loading gnomAD data...")
    
    # Load gnomAD data
    if gnomad_file.endswith('.parquet'):
        gnomad_df = pd.read_parquet(gnomad_file)
    else:
        gnomad_df = pd.read_csv(gnomad_file)
    
    print(f"  Loaded {len(gnomad_df):,} gnomAD variants")
    
    # Merge on variant_key
    print("\nMerging datasets...")
    
    # Select columns to merge from gnomAD (exclude overlapping columns)
    gnomad_merge_cols = ['variant_key', 'af_total', 'max_af', 'ac_total', 'an_total'] + \
                        [c for c in gnomad_df.columns if c.startswith('af_') and c not in ['af_total', 'max_af']]
    
    # Keep only columns that exist
    gnomad_merge_cols = [c for c in gnomad_merge_cols if c in gnomad_df.columns]
    
    merged_df = clinvar_df.merge(
        gnomad_df[gnomad_merge_cols],
        on='variant_key',
        how=merge_strategy,
        suffixes=('_clinvar', '_gnomad')
    )
    
    print(f"\nMerged dataset: {len(merged_df):,} variants")
    print(f"  Matched variants: {merged_df['af_total'].notna().sum():,}")
    print(f"  Unmatched variants: {merged_df['af_total'].isna().sum():,}")
    
    # Fill missing frequencies with 0.0 (variants not in gnomAD)
    freq_columns = [c for c in merged_df.columns if c.startswith('af_')]
    for col in freq_columns:
        merged_df[col] = merged_df[col].fillna(0.0)
    
    # Fill other missing numeric columns
    numeric_cols = ['ac_total', 'an_total', 'max_af']
    for col in numeric_cols:
        if col in merged_df.columns:
            merged_df[col] = merged_df[col].fillna(0.0)
    
    # Statistics
    print("\nDataset statistics:")
    print(f"  Pathogenic variants: {(merged_df['pathogenicity_label'] == 'pathogenic').sum():,}")
    print(f"  Benign variants: {(merged_df['pathogenicity_label'] == 'benign').sum():,}")
    print(f"  Average AF (pathogenic): {merged_df[merged_df['pathogenicity_label'] == 'pathogenic']['af_total'].mean():.6f}")
    print(f"  Average AF (benign): {merged_df[merged_df['pathogenicity_label'] == 'benign']['af_total'].mean():.6f}")
    
    # Save merged dataset
    ensure_dir(Path(output_file).parent)
    
    if output_file.endswith('.parquet'):
        merged_df.to_parquet(output_file, index=False, compression='snappy')
        print(f"\nSaved to: {output_file} (Parquet format)")
    else:
        merged_df.to_csv(output_file, index=False)
        print(f"\nSaved to: {output_file} (CSV format)")
    
    return merged_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Merge ClinVar and gnomAD datasets')
    parser.add_argument('--clinvar', required=True, help='Parsed ClinVar file (.csv or .parquet)')
    parser.add_argument('--gnomad', required=True, help='Parsed gnomAD file (.csv or .parquet)')
    parser.add_argument('--output', required=True, help='Output merged file (.csv or .parquet)')
    parser.add_argument('--merge-strategy', default='left', choices=['left', 'inner', 'outer'],
                       help='Merge strategy: left (keep all ClinVar), inner (only matched), outer (all)')
    
    args = parser.parse_args()
    
    merge_clinvar_gnomad(
        args.clinvar,
        args.gnomad,
        args.output,
        merge_strategy=args.merge_strategy
    )
