# Integration Test Report

## Overview

End-to-end integration testing of the complete cancer detection system including OncoRAX pipeline and Elasticsearch retrieval.

**Test Date**: OncoRAX
**Test Cases**: 5 cancer images

---

## Test Results

### Overall Performance

- **Total Cases Tested**: 5
- **Successfully Processed**: 5
- **Mass/Nodule in Top 3**: 5/5 (100.0%)
- **Mass/Nodule Probability >30%**: 5/5 (100.0%)
- **Elasticsearch Retrieval Works**: 5/5 (100.0%)

---

## Detailed Results

### Case 1: 00018645_000

**Image**: /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX/medagent/fixtures/cancer_images/00018645_000.png

**Differential Ranking**:
1. **Mass/Nodule**: 0.996 (99.6%)
2. **Pleural Effusion**: 0.002 (0.2%)
3. **Atelectasis**: 0.001 (0.1%)
4. **Pulmonary Edema**: 0.000 (0.0%)
5. **Pneumonia**: 0.000 (0.0%)

**Mass/Nodule Status**:
- Rank: #1
- Probability: 0.996 (99.6%)
- In Top 3: Yes ✅
- Above 30%: Yes

**Elasticsearch Retrieval**:
- Status: ✅ Working
- Retrieved: 5 cases
- Sample cases: 00025671_000, 00018663_009, 00005936_004

---

### Case 2: 00012704_008

**Image**: /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX/medagent/fixtures/cancer_images/00012704_008.png

**Differential Ranking**:
1. **Mass/Nodule**: 0.961 (96.1%)
2. **Pleural Effusion**: 0.019 (1.9%)
3. **Atelectasis**: 0.010 (1.0%)
4. **Pulmonary Edema**: 0.004 (0.4%)
5. **Pneumothorax**: 0.003 (0.3%)

**Mass/Nodule Status**:
- Rank: #1
- Probability: 0.961 (96.1%)
- In Top 3: Yes ✅
- Above 30%: Yes

**Elasticsearch Retrieval**:
- Status: ✅ Working
- Retrieved: 5 cases
- Sample cases: 00006044_010, 00019306_001, 00017464_011

---

### Case 3: 00018027_007

**Image**: /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX/medagent/fixtures/cancer_images/00018027_007.png

**Differential Ranking**:
1. **Mass/Nodule**: 0.875 (87.5%)
2. **Pleural Effusion**: 0.089 (8.9%)
3. **Pulmonary Edema**: 0.015 (1.6%)
4. **Atelectasis**: 0.014 (1.4%)
5. **Pneumonia**: 0.004 (0.4%)

**Mass/Nodule Status**:
- Rank: #1
- Probability: 0.875 (87.5%)
- In Top 3: Yes ✅
- Above 30%: Yes

**Elasticsearch Retrieval**:
- Status: ✅ Working
- Retrieved: 5 cases
- Sample cases: 00006044_010, 00018663_009, 00003803_006

---

### Case 4: 00018558_003

**Image**: /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX/medagent/fixtures/cancer_images/00018558_003.png

**Differential Ranking**:
1. **Mass/Nodule**: 0.913 (91.3%)
2. **Pleural Effusion**: 0.046 (4.6%)
3. **Pulmonary Edema**: 0.020 (2.0%)
4. **Atelectasis**: 0.016 (1.6%)
5. **Pneumonia**: 0.005 (0.5%)

**Mass/Nodule Status**:
- Rank: #1
- Probability: 0.913 (91.3%)
- In Top 3: Yes ✅
- Above 30%: Yes

**Elasticsearch Retrieval**:
- Status: ✅ Working
- Retrieved: 5 cases
- Sample cases: 00018558_003, 00006214_009, 00010007_017

---

### Case 5: 00006727_000

**Image**: /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX/medagent/fixtures/cancer_images/00006727_000.png

**Differential Ranking**:
1. **Mass/Nodule**: 0.961 (96.1%)
2. **Pleural Effusion**: 0.019 (1.9%)
3. **Atelectasis**: 0.010 (1.0%)
4. **Pulmonary Edema**: 0.004 (0.4%)
5. **Pneumothorax**: 0.003 (0.3%)

**Mass/Nodule Status**:
- Rank: #1
- Probability: 0.961 (96.1%)
- In Top 3: Yes ✅
- Above 30%: Yes

**Elasticsearch Retrieval**:
- Status: ✅ Working
- Retrieved: 5 cases
- Sample cases: 00006044_010, 00019306_001, 00017464_011

---


## System Integration Status

### Components Tested

1. **Differential Ranking**: ✅ Working
   - Mass/Nodule detection: 100.0% success rate

2. **Probability Calculation**: ✅ Working
   - Above threshold: 100.0% success rate

3. **Elasticsearch Retrieval**: ✅ Working
   - Success rate: 100.0%

### Recommendations

- ✅ All systems operational! Continue monitoring.

---

**Integration Test Report Generated**: test_complete_system.py
