#!/bin/bash
# Download gnomAD VCF file (subset - specific chromosomes)
# For TEST VERSION, we download only specific chromosomes to save space

set -e

# Configuration
GNOMAD_BASE_URL="https://gnomad-public-us-east-1.s3.amazonaws.com/release/3.1.2/vcf/genomes/"
VERSION="v3.1.2"
OUTPUT_DIR="data/raw/gnomad"
CHROMOSOMES="1 2 3 4 5"  # Default: first 5 chromosomes for TEST VERSION

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --chromosomes)
            CHROMOSOMES="$2"
            shift 2
            ;;
        --version)
            VERSION="$2"
            shift 2
            ;;
        --output-dir)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--chromosomes \"1 2 3\"] [--version v3.1.2] [--output-dir PATH]"
            exit 1
            ;;
    esac
done

mkdir -p "$OUTPUT_DIR"

echo "========================================="
echo "Downloading gnomAD Data"
echo "========================================="
echo "Version: $VERSION"
echo "Chromosomes: $CHROMOSOMES"
echo "Output directory: $OUTPUT_DIR"
echo ""
echo "WARNING: Each chromosome file is ~5-10 GB!"
echo "This may take a while..."
echo ""

DOWNLOADED_FILES=()

# Download each chromosome
for chr in $CHROMOSOMES; do
    # Format chromosome name (chr1, chr2, etc.)
    CHR_NAME="chr${chr}"
    
    # Construct filename
    VCF_FILE="gnomad.genomes.${VERSION}.${CHR_NAME}.vcf.bgz"
    INDEX_FILE="${VCF_FILE}.tbi"
    
    OUTPUT_VCF="${OUTPUT_DIR}/${VCF_FILE}"
    OUTPUT_INDEX="${OUTPUT_DIR}/${INDEX_FILE}"
    
    # Check if file already exists
    if [ -f "$OUTPUT_VCF" ]; then
        echo "✓ $VCF_FILE already exists, skipping..."
        DOWNLOADED_FILES+=("$OUTPUT_VCF")
        continue
    fi
    
    URL="${GNOMAD_BASE_URL}${VCF_FILE}"
    
    echo "Downloading chromosome $chr..."
    echo "  File: $VCF_FILE"
    echo "  URL: $URL"
    
    if command -v wget &> /dev/null; then
        wget -O "$OUTPUT_VCF" "$URL" || {
            echo "Error: Download failed for chromosome $chr"
            exit 1
        }
        # Download index
        wget -O "$OUTPUT_INDEX" "${GNOMAD_BASE_URL}${INDEX_FILE}" || echo "Warning: Index download failed"
    elif command -v curl &> /dev/null; then
        curl -L -o "$OUTPUT_VCF" "$URL" || {
            echo "Error: Download failed for chromosome $chr"
            exit 1
        }
        # Download index
        curl -L -o "$OUTPUT_INDEX" "${GNOMAD_BASE_URL}${INDEX_FILE}" || echo "Warning: Index download failed"
    else
        echo "Error: Neither wget nor curl found."
        exit 1
    fi
    
    FILE_SIZE=$(du -h "$OUTPUT_VCF" | cut -f1)
    echo "  ✓ Downloaded: $FILE_SIZE"
    echo ""
    
    DOWNLOADED_FILES+=("$OUTPUT_VCF")
done

# Create metadata file
METADATA_FILE="${OUTPUT_DIR}/data_info.yaml"
cat > "$METADATA_FILE" << EOF
# gnomAD Data Information
version: "$VERSION"
download_date: "$(date +"%Y-%m-%d %H:%M:%S")"
source_url: "$GNOMAD_BASE_URL"
chromosomes: [$CHROMOSOMES]
files_downloaded:
EOF

for file in "${DOWNLOADED_FILES[@]}"; do
    FILE_SIZE=$(du -h "$file" | cut -f1)
    echo "  - file: $(basename $file)" >> "$METADATA_FILE"
    echo "    size: $FILE_SIZE" >> "$METADATA_FILE"
done

cat >> "$METADATA_FILE" << EOF
notes: "TEST VERSION - Subset of chromosomes for initial testing. Full genomes would be ~50GB."
EOF

echo "========================================="
echo "Download Complete!"
echo "========================================="
echo ""
echo "Files downloaded: ${#DOWNLOADED_FILES[@]}"
echo "Total size: $(du -sh $OUTPUT_DIR | cut -f1)"
echo ""
echo "Metadata saved to: $METADATA_FILE"
echo ""
echo "Note: These are compressed VCF files (.bgz format)."
echo "They can be read directly with pysam or tabix."
