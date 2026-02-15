#!/usr/bin/env python3
"""
Download NIH ChestX-ray14 dataset from Kaggle.

This script requires Kaggle API credentials:
1. Go to https://www.kaggle.com/settings -> API -> Create New Token
2. Download kaggle.json
3. Place it at ~/.kaggle/kaggle.json
   OR set KAGGLE_USERNAME and KAGGLE_KEY environment variables
"""

import os
import sys
from pathlib import Path

def check_kaggle_credentials():
    """Check if Kaggle API credentials are available."""
    # Check for kaggle.json file
    kaggle_json = Path.home() / ".kaggle" / "kaggle.json"
    if kaggle_json.exists():
        print(f"✅ Found Kaggle credentials at {kaggle_json}")
        return True
    
    # Check for environment variables
    if os.getenv("KAGGLE_USERNAME") and os.getenv("KAGGLE_KEY"):
        print("✅ Found Kaggle credentials in environment variables")
        return True
    
    print("\n❌ Kaggle API credentials not found!")
    print("\n📋 SETUP INSTRUCTIONS:")
    print("   1. Go to https://www.kaggle.com/settings")
    print("   2. Scroll to 'API' section")
    print("   3. Click 'Create New Token'")
    print("   4. Download kaggle.json")
    print("   5. Place it at: ~/.kaggle/kaggle.json")
    print("      mkdir -p ~/.kaggle")
    print("      mv ~/Downloads/kaggle.json ~/.kaggle/")
    print("      chmod 600 ~/.kaggle/kaggle.json")
    print("\n   OR set environment variables:")
    print("      export KAGGLE_USERNAME='your_username'")
    print("      export KAGGLE_KEY='your_api_key'")
    return False


def download_dataset(download_images=False):
    """Download NIH ChestX-ray14 dataset from Kaggle."""
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError:
        print("\n❌ Kaggle package not installed!")
        print("   Install with: pip install kaggle")
        return False
    
    if not check_kaggle_credentials():
        return False
    
    print("\n" + "="*60)
    print("📥 Downloading NIH ChestX-ray14 Dataset")
    print("="*60)
    
    # Initialize Kaggle API
    try:
        api = KaggleApi()
        api.authenticate()
        print("✅ Authenticated with Kaggle API")
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        return False
    
    # Create output directory
    output_dir = Path("./nih")
    output_dir.mkdir(exist_ok=True)
    
    dataset = "nih-chest-xrays/data"
    
    # Always download CSV files (required)
    print("\n📊 Downloading CSV files...")
    try:
        api.dataset_download_files(
            dataset,
            path=str(output_dir),
            unzip=True,
            quiet=False
        )
        print("✅ CSV files downloaded and extracted")
    except Exception as e:
        print(f"❌ Error downloading CSV files: {e}")
        return False
    
    # Check if CSV files exist
    csv_path = output_dir / "Data_Entry_2017.csv"
    if not csv_path.exists():
        print(f"❌ Data_Entry_2017.csv not found after download!")
        print(f"   Check {output_dir} directory")
        return False
    
    print(f"✅ Found {csv_path}")
    print(f"   File size: {csv_path.stat().st_size / 1024 / 1024:.1f} MB")
    
    # Optionally download images
    if download_images:
        print("\n🖼️  Downloading image files (this may take a while)...")
        print("   Note: Full dataset is ~45GB. Consider using sample.zip for testing.")
        
        try:
            # Download sample first (5GB) for testing
            print("   Downloading sample.zip (5GB) for testing...")
            api.dataset_download_file(
                dataset,
                "sample.zip",
                path=str(output_dir),
                quiet=False
            )
            
            # Extract sample
            import zipfile
            sample_zip = output_dir / "sample.zip"
            if sample_zip.exists():
                print("   Extracting sample.zip...")
                with zipfile.ZipFile(sample_zip, 'r') as zip_ref:
                    zip_ref.extractall(output_dir / "images_sample")
                print("✅ Sample images extracted")
        except Exception as e:
            print(f"⚠️  Warning: Could not download images: {e}")
            print("   You can download them manually from Kaggle")
    else:
        print("\n💡 Tip: To download images, run with --images flag")
        print("   python scripts/download_nih_dataset.py --images")
    
    print("\n" + "="*60)
    print("✅ Dataset download complete!")
    print("="*60)
    print(f"   CSV files: {output_dir}")
    if download_images:
        print(f"   Sample images: {output_dir / 'images_sample'}")
    print("\n   Next step: Run prepare_cancer_subset.py")
    print("   python scripts/prepare_cancer_subset.py")
    
    return True


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Download NIH ChestX-ray14 dataset")
    parser.add_argument(
        "--images",
        action="store_true",
        help="Also download sample images (5GB)"
    )
    
    args = parser.parse_args()
    
    success = download_dataset(download_images=args.images)
    sys.exit(0 if success else 1)

