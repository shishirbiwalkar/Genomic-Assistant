# Setting Up GenomicAI Project on IU BigRed200 HPC

This guide explains how to transfer and run the project on Indiana University's BigRed200 HPC system.

## Prerequisites

1. **IU HPC Account**: You need an active IU account with HPC access
2. **SSH Access**: Configured SSH access to BigRed200
3. **SLURM Access**: Job submission permissions on BigRed200

## Step 1: Transfer Project to HPC

### Option A: Using `rsync` (Recommended)

From your local machine:
```bash
cd /Users/shishirbiwalkar/genomic-ai-project

# Transfer the entire project (excluding large data files)
rsync -avz --exclude 'data/raw/*' \
          --exclude 'data/processed/*' \
          --exclude 'data/features/*' \
          --exclude 'data/qc_results/*' \
          --exclude '.nextflow/' \
          --exclude 'work/' \
          --exclude '.snakemake/' \
          --exclude '__pycache__/' \
          --exclude '*.pyc' \
          --exclude '.git/' \
          ./ username@bigred200.uits.iu.edu:/N/u/username/Carbonate/genomic-ai-project/
```

Replace `username` with your IU username.

### Option B: Using `scp` (Alternative)

```bash
# Create a tarball excluding large files
tar --exclude='data/raw/*' \
    --exclude='data/processed/*' \
    --exclude='data/features/*' \
    --exclude='.nextflow' \
    --exclude='work' \
    -czf genomic-ai-project.tar.gz genomic-ai-project/

# Transfer
scp genomic-ai-project.tar.gz username@bigred200.uits.iu.edu:/N/u/username/Carbonate/

# On HPC: Extract
ssh username@bigred200.uits.iu.edu
cd /N/u/username/Carbonate/
tar -xzf genomic-ai-project.tar.gz
```

### Option C: Using Git (Best for Code Only)

If you've pushed to GitHub:
```bash
# On HPC
ssh username@bigred200.uits.iu.edu
cd /N/u/username/Carbonate/
git clone https://github.com/yourusername/genomic-ai-project.git
cd genomic-ai-project
```

## Step 2: Set Up Environment on HPC

### 2.1 Connect to BigRed200

```bash
ssh username@bigred200.uits.iu.edu
```

### 2.2 Navigate to Project Directory

```bash
cd /N/u/username/Carbonate/genomic-ai-project
# Or wherever you transferred the project
```

### 2.3 Load Required Modules

BigRed200 uses environment modules. Load required ones:

```bash
# Load Python module
module load python

# Load bioinformatics modules
module load samtools
module load bedtools

# Load Java (for Nextflow)
module load java

# Check available modules
module avail
```

### 2.4 Set Up Conda Environment

```bash
# Load Anaconda if available
module load anaconda
# OR use system conda if installed

# Create conda environment
conda env create -f environment.yml

# Activate environment
conda activate genomic-ai

# Install additional packages if needed
pip install -r requirements.txt
```

## Step 3: Configure for HPC

### 3.1 Update Nextflow Config for Slurm

Edit `pipelines/qc_pipeline/nextflow.config`:

```groovy
profiles {
    slurm {
        process {
            executor = 'slurm'
            queue = 'standard'  // Or your specific queue
            clusterOptions = '-A account_name'  // Your IU account name
            memory = { 8.GB * task.attempt }
            time = '2h'
        }
        
        executor {
            queueSize = 100
            pollInterval = '30 sec'
        }
    }
}
```

### 3.2 Update Snakemake for Slurm

The Snakemake pipeline can use Slurm profile. Create `profiles/slurm/config.yaml`:

```yaml
cluster:
  sbatch
  --partition=standard
  --account=account_name
  --time={resources.time}
  --mem={resources.mem}
  --cpus-per-task={resources.cpus}
  --job-name={rule}
  
default-resources:
  - time=02:00:00
  - mem=8G
  - cpus=4
```

## Step 4: Running on HPC

### 4.1 Running Nextflow Pipeline

**Interactive Job (for testing):**
```bash
# Request interactive session
salloc -A account_name -p standard --time=2:00:00 --mem=8G

# Activate environment
conda activate genomic-ai

# Run pipeline
cd /N/u/username/Carbonate/genomic-ai-project
nextflow run pipelines/qc_pipeline/main.nf \
    -profile slurm \
    --config_file config/qc_config.yaml
```

