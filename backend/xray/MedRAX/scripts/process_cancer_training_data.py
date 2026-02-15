#!/usr/bin/env python3
"""
Process cancer training data from trainingdata/cancer_subset/.

Loads metadata.json, finds images in nested folders, builds structured findings
with 0.90 confidence for mass/nodule (90% cancer indicator), and creates corpus documents.
"""

import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional

# Configuration
TRAINING_DATA_DIR = Path(__file__).parent.parent / "trainingdata" / "cancer_subset"
METADATA_PATH = TRAINING_DATA_DIR / "metadata.json"
IMAGES_ROOT = TRAINING_DATA_DIR / "images"

OUTPUT_DIR = Path(__file__).parent.parent / "medagent" / "fixtures"
IMAGE_OUTPUT_DIR = OUTPUT_DIR / "cancer_images"
CORPUS_PATH = OUTPUT_DIR / "radiology_cases.json"

# Confidence for cancer findings (90% of masses = cancer)
CANCER_CONFIDENCE = 0.90


def find_image_file(image_name: str, images_root: Path) -> Optional[Path]:
    """Find image file in nested folder structure."""
    # Search through images_*/images/ structure
    for zip_num in range(1, 13):
        zip_dir = images_root / f"images_{zip_num:03d}"
        if zip_dir.exists():
            img_path = zip_dir / "images" / image_name
            if img_path.exists():
                return img_path
    
    # Fallback: search all subdirectories
    for root, dirs, files in images_root.rglob(image_name):
        return Path(root) / image_name
    
    return None


def build_structured_findings(labels: str) -> List[Dict]:
    """Build structured findings from labels with high confidence for mass/nodule."""
    findings = []
    split_labels = [l.strip() for l in labels.split("|") if l.strip()]
    
    for label in split_labels:
        label_lower = label.lower()
        
        # Map to our finding labels
        finding_label = None
        confidence = 0.85  # Default confidence
        
        if "mass" in label_lower:
            finding_label = "mass"
            confidence = CANCER_CONFIDENCE  # 90% confidence (90% of masses = cancer)
        elif "nodule" in label_lower:
            finding_label = "nodule"
            confidence = CANCER_CONFIDENCE  # 90% confidence
        elif "infiltration" in label_lower:
            finding_label = "opacity"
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
                "confidence": confidence,
                "location": "lung_field"  # Default location
            }
            findings.append(finding)
    
    return findings


def create_corpus_document(metadata: Dict, image_path: Optional[Path]) -> Optional[Dict]:
    """Create a corpus document from metadata."""
    image_name = metadata.get("Image Index", "")
    labels = metadata.get("Finding Labels", "")
    age = metadata.get("Patient Age", "Unknown")
    gender = metadata.get("Patient Gender", "Unknown")
    view_position = metadata.get("View Position", "Unknown")
    
    if not image_name or not labels:
        return None
    
    # Build structured findings
    structured_findings = build_structured_findings(labels)
    
    if not structured_findings:
        return None
    
    # Create case ID from image name
    case_id = image_name.replace(".png", "").replace(".jpg", "").replace(".jpeg", "")
    
    # Build findings text
    findings_labels = [l.strip() for l in labels.split("|") if l.strip()]
    findings_text = f"Chest X-ray showing {', '.join(findings_labels)}."
    
    # Build impression text
    has_mass = "Mass" in labels
    has_nodule = "Nodule" in labels
    if has_mass or has_nodule:
        impression_text = f"Presence of {'mass' if has_mass else ''}{' and ' if (has_mass and has_nodule) else ''}{'nodule' if has_nodule else ''}. Clinical correlation and further imaging recommended for cancer evaluation."
    else:
        impression_text = f"Presence of {', '.join(findings_labels)}. Clinical correlation recommended."
    
    # Create document
    document = {
        "case_id": case_id,
        "modality": "CXR",
        "patient_age": int(age) if str(age).isdigit() else None,
        "patient_gender": gender,
        "view_position": view_position,
        "finding_labels": findings_labels,
        "findings_text": findings_text,
        "impression_text": impression_text,
        "structured_findings": structured_findings
    }
    
    return document


