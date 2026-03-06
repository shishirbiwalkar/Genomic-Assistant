"""
Extract conservation scores (PhyloP, PhastCons) for variants
Conservation scores indicate how evolutionarily conserved a position is
"""

import sys
import argparse
import pandas as pd
import pyBigWig
from pathlib import Path
from tqdm import tqdm

from src.utils.helpers import ensure_dir


def download_conservation_tracks():
    """
    Information about where to download conservation tracks
    Returns URLs and instructions
    """
    return {
        'phylop': {
            'url': 'https://hgdownload.soe.ucsc.edu/gbdb/hg38/phyloP100way/',
            'files': ['phyloP100way.hg38.bw'],
            'description': 'PhyloP 100-way vertebrate conservation scores'
        },
        'phastcons': {
            'url': 'https://hgdownload.soe.ucsc.edu/gbdb/hg38/phastCons100way/',
            'files': ['phastCons100way.hg38.bw'],
            'description': 'PhastCons 100-way vertebrate conservation scores'
        }
    }


def extract_phylop_scores(variants_df, bigwig_file, output_col='phylop_score'):
    """
    Extract PhyloP conservation scores for variants
    
    Parameters:
    -----------
    variants_df : pd.DataFrame
        DataFrame with columns: chromosome, position
    bigwig_file : str
        Path to PhyloP BigWig file
    output_col : str
        Name of output column
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added conservation scores
    """
    print(f"Extracting PhyloP scores from: {bigwig_file}")
    
    if not Path(bigwig_file).exists():
        print(f"Warning: BigWig file not found: {bigwig_file}")
        print("Skipping PhyloP scores. Download instructions:")
        info = download_conservation_tracks()
        print(f"  URL: {info['phylop']['url']}")
        variants_df[output_col] = None
        return variants_df
    
    try:
        bw = pyBigWig.open(bigwig_file)
    except Exception as e:
        print(f"Error opening BigWig file: {e}")
        variants_df[output_col] = None
        return variants_df
    
    scores = []
    
    for _, row in tqdm(variants_df.iterrows(), total=len(variants_df), desc="Extracting PhyloP"):
        chrom = str(row['chromosome'])
        pos = row['position'] - 1  # Convert to 0-based
        
        try:
            # Get score at this position
            score = bw.values(chrom, pos, pos + 1)[0]
            if score is None:
                score = 0.0
            scores.append(score)
        except Exception as e:
            scores.append(0.0)
    
    bw.close()
    variants_df[output_col] = scores
    
    print(f"  Extracted scores for {len(variants_df)} variants")
    print(f"  Mean PhyloP score: {variants_df[output_col].mean():.4f}")
    
    return variants_df


def extract_phastcons_scores(variants_df, bigwig_file, output_col='phastcons_score'):
    """
    Extract PhastCons conservation scores for variants
    
    Parameters:
    -----------
    variants_df : pd.DataFrame
        DataFrame with columns: chromosome, position
    bigwig_file : str
        Path to PhastCons BigWig file
    output_col : str
        Name of output column
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added conservation scores
    """
    print(f"Extracting PhastCons scores from: {bigwig_file}")
    
    if not Path(bigwig_file).exists():
        print(f"Warning: BigWig file not found: {bigwig_file}")
        print("Skipping PhastCons scores. Download instructions:")
        info = download_conservation_tracks()
        print(f"  URL: {info['phastcons']['url']}")
        variants_df[output_col] = None
        return variants_df
    
    try:
        bw = pyBigWig.open(bigwig_file)
    except Exception as e:
        print(f"Error opening BigWig file: {e}")
        variants_df[output_col] = None
        return variants_df
    
    scores = []
    
    for _, row in tqdm(variants_df.iterrows(), total=len(variants_df), desc="Extracting PhastCons"):
        chrom = str(row['chromosome'])
        pos = row['position'] - 1  # Convert to 0-based
        
        try:
            score = bw.values(chrom, pos, pos + 1)[0]
            if score is None:
                score = 0.0
            scores.append(score)
        except Exception:
            scores.append(0.0)
    
    bw.close()
    variants_df[output_col] = scores
    
    print(f"  Extracted scores for {len(variants_df)} variants")
    print(f"  Mean PhastCons score: {variants_df[output_col].mean():.4f}")
    
    return variants_df


def extract_conservation_scores(variants_df, phylop_file=None, phastcons_file=None):
    """
    Extract both PhyloP and PhastCons scores
    
    Parameters:
    -----------
    variants_df : pd.DataFrame
        DataFrame with variant information
    phylop_file : str, optional
        Path to PhyloP BigWig file
    phastcons_file : str, optional
        Path to PhastCons BigWig file
    
    Returns:
    --------
    pd.DataFrame : DataFrame with added conservation scores
    """
    df = variants_df.copy()
    
    if phylop_file:
        df = extract_phylop_scores(df, phylop_file)
    
    if phastcons_file:
        df = extract_phastcons_scores(df, phastcons_file)
    
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Extract conservation scores for variants')
    parser.add_argument('--input', required=True, help='Input variants file (.csv or .parquet)')
    parser.add_argument('--output', required=True, help='Output file (.csv or .parquet)')
    parser.add_argument('--phylop', help='Path to PhyloP BigWig file')
    parser.add_argument('--phastcons', help='Path to PhastCons BigWig file')
    
    args = parser.parse_args()
    
    # Load variants
    if args.input.endswith('.parquet'):
        df = pd.read_parquet(args.input)
    else:
        df = pd.read_csv(args.input)
    
    # Extract scores
    df = extract_conservation_scores(df, args.phylop, args.phastcons)
    
    # Save
    ensure_dir(Path(args.output).parent)
    if args.output.endswith('.parquet'):
        df.to_parquet(args.output, index=False, compression='snappy')
    else:
        df.to_csv(args.output, index=False)
    
    print(f"\nSaved to: {args.output}")