**Submit as SLURM Job:**
```bash
# Create job script
cat > submit_qc_pipeline.sh << 'EOF'
#!/bin/bash
#SBATCH --account=account_name
#SBATCH --partition=standard
#SBATCH --time=24:00:00
#SBATCH --mem=16G
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --job-name=qc_pipeline
#SBATCH --output=logs/qc_pipeline_%j.out
#SBATCH --error=logs/qc_pipeline_%j.err

cd $SLURM_SUBMIT_DIR
source ~/.bashrc
module load java python
conda activate genomic-ai

nextflow run pipelines/qc_pipeline/main.nf \
    -profile slurm \
    --config_file config/qc_config.yaml \
    --fastq_dir data/raw/fastq \
    --bam_dir data/raw/bam \
    --output_dir data/qc_results
EOF

# Submit job
sbatch submit_qc_pipeline.sh
```

### 4.2 Running Snakemake Pipeline

```bash
# With SLURM profile
snakemake --snakefile pipelines/qc_pipeline/Snakefile \
    --profile profiles/slurm \
    --configfile config/qc_config.yaml \
    --jobs 10
```

### 4.3 Running Variant Pipeline

**Download Data on HPC:**
```bash
# Create job for data download
cat > submit_download.sh << 'EOF'
#!/bin/bash
#SBATCH --account=account_name
#SBATCH --partition=standard
#SBATCH --time=12:00:00
#SBATCH --mem=8G
#SBATCH --job-name=download_data

cd $SLURM_SUBMIT_DIR
./scripts/download_clinvar.sh --version 2024-01-15
./scripts/download_gnomad.sh --chromosomes "1 2 3 4 5"
EOF

sbatch submit_download.sh
```

**Process Variants:**
```bash
# Submit processing job
cat > submit_variant_processing.sh << 'EOF'
#!/bin/bash
#SBATCH --account=account_name
#SBATCH --partition=standard
#SBATCH --time=48:00:00
#SBATCH --mem=32G
#SBATCH --cpus-per-task=8
#SBATCH --job-name=variant_process

cd $SLURM_SUBMIT_DIR
conda activate genomic-ai

python src/variant/prepare_training_data.py --config config/model_config.yaml
EOF

sbatch submit_variant_processing.sh
```

## Step 5: Data Transfer to HPC

### Transfer Large Data Files

```bash
# From local machine, transfer data files
rsync -avz --progress \
    data/raw/clinvar/ \
    username@bigred200.uits.iu.edu:/N/u/username/Carbonate/genomic-ai-project/data/raw/clinvar/

# Or use Globus if available (recommended for large files)
```

### Transfer Results Back

```bash
# From local machine, download results
rsync -avz --progress \
    username@bigred200.uits.iu.edu:/N/u/username/Carbonate/genomic-ai-project/results/ \
    ./results/
```

## Step 6: Monitoring Jobs

```bash
# Check job status
squeue -u username

# Check job details
scontrol show job JOBID

# Cancel job
scancel JOBID

# View output
tail -f logs/qc_pipeline_JOBID.out
```

## Important Notes for BigRed200

1. **Storage Locations:**
   - `/N/u/username/` - User home (backed up, limited space)
   - `/N/dc2/projects/` - Research projects (if available)
   - `/N/scratch/` - Scratch space (fast, temporary)

2. **Account Name:** You need your IU account name (not username)
   - Check with: `sacctmgr show associations user=username`

3. **Partition Names:** Common partitions on BigRed200:
   - `standard` - Default partition
   - `gpu` - GPU nodes
   - `largemem` - High memory nodes

4. **Module System:** Use `module avail` to see available software

5. **Conda:** May need to initialize conda in your `.bashrc`

## Troubleshooting

### Issue: "Permission denied"
- Check your account name: `sacctmgr show associations`
- Verify partition access: `sinfo -p standard`

### Issue: "Out of memory"
- Increase `--mem` in job script
- Use `largemem` partition if needed

### Issue: "Job time limit exceeded"
- Increase `--time` in job script
- Break job into smaller chunks

### Issue: "Module not found"
- Check available modules: `module avail`
- May need to load additional modules or use conda

## Next Steps

1. Transfer project to HPC
2. Set up environment
3. Test with small dataset
4. Run full pipeline
5. Monitor jobs and collect results

For IU HPC-specific help:
- https://kb.iu.edu/d/begi
- Contact Research Technologies: ithelp@iu.edu
