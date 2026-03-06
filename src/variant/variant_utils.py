"""
Utility functions for variant processing
"""

import re


def normalize_chromosome(chrom):
    """
    Normalize chromosome name to standard format (chr1, chr2, etc.)
    
    Parameters:
    -----------
    chrom : str
        Chromosome name (can be '1', 'chr1', '1', etc.)
    
    Returns:
    --------
    str : Normalized chromosome name (chr1, chr2, ..., chrX, chrY, chrM)
    """
    chrom = str(chrom).strip()
    
    # Remove 'chr' prefix if present, then re-add consistently
    chrom = re.sub(r'^chr', '', chrom, flags=re.IGNORECASE)
    
    # Handle special chromosomes
    chrom_mapping = {
        '23': 'X',
        '24': 'Y',
        '25': 'M',
        'MT': 'M'
    }
    
    if chrom in chrom_mapping:
        chrom = chrom_mapping[chrom]
    
    # Add 'chr' prefix
    return f"chr{chrom}"


def normalize_variant_coordinate(chrom, pos, ref, alt):
    """
    Normalize variant coordinates for consistent matching
    
    Parameters:
    -----------
    chrom : str
        Chromosome
    pos : int
        Position (1-based)
    ref : str
        Reference allele
    alt : str
        Alternate allele
    
    Returns:
    --------
    tuple : (normalized_chrom, normalized_pos, normalized_ref, normalized_alt)
    """
    chrom = normalize_chromosome(chrom)
    pos = int(pos)
    ref = ref.upper()
    alt = alt.upper()
    
    return (chrom, pos, ref, alt)


def variant_key(chrom, pos, ref, alt):
    """
    Create a unique key for a variant
    
    Parameters:
    -----------
    chrom : str
        Chromosome
    pos : int
        Position
    ref : str
        Reference allele
    alt : str
        Alternate allele
    
    Returns:
    --------
    str : Variant key in format "chr:pos:ref:alt"
    """
    chrom, pos, ref, alt = normalize_variant_coordinate(chrom, pos, ref, alt)
    return f"{chrom}:{pos}:{ref}:{alt}"


def parse_variant_key(variant_key_str):
    """
    Parse a variant key back into components
    
    Parameters:
    -----------
    variant_key_str : str
        Variant key in format "chr:pos:ref:alt"
    
    Returns:
    --------
    tuple : (chrom, pos, ref, alt)
    """
    parts = variant_key_str.split(':')
    if len(parts) != 4:
        raise ValueError(f"Invalid variant key format: {variant_key_str}")
    
    chrom, pos, ref, alt = parts
    return (chrom, int(pos), ref, alt)


def standardize_clinical_significance(significance_str):
    """
    Standardize ClinVar clinical significance to binary classification
    
    Parameters:
    -----------
    significance_str : str
        Clinical significance from ClinVar
    
    Returns:
    --------
    str : 'pathogenic', 'benign', or 'uncertain'
    """
    if not significance_str:
        return 'uncertain'
    
    significance_lower = significance_str.lower()
    
    # Pathogenic variants
    if 'pathogenic' in significance_lower and 'likely pathogenic' not in significance_lower:
        # Check if it's "likely pathogenic" first
        if 'likely pathogenic' in significance_lower or 'likely_pathogenic' in significance_lower:
            return 'pathogenic'
        elif 'pathogenic' in significance_lower:
            return 'pathogenic'
    
    # Benign variants
    if 'benign' in significance_lower:
        if 'likely benign' in significance_lower or 'likely_benign' in significance_lower:
            return 'benign'
        elif 'benign' in significance_lower:
            return 'benign'
    
    # Uncertain significance
    return 'uncertain'
