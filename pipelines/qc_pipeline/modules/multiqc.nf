/*
 * MultiQC module for Nextflow
 * Aggregates QC results into a single HTML report
 */

process MULTIQC {
    tag "multiqc"
    label 'process_small'
    
    publishDir "${output_dir}", mode: 'copy', pattern: 'multiqc_report.html'
    
    input:
    path qc_results
    val output_dir
    
    output:
    path("multiqc_report.html"), emit: report
    path("multiqc_data"), emit: data
    
    script:
    """
    if ! command -v multiqc &> /dev/null; then
        echo "Warning: MultiQC not found. Creating placeholder report..."
        echo "<html><body><h1>MultiQC Report</h1><p>MultiQC not installed. Install with: conda install -c bioconda multiqc</p></body></html>" > multiqc_report.html
        mkdir -p multiqc_data
    else
        multiqc . \\
            -o . \\
            -n multiqc_report.html \\
            --force \\
            --cl-config "report_comment: 'GenomicAI QC Pipeline Report - TEST VERSION'"
    fi
    """
}
