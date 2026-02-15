# Logging Documentation

## Overview

The OncoRAX report pipeline generates comprehensive log files for debugging, audit, and analysis purposes. All logs are saved to the `logs/` directory.

## Log File Location

- **Directory**: `logs/` (created automatically)
- **Naming**: `medagent_{case_id}_{timestamp}.log`
  - Example: `medagent_case_001_20240214_151210.log`
  - If no case_id provided: `medagent_default_{timestamp}.log`

## Log File Format

Each log file contains:

1. **Pipeline Start**: Timestamp, image path, configuration
2. **Step-by-Step Logging**: Each pipeline step with status
3. **OncoRAX Output**: Findings, impression, structured findings
4. **Critique Results**: Missing checks, contradictions, uncertainty
5. **Retrieval Results**: Retrieved cases with similarity scores
6. **Differential Ranking**: Top conditions with probabilities
7. **Report Composition**: Section counts and summary
8. **Pipeline Completion**: Final summary and log file path

## Log Levels

- **INFO**: Normal pipeline execution, step completions
- **ERROR**: Step failures, exceptions
- **WARNING**: (Future use)

## Example Log Entry

```
2024-02-14 15:12:10 - medagent - INFO - [pipeline.py:350] - ================================================================================
2024-02-14 15:12:10 - medagent - INFO - [pipeline.py:351] - OncoRAX REPORT PIPELINE STARTED
2024-02-14 15:12:10 - medagent - INFO - [pipeline.py:352] - ================================================================================
2024-02-14 15:12:10 - medagent - INFO - [pipeline.py:353] - Image: demo/chest/normal1.jpg
2024-02-14 15:12:10 - medagent - INFO - [pipeline.py:354] - Model Directory: ~/OncoRAX-models
2024-02-14 15:12:10 - medagent - INFO - [pipeline.py:355] - Selected Tools: ['ImageVisualizerTool', 'ChestXRayClassifierTool', ...]
2024-02-14 15:12:10 - medagent - INFO - [pipeline.py:356] - [INITIALIZATION] started
2024-02-14 15:12:11 - medagent - INFO - [pipeline.py:357] - [INITIALIZATION] completed - tools=['ImageVisualizerTool', ...]
2024-02-14 15:12:11 - medagent - INFO - [pipeline.py:358] - [INFERENCE] started
2024-02-14 15:12:15 - medagent - INFO - [pipeline.py:359] - [INFERENCE] OncoRAX Output:
2024-02-14 15:12:15 - medagent - INFO - [pipeline.py:360] -   Findings: Bilateral lower lobe opacities...
2024-02-14 15:12:15 - medagent - INFO - [pipeline.py:361] -   Impression: Pneumonia, likely bacterial
2024-02-14 15:12:15 - medagent - INFO - [pipeline.py:362] -   Structured Findings Count: 3
...
```

## Usage

### Basic Usage (Default Logging)

```bash
python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
```

Logs saved to: `logs/medagent_default_{timestamp}.log`

### With Case ID

```bash
python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json --case-id case_001
```

Logs saved to: `logs/medagent_case_001_{timestamp}.log`

### Custom Log Directory

```bash
python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json --log-dir custom_logs
```

Logs saved to: `custom_logs/medagent_default_{timestamp}.log`

## Log File Contents

### What's Logged

1. **Pipeline Configuration**
   - Image path
   - Model directory
   - Selected tools
   - Environment variables status

2. **Each Pipeline Step**
   - Step name and status (started/completed/failed)
   - Step artifacts (counts, IDs, etc.)
   - Errors with full tracebacks

3. **OncoRAX Inference Output**
   - Findings text (truncated if long)
   - Impression text
   - Structured findings with confidence scores
   - Tool outputs

4. **Critique Analysis**
   - Missing checks list
   - Contradictions detected
   - Uncertainty notes count

5. **Case Retrieval**
   - Number of cases retrieved
   - Top cases with similarity scores
   - Key differences identified

6. **Differential Ranking**
   - Top N conditions with probabilities
   - Total probability (should be ~1.0)
   - Rationale for each condition
   - Supporting findings

7. **Report Composition**
   - Number of findings
   - Number of differential items
   - Patient summary length
   - Visualization data counts

8. **Final Summary**
   - Total pipeline steps
   - Report section counts
   - Log file path

## Log File Management

### Automatic Cleanup

Logs are not automatically deleted. You may want to:

1. **Archive old logs**:
   ```bash
   mkdir -p logs/archive
   mv logs/*.log logs/archive/
   ```

2. **Set up log rotation** (future enhancement)

3. **Add to .gitignore** (already done)

### Log File Size

Typical log file sizes:
- Simple run: ~5-10 KB
- Full pipeline with errors: ~20-50 KB
- With verbose tool outputs: ~100+ KB

## Integration with OncoRAX Tool Logs

OncoRAX agent also generates tool call logs in `logs/` directory:
- Format: `tool_calls_{timestamp}.json`
- Contains: Tool invocations, arguments, results

These are separate from pipeline logs but complement them.

## Troubleshooting

### Logs Not Being Created

1. Check directory permissions:
   ```bash
   ls -ld logs/
   ```

2. Check if logs directory exists:
   ```bash
   mkdir -p logs
   ```

3. Check Python logging permissions

### Log Files Too Large

- Logs include full error tracebacks
- Consider implementing log rotation
- Archive old logs periodically

### Finding Specific Logs

```bash
# Find logs by case ID
ls logs/medagent_case_001_*.log

# Find logs by date
ls logs/medagent_*_20240214_*.log

# Find latest log
ls -t logs/*.log | head -1
```

## Example: Viewing Logs

```bash
# View latest log
tail -f logs/$(ls -t logs/*.log | head -1)

# Search for errors
grep ERROR logs/*.log

# Search for specific case
grep "case_001" logs/*.log

# Count pipeline steps
grep "\[.*\]" logs/medagent_*.log | wc -l
```

