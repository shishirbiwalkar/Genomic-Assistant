# Step 5: Variant Data Collection - Detailed Plan

## Overview

Step 5 will build scripts to automatically download, parse, and prepare variant data from public genomics databases. This data will feed into the ML model for variant pathogenicity classification.

## Data Sources

### 1. **ClinVar** (Primary Source for Labels)
- **What**: Database of clinically significant variants with pathogenicity classifications
- **URL**: https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/
- **File**: `clinvar.vcf.gz` (monthly updates)
- **Why**: Provides labeled data (Pathogenic, Benign, Likely Pathogenic, etc.)
- **Size**: ~100-200 MB (compressed)

**Data Structure**:
- Chromosome, position, reference allele, alternate allele
- Clinical significance (Pathogenic, Benign, VUS, etc.)
- Review status (how well-reviewed the variant is)
- Condition/disease associations

### 2. **gnomAD** (Population Frequencies)
- **What**: Genomic dataset with allele frequencies across populations
- **URL**: https://gnomad.broadinstitute.org/downloads
- **Files**: `gnomad.genomes.v3.1.2.sites.vcf.gz` and/or exomes
- **Why**: Provides population frequency data (key feature for classification)
- **Size**: ~40-50 GB (genomes, can download subsets)

**Data Structure**:
- Variant coordinates
- Allele frequencies across populations
- Quality metrics
- Filter status

### 3. **1000 Genomes** (Optional - Additional Population Data)
- **What**: Large-scale population sequencing project
- **URL**: https://www.internationalgenome.org/data
- **Why**: Additional population frequency validation

### 4. **dbSNP** (Optional - Variant IDs)
- **What**: Database of single nucleotide polymorphisms
- **URL**: https://ftp.ncbi.nlm.nih.gov/snp/
- **Why**: Standard variant identifiers (rsIDs)

## Implementation Plan

### Part A: Data Download Scripts

#### `scripts/download_clinvar.sh`
```bash
# Downloads ClinVar VCF file
# Handles decompression if needed
# Validates download integrity
```

**Features**:
- Automatic download from NCBI FTP
- MD5 checksum validation
- Date tracking for updates
- Resume capability for interrupted downloads

#### `scripts/download_gnomad.sh`
```bash
# Downloads gnomAD data (can specify subsets)
# Handles large file downloads with resume
# Option to download specific chromosomes or regions
```

**Features**:
- Selective chromosome download (to save space)
- Progress tracking for large files
- Option for exomes vs genomes
- Index file download (.tbi)

### Part B: Data Parsing Scripts (Python)

#### `src/variant/clinvar_parser.py`
```python
# Parses ClinVar VCF file
# Extracts:
#   - Variant coordinates (chr, pos, ref, alt)
#   - Clinical significance
#   - Review status
#   - Disease associations
# Outputs: Cleaned CSV/Parquet file
```

**Functions**:
- `parse_clinvar_vcf(input_vcf, output_csv)`
- `extract_clinical_significance(variant_record)`
- `standardize_labels(significance_string)`  # Convert to binary: Pathogenic/Benign
- `filter_high_quality(records, min_review_stars)`  # Keep well-reviewed variants

**Output Format**:
```csv
chromosome,position,ref_allele,alt_allele,clinical_significance,review_status,pathogenicity_label
1,1000,A,G,Pathogenic,reviewed_by_expert_panel,pathogenic
1,2000,C,T,Benign,reviewed_by_expert_panel,benign
...
```

#### `src/variant/gnomad_parser.py`
```python
# Parses gnomAD VCF file
# Extracts:
#   - Allele frequencies (AC, AN, AF)
#   - Population-specific frequencies
#   - Quality metrics
# Outputs: Variant frequency database
```

**Functions**:
- `parse_gnomad_vcf(input_vcf, output_parquet)`
- `extract_population_frequencies(variant_record)`
- `calculate_max_af(variant_record)`  # Maximum allele frequency
- `filter_by_quality(variant_record)`  # Quality filters

**Output Format**:
```csv
chromosome,position,ref_allele,alt_allele,af_total,af_afr,af_eas,af_eur,af_nfe,...
1,1000,A,G,0.0001,0.0002,0.0,0.0001,0.0001,...
...
```

#### `src/variant/variant_merger.py`
```python
# Merges ClinVar and gnomAD data
# Creates unified variant dataset with:
#   - Variant coordinates (key for merging)
#   - Pathogenicity labels (from ClinVar)
#   - Population frequencies (from gnomAD)
# Handles coordinate matching
```

**Functions**:
- `merge_clinvar_gnomad(clinvar_df, gnomad_df, output_path)`
- `normalize_coordinates(df)`  # Standardize chromosome naming (chr1 vs 1)
- `match_variants(clinvar_variant, gnomad_df)`  # Find matching variant in gnomAD
- `handle_missing_data(strategy='default_freq')`  # What to do if variant not in gnomAD

### Part C: Data Processing Pipeline

#### `src/variant/prepare_training_data.py`
```python
# Main script that orchestrates:
#   1. Download data (if needed)
#   2. Parse ClinVar
#   3. Parse gnomAD
#   4. Merge datasets
#   5. Filter and clean
#   6. Create train/validation/test splits
```

