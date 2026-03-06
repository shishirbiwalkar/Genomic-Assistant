#!/bin/bash
# Transfer project to IU BigRed200 HPC
# Usage: ./scripts/transfer_to_hpc.sh username

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 <iu_username>"
    echo "Example: $0 shishirbiwalkar"
    exit 1
fi

USERNAME=$1
HPC_HOST="bigred200.uits.iu.edu"
HPC_PATH="/N/u/${USERNAME}/Carbonate/genomic-ai-project"

echo "========================================="
echo "Transferring Project to IU BigRed200"
echo "========================================="
echo ""
echo "Username: $USERNAME"
echo "Host: $HPC_HOST"
echo "Destination: $HPC_PATH"
echo ""
read -p "Continue? (y/n) " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Transfer cancelled."
    exit 1
fi

echo ""
echo "Step 1: Creating destination directory on HPC..."
ssh ${USERNAME}@${HPC_HOST} "mkdir -p ${HPC_PATH}"

echo ""
echo "Step 2: Transferring project files..."
echo "  Excluding large data files and cache..."
echo ""

# Transfer using rsync, excluding large files
rsync -avz --progress \
    --exclude='data/raw/*' \
    --exclude='data/processed/*' \
    --exclude='data/features/*' \
    --exclude='data/qc_results/*' \
    --exclude='.nextflow/' \
    --exclude='work/' \
    --exclude='.snakemake/' \
    --exclude='snakemake-tmp-*/' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='.git/' \
    --exclude='models/*.pkl' \
    --exclude='models/*.h5' \
    --exclude='*.log' \
    --exclude='.DS_Store' \
    ./ ${USERNAME}@${HPC_HOST}:${HPC_PATH}/

echo ""
echo "Step 3: Creating necessary directories on HPC..."
ssh ${USERNAME}@${HPC_HOST} "cd ${HPC_PATH} && \
    mkdir -p data/{raw,processed,features,qc_results} && \
    mkdir -p logs models results/{plots,}"

echo ""
echo "========================================="
echo "Transfer Complete!"
echo "========================================="
echo ""
echo "Next steps on HPC:"
echo ""
echo "1. SSH to HPC:"
echo "   ssh ${USERNAME}@${HPC_HOST}"
echo ""
echo "2. Navigate to project:"
echo "   cd ${HPC_PATH}"
echo ""
echo "3. Run setup script:"
echo "   ./scripts/setup_hpc.sh"
echo ""
echo "4. Set up conda environment:"
echo "   module load anaconda"
echo "   conda env create -f environment.yml"
echo "   conda activate genomic-ai"
echo ""
echo "5. Update account names in:"
echo "   - slurm_scripts/*.sh"
echo "   - profiles/slurm/config.yaml"
echo "   - pipelines/qc_pipeline/nextflow.config"
echo ""
echo "6. Submit jobs:"
echo "   sbatch slurm_scripts/submit_qc_pipeline.sh"
echo ""
