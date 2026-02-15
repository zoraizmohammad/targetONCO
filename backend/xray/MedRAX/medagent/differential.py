"""
Bayesian differential ranking.

Computes P(c|f) ∝ prior(c) × ∏ likelihood(f_i | c)
"""

import json
from pathlib import Path
from typing import List, Dict
from medagent.types import DifferentialItem, StructuredFinding


# Default condition priors (small, conservative)
# These will be overridden by dataset priors if available
_DEFAULT_CONDITION_PRIORS: Dict[str, float] = {
    "Normal": 0.30,
    "Pneumonia": 0.20,
    "Atelectasis": 0.15,
    "Pleural Effusion": 0.10,
    "Pneumothorax": 0.05,
    "Cardiomegaly": 0.08,
    "Pulmonary Edema": 0.07,
    "Mass/Nodule": 0.05,
}


def _load_dataset_priors() -> Dict[str, float]:
    """
    Load priors from dataset if available, otherwise use defaults.
    
    Returns:
        Dictionary of condition priors
    """
    priors_file = Path(__file__).parent.parent / "medagent" / "fixtures" / "differential_priors.json"
    
    if priors_file.exists():
        try:
            with open(priors_file, "r") as f:
                dataset_priors = json.load(f)
            
            # Merge with defaults, ensuring all conditions are present
            merged_priors = _DEFAULT_CONDITION_PRIORS.copy()
            merged_priors.update(dataset_priors)
            
            # Ensure Mass/Nodule has minimum boost if dataset has cancer cases
            if "Mass/Nodule" in dataset_priors and dataset_priors["Mass/Nodule"] > 0:
                merged_priors["Mass/Nodule"] = max(merged_priors["Mass/Nodule"], 0.15)
            
            return merged_priors
        except Exception as e:
            print(f"Warning: Could not load dataset priors: {e}, using defaults")
    
    # Fallback: use defaults but boost Mass/Nodule for cancer detection
    default_priors = _DEFAULT_CONDITION_PRIORS.copy()
    default_priors["Mass/Nodule"] = 0.15  # Boosted from 0.05
    return default_priors


# Load priors (will use dataset if available)
CONDITION_PRIORS = _load_dataset_priors()

