# Quick Start: Download NIH Dataset

## Step 1: Install Kaggle Package

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX
python3 -m pip install kaggle
```

## Step 2: Set Up Kaggle API Credentials

1. Go to https://www.kaggle.com/settings
2. Click "Create New Token" in the API section
3. Download `kaggle.json`

```bash
# Create directory and move credentials
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

## Step 3: Download Dataset

```bash
# Download CSV files (required, ~8MB)
python3 scripts/download_nih_dataset.py

# Or download CSV + sample images (5GB)
python3 scripts/download_nih_dataset.py --images
```

## Step 4: Prepare Cancer Subset

```bash
python3 scripts/prepare_cancer_subset.py
```

This will:
- ✅ Compute dataset-based priors
- ✅ Create cancer corpus
- ✅ Update differential ranking system

## Verify It Works

```bash
# Check downloaded data
ls -lh nih/Data_Entry_2017.csv

# Check prepared priors
cat medagent/fixtures/differential_priors.json

# Test cancer detection
python3 scripts/run_case.py demo/chest/cancer.png
```

## Troubleshooting

**"Kaggle API credentials not found"**
- Make sure `~/.kaggle/kaggle.json` exists
- Check permissions: `chmod 600 ~/.kaggle/kaggle.json`

**"403 Forbidden"**
- Accept dataset terms on Kaggle website
- Go to: https://www.kaggle.com/datasets/nih-chest-xrays/data
- Click "I Understand and Accept"

For detailed instructions, see `docs/KAGGLE_SETUP.md`

