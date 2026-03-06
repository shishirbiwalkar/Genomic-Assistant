#!/bin/bash
# Download small test FASTQ/BAM files for pipeline testing
# These are small example files from public repositories

set -e

echo "========================================="
echo "Downloading Test Data for Pipeline Testing"
echo "========================================="
echo ""

# Create directories
mkdir -p data/raw/fastq
mkdir -p data/raw/bam

# Option 1: Download test FASTQ from ENA (small example)
echo "Downloading test FASTQ file..."
echo ""

# Small test FASTQ file (from NCBI SRA test data)
# Using a known small test dataset
TEST_FASTQ_URL1="https://raw.githubusercontent.com/nf-core/test-datasets/modules/data/genomics/sarscov2/test_data/test_minimal_R1.fastq.gz"
TEST_FASTQ_URL2="https://raw.githubusercontent.com/nf-core/test-datasets/modules/data/genomics/sarscov2/test_data/test_minimal_R2.fastq.gz"

DOWNLOADED=0

# Try downloading test FASTQ files
if command -v wget &> /dev/null; then
    echo "  Downloading test FASTQ R1..."
    if wget -q --spider "$TEST_FASTQ_URL1" 2>/dev/null; then
        wget -O data/raw/fastq/test_sample_R1.fastq.gz "$TEST_FASTQ_URL1" 2>&1 | tail -1
        if [ -f "data/raw/fastq/test_sample_R1.fastq.gz" ]; then
            FILE_SIZE=$(du -h data/raw/fastq/test_sample_R1.fastq.gz | cut -f1)
            echo "  ✓ Downloaded: test_sample_R1.fastq.gz ($FILE_SIZE)"
            DOWNLOADED=1
        fi
    else
        echo "  ⚠ Could not access URL. Trying alternative..."
    fi
elif command -v curl &> /dev/null; then
    echo "  Downloading test FASTQ R1..."
    if curl -s -I "$TEST_FASTQ_URL1" | grep -q "200 OK"; then
        curl -L -o data/raw/fastq/test_sample_R1.fastq.gz "$TEST_FASTQ_URL1"
        if [ -f "data/raw/fastq/test_sample_R1.fastq.gz" ]; then
            FILE_SIZE=$(du -h data/raw/fastq/test_sample_R1.fastq.gz | cut -f1)
            echo "  ✓ Downloaded: test_sample_R1.fastq.gz ($FILE_SIZE)"
            DOWNLOADED=1
        fi
    else
        echo "  ⚠ Could not access URL. Trying alternative..."
    fi
else
    echo "  ✗ Neither wget nor curl found. Cannot download files."
fi

if [ $DOWNLOADED -eq 0 ]; then
    echo ""
    echo "  Alternative: Download using SRA Toolkit"
    echo "  ========================================"
    echo ""
    echo "  Install SRA Toolkit:"
    echo "    conda install -c bioconda sra-tools"
    echo "    # OR: brew install sra-tools (macOS)"
    echo ""
    echo "  Then download a small test dataset:"
    echo "    fastq-dump --split-files --gzip SRR123456 --outdir data/raw/fastq/"
    echo ""
    echo "  Small test accessions (check availability first):"
    echo "    - ERR022075 (small E. coli dataset)"
    echo "    - SRR390728 (small test dataset)"
    echo ""
fi

echo ""
echo "========================================="
echo "BAM File Options"
echo "========================================="
echo ""
echo "BAM files are typically generated from FASTQ alignment."
echo "Options:"
echo ""
echo "1. Download FASTQ and align yourself:"
echo "   - Use BWA or STAR for alignment"
echo "   - Convert SAM to BAM: samtools view -bS align.sam > align.bam"
echo ""
echo "2. Download pre-aligned BAM (if available):"
echo "   - 1000 Genomes: ftp://ftp.1000genomes.ebi.ac.uk/"
echo "   - ENCODE: https://www.encodeproject.org/"
echo ""
echo "3. Create a minimal test BAM for testing:"
echo "   - Use samtools to create from a reference"
echo ""

# Check what we have
echo "========================================="
echo "Current Data Status"
echo "========================================="
echo ""

FASTQ_COUNT=$(ls -1 data/raw/fastq/*.fastq* data/raw/fastq/*.fq* 2>/dev/null | wc -l | tr -d ' ')
if [ "$FASTQ_COUNT" -gt 0 ]; then
    echo "✓ FASTQ files found ($FASTQ_COUNT files):"
    ls -lh data/raw/fastq/*.fastq* data/raw/fastq/*.fq* 2>/dev/null | head -5 | awk '{print "  " $9 " (" $5 ")"}'
else
    echo "⚠ No FASTQ files in data/raw/fastq/"
fi

echo ""

BAM_COUNT=$(ls -1 data/raw/bam/*.bam 2>/dev/null | wc -l | tr -d ' ')
if [ "$BAM_COUNT" -gt 0 ]; then
    echo "✓ BAM files found ($BAM_COUNT files):"
    ls -lh data/raw/bam/*.bam 2>/dev/null | head -5 | awk '{print "  " $9 " (" $5 ")"}'
else
    echo "⚠ No BAM files in data/raw/bam/"
fi

echo ""
echo "========================================="
echo "Done!"
echo "========================================="
echo ""
if [ $DOWNLOADED -eq 1 ]; then
    echo "✓ Test data downloaded successfully!"
    echo ""
    echo "You can now test the pipeline:"
    echo "  ./scripts/test_nextflow_pipeline.sh"
else
    echo "⚠ Could not auto-download test data."
    echo ""
    echo "Manual download options:"
    echo "1. Use SRA Toolkit (recommended):"
    echo "   conda install -c bioconda sra-tools"
    echo "   fastq-dump --split-files ERR022075 --outdir data/raw/fastq/"
    echo ""
    echo "2. Download from NCBI SRA:"
    echo "   https://www.ncbi.nlm.nih.gov/sra"
    echo ""
    echo "3. Download from ENA:"
    echo "   https://www.ebi.ac.uk/ena/browser/home"
fi
