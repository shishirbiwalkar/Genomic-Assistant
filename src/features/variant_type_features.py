"""
Extract variant type and sequence-based features
"""

import pandas as pd
import numpy as np


def calculate_variant_type_features(df):
    """
    Calculate features based on variant type and sequence context
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with ref_allele, alt_allele columns
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added variant type features
    """
    df = df.copy()
    
    # Variant type classification
    def classify_variant(ref, alt):
        if len(ref) == 1 and len(alt) == 1:
            return 'SNV'
        elif len(ref) > len(alt):
            return 'deletion'
        elif len(ref) < len(alt):
            return 'insertion'
        else:
            return 'complex'
    
    df['variant_type'] = df.apply(lambda x: classify_variant(x['ref_allele'], x['alt_allele']), axis=1)
    
    # Variant type encoding
    df['is_snv'] = (df['variant_type'] == 'SNV').astype(int)
    df['is_indel'] = df['variant_type'].isin(['deletion', 'insertion']).astype(int)
    df['is_complex'] = (df['variant_type'] == 'complex').astype(int)
    
    # Nucleotide changes (for SNVs)
    if 'ref_allele' in df.columns and 'alt_allele' in df.columns:
        df['nucleotide_change'] = df['ref_allele'] + '>' + df['alt_allele']
        
        # Transition vs transversion
        transitions = ['A>G', 'G>A', 'C>T', 'T>C']
        df['is_transition'] = df['nucleotide_change'].isin(transitions).astype(int)
        df['is_transversion'] = (~df['is_transition'] & df['is_snv']).astype(int)
        
        # Specific nucleotide changes (high priority)
        df['is_cpg'] = (df['nucleotide_change'] == 'C>T').astype(int)  # CpG sites
    
    # Variant length
    df['ref_length'] = df['ref_allele'].str.len()
    df['alt_length'] = df['alt_allele'].str.len()
    df['length_change'] = df['alt_length'] - df['ref_length']
    
    return df


def calculate_sequence_complexity(df):
    """
    Calculate simple sequence complexity features
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with ref_allele, alt_allele columns
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added complexity features
    """
    df = df.copy()
    
    # GC content of reference allele
    if 'ref_allele' in df.columns:
        df['ref_gc_content'] = df['ref_allele'].apply(
            lambda x: (x.upper().count('G') + x.upper().count('C')) / len(x) if len(x) > 0 else 0
        )
    
    # Length features
    if 'ref_length' in df.columns:
        df['ref_is_short'] = (df['ref_length'] <= 3).astype(int)
        df['ref_is_long'] = (df['ref_length'] > 10).astype(int)
    
    return df


def extract_variant_type_features(variants_df):
    """
    Extract all variant type and sequence features
    
    Parameters:
    -----------
    variants_df : pd.DataFrame
        DataFrame with variant information
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added features
    """
    df = variants_df.copy()
    
    # Variant type features
    df = calculate_variant_type_features(df)
    
    # Sequence complexity features
    df = calculate_sequence_complexity(df)
    
    return df
