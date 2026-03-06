/*
 * FastQC module for Nextflow
 * Performs quality control on FASTQ files
 */

process FASTQC {
    tag "${sample}"
    label 'process_medium'
    
    publishDir "${output_dir}/fastqc", mode: 'copy', pattern: '*.{html,zip}'
    
    input:
    tuple val(sample), path(fastq_file)
    val output_dir
    val threads
    
    output:
    tuple val(sample), path("${sample}_fastqc.html"), emit: fastqc_html
    tuple val(sample), path("${sample}_fastqc.zip"), emit: fastqc_zip
    path("*.html"), emit: fastqc_html_files
    path("*.zip"), emit: fastqc_zip_files
    
    script:
    """
    fastqc \\
        -t ${threads} \\
        -o . \\
        ${fastq_file}
    """
}
