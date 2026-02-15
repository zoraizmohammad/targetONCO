#!/usr/bin/env python3
"""
Comprehensive cancer system validation.

End-to-end testing: run pipeline on 10 cancer images, verify improvements,
test Elasticsearch retrieval (if available), generate final validation report.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from medagent.differential import compute_differential, CONDITION_PRIORS
from medagent.differential import LIKELIHOODS
from medagent.types import StructuredFinding

# Configuration
OUTPUT_DIR = Path(__file__).parent.parent / "medagent" / "fixtures"
CORPUS_PATH = OUTPUT_DIR / "radiology_cases.json"
IMAGE_DIR = OUTPUT_DIR / "cancer_images"
PRIORS_PATH = OUTPUT_DIR / "differential_priors.json"
VALIDATION_REPORT_PATH = Path(__file__).parent.parent / "docs" / "CANCER_VALIDATION_REPORT.md"


def validate_priors() -> Dict:
    """Validate that priors are loaded correctly."""
    print("\n📊 Validating priors...")
    
    # Load priors
    if not PRIORS_PATH.exists():
        return {"status": "error", "message": "Priors file not found"}
    
    with open(PRIORS_PATH, "r") as f:
        priors = json.load(f)
    
    mass_nodule_prior = priors.get("Mass/Nodule", 0.0)
    
    result = {
        "status": "success",
        "priors_loaded": True,
        "mass_nodule_prior": mass_nodule_prior,
        "meets_target": mass_nodule_prior >= 0.25 and mass_nodule_prior <= 0.30,
        "all_conditions_present": len(priors) >= 8
    }
    
    print(f"   Mass/Nodule prior: {mass_nodule_prior:.3f}")
    print(f"   Target range (0.25-0.30): {'✅' if result['meets_target'] else '❌'}")
    
    return result


def validate_likelihoods() -> Dict:
    """Validate likelihood mappings."""
    print("\n📊 Validating likelihood mappings...")
    
    mass_likelihood = LIKELIHOODS.get("mass", {}).get("Mass/Nodule", 0.0)
    nodule_likelihood = LIKELIHOODS.get("nodule", {}).get("Mass/Nodule", 0.0)
    
    result = {
        "status": "success",
        "mass_likelihood": mass_likelihood,
        "nodule_likelihood": nodule_likelihood,
        "meets_target": mass_likelihood >= 0.98 and nodule_likelihood >= 0.98
    }
    
    print(f"   Mass → Mass/Nodule: {mass_likelihood:.3f}")
    print(f"   Nodule → Mass/Nodule: {nodule_likelihood:.3f}")
    print(f"   Target (≥0.98): {'✅' if result['meets_target'] else '❌'}")
    
    return result


def validate_corpus() -> Dict:
    """Validate corpus."""
    print("\n📊 Validating corpus...")
    
    if not CORPUS_PATH.exists():
        return {"status": "error", "message": "Corpus file not found"}
    
    with open(CORPUS_PATH, "r") as f:
        corpus = json.load(f)
    
    cancer_cases = [c for c in corpus if "Mass" in str(c.get("finding_labels", [])) or "Nodule" in str(c.get("finding_labels", []))]
    
    result = {
        "status": "success",
        "total_cases": len(corpus),
        "cancer_cases": len(cancer_cases),
        "meets_target": len(cancer_cases) >= 300
    }
    
    print(f"   Total cases: {len(corpus)}")
    print(f"   Cancer cases: {len(cancer_cases)}")
    print(f"   Target (≥300): {'✅' if result['meets_target'] else '❌'}")
    
    return result


def test_elasticsearch_retrieval() -> Optional[Dict]:
    """Test Elasticsearch retrieval if available."""
    print("\n📊 Testing Elasticsearch retrieval...")
    
    # Load environment variables from .env file
    from pathlib import Path
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    
    # Check if Elasticsearch is configured
    elastic_cloud_id = os.getenv("ELASTIC_CLOUD_ID")
    elastic_api_key = os.getenv("ELASTIC_API_KEY")
    
    if not elastic_cloud_id or not elastic_api_key:
        print("   ⚠️  Elasticsearch not configured (missing credentials)")
        return {"status": "skipped", "reason": "Missing Elasticsearch credentials"}
    
    try:
        from elasticsearch import Elasticsearch
        from medagent.retrieval import retrieve_similar_cases
        
        # Handle both Cloud ID and URL formats
        if elastic_cloud_id.startswith('http'):
            es_client = Elasticsearch(
                hosts=[elastic_cloud_id],
                api_key=elastic_api_key,
                request_timeout=30
            )
        else:
            es_client = Elasticsearch(
                cloud_id=elastic_cloud_id,
                api_key=elastic_api_key,
                request_timeout=30
            )
        
        if not es_client.ping():
            return {"status": "error", "message": "Cannot connect to Elasticsearch"}
        
        # Test retrieval with a sample query
        test_findings = [
            StructuredFinding(label="mass", confidence=0.90, location="lung_field")
        ]
        
        retrieved = retrieve_similar_cases(
            findings_text="Chest X-ray showing mass.",
            structured_findings=test_findings,
            top_k=5
        )
        
        result = {
            "status": "success",
            "connected": True,
            "retrieval_works": len(retrieved) > 0,
            "retrieved_count": len(retrieved)
        }
        
        print(f"   Connected: ✅")
        print(f"   Retrieved cases: {len(retrieved)}")
        
        return result
        
    except ImportError:
        return {"status": "error", "message": "Elasticsearch package not installed"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def test_cancer_detection() -> Dict:
    """Test cancer detection on sample cases."""
    print("\n📊 Testing cancer detection...")
    
    # Load cancer cases
    if not CORPUS_PATH.exists():
        return {"status": "error", "message": "Corpus not found"}
    
    with open(CORPUS_PATH, "r") as f:
        corpus = json.load(f)
    
    cancer_cases = [c for c in corpus if "Mass" in str(c.get("finding_labels", [])) or "Nodule" in str(c.get("finding_labels", []))]
    
    if len(cancer_cases) == 0:
        return {"status": "error", "message": "No cancer cases found"}
    
    # Test 10 cases
    test_cases = cancer_cases[:10]
    results = []
    
    for case in test_cases:
        structured_findings = []
        for finding_dict in case.get("structured_findings", []):
            finding = StructuredFinding(
                label=finding_dict["label"],
                confidence=finding_dict.get("confidence", 0.85),
                location=finding_dict.get("location", "lung_field")
            )
            structured_findings.append(finding)
        
        differential = compute_differential(structured_findings)
        
        # Find Mass/Nodule
        mass_nodule_item = None
        mass_nodule_rank = None
        for idx, item in enumerate(differential, 1):
            if item.condition == "Mass/Nodule":
                mass_nodule_item = item
                mass_nodule_rank = idx
                break
        
        results.append({
            "case_id": case.get("case_id", "unknown"),
            "mass_nodule_rank": mass_nodule_rank,
            "mass_nodule_probability": mass_nodule_item.probability if mass_nodule_item else 0.0,
            "top_3": mass_nodule_rank is not None and mass_nodule_rank <= 3,
            "above_30": mass_nodule_item.probability > 0.30 if mass_nodule_item else False
        })
    
    total = len(results)
    top_3_count = sum(1 for r in results if r["top_3"])
    above_30_count = sum(1 for r in results if r["above_30"])
    avg_prob = sum(r["mass_nodule_probability"] for r in results) / total if total > 0 else 0.0
    
    result = {
        "status": "success",
        "total_tested": total,
        "top_3_count": top_3_count,
        "top_3_rate": top_3_count / total if total > 0 else 0.0,
        "above_30_count": above_30_count,
        "above_30_rate": above_30_count / total if total > 0 else 0.0,
        "avg_probability": avg_prob,
        "meets_targets": top_3_count == total and above_30_count == total
    }
    
    print(f"   Tested: {total} cases")
    print(f"   Top 3 rate: {result['top_3_rate']*100:.1f}%")
    print(f"   >30% rate: {result['above_30_rate']*100:.1f}%")
    print(f"   Avg probability: {avg_prob:.3f}")
    
    return result


def generate_validation_report(validation_results: Dict) -> str:
    """Generate comprehensive validation report."""
    report = f"""# Cancer System Validation Report

