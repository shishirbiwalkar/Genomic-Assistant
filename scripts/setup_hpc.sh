#!/bin/bash
# Setup script for IU BigRed200 HPC
# This script helps configure the project for HPC execution

set -e

echo "========================================="
echo "GenomicAI HPC Setup for BigRed200"
echo "========================================="
echo ""

# Check if we're on HPC
if [[ "$HOSTNAME" == *"bigred200"* ]] || [[ "$HOSTNAME" == *"carbonate"* ]]; then
    echo "✓ Detected HPC environment: $HOSTNAME"
    ON_HPC=true
else
    echo "⚠ Not on HPC system. This script prepares configuration for HPC."
    ON_HPC=false
fi

echo ""
echo "Step 1: Creating HPC-specific directories..."
mkdir -p logs
mkdir -p profiles/slurm
mkdir -p slurm_scripts
echo "✓ Directories created"
echo ""

echo "Step 2: Creating SLURM profile for Snakemake..."
cat > profiles/slurm/config.yaml << 'EOF'
# SLURM profile for Snakemake on BigRed200

cluster:
  sbatch
  --partition=standard
  --account={resources.account}
  --time={resources.time}
  --mem={resources.mem}
  --cpus-per-task={resources.cpus}
  --job-name={rule}
  --output=logs/{rule}_%j.out
  --error=logs/{rule}_%j.err

default-resources:
  - time=02:00:00
  - mem=8G
  - cpus=4
  - account=YOUR_ACCOUNT_NAME  # Replace with your IU account name

restart-times: 2
max-jobs-per-second: 10
max-status-checks-per-second: 10
EOF

echo "✓ Created profiles/slurm/config.yaml"
echo "  ⚠ IMPORTANT: Edit this file and replace YOUR_ACCOUNT_NAME with your IU account"
echo ""

echo "Step 3: Creating example SLURM job scripts..."

# QC Pipeline job script
cat > slurm_scripts/submit_qc_pipeline.sh << 'EOFPIPELINE'
#!/bin/bash
#SBATCH --account=YOUR_ACCOUNT_NAME
#SBATCH --partition=standard
#SBATCH --time=24:00:00
#SBATCH --mem=16G
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --job-name=qc_pipeline
#SBATCH --output=logs/qc_pipeline_%j.out
#SBATCH --error=logs/qc_pipeline_%j.err

# Setup
cd $SLURM_SUBMIT_DIR
source ~/.bashrc

# Load modules
module load java python || true

# Activate conda environment
conda activate genomic-ai || source activate genomic-ai

# Run Nextflow pipeline
nextflow run pipelines/qc_pipeline/main.nf \
    -profile slurm \
    --config_file config/qc_config.yaml \
    --fastq_dir data/raw/fastq \
    --bam_dir data/raw/bam \
    --output_dir data/qc_results

echo "Pipeline completed!"
EOFPIPELINE

chmod +x slurm_scripts/submit_qc_pipeline.sh
echo "✓ Created slurm_scripts/submit_qc_pipeline.sh"

# Variant processing job script
cat > slurm_scripts/submit_variant_processing.sh << 'EOFVARIANT'
#!/bin/bash
#SBATCH --account=YOUR_ACCOUNT_NAME
#SBATCH --partition=standard
#SBATCH --time=48:00:00
#SBATCH --mem=32G
#SBATCH --cpus-per-task=8
#SBATCH --job-name=variant_process
#SBATCH --output=logs/variant_process_%j.out
#SBATCH --error=logs/variant_process_%j.err

cd $SLURM_SUBMIT_DIR
source ~/.bashrc
conda activate genomic-ai || source activate genomic-ai

python src/variant/prepare_training_data.py --config config/model_config.yaml
EOFVARIANT

chmod +x slurm_scripts/submit_variant_processing.sh
echo "✓ Created slurm_scripts/submit_variant_processing.sh"

# Feature extraction job script
cat > slurm_scripts/submit_feature_extraction.sh << 'EOFFEATURES'
#!/bin/bash
#SBATCH --account=YOUR_ACCOUNT_NAME
#SBATCH --partition=standard
#SBATCH --time=24:00:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=4
#SBATCH --job-name=feature_extract
#SBATCH --output=logs/feature_extract_%j.out
#SBATCH --error=logs/feature_extract_%j.err

cd $SLURM_SUBMIT_DIR
source ~/.bashrc
conda activate genomic-ai || source activate genomic-ai

python src/features/feature_extractor.py \
    --input data/processed/variants_merged.parquet \
    --output data/features/variant_features.parquet \
    --config config/model_config.yaml
EOFFEATURES

chmod +x slurm_scripts/submit_feature_extraction.sh
echo "✓ Created slurm_scripts/submit_feature_extraction.sh"

# Model training job script
cat > slurm_scripts/submit_model_training.sh << 'EOFMODEL'
#!/bin/bash
#SBATCH --account=YOUR_ACCOUNT_NAME
#SBATCH --partition=standard
#SBATCH --time=12:00:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=4
#SBATCH --job-name=train_model
#SBATCH --output=logs/train_model_%j.out
#SBATCH --error=logs/train_model_%j.err

cd $SLURM_SUBMIT_DIR
source ~/.bashrc
conda activate genomic-ai || source activate genomic-ai

python src/models/train_classifier.py --config config/model_config.yaml
EOFMODEL

chmod +x slurm_scripts/submit_model_training.sh
echo "✓ Created slurm_scripts/submit_model_training.sh"

echo ""
echo "Step 4: Updating Nextflow config for Slurm..."
# Check if nextflow.config needs updating
if grep -q "YOUR_ACCOUNT_NAME" pipelines/qc_pipeline/nextflow.config 2>/dev/null || ! grep -q "account_name" pipelines/qc_pipeline/nextflow.config 2>/dev/null; then
    echo "✓ Nextflow config needs account name - edit pipelines/qc_pipeline/nextflow.config"
fi

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "⚠ IMPORTANT: Before submitting jobs, update:"
echo ""
echo "1. Account name in all SLURM scripts:"
echo "   Edit slurm_scripts/*.sh and replace YOUR_ACCOUNT_NAME"
echo ""
echo "2. Account name in Snakemake profile:"
echo "   Edit profiles/slurm/config.yaml"
echo ""
echo "3. Account name in Nextflow config:"
echo "   Edit pipelines/qc_pipeline/nextflow.config"
echo ""
echo "To find your account name on HPC:"
echo "  sacctmgr show associations user=\$USER"
echo ""
echo "To submit a job:"
echo "  sbatch slurm_scripts/submit_qc_pipeline.sh"
echo ""
echo "To check job status:"
echo "  squeue -u \$USER"
echo ""
echo "See docs/HPC_SETUP.md for detailed instructions!"
