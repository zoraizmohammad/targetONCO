#!/usr/bin/env python3
"""
Prepare cancer-focused subset from NIH ChestX-ray14 dataset.

Filters Mass/Nodule cases, creates curated corpus, and computes priors.
"""

import os
import sys
import json
import shutil
import random
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional

# =========================
# CONFIGURATION
# =========================

NIH_ROOT = Path("./nih")  # folder where Kaggle dataset is extracted
CSV_PATH = NIH_ROOT / "Data_Entry_2017.csv"
BBOX_PATH = NIH_ROOT / "BBox_List_2017.csv"

OUTPUT_DIR = Path("./medagent/fixtures")
IMAGE_OUTPUT_DIR = OUTPUT_DIR / "cancer_images"
NUM_SAMPLES = 300  # adjust for your hardware

RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# =========================
# HELPER FUNCTIONS
# =========================

def find_image_file(image_name: str, nih_root: Path) -> Optional[Path]:
    """Search through NIH image folders for the file."""
    # Try common patterns
    for zip_num in range(1, 13):
        zip_dir = nih_root / f"images_{zip_num:03d}"
        if zip_dir.exists():
            img_path = zip_dir / "images" / image_name
            if img_path.exists():
                return img_path
            # Also try direct in zip_dir
            img_path = zip_dir / image_name
            if img_path.exists():
                return img_path
    
    # Fallback: search all subdirectories
    for root, dirs, files in os.walk(nih_root):
        if image_name in files:
            return Path(root) / image_name
    return None


def build_structured_findings(labels: str, bbox_df=None, image_name=None) -> List[Dict]:
    """Build structured findings from labels."""
    findings = []
    split_labels = [l.strip() for l in labels.split("|") if l.strip()]
    
    for label in split_labels:
        label_lower = label.lower()
        
        # Map to our finding labels
        finding_label = None
        if "mass" in label_lower:
            finding_label = "mass"
        elif "nodule" in label_lower:
            finding_label = "nodule"
        elif "infiltration" in label_lower:
            finding_label = "opacity"  # Map infiltration to opacity
        elif "effusion" in label_lower:
            finding_label = "pleural_effusion"
        elif "atelectasis" in label_lower:
            finding_label = "volume_loss"
        elif "pneumothorax" in label_lower:
            finding_label = "pneumothorax"
        elif "cardiomegaly" in label_lower:
            finding_label = "cardiomegaly"
        elif "edema" in label_lower:
            finding_label = "opacity"  # Edema often shows as opacity
        elif "pneumonia" in label_lower:
            finding_label = "opacity"
        elif "emphysema" in label_lower:
            finding_label = "opacity"
        elif "fibrosis" in label_lower:
            finding_label = "opacity"
        elif "pleural_thickening" in label_lower or "pleural thickening" in label_lower:
            finding_label = "pleural_effusion"  # Related finding
        
        if finding_label:
            finding = {
                "label": finding_label,
                "confidence": 0.85,  # High confidence for labeled data
                "location": "lung_field"  # Default, can be refined with bbox
            }
            
            # Add bounding box if available
            if bbox_df is not None and image_name is not None:
                match = bbox_df[bbox_df["Image Index"] == image_name]
                if not match.empty:
                    bbox_row = match.iloc[0]
                    try:
                        finding["bbox"] = {
                            "x": float(bbox_row["Bbox x"]),
                            "y": float(bbox_row["Bbox y"]),
                            "w": float(bbox_row["Bbox w"]),
                            "h": float(bbox_row["Bbox h"])
                        }
                        # Try to infer location from bbox
                        bbox_y = float(bbox_row["Bbox y"])
                        if bbox_y < 0.33:
                            finding["location"] = "upper_lobe"
                        elif bbox_y < 0.66:
                            finding["location"] = "middle_lobe"
                        else:
                            finding["location"] = "lower_lobe"
                    except (ValueError, KeyError):
                        pass  # Skip bbox if invalid
            
            findings.append(finding)
    
    return findings


