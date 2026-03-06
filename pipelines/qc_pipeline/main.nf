/*
 * Nextflow QC Pipeline for NGS Quality Control (TEST VERSION)
 * This pipeline performs automated QC on FASTQ files and BAM files
 */

nextflow.enable.dsl = 2

// Include modules
include { FASTQC } from './modules/fastqc.nf'
include { ALIGNMENT_QC } from './modules/alignment_qc.nf'
include { COVERAGE_QC } from './modules/coverage_qc.nf'
include { MULTIQC } from './modules/multiqc.nf'

// Workflow parameters (can be overridden via --param on command line)
params.fastq_dir = 'data/raw/fastq'
params.bam_dir = 'data/raw/bam'
params.output_dir = 'data/qc_results'
params.threads = 4
params.min_coverage = 10
params.target_coverage = 30

// Channel definitions
ch_fastq = Channel.fromPath("${params.fastq_dir}/*.{fastq,fq,fastq.gz,fq.gz}", checkIfExists: false)
ch_bam = Channel.fromPath("${params.bam_dir}/*.bam", checkIfExists: false)

workflow {
    // Main workflow
    
    // Prepare inputs with sample names (remove extensions)
    ch_fastq_input = ch_fastq.map { file -> 
        def base = file.baseName
        // Remove .fastq or .fq from baseName if present
        base = base.replaceAll(/\\.(fastq|fq)\$/, '')
        tuple(base, file) 
    }
    ch_bam_input = ch_bam.map { file -> tuple(file.baseName, file) }
    
    // FastQC analysis on FASTQ files
    FASTQC(ch_fastq_input, params.output_dir, params.threads)
    
    // Alignment QC on BAM files
    ALIGNMENT_QC(ch_bam_input, params.output_dir)
    
    // Coverage analysis on BAM files
    COVERAGE_QC(ch_bam_input, params.output_dir, params.min_coverage, params.target_coverage)
    
    // Collect all QC results for MultiQC
    // Use .ifEmpty() to handle cases where channels are empty
    ch_multiqc_input = Channel.empty()
                        .mix(FASTQC.out.fastqc_zip_files.flatten().ifEmpty([]))
                        .mix(ALIGNMENT_QC.out.stats_files.flatten().ifEmpty([]))
                        .mix(COVERAGE_QC.out.summary_files.flatten().ifEmpty([]))
    
    // Generate MultiQC report (only if there are results)
    MULTIQC(ch_multiqc_input.collect().ifEmpty([]), params.output_dir)
}