def main():
    """Main processing function."""
    print("="*60)
    print("Cancer Training Data Processing")
    print("="*60)
    
    # Load metadata
    if not METADATA_PATH.exists():
        print(f"❌ Error: Metadata file not found at {METADATA_PATH}")
        return
    
    print(f"\n📊 Loading metadata from {METADATA_PATH}...")
    with open(METADATA_PATH, "r") as f:
        metadata_list = json.load(f)
    
    print(f"   Total cases in metadata: {len(metadata_list)}")
    
    # Create output directories
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Load existing corpus if it exists
    existing_corpus = []
    existing_ids = set()
    if CORPUS_PATH.exists():
        try:
            with open(CORPUS_PATH, "r") as f:
                existing_corpus = json.load(f)
            existing_ids = {c.get("case_id") for c in existing_corpus}
            print(f"\n📂 Found existing corpus with {len(existing_corpus)} cases")
        except Exception as e:
            print(f"   ⚠️  Warning: Could not load existing corpus: {e}")
    
    # Process cases
    print(f"\n🔄 Processing {len(metadata_list)} cases...")
    new_corpus = []
    copied_count = 0
    skipped_count = 0
    
    for idx, metadata in enumerate(metadata_list, 1):
        image_name = metadata.get("Image Index", "")
        
        if idx % 50 == 0:
            print(f"   Processing {idx}/{len(metadata_list)}...")
        
        # Skip if already in corpus
        case_id = image_name.replace(".png", "").replace(".jpg", "").replace(".jpeg", "")
        if case_id in existing_ids:
            continue
        
        # Find image
        image_path = find_image_file(image_name, IMAGES_ROOT)
        
        if image_path is None:
            skipped_count += 1
            if skipped_count <= 5:
                print(f"   ⚠️  Warning: Image not found: {image_name}")
            continue
        
        # Copy image to output directory
        dest_path = IMAGE_OUTPUT_DIR / image_name
        try:
            shutil.copy(image_path, dest_path)
            copied_count += 1
        except Exception as e:
            skipped_count += 1
            if skipped_count <= 5:
                print(f"   ⚠️  Warning: Failed to copy {image_name}: {e}")
            continue
        
        # Create corpus document
        document = create_corpus_document(metadata, image_path)
        if document:
            new_corpus.append(document)
    
    print(f"\n✅ Successfully processed {copied_count} cases")
    if skipped_count > 0:
        print(f"   ⚠️  Skipped {skipped_count} cases (images not found or copy failed)")
    
    # Combine with existing corpus
    combined_corpus = existing_corpus + new_corpus
    
    # Save corpus
    with open(CORPUS_PATH, "w") as f:
        json.dump(combined_corpus, f, indent=2)
    
    print(f"\n✅ Saved corpus to {CORPUS_PATH}")
    print(f"   Total cases: {len(combined_corpus)} ({len(existing_corpus)} existing + {len(new_corpus)} new)")
    print(f"   Images copied to: {IMAGE_OUTPUT_DIR}")
    
    # Statistics
    mass_count = sum(1 for c in new_corpus if "Mass" in str(c.get("finding_labels", [])))
    nodule_count = sum(1 for c in new_corpus if "Nodule" in str(c.get("finding_labels", [])))
    
    print(f"\n📊 New Cases Statistics:")
    print(f"   Total new cases: {len(new_corpus)}")
    print(f"   Cases with Mass: {mass_count}")
    print(f"   Cases with Nodule: {nodule_count}")
    print(f"   High confidence (0.90) applied to mass/nodule findings")
    
    print("\n✅ Done! Ready for next phase.")


if __name__ == "__main__":
    main()