## Overview

This report provides comprehensive validation of the cancer detection system improvements.

**Validation Date**: {Path(__file__).parent.parent.name}
**System Version**: Cancer Training v1.0

---

## Validation Results

### 1. Priors Validation

"""
    
    priors_result = validation_results.get("priors", {})
    if priors_result.get("status") == "success":
        report += f"""✅ **Status**: Success
- **Mass/Nodule Prior**: {priors_result['mass_nodule_prior']:.3f}
- **Target Range (0.25-0.30)**: {'✅ Met' if priors_result['meets_target'] else '❌ Not Met'}
- **All Conditions Present**: {'✅' if priors_result['all_conditions_present'] else '❌'}

"""
    else:
        report += f"❌ **Status**: Error - {priors_result.get('message', 'Unknown error')}\n\n"
    
    report += "### 2. Likelihood Mappings Validation\n\n"
    likelihood_result = validation_results.get("likelihoods", {})
    if likelihood_result.get("status") == "success":
        report += f"""✅ **Status**: Success
- **Mass → Mass/Nodule**: {likelihood_result['mass_likelihood']:.3f}
- **Nodule → Mass/Nodule**: {likelihood_result['nodule_likelihood']:.3f}
- **Target (≥0.98)**: {'✅ Met' if likelihood_result['meets_target'] else '❌ Not Met'}

"""
    else:
        report += f"❌ **Status**: Error\n\n"
    
    report += "### 3. Corpus Validation\n\n"
    corpus_result = validation_results.get("corpus", {})
    if corpus_result.get("status") == "success":
        report += f"""✅ **Status**: Success
