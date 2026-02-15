#!/usr/bin/env python3
"""
Test cancer detection improvements.

Tests 5-10 cancer cases, verifies Mass/Nodule in top 3 with >30% probability,
and generates test report.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from medagent.differential import compute_differential
from medagent.types import StructuredFinding

# Configuration
OUTPUT_DIR = Path(__file__).parent.parent / "medagent" / "fixtures"
CORPUS_PATH = OUTPUT_DIR / "radiology_cases.json"
IMAGE_DIR = OUTPUT_DIR / "cancer_images"
TEST_REPORT_PATH = Path(__file__).parent.parent / "docs" / "CANCER_TEST_REPORT.md"


def load_cancer_cases() -> List[Dict]:
    """Load cancer cases from corpus."""
    if not CORPUS_PATH.exists():
        print(f"❌ Error: Corpus not found at {CORPUS_PATH}")
        return []
    
    with open(CORPUS_PATH, "r") as f:
        corpus = json.load(f)
    
    # Filter cancer cases
    cancer_cases = []
    for case in corpus:
        labels = case.get("finding_labels", [])
        if "Mass" in str(labels) or "Nodule" in str(labels):
            cancer_cases.append(case)
    
    return cancer_cases


def test_case(case: Dict) -> Dict:
    """Test a single cancer case."""
    structured_findings = []
    for finding_dict in case.get("structured_findings", []):
        finding = StructuredFinding(
            label=finding_dict["label"],
            confidence=finding_dict.get("confidence", 0.85),
            location=finding_dict.get("location", "lung_field")
        )
        structured_findings.append(finding)
    
    # Compute differential
    differential = compute_differential(structured_findings)
    
    # Find Mass/Nodule in differential
    mass_nodule_item = None
    mass_nodule_rank = None
    for idx, item in enumerate(differential, 1):
        if item.condition == "Mass/Nodule":
            mass_nodule_item = item
            mass_nodule_rank = idx
            break
    
    return {
        "case_id": case.get("case_id", "unknown"),
        "finding_labels": case.get("finding_labels", []),
        "differential": [
            {
                "condition": item.condition,
                "probability": item.probability,
                "rationale": item.rationale
            }
            for item in differential[:5]  # Top 5
        ],
        "mass_nodule_rank": mass_nodule_rank,
        "mass_nodule_probability": mass_nodule_item.probability if mass_nodule_item else 0.0,
        "top_3_contains_cancer": mass_nodule_rank is not None and mass_nodule_rank <= 3,
        "probability_above_threshold": mass_nodule_item.probability > 0.30 if mass_nodule_item else False
    }


def generate_test_report(results: List[Dict]) -> str:
    """Generate test report."""
    total = len(results)
    top_3_count = sum(1 for r in results if r["top_3_contains_cancer"])
    above_threshold_count = sum(1 for r in results if r["probability_above_threshold"])
    avg_probability = sum(r["mass_nodule_probability"] for r in results) / total if total > 0 else 0.0
    
    report = f"""# Cancer Detection Test Report

## Overview

This report summarizes the results of testing cancer detection improvements on {total} cancer cases.

**Test Date**: {Path(__file__).parent.parent.name}
**Test Cases**: {total} cancer cases from corpus

---

## Test Results Summary

### Overall Performance

- **Total Cases Tested**: {total}
- **Mass/Nodule in Top 3**: {top_3_count} ({100*top_3_count/total:.1f}%)
- **Mass/Nodule Probability >30%**: {above_threshold_count} ({100*above_threshold_count/total:.1f}%)
- **Average Mass/Nodule Probability**: {avg_probability:.3f}

### Success Criteria

✅ **Target**: Mass/Nodule in top 3 differential diagnoses
- **Achieved**: {top_3_count}/{total} cases ({100*top_3_count/total:.1f}%)

✅ **Target**: Mass/Nodule probability >30%
- **Achieved**: {above_threshold_count}/{total} cases ({100*above_threshold_count/total:.1f}%)

---

## Detailed Results

"""
    
    for idx, result in enumerate(results, 1):
        status_icon = "✅" if result["top_3_contains_cancer"] and result["probability_above_threshold"] else "⚠️"
        
        report += f"""### Case {idx}: {result['case_id']}