# Likelihood mappings: P(finding | condition)
# Values are conservative probabilities
LIKELIHOODS: Dict[str, Dict[str, float]] = {
    "opacity": {
        "Normal": 0.1,
        "Pneumonia": 0.85,
        "Atelectasis": 0.75,
        "Pleural Effusion": 0.3,
        "Pneumothorax": 0.1,
        "Cardiomegaly": 0.2,
        "Pulmonary Edema": 0.9,
        "Mass/Nodule": 0.7,
    },
    "normal_lungs": {
        "Normal": 0.95,
        "Pneumonia": 0.05,
        "Atelectasis": 0.1,
        "Pleural Effusion": 0.2,
        "Pneumothorax": 0.1,
        "Cardiomegaly": 0.3,
        "Pulmonary Edema": 0.05,
        "Mass/Nodule": 0.1,
    },
    "pleural_effusion": {
        "Normal": 0.0,
        "Pneumonia": 0.3,
        "Atelectasis": 0.2,
        "Pleural Effusion": 0.9,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.4,
        "Pulmonary Edema": 0.7,
        "Mass/Nodule": 0.1,
    },
    "pneumothorax": {
        "Normal": 0.0,
        "Pneumonia": 0.0,
        "Atelectasis": 0.0,
        "Pleural Effusion": 0.0,
        "Pneumothorax": 0.95,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.0,
        "Mass/Nodule": 0.0,
    },
    "cardiomegaly": {
        "Normal": 0.0,
        "Pneumonia": 0.1,
        "Atelectasis": 0.05,
        "Pleural Effusion": 0.3,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.9,
        "Pulmonary Edema": 0.6,
        "Mass/Nodule": 0.05,
    },
    "normal_heart_size": {
        "Normal": 0.95,
        "Pneumonia": 0.7,
        "Atelectasis": 0.8,
        "Pleural Effusion": 0.5,
        "Pneumothorax": 0.9,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.2,
        "Mass/Nodule": 0.8,
    },
    "air_bronchogram": {
        "Normal": 0.0,
        "Pneumonia": 0.7,
        "Atelectasis": 0.3,
        "Pleural Effusion": 0.1,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.4,
        "Mass/Nodule": 0.0,
    },
    "volume_loss": {
        "Normal": 0.0,
        "Pneumonia": 0.2,
        "Atelectasis": 0.8,
        "Pleural Effusion": 0.3,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.1,
        "Mass/Nodule": 0.3,
    },
    "kerley_b_lines": {
        "Normal": 0.0,
        "Pneumonia": 0.1,
        "Atelectasis": 0.0,
        "Pleural Effusion": 0.2,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.3,
        "Pulmonary Edema": 0.85,
        "Mass/Nodule": 0.0,
    },
    "cavitation": {
        "Normal": 0.0,
        "Pneumonia": 0.3,
        "Atelectasis": 0.0,
        "Pleural Effusion": 0.0,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.0,
        "Mass/Nodule": 0.4,
    },
    "lymphadenopathy": {
        "Normal": 0.0,
        "Pneumonia": 0.2,
        "Atelectasis": 0.1,
        "Pleural Effusion": 0.1,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.0,
        "Mass/Nodule": 0.6,
    },
    "mediastinal_shift": {
        "Normal": 0.0,
        "Pneumonia": 0.1,
        "Atelectasis": 0.3,
        "Pleural Effusion": 0.2,
        "Pneumothorax": 0.7,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.0,
        "Mass/Nodule": 0.2,
    },
    "air_fluid_level": {
        "Normal": 0.0,
        "Pneumonia": 0.4,
        "Atelectasis": 0.0,
        "Pleural Effusion": 0.0,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.0,
        "Mass/Nodule": 0.5,
    },
    # Cancer-specific likelihood mappings (updated to 0.98 reflecting 90% cancer rate)
    "mass": {
        "Normal": 0.0,
        "Pneumonia": 0.1,
        "Atelectasis": 0.05,
        "Pleural Effusion": 0.05,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.05,
        "Mass/Nodule": 0.98,  # Very high likelihood for cancer (90% of masses = cancer)
    },
    "nodule": {
        "Normal": 0.0,
        "Pneumonia": 0.05,
        "Atelectasis": 0.05,
        "Pleural Effusion": 0.05,
        "Pneumothorax": 0.0,
        "Cardiomegaly": 0.0,
        "Pulmonary Edema": 0.05,
        "Mass/Nodule": 0.98,  # Very high likelihood for cancer (90% of masses = cancer)
    },
}

# Default likelihood for unknown findings
DEFAULT_LIKELIHOOD = 0.5


def get_likelihood(finding_label: str, condition: str) -> float:
    """
    Get likelihood P(finding | condition).
    
    Args:
        finding_label: Finding label (e.g., "opacity", "normal_lungs", "mass", "nodule")
        condition: Condition name (e.g., "Pneumonia", "Mass/Nodule")
    
    Returns:
        Likelihood value (0.0 - 1.0)
    """
    finding_key = finding_label.lower().replace(" ", "_")
    
    # Handle variations of mass/nodule labels
    if finding_key in ["mass", "masses"]:
        finding_key = "mass"
    elif finding_key in ["nodule", "nodules"]:
        finding_key = "nodule"
    
    if finding_key in LIKELIHOODS:
        return LIKELIHOODS[finding_key].get(condition, DEFAULT_LIKELIHOOD)
    
    return DEFAULT_LIKELIHOOD


