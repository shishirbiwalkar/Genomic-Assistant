"""
Snakemake script for coverage analysis
Calculates coverage statistics from BAM files
"""

import sys
import os
import pysam
from collections import defaultdict

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))

from src.utils.helpers import ensure_dir

def calculate_coverage_stats(bam_file, min_coverage=10, target_coverage=30):
    """
    Calculate coverage statistics from a BAM file
    
    Parameters:
    -----------
    bam_file : str
        Path to BAM file
    min_coverage : int
        Minimum coverage threshold
    target_coverage : int
        Target coverage threshold
    
    Returns:
    --------
    dict : Dictionary with coverage statistics
    """
    coverage_dict = defaultdict(int)
    total_positions = 0
    bases_at_min_coverage = 0
    bases_at_target_coverage = 0
    
    try:
        bam = pysam.AlignmentFile(bam_file, "rb")
        
        # Get reference lengths
        ref_lengths = dict(zip(bam.references, bam.lengths))
        
        # Calculate coverage for each reference
        for ref_name, ref_length in ref_lengths.items():
            total_positions += ref_length
            
            # Use pileup to calculate coverage
            for pileupcolumn in bam.pileup(ref_name, truncate=True):
                coverage = pileupcolumn.n
                coverage_dict[coverage] += 1
                
                if coverage >= min_coverage:
                    bases_at_min_coverage += 1
                if coverage >= target_coverage:
                    bases_at_target_coverage += 1
        
        # Calculate statistics
        if coverage_dict:
            total_coverage = sum(cov * count for cov, count in coverage_dict.items())
            total_bases = sum(coverage_dict.values())
            mean_coverage = total_coverage / total_bases if total_bases > 0 else 0
            
            # Find median coverage
            sorted_coverage = sorted(coverage_dict.items())
            cumulative = 0
            median_coverage = 0
            for cov, count in sorted_coverage:
                cumulative += count
                if cumulative >= total_bases / 2:
                    median_coverage = cov
                    break
        else:
            mean_coverage = 0
            median_coverage = 0
        
        stats = {
            'mean_coverage': mean_coverage,
            'median_coverage': median_coverage,
            'total_positions': total_positions,
            'bases_at_min_coverage': bases_at_min_coverage,
            'bases_at_target_coverage': bases_at_target_coverage,
            'percent_at_min_coverage': (bases_at_min_coverage / total_positions * 100) if total_positions > 0 else 0,
            'percent_at_target_coverage': (bases_at_target_coverage / total_positions * 100) if total_positions > 0 else 0
        }
        
        bam.close()
        
    except Exception as e:
        print(f"Error processing BAM file {bam_file}: {e}", file=sys.stderr)
        raise
    
    return stats

def write_coverage_summary(stats, output_file, min_coverage, target_coverage):
    """Write coverage statistics to a text file"""
    ensure_dir(os.path.dirname(output_file))
    
    with open(output_file, 'w') as f:
        f.write("Coverage Analysis Summary\n")
        f.write("=" * 40 + "\n\n")
        f.write(f"Mean Coverage: {stats['mean_coverage']:.2f}x\n")
        f.write(f"Median Coverage: {stats['median_coverage']:.2f}x\n")
        f.write(f"Total Genomic Positions: {stats['total_positions']:,}\n\n")
        f.write(f"Bases at >= {min_coverage}x coverage: {stats['bases_at_min_coverage']:,}\n")
        f.write(f"Percentage at >= {min_coverage}x: {stats['percent_at_min_coverage']:.2f}%\n\n")
        f.write(f"Bases at >= {target_coverage}x coverage: {stats['bases_at_target_coverage']:,}\n")
        f.write(f"Percentage at >= {target_coverage}x: {stats['percent_at_target_coverage']:.2f}%\n")

# Support both Snakemake and command-line arguments (for Nextflow)
if __name__ == "__main__":
    import argparse
    
    # Check if running in Snakemake context
    try:
        snakemake
        # Snakemake mode
        input_bam = snakemake.input.bam
        output_summary = snakemake.output.summary
        min_cov = snakemake.params.min_coverage
        target_cov = snakemake.params.target_coverage
    except NameError:
        # Command-line mode (Nextflow)
        parser = argparse.ArgumentParser(description='Calculate coverage statistics')
        parser.add_argument('--input', required=True, help='Input BAM file')
        parser.add_argument('--output', required=True, help='Output coverage summary file')
        parser.add_argument('--min_coverage', type=int, default=10, help='Minimum coverage threshold')
        parser.add_argument('--target_coverage', type=int, default=30, help='Target coverage threshold')
        args = parser.parse_args()
        input_bam = args.input
        output_summary = args.output
        min_cov = args.min_coverage
        target_cov = args.target_coverage
    
    print(f"Processing BAM file for coverage: {input_bam}")
    stats = calculate_coverage_stats(input_bam, min_cov, target_cov)
    write_coverage_summary(stats, output_summary, min_cov, target_cov)
    print(f"Coverage analysis complete. Results written to: {output_summary}")