**Findings**: {', '.join(result['finding_labels'])}

**Mass/Nodule Status**:
- Rank: #{result['mass_nodule_rank'] if result['mass_nodule_rank'] else 'Not in top 5'}
- Probability: {result['mass_nodule_probability']:.3f} ({result['mass_nodule_probability']*100:.1f}%)
- In Top 3: {'Yes' if result['top_3_contains_cancer'] else 'No'} {status_icon}
- Above 30%: {'Yes' if result['probability_above_threshold'] else 'No'}

**Top 5 Differential Diagnoses**:
"""
        for rank, item in enumerate(result['differential'], 1):
            report += f"{rank}. **{item['condition']}**: {item['probability']:.3f} ({item['probability']*100:.1f}%)\n"
        
        report += "\n---\n\n"
    
    report += f"""
## Analysis

### Performance Metrics

1. **Top 3 Detection Rate**: {100*top_3_count/total:.1f}%
   - Target: 100%
   - Status: {'✅ Excellent' if top_3_count/total >= 0.9 else '⚠️ Needs Improvement' if top_3_count/total >= 0.7 else '❌ Poor'}

2. **Probability Threshold**: {100*above_threshold_count/total:.1f}%
   - Target: 100%
   - Status: {'✅ Excellent' if above_threshold_count/total >= 0.9 else '⚠️ Needs Improvement' if above_threshold_count/total >= 0.7 else '❌ Poor'}

3. **Average Probability**: {avg_probability:.3f}
   - Target: >0.30
   - Status: {'✅ Excellent' if avg_probability >= 0.30 else '⚠️ Needs Improvement'}

### Recommendations

"""
    
    if top_3_count/total < 0.9:
        report += "- Consider further boosting Mass/Nodule prior\n"
    if above_threshold_count/total < 0.9:
        report += "- Review likelihood mappings for mass/nodule findings\n"
    if avg_probability < 0.30:
        report += "- Increase confidence weighting for cancer findings\n"
    
    if top_3_count/total >= 0.9 and above_threshold_count/total >= 0.9:
        report += "- ✅ System performing well! Continue monitoring.\n"
    
    report += f"""
---

**Test Report Generated**: {Path(__file__).name}
"""
    
    return report


def main():
    """Main function."""
    print("="*60)
    print("Cancer Detection Testing")
    print("="*60)
    
    # Load cancer cases
    print("\n📊 Loading cancer cases from corpus...")
    cancer_cases = load_cancer_cases()
    print(f"   Found {len(cancer_cases)} cancer cases")
    
    if len(cancer_cases) == 0:
        print("❌ No cancer cases found in corpus!")
        return
    
    # Select 5-10 cases for testing
    test_cases = cancer_cases[:min(10, len(cancer_cases))]
    print(f"\n🧪 Testing {len(test_cases)} cases...")
    
    # Test each case
    results = []
    for idx, case in enumerate(test_cases, 1):
        print(f"   Testing case {idx}/{len(test_cases)}: {case.get('case_id', 'unknown')}")
        result = test_case(case)
        results.append(result)
    
    # Generate report
    print("\n📝 Generating test report...")
    report = generate_test_report(results)
    
    # Save report
    TEST_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(TEST_REPORT_PATH, "w") as f:
        f.write(report)
    print(f"   ✅ Saved to {TEST_REPORT_PATH}")
    
    # Print summary
    total = len(results)
    top_3_count = sum(1 for r in results if r["top_3_contains_cancer"])
    above_threshold_count = sum(1 for r in results if r["probability_above_threshold"])
    avg_probability = sum(r["mass_nodule_probability"] for r in results) / total if total > 0 else 0.0
    
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    print(f"   Total Cases: {total}")
    print(f"   Mass/Nodule in Top 3: {top_3_count}/{total} ({100*top_3_count/total:.1f}%)")
    print(f"   Probability >30%: {above_threshold_count}/{total} ({100*above_threshold_count/total:.1f}%)")
    print(f"   Average Probability: {avg_probability:.3f}")
    print("\n✅ Testing complete!")


if __name__ == "__main__":
    main()