def compute_dataset_priors(df: pd.DataFrame) -> Dict[str, float]:
    """Compute condition priors from dataset frequencies."""
    # Count all labels
    all_labels = []
    for labels in df["Finding Labels"].dropna():
        all_labels.extend([l.strip() for l in labels.split("|")])
    
    label_counts = pd.Series(all_labels).value_counts()
    total = len(df)
    
    # Map to our condition names
    priors = {
        "Normal": label_counts.get("No Finding", 0) / total if "No Finding" in label_counts else 0.0,
        "Pneumonia": label_counts.get("Pneumonia", 0) / total if "Pneumonia" in label_counts else 0.0,
        "Atelectasis": label_counts.get("Atelectasis", 0) / total if "Atelectasis" in label_counts else 0.0,
        "Pleural Effusion": label_counts.get("Effusion", 0) / total if "Effusion" in label_counts else 0.0,
        "Pneumothorax": label_counts.get("Pneumothorax", 0) / total if "Pneumothorax" in label_counts else 0.0,
        "Cardiomegaly": label_counts.get("Cardiomegaly", 0) / total if "Cardiomegaly" in label_counts else 0.0,
        "Pulmonary Edema": label_counts.get("Edema", 0) / total if "Edema" in label_counts else 0.0,
        "Mass/Nodule": (label_counts.get("Mass", 0) + label_counts.get("Nodule", 0)) / total if ("Mass" in label_counts or "Nodule" in label_counts) else 0.0,
    }
    
    # Normalize to reasonable values (not 1.0, since cases can have multiple labels)
    # Scale so max is around 0.3, but keep relative proportions
    max_prior = max(priors.values()) if priors.values() else 0.0
    if max_prior > 0:
        scale = 0.3 / max_prior  # Scale so max prior is 0.3
        priors = {k: v * scale for k, v in priors.items()}
    
    # Ensure Mass/Nodule has minimum prior if we have cancer cases
    mass_nodule_count = label_counts.get("Mass", 0) + label_counts.get("Nodule", 0)
    if priors["Mass/Nodule"] < 0.10 and mass_nodule_count > 0:
        priors["Mass/Nodule"] = 0.15  # Boost cancer prior
    
    return priors


# =========================
# MAIN SCRIPT
# =========================

