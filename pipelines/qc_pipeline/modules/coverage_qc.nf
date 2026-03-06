/*
 * Coverage QC module for Nextflow
 * Calculates coverage statistics from BAM files
 */

process COVERAGE_QC {
    tag "${sample}"
    label 'process_large'
    
    publishDir "${output_dir}/coverage", mode: 'copy', pattern: '*_coverage_summary.txt'
    
    input:
    tuple val(sample), path(bam_file)
    val output_dir
    val min_coverage
    val target_coverage
    
    output:
    tuple val(sample), path("${sample}_coverage_summary.txt"), emit: summary
    path("*_coverage_summary.txt"), emit: summary_files
    
    script:
    def script_path = projectDir.toString() + '/../src/qc/coverage_analysis.py'
    """
    python3 ${script_path} \\
        --input ${bam_file} \\
        --output ${sample}_coverage_summary.txt \\
        --min_coverage ${min_coverage} \\
        --target_coverage ${target_coverage}
    """
}
