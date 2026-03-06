"""
Parse gnomAD VCF file and extract population frequency information
"""

import sys
import argparse
import pandas as pd
from pathlib import Path
import pysam
from tqdm import tqdm

from src.variant.variant_utils import normalize_chromosome, variant_key
from src.utils.helpers import ensure_dir


def extract_population_frequencies(info):
    """
    Extract population allele frequencies from gnomAD INFO field
    
    Parameters:
    -----------
    info : dict
        INFO dictionary from pysam VariantRecord
    
    Returns:
    --------
    dict : Dictionary with population frequency data
    """
    freq_data = {}
    
    # Overall allele frequency
    if 'AF' in info:
        freq_data['af_total'] = info['AF'][0] if isinstance(info['AF'], (list, tuple)) else info['AF']
    else:
        freq_data['af_total'] = 0.0
    
    # Population-specific frequencies (if available)
    pop_codes = {
        'afr': 'African/African American',
        'ami': 'Amish',
        'amr': 'Latino/Admixed American',
        'asj': 'Ashkenazi Jewish',
        'eas': 'East Asian',
        'fin': 'Finnish',
        'nfe': 'Non-Finnish European',
        'oth': 'Other',
        'sas': 'South Asian',
        'mde': 'Middle Eastern',
        'uniform': 'Uniform',
        'raw': 'Raw'
    }
    
    for pop_code in pop_codes.keys():
        af_key = f'AF_{pop_code}'
        if af_key in info:
            freq_data[f'af_{pop_code}'] = info[af_key][0] if isinstance(info[af_key], (list, tuple)) else info[af_key]
        else:
            freq_data[f'af_{pop_code}'] = 0.0
    
    # Calculate maximum allele frequency across all populations
    af_values = [v for k, v in freq_data.items() if k.startswith('af_')]
    freq_data['max_af'] = max(af_values) if af_values else 0.0
    
    # Allele count and number
    freq_data['ac_total'] = info.get('AC', [0])[0] if 'AC' in info else 0
    freq_data['an_total'] = info.get('AN', [0])[0] if 'AN' in info else 0
    
    return freq_data


def parse_gnomad_vcf(input_vcf, output_file, chromosomes=None):
    """
    Parse gnomAD VCF file and extract population frequencies
    
    Parameters:
    -----------
    input_vcf : str
        Path to gnomAD VCF file (.bgz)
    output_file : str
        Output CSV/Parquet file path
    chromosomes : list, optional
        List of chromosomes to process (e.g., ['chr1', 'chr2'])
        If None, processes all chromosomes
    """
    print(f"Parsing gnomAD VCF: {input_vcf}")
    
    variants = []
    
    # Open VCF file
    try:
        vcf = pysam.VariantFile(input_vcf)
    except Exception as e:
        print(f"Error opening VCF file: {e}")
        sys.exit(1)
    
    # Filter by chromosome if specified
    if chromosomes:
        chromosomes = [normalize_chromosome(c) for c in chromosomes]
        print(f"Processing chromosomes: {chromosomes}")
    else:
        print("Processing all chromosomes...")
    
    print(f"Extracting population frequencies...")
    
    # Process each variant
    for record in tqdm(vcf, desc="Reading variants"):
        try:
            chrom = normalize_chromosome(record.chrom)
            
            # Skip if chromosome filter specified
            if chromosomes and chrom not in chromosomes:
                continue
            
            pos = record.pos
            ref = record.ref
            alt = record.alts[0] if record.alts else None
            
            if alt is None:
                continue
            
            # Extract population frequencies
            freq_data = extract_population_frequencies(record.info)
            
            # Extract quality metrics
            qual = record.qual if record.qual else 0.0
            filter_status = ','.join(record.filter.keys()) if record.filter else 'PASS'
            
            variant = {
                'chromosome': chrom,
                'position': pos,
                'ref_allele': ref,
                'alt_allele': alt,
                'variant_key': variant_key(chrom, pos, ref, alt),
                'quality': qual,
                'filter_status': filter_status,
                **freq_data
            }
            
            variants.append(variant)
            
            # For TEST VERSION, limit number of variants if needed
            # (Remove this for full processing)
            
        except Exception as e:
            print(f"Warning: Error processing variant at {record.chrom}:{record.pos}: {e}", file=sys.stderr)
            continue
    
    vcf.close()
    
    # Create DataFrame
    df = pd.DataFrame(variants)
    
    if len(df) == 0:
        print("Error: No variants found")
        sys.exit(1)
    
    print(f"\nParsed {len(df):,} variants")
    print(f"Variants with AF > 0: {(df['af_total'] > 0).sum():,}")
    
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
    parser = argparse.ArgumentParser(description='Parse gnomAD VCF file')
    parser.add_argument('--input', required=True, help='Input gnomAD VCF file (.bgz)')
    parser.add_argument('--output', required=True, help='Output file (.csv or .parquet)')
    parser.add_argument('--chromosomes', nargs='+', help='Chromosomes to process (e.g., chr1 chr2)')
    
    args = parser.parse_args()
    
    parse_gnomad_vcf(
        args.input,
        args.output,
        chromosomes=args.chromosomes
    )