**Features**:
- Configurable via `config/model_config.yaml`
- Progress logging
- Data validation checks
- Memory-efficient processing (chunking for large files)

### Part D: Helper Utilities

#### `src/variant/variant_utils.py`
```python
# Utility functions:
#   - Variant coordinate normalization
#   - VCF parsing helpers
#   - Data validation
#   - Format conversion
```

## Workflow

### Step-by-Step Process:

1. **Download Phase**
   ```bash
   ./scripts/download_clinvar.sh
   ./scripts/download_gnomad.sh --chromosomes 1 2 3  # Or specific chromosomes
   ```

2. **Parsing Phase**
   ```python
   python src/variant/clinvar_parser.py \
       --input data/raw/clinvar/clinvar.vcf.gz \
       --output data/processed/clinvar_parsed.parquet
   
   python src/variant/gnomad_parser.py \
       --input data/raw/gnomad/gnomad.vcf.gz \
       --output data/processed/gnomad_parsed.parquet
   ```

3. **Merging Phase**
   ```python
   python src/variant/variant_merger.py \
       --clinvar data/processed/clinvar_parsed.parquet \
       --gnomad data/processed/gnomad_parsed.parquet \
       --output data/processed/variants_merged.parquet
   ```

4. **Preparation Phase**
   ```python
   python src/variant/prepare_training_data.py \
       --config config/model_config.yaml \
       --output data/processed/training_data.parquet
   ```

## Data Quality Considerations

### Labeling Strategy

**ClinVar provides multiple significance levels**:
- Pathogenic (P)
- Likely Pathogenic (LP)
- Benign (B)
- Likely Benign (LB)
- Variant of Uncertain Significance (VUS)
- Conflicting interpretations

**For TEST VERSION**, we'll use:
- **Pathogenic class**: P + LP
- **Benign class**: B + LB
- **Exclude**: VUS and conflicting (or treat as separate class later)

**For PRODUCTION**, we can:
- Add VUS as a third class
- Weight variants by review status
- Use multi-class classification

### Data Filtering

1. **Quality filters**:
   - Only well-reviewed variants (review status)
   - Remove low-confidence variants
   - Filter by ClinVar review stars (e.g., >= 2 stars)

2. **Variant type filters**:
   - Start with SNVs (single nucleotide variants)
   - Can expand to indels later

3. **Population frequency filters**:
   - Exclude variants with high population frequency if labeled pathogenic (may indicate labeling error)

### Memory Efficiency

- Use **Parquet format** for storage (compressed, columnar)
- Process in **chunks** for large files
- Use **Dask or Polars** for large-scale processing (if needed)

## Output Data Structure

### Final Training Dataset

```python
# Parquet/CSV format:
columns = [
    # Variant identification
    'chromosome', 'position', 'ref_allele', 'alt_allele',
    
    # Labels (from ClinVar)
    'pathogenicity_label',  # 'pathogenic' or 'benign'
    'clinical_significance',  # Original ClinVar classification
    'review_status',  # How well-reviewed
    
    # Population frequencies (from gnomAD)
    'af_total',  # Overall allele frequency
    'af_afr', 'af_eas', 'af_eur', 'af_nfe',  # Population-specific
    'max_af',  # Maximum frequency across populations
    
    # Additional features (to be added in Step 6)
    # 'phylop_score', 'phastcons_score', etc.
]
```

## Integration with HPC

### For Large Downloads

On Indiana University HPC:
```bash
# Submit download job
sbatch scripts/slurm_download_gnomad.sh

# Download in chunks
# Process in parallel across nodes
```

### For Large Processing

```python
# Use multiprocessing or Dask
# Process chromosomes in parallel
# Merge results
```

## TEST VERSION Scope

### What we'll build:
1. ✅ ClinVar download and parsing
2. ✅ gnomAD download (subset) and parsing
3. ✅ Basic merging script
4. ✅ Simple train/test split
5. ✅ Data validation

### What we'll defer to PRODUCTION:
1. ⏳ Full gnomAD download (all chromosomes)
2. ⏳ Advanced filtering strategies
3. ⏳ Multiple variant types (indels, CNVs)
4. ⏳ Integration with other databases
5. ⏳ Automated update pipelines
6. ⏳ Data versioning system

## Example Usage (End-to-End)

```bash
# 1. Download data
cd /path/to/genomic-ai-project
./scripts/download_clinvar.sh
./scripts/download_gnomad.sh --chromosomes 1-5  # Start with first 5 chromosomes

# 2. Parse and prepare
conda activate genomic-ai
python src/variant/prepare_training_data.py \
    --config config/model_config.yaml

# 3. Verify output
python -c "import pandas as pd; df = pd.read_parquet('data/processed/training_data.parquet'); print(df.shape, df.columns.tolist())"
```

## Expected Output

After Step 5, you'll have:
- `data/processed/training_data.parquet` - Clean, labeled variant dataset
- `data/processed/variants_merged.parquet` - Merged ClinVar + gnomAD data
- `data/processed/clinvar_parsed.parquet` - Parsed ClinVar data
- `data/processed/gnomad_parsed.parquet` - Parsed gnomAD data

Ready for Step 6 (Feature Extraction) where we'll add:
- Conservation scores
- Functional predictions
- Regulatory annotations
- etc.