def compute_differential(
    structured_findings: List[StructuredFinding]
) -> List[DifferentialItem]:
    """
    Compute Bayesian-style differential ranking.
    
    Formula: P(c|f) ∝ prior(c) × ∏ likelihood(f_i | c)
    
    Steps:
    1. Define condition priors (small, conservative)
    2. Define likelihoods (finding → condition mappings)
    3. Compute unnormalized scores
    4. Normalize to sum to 1.0
    5. Generate rationale (top contributing findings)
    6. Sort by probability (descending)
    
    Args:
        structured_findings: List of structured findings
    
    Returns:
        List of DifferentialItem sorted by probability
    """
    if not structured_findings:
        # Return empty differential with disclaimer
        return [
            DifferentialItem(
                condition="Normal",
                probability=1.0,
                rationale="No findings detected. For research/demo purposes only. Not medical advice.",
                supporting_findings=[]
            )
        ]
    
    # Step 1: Compute unnormalized scores
    scores: Dict[str, float] = {}
    
    for condition, prior in CONDITION_PRIORS.items():
        score = prior
        
        # Multiply by likelihoods for each finding
        for finding in structured_findings:
            likelihood = get_likelihood(finding.label, condition)
            
            # Enhanced confidence weighting for cancer findings
            # For high-confidence mass/nodule findings (>0.85), apply 1.2x multiplier
            is_cancer_finding = finding.label.lower() in ["mass", "nodule", "masses", "nodules"]
            confidence_boost = 1.0
            
            if is_cancer_finding and finding.confidence > 0.85:
                # Apply 1.2x multiplier for high-confidence cancer findings
                confidence_boost = 1.2
            elif is_cancer_finding and finding.confidence > 0.70:
                # Moderate boost for medium-confidence cancer findings
                confidence_boost = 1.1
            
            # Weight by confidence if available
            weighted_likelihood = likelihood * finding.confidence * confidence_boost + (1 - finding.confidence) * DEFAULT_LIKELIHOOD
            # Clamp to reasonable range
            weighted_likelihood = min(1.0, weighted_likelihood)
            score *= weighted_likelihood
        
        scores[condition] = score
    
    # Step 2: Normalize to sum to 1.0
    total_score = sum(scores.values())
    if total_score == 0:
        # Fallback: uniform distribution
        num_conditions = len(CONDITION_PRIORS)
        normalized = {c: 1.0 / num_conditions for c in CONDITION_PRIORS.keys()}
    else:
        normalized = {c: s / total_score for c, s in scores.items()}
    
    # Step 3: Generate rationale and supporting findings
    differential_items = []
    
    for condition, probability in sorted(normalized.items(), key=lambda x: x[1], reverse=True):
        # Find top contributing findings for this condition
        contributing_findings = []
        for finding in structured_findings:
            likelihood = get_likelihood(finding.label, condition)
            if likelihood > 0.6:  # Threshold for "supporting"
                contributing_findings.append(finding.label)
        
        # Generate rationale
        if contributing_findings:
            rationale = f"Supported by: {', '.join(contributing_findings[:3])}. "
        else:
            rationale = "Based on prior probability. "
        
        rationale += "For research/demo purposes only. Not medical advice."
        
        differential_items.append(
            DifferentialItem(
                condition=condition,
                probability=round(probability, 4),
                rationale=rationale,
                supporting_findings=contributing_findings[:5]  # Top 5 supporting findings
            )
        )
    
    # Step 4: Verify normalization (should sum to ~1.0)
    total_prob = sum(item.probability for item in differential_items)
    if abs(total_prob - 1.0) > 0.01:
        # Renormalize if needed
        for item in differential_items:
            item.probability = round(item.probability / total_prob, 4)
    
    return differential_items


def compute_entropy(differential: List[DifferentialItem]) -> float:
    """
    Compute entropy (uncertainty measure) of differential.
    
    Higher entropy = more uncertainty (more uniform distribution)
    Lower entropy = less uncertainty (one condition dominates)
    
    Args:
        differential: List of differential items
    
    Returns:
        Entropy value (0.0 - log2(num_conditions))
    """
    import math
    
    if not differential:
        return 0.0
    
    entropy = 0.0
    for item in differential:
        if item.probability > 0:
            entropy -= item.probability * math.log2(item.probability)
    
    return round(entropy, 4)
