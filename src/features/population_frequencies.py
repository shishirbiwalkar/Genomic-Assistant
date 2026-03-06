"""
Extract and process population frequency features
Builds on gnomAD data already merged, adds derived features
"""

import pandas as pd
import numpy as np


def calculate_frequency_features(df):
    """
    Calculate derived features from population frequencies
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with population frequency columns (af_total, af_afr, etc.)
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added frequency features
    """
    df = df.copy()
    
    # Log transform frequencies (handle zeros)
    if 'af_total' in df.columns:
        df['log_af_total'] = np.log10(df['af_total'] + 1e-6)
        df['af_total_binned'] = pd.cut(df['af_total'], 
                                       bins=[0, 1e-5, 1e-4, 1e-3, 1e-2, 1],
                                       labels=['rare', 'very_rare', 'rare_common', 'common', 'very_common'],
                                       include_lowest=True)
    
    # Calculate frequency spread across populations
    freq_cols = [c for c in df.columns if c.startswith('af_') and c != 'af_total' and c != 'max_af']
    if freq_cols:
        freq_matrix = df[freq_cols].values
        df['freq_std'] = np.std(freq_matrix, axis=1)
        df['freq_range'] = np.max(freq_matrix, axis=1) - np.min(freq_matrix, axis=1)
        
        # Number of populations with non-zero frequency
        df['num_populations'] = (freq_matrix > 0).sum(axis=1)
    
    # Variant frequency category
    if 'max_af' in df.columns:
        df['frequency_category'] = pd.cut(df['max_af'],
                                          bins=[0, 1e-5, 1e-3, 1e-2, 0.05, 1],
                                          labels=['ultra_rare', 'rare', 'low_freq', 'common', 'very_common'],
                                          include_lowest=True)
        
        # Indicator for very rare variants (likely pathogenic)
        df['is_ultra_rare'] = (df['max_af'] < 1e-5).astype(int)
        df['is_rare'] = ((df['max_af'] >= 1e-5) & (df['max_af'] < 1e-3)).astype(int)
        df['is_common'] = (df['max_af'] >= 0.01).astype(int)
    
    return df


def calculate_allele_count_features(df):
    """
    Calculate features from allele counts
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with ac_total, an_total columns
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added count features
    """
    df = df.copy()
    
    if 'ac_total' in df.columns and 'an_total' in df.columns:
        # Allele count ratio
        df['ac_ratio'] = df['ac_total'] / (df['an_total'] + 1)
        
        # Coverage indicator
        df['has_high_coverage'] = (df['an_total'] > 10000).astype(int)
        df['has_low_coverage'] = (df['an_total'] < 1000).astype(int)
    
    return df


def extract_population_features(variants_df):
    """
    Extract all population frequency-related features
    
    Parameters:
    -----------
    variants_df : pd.DataFrame
        DataFrame with variant and frequency data
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added features
    """
    df = variants_df.copy()
    
    # Add frequency features
    df = calculate_frequency_features(df)
    
    # Add allele count features
    df = calculate_allele_count_features(df)
    
    return df
