"""
Snakemake script for alignment quality control analysis
Calculates alignment statistics from BAM files
"""

import sys
import os
import pysam
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))

from src.utils.helpers import ensure_dir

def calculate_alignment_stats(bam_file):
    """
    Calculate alignment statistics from a BAM file
    
    Parameters:
    -----------
    bam_file : str
        Path to BAM file
    
    Returns:
    --------
    dict : Dictionary with alignment statistics
    """
    stats = {
        'total_reads': 0,
        'mapped_reads': 0,
        'unmapped_reads': 0,
        'properly_paired': 0,
        'duplicate_reads': 0,
        'read_lengths': [],
        'mean_quality': 0.0
    }
    
    try:
        bam = pysam.AlignmentFile(bam_file, "rb")
        
        total_quality = 0
        quality_count = 0
        
        for read in bam:
            stats['total_reads'] += 1
            
            if read.is_unmapped:
                stats['unmapped_reads'] += 1
            else:
                stats['mapped_reads'] += 1
                
                if read.is_proper_pair:
                    stats['properly_paired'] += 1
                
                if read.is_duplicate:
                    stats['duplicate_reads'] += 1
                
                if read.query_length:
                    stats['read_lengths'].append(read.query_length)
                
                # Calculate mean quality if available
                if read.query_qualities:
                    total_quality += sum(read.query_qualities) / len(read.query_qualities)
                    quality_count += 1
        
        if quality_count > 0:
            stats['mean_quality'] = total_quality / quality_count
        
        if stats['read_lengths']:
            stats['mean_read_length'] = sum(stats['read_lengths']) / len(stats['read_lengths'])
            stats['min_read_length'] = min(stats['read_lengths'])
            stats['max_read_length'] = max(stats['read_lengths'])
        else:
            stats['mean_read_length'] = 0
            stats['min_read_length'] = 0
            stats['max_read_length'] = 0
        
        bam.close()
        
    except Exception as e:
        print(f"Error processing BAM file {bam_file}: {e}", file=sys.stderr)
        raise
    
    return stats

def write_stats_file(stats, output_file):
    """Write statistics to a text file"""
    ensure_dir(os.path.dirname(output_file))
    
    with open(output_file, 'w') as f:
        f.write("Alignment Quality Control Statistics\n")
        f.write("=" * 40 + "\n\n")
        f.write(f"Total Reads: {stats['total_reads']:,}\n")
        f.write(f"Mapped Reads: {stats['mapped_reads']:,}\n")
        f.write(f"Unmapped Reads: {stats['unmapped_reads']:,}\n")
        f.write(f"Mapping Rate: {(stats['mapped_reads']/stats['total_reads']*100):.2f}%\n\n")
        f.write(f"Properly Paired: {stats['properly_paired']:,}\n")
        f.write(f"Duplicate Reads: {stats['duplicate_reads']:,}\n")
        f.write(f"Duplicate Rate: {(stats['duplicate_reads']/stats['total_reads']*100):.2f}%\n\n")
        f.write(f"Mean Read Length: {stats.get('mean_read_length', 0):.0f} bp\n")
        f.write(f"Min Read Length: {stats.get('min_read_length', 0)} bp\n")
        f.write(f"Max Read Length: {stats.get('max_read_length', 0)} bp\n")
        f.write(f"Mean Quality Score: {stats['mean_quality']:.2f}\n")

# Support both Snakemake and command-line arguments (for Nextflow)
if __name__ == "__main__":
    import argparse
    
    # Check if running in Snakemake context
    try:
        snakemake
        # Snakemake mode
        input_bam = snakemake.input.bam
        output_stats = snakemake.output.stats
    except NameError:
        # Command-line mode (Nextflow)
        parser = argparse.ArgumentParser(description='Calculate alignment QC statistics')
        parser.add_argument('--input', required=True, help='Input BAM file')
        parser.add_argument('--output', required=True, help='Output statistics file')
        args = parser.parse_args()
        input_bam = args.input
        output_stats = args.output
    
    print(f"Processing BAM file: {input_bam}")
    stats = calculate_alignment_stats(input_bam)
    write_stats_file(stats, output_stats)
    print(f"Alignment QC complete. Results written to: {output_stats}")
