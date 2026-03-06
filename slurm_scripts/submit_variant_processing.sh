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
