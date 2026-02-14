# Quick Start Guide - Running MedRAX Pipeline

## Option 1: Using Setup Script (Recommended)

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/MedRAX

# Run with default image (normal1.jpg)
./setup_and_run.sh

# Or specify custom image and output
./setup_and_run.sh demo/chest/pneumonia1.jpg my_report.json
```

This script will:
1. Create a virtual environment (if needed)
2. Install required dependencies
3. Run the pipeline

## Option 2: Manual Setup

### Step 1: Create Virtual Environment

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/MedRAX
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install --upgrade pip
pip install python-dotenv langchain-openai langgraph
```

Or install all MedRAX dependencies:
```bash
pip install -e .
```

### Step 3: Set Up Environment Variables

Create a `.env` file in the MedRAX directory:

```bash
cat > .env << EOF
OPENAI_API_KEY=your_openai_api_key_here
MODEL_DIR=~/medrax-models
OPENAI_MODEL=gpt-4o
EOF
```

### Step 4: Run the Pipeline

```bash
# Basic usage
python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json

# With custom model directory
python scripts/run_case.py --image demo/chest/pneumonia1.jpg --output report.json --model-dir ~/medrax-models

# With specific tools
python scripts/run_case.py --image demo/chest/normal2.jpg --output report.json --tools ImageVisualizerTool ChestXRayClassifierTool
```

## Option 3: Demo Mode (No MedRAX Agent Required)

If you just want to see the pipeline components working without the actual MedRAX agent:

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/MedRAX
python3 scripts/demo_pipeline.py
```

This runs with mock data and shows all components working.

## Available Test Images

- `demo/chest/normal1.jpg` through `normal6.jpg` - Normal chest X-rays
- `demo/chest/pneumonia1.jpg` through `pneumonia5.jpg` - Pneumonia cases
- `demo/chest/effusion1.png` - Pleural effusion case
- `demo/chest/*.dcm` - DICOM files

## Troubleshooting

### ModuleNotFoundError: No module named 'dotenv'

Install dependencies:
```bash
pip install python-dotenv langchain-openai langgraph
```

Or use the setup script:
```bash
./setup_and_run.sh
```

### OPENAI_API_KEY not set

Create a `.env` file with your API key:
```bash
echo "OPENAI_API_KEY=your_key_here" > .env
```

### Permission errors

Make sure the script is executable:
```bash
chmod +x setup_and_run.sh
```

## Expected Output

The pipeline will:
1. Print the doctor report (markdown) to stdout
2. Print the pipeline timeline
3. Save a complete JSON report to the specified output file

The JSON report includes:
- Doctor report (all sections)
- Patient summary
- Differential diagnosis table
- Timeline of pipeline steps
- Visualization data

