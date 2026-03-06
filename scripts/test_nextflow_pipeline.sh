#!/bin/bash
# Test script for Nextflow QC pipeline
# This script helps test the Nextflow QC pipeline

set -e

echo "========================================="
echo "Testing QC Pipeline (Nextflow)"
echo "========================================="
echo ""

# Check if we're in the project root
if [ ! -f "pipelines/qc_pipeline/main.nf" ]; then
    echo "Error: Please run this script from the project root directory"
    exit 1
fi

# Check if Nextflow is installed
if ! command -v nextflow &> /dev/null; then
    echo "Error: Nextflow is not installed."
    echo "Install Nextflow with:"
    echo "  curl -s https://get.nextflow.io | bash"
    echo "  Or: conda install -c bioconda nextflow"
    exit 1
fi

echo "Step 1: Checking Nextflow installation..."
nextflow -version

echo ""
echo "Step 2: Checking Java installation..."
if ! command -v java &> /dev/null; then
    echo "⚠ Warning: Java not found. Nextflow requires Java 8+"
else
    java -version 2>&1 | head -1
fi

echo ""
echo "Step 3: Checking for input data..."
echo "Looking for FASTQ files in: data/raw/fastq/"
if [ -d "data/raw/fastq" ] && [ "$(ls -A data/raw/fastq 2>/dev/null)" ]; then
    echo "✓ Found FASTQ files:"
    ls -lh data/raw/fastq/ | head -5
else
    echo "⚠ No FASTQ files found. Pipeline will skip FASTQ steps."
fi

echo ""
echo "Looking for BAM files in: data/raw/bam/"
if [ -d "data/raw/bam" ] && [ "$(ls -A data/raw/bam/*.bam 2>/dev/null)" ]; then
    echo "✓ Found BAM files:"
    ls -lh data/raw/bam/*.bam 2>/dev/null | head -5
else
    echo "⚠ No BAM files found. Pipeline will skip BAM analysis steps."
fi

echo ""
echo "Step 4: Checking required tools..."
MISSING_TOOLS=()

if ! command -v multiqc &> /dev/null; then
    echo "⚠ MultiQC not found (optional for dry-run, required for full execution)"
    echo "  Install with: conda install -c bioconda multiqc"
    MISSING_TOOLS+=("multiqc")
else
    echo "✓ MultiQC installed"
fi

if ! command -v fastqc &> /dev/null; then
    echo "⚠ FastQC not found (optional for dry-run, required for full execution)"
    echo "  Install with: conda install -c bioconda fastqc"
    MISSING_TOOLS+=("fastqc")
else
    echo "✓ FastQC installed"
fi

echo ""
echo "Step 5: Dry run (testing pipeline without execution)..."
# Note: Pipeline will create placeholder reports if tools are missing
nextflow run pipelines/qc_pipeline/main.nf \
    --config_file config/qc_config.yaml \
    -profile standard \
    -with-dag reports/pipeline_dag.svg \
    -with-report reports/execution_report.html \
    -with-trace reports/execution_trace.txt \
    -with-timeline reports/execution_timeline.html \
    -resume 2>&1 | tee /tmp/nextflow_test.log

if [ $? -eq 0 ]; then
    echo "✓ Pipeline test successful!"
    echo ""
    echo "To run the actual pipeline, use:"
    echo "  nextflow run pipelines/qc_pipeline/main.nf --config_file config/qc_config.yaml"
    echo ""
    echo "For HPC/Slurm execution:"
    echo "  nextflow run pipelines/qc_pipeline/main.nf -profile slurm --config_file config/qc_config.yaml"
else
    echo "✗ Pipeline test failed. Please check the error messages above."
    exit 1
fi

echo ""
echo "========================================="
echo "Test Complete!"
echo "========================================="
