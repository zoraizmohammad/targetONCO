# Kaggle Dataset Setup Guide

This guide explains how to set up Kaggle API credentials and download the NIH ChestX-ray14 dataset for cancer detection training.

## Prerequisites

1. **Kaggle Account**: Sign up at https://www.kaggle.com (free)
2. **Python 3.10+**: Already installed
3. **Kaggle Package**: Will be installed automatically

## Step 1: Get Kaggle API Credentials

1. Go to https://www.kaggle.com/settings
2. Scroll down to the **"API"** section
3. Click **"Create New Token"**
4. This will download a file called `kaggle.json`

## Step 2: Install Kaggle Credentials

### Option A: Using kaggle.json file (Recommended)

```bash
# Create the .kaggle directory
mkdir -p ~/.kaggle

# Move the downloaded kaggle.json file
mv ~/Downloads/kaggle.json ~/.kaggle/

# Set proper permissions (required by Kaggle API)
chmod 600 ~/.kaggle/kaggle.json
```

### Option B: Using Environment Variables

```bash
export KAGGLE_USERNAME='your_kaggle_username'
export KAGGLE_KEY='your_api_key_from_kaggle.json'
```

## Step 3: Install Dependencies

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX

# Install kaggle package
pip install kaggle

# Or install all dependencies
pip install -e .
```

## Step 4: Download the Dataset

### Automatic Download (Recommended)

```bash
# Download CSV files only (required, ~8MB)
python scripts/download_nih_dataset.py

# Or download CSV + sample images (5GB for testing)
python scripts/download_nih_dataset.py --images
```

### Manual Download

If automatic download fails:

1. Go to https://www.kaggle.com/datasets/nih-chest-xrays/data
2. Click **"Download"** button
3. Download `Data_Entry_2017.csv` (required)
4. Optionally download `BBox_List_2017.csv` (for bounding boxes)
5. Extract to `./nih/` directory:
   ```bash
   mkdir -p nih
   mv ~/Downloads/Data_Entry_2017.csv nih/
   mv ~/Downloads/BBox_List_2017.csv nih/  # if downloaded
   ```

## Step 5: Prepare Cancer Subset

After downloading the dataset, prepare the cancer-focused subset:

```bash
python scripts/prepare_cancer_subset.py
```

This will:
- ✅ Filter Mass/Nodule cases from the dataset
- ✅ Compute dataset-based priors (more accurate than defaults)
- ✅ Create curated corpus with 300 cancer cases
- ✅ Copy images to `medagent/fixtures/cancer_images/`
- ✅ Update `medagent/fixtures/differential_priors.json`

## Verification

Check that everything is set up correctly:

```bash
# Check Kaggle credentials
ls -la ~/.kaggle/kaggle.json

# Check downloaded data
ls -lh nih/Data_Entry_2017.csv

# Check prepared data
ls -lh medagent/fixtures/differential_priors.json
ls medagent/fixtures/cancer_images/ | head -5
```

## Troubleshooting

### "Kaggle API credentials not found"

- Make sure `kaggle.json` is at `~/.kaggle/kaggle.json`
- Check file permissions: `chmod 600 ~/.kaggle/kaggle.json`
- Verify the file contains valid JSON with `username` and `key` fields

### "ModuleNotFoundError: No module named 'kaggle'"

```bash
pip install kaggle
```

### "403 Forbidden" or "401 Unauthorized"

- Regenerate your Kaggle API token
- Make sure you've accepted the dataset's terms of use on Kaggle
- Go to the dataset page and click "I Understand and Accept"

### Download is slow or fails

- The full dataset is ~45GB. Use `--images` flag to download only the 5GB sample
- Check your internet connection
- Try downloading manually from Kaggle website

## What Gets Downloaded

### Required Files (Auto-downloaded)
- `Data_Entry_2017.csv` (~8MB) - Contains all case labels

### Optional Files
- `BBox_List_2017.csv` - Bounding box coordinates for findings
- `sample.zip` (~5GB) - Sample of 5,606 images for testing
- Full image zips (45GB total) - All 112,120 images

For cancer detection, we only need the CSV files to compute priors. Images are optional but useful for testing.

## Next Steps

After setup, the system will:
1. ✅ Use dataset-based priors (more accurate)
2. ✅ Have a curated corpus of cancer cases
3. ✅ Improve cancer detection accuracy significantly

Run a test case:
```bash
python scripts/run_case.py demo/chest/cancer.png
```

You should see "Mass/Nodule" in the top 3 differential diagnoses with >20% probability!

