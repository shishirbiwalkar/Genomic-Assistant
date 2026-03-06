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
