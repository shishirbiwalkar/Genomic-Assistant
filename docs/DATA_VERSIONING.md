# Data Versioning and Updates Strategy

## The Question: Will the data be the same all the time?

### Short Answer:
- **For TEST VERSION**: Yes, we'll use a **fixed snapshot/version** of data for reproducibility
- **For PRODUCTION**: We'll implement a **versioning system** to track data versions and handle updates

## Why This Matters

### Reproducibility (Critical for Science!)
- **Same data = Same results**: For reproducibility, you want to use the same data version
- **Peer review**: Others should be able to replicate your results with the same data
- **Model comparison**: Compare different models fairly using the same training data

### Data Updates (Important for Production)
- **ClinVar updates monthly**: New variants are added, classifications change
- **gnomAD updates periodically**: New population data becomes available
- **Better annotations**: New functional predictions, conservation scores

## Our Approach

### Phase 1: TEST VERSION (Fixed Data Snapshot)

We'll download and **freeze** a specific version:
- ClinVar: Download once, save the date/version
- gnomAD: Use a specific release (e.g., v3.1.2)
- Document exactly what was used

**Benefits**:
- Reproducible results
- Can share exact dataset with others
- Easier debugging and testing

### Phase 2: PRODUCTION VERSION (Versioned Data)

We'll implement:
- Data versioning system
- Update mechanisms
- Ability to retrain with new data
- Track which version was used for each model

## Implementation Strategy

### Option 1: Snapshot Approach (TEST VERSION - Simple)

```bash
# Download once, save with date
data/
├── raw/
│   ├── clinvar/
│   │   ├── clinvar_2024-01-15.vcf.gz    # Specific date snapshot
│   │   └── README.md                     # Notes about this version
│   └── gnomad/
│       ├── gnomad_v3.1.2_chr1-5.vcf.gz  # Specific release
│       └── README.md
```

**Pros**: Simple, reproducible
**Cons**: Manual updates

### Option 2: Versioned Approach (PRODUCTION - Recommended)

```bash
data/
├── raw/
│   ├── clinvar/
│   │   ├── v1_clinvar_2024-01-15.vcf.gz
│   │   ├── v2_clinvar_2024-02-15.vcf.gz  # Updated version
│   │   └── versions.yaml                 # Version metadata
│   └── gnomad/
│       ├── v3.1.2/
│       │   └── gnomad_chr1-5.vcf.gz
│       └── v3.2.0/                       # New release
│           └── gnomad_chr1-5.vcf.gz
```

**Pros**: Can track updates, compare versions
**Cons**: More complex

### Option 3: Git-LFS / DVC Approach (Advanced)

Use Data Version Control (DVC) or Git-LFS:
- Track data versions in git-like system
- Automatic checksums
- Easy to share and version

## Recommendation for Your Project

### TEST VERSION:
Use **Option 1 (Snapshot)** - Simple and sufficient:
1. Download data once
2. Document the download date/version
3. Save metadata file with data info
4. Use this fixed dataset for all experiments

### PRODUCTION VERSION:
Use **Option 2 (Versioned)** with automation:
1. Automated download scripts with version tracking
2. Version metadata files (YAML/JSON)
3. Configuration to specify which version to use
4. Retraining pipeline that uses specified version

## Implementation Plan

### Step 5a: Fixed Snapshot (TEST VERSION)

Create scripts that:
1. Download data with version/date in filename
2. Save metadata about the download
3. Create a "lock file" that specifies exact versions used

**Example metadata file**:
```yaml
# data/raw/clinvar/data_info.yaml
version: "2024-01-15"
download_date: "2024-01-20"
source_url: "https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/"
file: "clinvar_2024-01-15.vcf.gz"
file_size_mb: 187
md5_checksum: "abc123..."
notes: "TEST VERSION - Fixed snapshot for reproducibility"
```

### Step 5b: Version Management (PRODUCTION - Later)

Add to config:
```yaml
# config/model_config.yaml
data:
  version: "v1"  # Specify which version to use
  clinvar:
    version: "2024-01-15"
    auto_update: false  # Set to true for automatic updates
  gnomad:
    version: "v3.1.2"
    chromosomes: [1, 2, 3, 4, 5]
```

## Best Practices

### For Reproducibility:
1. ✅ Always document data version/date
2. ✅ Use checksums (MD5/SHA256) to verify data integrity
3. ✅ Save data alongside code (or document exactly where to get it)
4. ✅ Create a data manifest file listing all data files and versions

### For Updates:
1. ✅ Keep old versions when updating
2. ✅ Log which version was used for each model training
3. ✅ Re-train models periodically with new data
4. ✅ Compare model performance across data versions

## Workflow Examples

### Downloading Fixed Snapshot (TEST):
```bash
# First time - downloads and freezes
./scripts/download_clinvar.sh --version 2024-01-15 --freeze

# Creates:
# - data/raw/clinvar/clinvar_2024-01-15.vcf.gz
# - data/raw/clinvar/data_info.yaml
# - data/raw/clinvar/.version_lock  # Locks this version
```

### Using Specific Version:
```bash
# Use the frozen version
python src/variant/prepare_training_data.py \
    --config config/model_config.yaml \
    --data-version v1  # Uses frozen version
```

### Updating to New Version (PRODUCTION):
```bash
# Download new version
./scripts/download_clinvar.sh --version 2024-02-15

# Now you have both:
# - clinvar_2024-01-15.vcf.gz (v1)
# - clinvar_2024-02-15.vcf.gz (v2)

# Train with new version
python src/variant/prepare_training_data.py \
    --config config/model_config.yaml \
    --data-version v2
```

## Answer to Your Question

**Will it be the same data all the time?**

- **For TEST VERSION**: **YES** - We'll download once and freeze it. This ensures:
  - Reproducible experiments
  - Same results every time
  - Easy to share and document

- **For PRODUCTION**: **NO** - You can download new versions, but:
  - Old versions are kept
  - You choose which version to use
  - Each model run documents which data version was used

**Think of it like code versioning (Git):**
- You have a specific version (commit) for your experiment
- You can update to newer versions when needed
- But you can always go back to the original version for reproducibility

## Recommendation

For your project:
1. **Start with fixed snapshot** (simple, reproducible)
2. **Document the version clearly** (in README and metadata)
3. **Later add versioning** (when you need updates)

This way you get:
- ✅ Reproducible results NOW
- ✅ Flexibility for updates LATER
- ✅ Best of both worlds
