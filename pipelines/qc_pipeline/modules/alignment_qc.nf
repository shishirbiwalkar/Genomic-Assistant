/*
 * Alignment QC module for Nextflow
 * Calculates alignment statistics from BAM files
 */

process ALIGNMENT_QC {
    tag "${sample}"
    label 'process_medium'
    
    publishDir "${output_dir}/alignment_qc", mode: 'copy', pattern: '*_alignment_stats.txt'
    
    input:
    tuple val(sample), path(bam_file)
    val output_dir
    
    output:
    tuple val(sample), path("${sample}_alignment_stats.txt"), emit: stats
    path("*_alignment_stats.txt"), emit: stats_files
    
    script:
    def script_path = projectDir.toString() + '/../src/qc/alignment_qc.py'
    """
    python3 ${script_path} \\
        --input ${bam_file} \\
        --output ${sample}_alignment_stats.txt
    """
}
