#!/bin/bash
# Download conservation tracks (PhyloP, PhastCons) from UCSC
# These BigWig files are large (~1-2 GB each)

set -e

OUTPUT_DIR="data/raw/conservation"
BASE_URL="https://hgdownload.soe.ucsc.edu/gbdb/hg38"

mkdir -p "$OUTPUT_DIR"

echo "========================================="
echo "Downloading Conservation Tracks"
echo "========================================="
echo "Output directory: $OUTPUT_DIR"
echo ""

# PhyloP 100-way vertebrate
echo "Downloading PhyloP 100-way conservation scores..."
PHYLOP_URL="${BASE_URL}/phyloP100way/phyloP100way.hg38.bw"
PHYLOP_FILE="${OUTPUT_DIR}/phyloP100way.hg38.bw"

if [ -f "$PHYLOP_FILE" ]; then
    echo "✓ PhyloP file already exists, skipping..."
else
    echo "  URL: $PHYLOP_URL"
    if command -v wget &> /dev/null; then
        wget -O "$PHYLOP_FILE" "$PHYLOP_URL" || {
            echo "Error: Download failed"
            exit 1
        }
    elif command -v curl &> /dev/null; then
        curl -L -o "$PHYLOP_FILE" "$PHYLOP_URL" || {
            echo "Error: Download failed"
            exit 1
        }
    else
        echo "Error: Neither wget nor curl found."
        exit 1
    fi
    echo "  ✓ Downloaded PhyloP"
fi

echo ""

# PhastCons 100-way vertebrate
echo "Downloading PhastCons 100-way conservation scores..."
PHASTCONS_URL="${BASE_URL}/phastCons100way/phastCons100way.hg38.bw"
PHASTCONS_FILE="${OUTPUT_DIR}/phastCons100way.hg38.bw"

if [ -f "$PHASTCONS_FILE" ]; then
    echo "✓ PhastCons file already exists, skipping..."
else
    echo "  URL: $PHASTCONS_URL"
    if command -v wget &> /dev/null; then
        wget -O "$PHASTCONS_FILE" "$PHASTCONS_URL" || {
            echo "Error: Download failed"
            exit 1
        }
    elif command -v curl &> /dev/null; then
        curl -L -o "$PHASTCONS_FILE" "$PHASTCONS_URL" || {
            echo "Error: Download failed"
            exit 1
        }
    else
        echo "Error: Neither wget nor curl found."
        exit 1
    fi
    echo "  ✓ Downloaded PhastCons"
fi

echo ""
echo "========================================="
echo "Download Complete!"
echo "========================================="
echo ""
echo "Files downloaded:"
echo "  - $(du -h $PHYLOP_FILE | cut -f1): $(basename $PHYLOP_FILE)"
echo "  - $(du -h $PHASTCONS_FILE | cut -f1): $(basename $PHASTCONS_FILE)"
echo ""
echo "Note: These files are large (~1-2 GB each)."
echo "They can be used for feature extraction in Step 6."
