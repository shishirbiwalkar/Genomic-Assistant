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
