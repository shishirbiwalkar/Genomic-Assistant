#!/bin/bash
# Installation script for GenomicAI project
# This script helps set up the Python environment and dependencies

set -e  # Exit on error

echo "========================================="
echo "GenomicAI Project Setup"
echo "========================================="
echo ""

# Check if conda is installed
if ! command -v conda &> /dev/null; then
    echo "Error: Conda is not installed. Please install Anaconda or Miniconda first."
    echo "Visit: https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

echo "Step 1: Creating conda environment from environment.yml..."
conda env create -f environment.yml

echo ""
echo "Step 2: Activating environment..."
echo "To activate the environment, run:"
echo "  conda activate genomic-ai"

echo ""
echo "Step 3: Installing additional Python packages via pip..."
conda run -n genomic-ai pip install -r requirements.txt

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Activate the environment: conda activate genomic-ai"
echo "2. Verify installation: python -c 'import snakemake; print(snakemake.__version__)'"
echo "3. Check if FastQC is available: fastqc --version"
echo "4. Check if MultiQC is available: multiqc --version"
echo ""
echo "For HPC setup, see: scripts/setup_hpc.sh (to be created)"
