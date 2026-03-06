#!/bin/bash
# Test script for QC pipeline
# This script helps test the Snakemake QC pipeline

set -e

echo "========================================="
echo "Testing QC Pipeline (Snakemake)"
echo "========================================="
echo ""

# Check if we're in the project root
if [ ! -f "pipelines/qc_pipeline/Snakefile" ]; then
    echo "Error: Please run this script from the project root directory"
    exit 1
fi

# Check if conda environment is activated
if [ -z "$CONDA_DEFAULT_ENV" ]; then
    echo "Warning: Conda environment not activated. Activating genomic-ai..."
    eval "$(conda shell.bash hook)"
    conda activate genomic-ai 2>/dev/null || {
        echo "Error: Could not activate genomic-ai environment"
        echo "Please run: conda activate genomic-ai"
        exit 1
    }
fi

echo "Step 1: Checking Snakemake installation..."
snakemake --version

echo ""
echo "Step 2: Checking for input data..."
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
echo "Step 3: Dry run (testing pipeline without execution)..."
snakemake --snakefile pipelines/qc_pipeline/Snakefile \
          --configfile config/qc_config.yaml \
          --dry-run \
          --quiet

if [ $? -eq 0 ]; then
    echo "✓ Dry run successful!"
    echo ""
    echo "To run the actual pipeline, use:"
    echo "  snakemake --snakefile pipelines/qc_pipeline/Snakefile --configfile config/qc_config.yaml --cores 4"
else
    echo "✗ Dry run failed. Please check the error messages above."
    exit 1
fi

echo ""
echo "========================================="
echo "Test Complete!"
echo "========================================="
