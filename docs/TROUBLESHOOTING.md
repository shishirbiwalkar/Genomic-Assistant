# Troubleshooting Guide

## Common Errors and Solutions

### Error: `multiqc: command not found` (Exit status 127)

**Problem**: MultiQC is not installed in your environment.

**Solution Options**:

1. **Install MultiQC** (Recommended):
   ```bash
   conda activate genomic-ai
   conda install -c bioconda multiqc
   ```

2. **Use the fixed pipeline** (Works without MultiQC):
   The pipeline now creates a placeholder report if MultiQC is missing. 
   Make sure to clear Nextflow cache:
   ```bash
   rm -rf .nextflow work
   ./scripts/test_nextflow_pipeline.sh
   ```

### Error: Nextflow cache issues

**Problem**: Nextflow might be using cached modules that have errors.

**Solution**:
```bash
# Clear Nextflow cache
rm -rf .nextflow work

# Run again
nextflow run pipelines/qc_pipeline/main.nf -resume
```

### Error: `conda: command not found`

**Problem**: Conda is not installed or not in PATH.

**Solution**:
1. Install Miniconda or Anaconda
2. Or initialize conda in your shell:
   ```bash
   source ~/miniconda3/etc/profile.d/conda.sh
   # or
   eval "$(conda shell.bash hook)"
   ```

### Error: Module import errors

**Problem**: Python can't find modules in `src/`.

**Solution**:
Make sure you're running from the project root:
```bash
cd /Users/shishirbiwalkar/genomic-ai-project
python src/models/train_classifier.py --config config/model_config.yaml
```

### Error: No data files found

**Problem**: Pipeline is looking for FASTQ/BAM files but can't find them.

**Solution**: This is expected for testing! The pipeline will skip those steps.
- For actual use, place your data in:
  - `data/raw/fastq/` for FASTQ files
  - `data/raw/bam/` for BAM files

### Error: YAML configuration errors

**Problem**: Config file has invalid YAML syntax.

**Solution**:
```bash
# Validate YAML
python3 -c "import yaml; yaml.safe_load(open('config/qc_config.yaml'))"
```

### Still having issues?

1. Check that you're in the project root directory
2. Verify dependencies are installed: `conda list`
3. Check Nextflow version: `nextflow -version`
4. Clear Nextflow cache and try again
5. Share the full error message for specific help