- **Total Cases**: {corpus_result['total_cases']}
- **Cancer Cases**: {corpus_result['cancer_cases']}
- **Target (≥300)**: {'✅ Met' if corpus_result['meets_target'] else '❌ Not Met'}

"""
    else:
        report += f"❌ **Status**: Error - {corpus_result.get('message', 'Unknown error')}\n\n"
    
    report += "### 4. Cancer Detection Testing\n\n"
    detection_result = validation_results.get("detection", {})
    if detection_result.get("status") == "success":
        report += f"""✅ **Status**: Success
- **Cases Tested**: {detection_result['total_tested']}
- **Top 3 Rate**: {detection_result['top_3_rate']*100:.1f}%
- **>30% Probability Rate**: {detection_result['above_30_rate']*100:.1f}%
- **Average Probability**: {detection_result['avg_probability']:.3f}
- **All Targets Met**: {'✅ Yes' if detection_result['meets_targets'] else '❌ No'}

"""
    else:
        report += f"❌ **Status**: Error - {detection_result.get('message', 'Unknown error')}\n\n"
    
    report += "### 5. Elasticsearch Integration\n\n"
    es_result = validation_results.get("elasticsearch", {})
    if es_result.get("status") == "success":
        report += f"""✅ **Status**: Success
- **Connected**: ✅
- **Retrieval Works**: {'✅' if es_result.get('retrieval_works') else '❌'}
- **Retrieved Cases**: {es_result.get('retrieved_count', 0)}

"""
    elif es_result.get("status") == "skipped":
        report += f"⚠️ **Status**: Skipped - {es_result.get('reason', 'Unknown')}\n\n"
    else:
        report += f"❌ **Status**: Error - {es_result.get('message', 'Unknown error')}\n\n"
    
    # Overall summary
    all_passed = (
        priors_result.get("meets_target", False) and
        likelihood_result.get("meets_target", False) and
        corpus_result.get("meets_target", False) and
        detection_result.get("meets_targets", False)
    )
    
    report += f"""---

## Overall Validation Summary

### System Status: {'✅ PASSED' if all_passed else '⚠️ NEEDS ATTENTION'}

**Key Metrics**:
- Priors: {'✅' if priors_result.get('meets_target') else '❌'}
- Likelihoods: {'✅' if likelihood_result.get('meets_target') else '❌'}
- Corpus: {'✅' if corpus_result.get('meets_target') else '❌'}
- Detection: {'✅' if detection_result.get('meets_targets') else '❌'}

### Recommendations

"""
    
    if not priors_result.get("meets_target"):
        report += "- Review and adjust Mass/Nodule prior\n"
    if not likelihood_result.get("meets_target"):
        report += "- Verify likelihood mappings are correctly set\n"
    if not corpus_result.get("meets_target"):
        report += "- Ensure all cancer cases are in corpus\n"
    if not detection_result.get("meets_targets"):
        report += "- Review confidence weighting and likelihood calculations\n"
    
    if all_passed:
        report += "- ✅ System is performing well! Continue monitoring.\n"
        report += "- Consider setting up Elasticsearch for enhanced retrieval\n"
    
    report += f"""
---

**Validation Report Generated**: {Path(__file__).name}
"""
    
    return report


def main():
    """Main validation function."""
    print("="*60)
    print("Comprehensive Cancer System Validation")
    print("="*60)
    
    validation_results = {}
    
    # Run all validations
    validation_results["priors"] = validate_priors()
    validation_results["likelihoods"] = validate_likelihoods()
    validation_results["corpus"] = validate_corpus()
    validation_results["detection"] = test_cancer_detection()
    validation_results["elasticsearch"] = test_elasticsearch_retrieval()
    
    # Generate report
    print("\n📝 Generating validation report...")
    report = generate_validation_report(validation_results)
    
    # Save report
    VALIDATION_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(VALIDATION_REPORT_PATH, "w") as f:
        f.write(report)
    print(f"   ✅ Saved to {VALIDATION_REPORT_PATH}")
    
    # Print summary
    print("\n" + "="*60)
    print("📊 VALIDATION SUMMARY")
    print("="*60)
    
    priors = validation_results.get("priors", {})
    likelihoods = validation_results.get("likelihoods", {})
    corpus = validation_results.get("corpus", {})
    detection = validation_results.get("detection", {})
    
    print(f"   Priors: {'✅' if priors.get('meets_target') else '❌'}")
    print(f"   Likelihoods: {'✅' if likelihoods.get('meets_target') else '❌'}")
    print(f"   Corpus: {'✅' if corpus.get('meets_target') else '❌'}")
    print(f"   Detection: {'✅' if detection.get('meets_targets') else '❌'}")
    
    all_passed = (
        priors.get("meets_target", False) and
        likelihoods.get("meets_target", False) and
        corpus.get("meets_target", False) and
        detection.get("meets_targets", False)
    )
    
    print(f"\n   Overall Status: {'✅ PASSED' if all_passed else '⚠️ NEEDS ATTENTION'}")
    print("\n✅ Validation complete!")


if __name__ == "__main__":
    main()

