# ✅ Dataset Download System - Setup Complete!

## What Was Done

I've set up an **automatic dataset download system** for the NIH ChestX-ray14 dataset. Here's what's now in place:

### ✅ Files Created/Updated

1. **`scripts/download_nih_dataset.py`** - New script to download dataset via Kaggle API
2. **`scripts/prepare_cancer_subset.py`** - Updated to auto-download if dataset missing
3. **`pyproject.toml`** - Added `kaggle>=1.5.0` dependency
4. **`docs/KAGGLE_SETUP.md`** - Comprehensive setup guide
5. **`QUICK_DOWNLOAD.md`** - Quick start guide

## What You Need to Do

### Step 1: Install Kaggle Package

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX

# If using virtual environment:
source venv/bin/activate  # or your venv path
pip install kaggle

# Or if using system Python:
python3 -m pip install --user kaggle
```

### Step 2: Get Kaggle API Credentials

1. **Go to**: https://www.kaggle.com/settings
2. **Scroll to "API" section**
3. **Click "Create New Token"**
4. **Download** `kaggle.json`

### Step 3: Install Credentials

```bash
# Create directory
mkdir -p ~/.kaggle

# Move downloaded file
mv ~/Downloads/kaggle.json ~/.kaggle/

# Set permissions (REQUIRED by Kaggle)
chmod 600 ~/.kaggle/kaggle.json
```

### Step 4: Accept Dataset Terms

**IMPORTANT**: Before downloading, you must accept the dataset terms:

1. Go to: https://www.kaggle.com/datasets/nih-chest-xrays/data
2. Click **"I Understand and Accept"** button
3. This is required for API downloads

### Step 5: Download Dataset

```bash
# Download CSV files only (required, ~8MB)
python3 scripts/download_nih_dataset.py

# Or download CSV + sample images (5GB for testing)
python3 scripts/download_nih_dataset.py --images
```

### Step 6: Prepare Cancer Subset

```bash
python3 scripts/prepare_cancer_subset.py
```

This will:
- ✅ Filter 300 Mass/Nodule cases
- ✅ Compute dataset-based priors (more accurate!)
- ✅ Create curated corpus
- ✅ Copy images to `medagent/fixtures/cancer_images/`

## How It Works Now

### Automatic Download
The `prepare_cancer_subset.py` script will **automatically attempt to download** the dataset if it's missing:

```python
# If CSV not found, it tries to download
if not CSV_PATH.exists():
    download_dataset_if_needed()  # Auto-download!
```

### Manual Download
You can also download manually using the dedicated script:

```bash
python3 scripts/download_nih_dataset.py
```

## Verification

After setup, verify everything works:

```bash
# Check credentials
ls -la ~/.kaggle/kaggle.json

# Check downloaded data
ls -lh nih/Data_Entry_2017.csv

# Check prepared priors
cat medagent/fixtures/differential_priors.json

# Test cancer detection
python3 scripts/run_case.py demo/chest/cancer.png
```

## Expected Results

After downloading and preparing the dataset:

1. **Dataset-based priors** will be computed from actual frequencies
2. **Mass/Nodule prior** will be more accurate (likely 0.10-0.15 based on dataset)
3. **300 cancer cases** will be in the corpus for retrieval
4. **Cancer detection accuracy** will improve significantly

## Current Status

- ✅ **Download script created** - Ready to use
- ✅ **Auto-download integrated** - Will attempt download if missing
- ✅ **Dependencies added** - `kaggle` package in `pyproject.toml`
- ⏳ **Waiting for**: Kaggle API credentials setup
- ⏳ **Waiting for**: Dataset download

## Troubleshooting

### "Kaggle API credentials not found"
- Make sure `~/.kaggle/kaggle.json` exists
- Check permissions: `chmod 600 ~/.kaggle/kaggle.json`

### "403 Forbidden"
- **Accept dataset terms** on Kaggle website first!
- Go to dataset page and click "I Understand and Accept"

### "ModuleNotFoundError: No module named 'kaggle'"
```bash
pip install kaggle
# or
python3 -m pip install --user kaggle
```

### Download fails or is slow
- Full dataset is ~45GB. Use `--images` flag for 5GB sample only
- Check internet connection
- Try manual download from Kaggle website

## Next Steps

1. **Install kaggle package**: `pip install kaggle`
2. **Set up credentials**: Follow Step 2-3 above
3. **Accept dataset terms**: Go to Kaggle dataset page
4. **Run download**: `python3 scripts/download_nih_dataset.py`
5. **Prepare subset**: `python3 scripts/prepare_cancer_subset.py`
6. **Test**: Run a cancer case and verify improved accuracy!

## Files Reference

- **Setup Guide**: `docs/KAGGLE_SETUP.md` (detailed)
- **Quick Start**: `QUICK_DOWNLOAD.md` (quick reference)
- **Download Script**: `scripts/download_nih_dataset.py`
- **Prep Script**: `scripts/prepare_cancer_subset.py`

---

**Once you complete these steps, the system will automatically use the real dataset for training and cancer detection!** 🎯