def download_dataset_if_needed():
    """Attempt to download dataset if missing."""
    print(f"\n📥 Dataset not found. Attempting to download...")
    
    # Check if download script exists
    download_script = Path(__file__).parent / "download_nih_dataset.py"
    if not download_script.exists():
        print("   Download script not found. Please download manually.")
        return False
    
    # Try to run download script
    import subprocess
    try:
        result = subprocess.run(
            [sys.executable, str(download_script)],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        if result.returncode == 0:
            print("✅ Dataset downloaded successfully!")
            return CSV_PATH.exists()
        else:
            print(f"⚠️  Download script returned error:")
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print("⚠️  Download timed out. Please run download script manually.")
        return False
    except Exception as e:
        print(f"⚠️  Could not run download script: {e}")
        return False


def main():
    print("="*60)
    print("NIH ChestX-ray14 Cancer Subset Preparation")
    print("="*60)
    
    if not CSV_PATH.exists():
        print(f"\n⚠️  Warning: CSV file not found at {CSV_PATH}")
        print("   This script requires the NIH ChestX-ray14 dataset.")
        
        # Try to download automatically
        if not download_dataset_if_needed():
            print("\n   Manual download instructions:")
            print("   1. Run: python scripts/download_nih_dataset.py")
            print("   2. Or download from: https://www.kaggle.com/datasets/nih-chest-xrays/data")
            print("   3. Place Data_Entry_2017.csv in ./nih/ directory")
            print("\n   For now, creating default priors file without dataset...")
            
            # Create default priors with boosted Mass/Nodule
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            default_priors = {
                "Normal": 0.25,
                "Pneumonia": 0.18,
                "Atelectasis": 0.12,
                "Pleural Effusion": 0.08,
                "Pneumothorax": 0.04,
                "Cardiomegaly": 0.07,
                "Pulmonary Edema": 0.06,
                "Mass/Nodule": 0.20,  # Boosted for cancer detection
            }
            
            priors_path = OUTPUT_DIR / "differential_priors.json"
            with open(priors_path, "w") as f:
                json.dump(default_priors, f, indent=2)
            
            print(f"✅ Created default priors file: {priors_path}")
            print("   Mass/Nodule prior set to 0.20 (boosted for cancer detection)")
            print("\n   ⚠️  Note: Using default priors. For better accuracy,")
            print("      download the dataset and re-run this script.")
            return
    
    print(f"\n📊 Loading dataset from {CSV_PATH}...")
    try:
        df = pd.read_csv(CSV_PATH)
        print(f"   Total cases in dataset: {len(df)}")
    except Exception as e:
        print(f"❌ Error loading CSV: {e}")
        return
    
    # Compute priors from full dataset
    print("\n📈 Computing priors from full dataset...")
    full_priors = compute_dataset_priors(df)
    print("   Priors computed:")
    for condition, prior in sorted(full_priors.items(), key=lambda x: x[1], reverse=True):
        print(f"     {condition}: {prior:.3f}")
    
    # Filter cancer cases
    print("\n🔍 Filtering Mass/Nodule cases...")
    cancer_df = df[
        df["Finding Labels"].str.contains("Mass|Nodule", na=False, case=False)
    ]
    print(f"   Total cancer-relevant cases: {len(cancer_df)}")
    
    if len(cancer_df) == 0:
        print("❌ No Mass/Nodule cases found in dataset!")
        return
    
    # Sample for local testing
    sample_size = min(NUM_SAMPLES, len(cancer_df))
    cancer_sample = cancer_df.sample(n=sample_size, random_state=RANDOM_SEED)
    print(f"   Selected {len(cancer_sample)} cases for corpus")
    
    # Load bounding boxes if available
    bbox_df = None
    if BBOX_PATH.exists():
        print(f"\n📦 Loading bounding boxes from {BBOX_PATH}...")
        try:
            bbox_df = pd.read_csv(BBOX_PATH)
            print(f"   Loaded {len(bbox_df)} bounding box entries")
        except Exception as e:
            print(f"   ⚠️  Warning: Could not load bounding boxes: {e}")
    else:
        print(f"\n⚠️  Bounding box file not found at {BBOX_PATH} (optional)")
    
    # Create output directories
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Process cases
    print(f"\n🔄 Processing {len(cancer_sample)} cases...")
    corpus = []
    label_counts = {}
    copied_count = 0
    skipped_count = 0
    
    for idx, (_, row) in enumerate(cancer_sample.iterrows(), 1):
        image_name = row["Image Index"]
        labels = row["Finding Labels"]
        age = row.get("Patient Age", "Unknown")
        gender = row.get("Patient Gender", "Unknown")
        
        if idx % 50 == 0:
            print(f"   Processing {idx}/{len(cancer_sample)}...")
        
        # Find and copy image
        image_path = find_image_file(image_name, NIH_ROOT)
        
        if image_path is None:
            skipped_count += 1
            if skipped_count <= 5:  # Only show first 5 warnings
                print(f"   ⚠️  Warning: image not found {image_name}")
            continue
        
        # Copy image to curated folder
        dest_path = IMAGE_OUTPUT_DIR / image_name
        try:
            shutil.copy(image_path, dest_path)
            copied_count += 1
        except Exception as e:
            skipped_count += 1
            if skipped_count <= 5:
                print(f"   ⚠️  Warning: failed to copy {image_name}: {e}")
            continue
        
        # Build structured findings
        structured_findings = build_structured_findings(
            labels, bbox_df, image_name
        )
        
        # Update label counts for priors
        for finding in structured_findings:
            label = finding["label"]
            label_counts[label] = label_counts.get(label, 0) + 1
        
        # Create document
        document = {
            "case_id": image_name.replace(".png", "").replace(".jpg", "").replace(".jpeg", ""),
            "modality": "CXR",
            "patient_age": int(age) if str(age).isdigit() else None,
            "patient_gender": gender,
            "finding_labels": [l.strip() for l in labels.split("|")],
            "findings_text": f"Chest X-ray showing {labels.replace('|', ', ')}.",
            "impression_text": f"Presence of {labels.replace('|', ', ')}. Clinical correlation recommended.",
            "structured_findings": structured_findings
        }
        
        corpus.append(document)
    
    print(f"\n✅ Successfully processed {copied_count} cases")
    if skipped_count > 0:
        print(f"   ⚠️  Skipped {skipped_count} cases (images not found)")
    
    # Save corpus JSON (append to existing or replace)
    corpus_path = OUTPUT_DIR / "radiology_cases.json"
    
    # Load existing corpus if it exists
    existing_corpus = []
    if corpus_path.exists():
        try:
            with open(corpus_path, "r") as f:
                existing_corpus = json.load(f)
            print(f"\n📂 Found existing corpus with {len(existing_corpus)} cases")
        except:
            pass
    
    # Combine (avoid duplicates)
    existing_ids = {c.get("case_id") for c in existing_corpus}
    new_cases = [c for c in corpus if c["case_id"] not in existing_ids]
    
    combined_corpus = existing_corpus + new_cases
    
    with open(corpus_path, "w") as f:
        json.dump(combined_corpus, f, indent=2)
    
    print(f"✅ Saved corpus to {corpus_path}")
    print(f"   Total cases: {len(combined_corpus)} ({len(existing_corpus)} existing + {len(new_cases)} new)")
    
    # Save priors
    priors_path = OUTPUT_DIR / "differential_priors.json"
    with open(priors_path, "w") as f:
        json.dump(full_priors, f, indent=2)
    
    print(f"✅ Saved differential priors to {priors_path}")
    
    # Summary
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    print(f"   Cancer cases in corpus: {len(new_cases)}")
    print(f"   Total corpus size: {len(combined_corpus)}")
    print(f"   Images copied to: {IMAGE_OUTPUT_DIR}")
    print(f"   Mass/Nodule prior: {full_priors.get('Mass/Nodule', 0):.3f}")
    print("\n✅ Done! Ready to use with OncoRAX pipeline.")


if __name__ == "__main__":
    main()


