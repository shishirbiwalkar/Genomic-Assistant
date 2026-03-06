"""
Parse ClinVar VCF file and extract variant information
"""

import sys
import argparse
import gzip
import pandas as pd
from pathlib import Path
import pysam
from tqdm import tqdm

from src.variant.variant_utils import (
    normalize_chromosome,
    normalize_variant_coordinate,
    variant_key,
    standardize_clinical_significance
)
from src.utils.helpers import ensure_dir


def parse_clinvar_vcf(input_vcf, output_file, min_review_stars=0):
    """
    Parse ClinVar VCF file and extract variant information
    
    Parameters:
    -----------
    input_vcf : str
        Path to ClinVar VCF file (can be .gz)
    output_file : str
        Output CSV/Parquet file path
    min_review_stars : int
        Minimum number of review stars (0-4) to include variant
    """
    print(f"Parsing ClinVar VCF: {input_vcf}")
    print(f"Minimum review stars: {min_review_stars}")
    
    variants = []
    
    # Open VCF file
    try:
        vcf = pysam.VariantFile(input_vcf)
    except Exception as e:
        print(f"Error opening VCF file: {e}")
        sys.exit(1)
    
    print(f"Processing variants...")
    
    # Process each variant
    for record in tqdm(vcf, desc="Reading variants"):
        try:
            # Extract basic information
            chrom = normalize_chromosome(record.chrom)
            pos = record.pos
            ref = record.ref
            alt = record.alts[0] if record.alts else None
            
            if alt is None:
                continue
            
            # Extract INFO fields
            info = record.info
            
            # Clinical significance
            clin_sig = info.get('CLNSIG', ['Uncertain significance'])[0]
            
            # Review status (stars)
            review_stars = len(info.get('CLNREVSTAT', []))
            
            # Filter by review stars
            if review_stars < min_review_stars:
                continue
            
            # Standardize clinical significance
            pathogenicity = standardize_clinical_significance(clin_sig)
            
            # Skip uncertain variants for now (can be included later)
            if pathogenicity == 'uncertain':
                continue
            
            # Extract additional information
            variant_type = info.get('CLNVC', ['unknown'])[0]
            gene_info = info.get('GENEINFO', [''])[0]
            
            variant = {
                'chromosome': chrom,
                'position': pos,
                'ref_allele': ref,
                'alt_allele': alt,
                'clinical_significance': clin_sig,
                'pathogenicity_label': pathogenicity,
                'review_stars': review_stars,
                'variant_type': variant_type,
                'gene_info': gene_info,
                'variant_key': variant_key(chrom, pos, ref, alt)
            }
            
            variants.append(variant)
            
        except Exception as e:
            print(f"Warning: Error processing variant at {record.chrom}:{record.pos}: {e}", file=sys.stderr)
            continue
    
    vcf.close()
    
    # Create DataFrame
    df = pd.DataFrame(variants)
    
    if len(df) == 0:
        print("Error: No variants found matching criteria")
        sys.exit(1)
    
    # Statistics
    print(f"\nParsed {len(df)} variants")
    print(f"Pathogenic: {(df['pathogenicity_label'] == 'pathogenic').sum()}")
    print(f"Benign: {(df['pathogenicity_label'] == 'benign').sum()}")
    
    # Save to file
    ensure_dir(Path(output_file).parent)
    
    if output_file.endswith('.parquet'):
        df.to_parquet(output_file, index=False, compression='snappy')
        print(f"\nSaved to: {output_file} (Parquet format)")
    else:
        df.to_csv(output_file, index=False)
        print(f"\nSaved to: {output_file} (CSV format)")
    
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Parse ClinVar VCF file')
    parser.add_argument('--input', required=True, help='Input ClinVar VCF file (.vcf.gz)')
    parser.add_argument('--output', required=True, help='Output file (.csv or .parquet)')
    parser.add_argument('--min-review-stars', type=int, default=0,
                       help='Minimum review stars (0-4) to include variant (default: 0)')
    
    args = parser.parse_args()
    
    parse_clinvar_vcf(
        args.input,
        args.output,
        min_review_stars=args.min_review_stars
    )
