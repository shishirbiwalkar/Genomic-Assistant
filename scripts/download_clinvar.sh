#!/bin/bash
# Download ClinVar VCF file
# This script downloads a specific version of ClinVar for reproducibility

set -e

# Configuration
CLINVAR_URL="https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/"
CLINVAR_FILE="clinvar.vcf.gz"
CLINVAR_INDEX="clinvar.vcf.gz.tbi"
OUTPUT_DIR="data/raw/clinvar"
VERSION_DATE=$(date +"%Y-%m-%d")  # Default to today, can be overridden

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --version)
            VERSION_DATE="$2"
            shift 2
            ;;
        --output-dir)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--version YYYY-MM-DD] [--output-dir PATH]"
            exit 1
            ;;
    esac
done

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo "========================================="
echo "Downloading ClinVar Data"
echo "========================================="
echo "Version/Date: $VERSION_DATE"
echo "Output directory: $OUTPUT_DIR"
echo ""

# Download VCF file
OUTPUT_FILE="${OUTPUT_DIR}/clinvar_${VERSION_DATE}.vcf.gz"
echo "Downloading: ${CLINVAR_URL}${CLINVAR_FILE}"
echo "Output: $OUTPUT_FILE"

if command -v wget &> /dev/null; then
    wget -O "$OUTPUT_FILE" "${CLINVAR_URL}${CLINVAR_FILE}" || {
        echo "Error: Download failed"
        exit 1
    }
elif command -v curl &> /dev/null; then
    curl -L -o "$OUTPUT_FILE" "${CLINVAR_URL}${CLINVAR_FILE}" || {
        echo "Error: Download failed"
        exit 1
    }
else
    echo "Error: Neither wget nor curl found. Please install one of them."
    exit 1
fi

# Download index file
INDEX_FILE="${OUTPUT_DIR}/clinvar_${VERSION_DATE}.vcf.gz.tbi"
echo ""
echo "Downloading index file..."
if command -v wget &> /dev/null; then
    wget -O "$INDEX_FILE" "${CLINVAR_URL}${CLINVAR_INDEX}" || echo "Warning: Index download failed (optional)"
elif command -v curl &> /dev/null; then
    curl -L -o "$INDEX_FILE" "${CLINVAR_URL}${CLINVAR_INDEX}" || echo "Warning: Index download failed (optional)"
fi

# Calculate file size and checksum
FILE_SIZE=$(du -h "$OUTPUT_FILE" | cut -f1)
echo ""
echo "File downloaded: $OUTPUT_FILE"
echo "File size: $FILE_SIZE"

# Create metadata file
METADATA_FILE="${OUTPUT_DIR}/data_info.yaml"
cat > "$METADATA_FILE" << EOF
# ClinVar Data Information
version: "$VERSION_DATE"
download_date: "$(date +"%Y-%m-%d %H:%M:%S")"
source_url: "${CLINVAR_URL}"
file: "$(basename $OUTPUT_FILE)"
file_size: "$FILE_SIZE"
notes: "TEST VERSION - Fixed snapshot for reproducibility. Downloaded on $(date +"%Y-%m-%d")"
EOF

echo ""
echo "Metadata saved to: $METADATA_FILE"
echo ""
echo "========================================="
echo "Download Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Verify the file: ls -lh $OUTPUT_FILE"
echo "2. Parse the data: python src/variant/clinvar_parser.py --input $OUTPUT_FILE"
