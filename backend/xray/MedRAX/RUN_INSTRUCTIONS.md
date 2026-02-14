# How to Run the MedRAX Pipeline

## Quick Fix for Missing Dependencies

The error you're seeing is because `python-dotenv` is not installed. Here are the solutions:

### Solution 1: Install with --break-system-packages (Quick)

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/MedRAX

# Install dependencies
pip3 install --break-system-packages python-dotenv langchain-openai langgraph

# Then run
python3 scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
```

### Solution 2: Use Virtual Environment (Recommended)

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/MedRAX

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install python-dotenv langchain-openai langgraph

# Run the pipeline
python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
```

### Solution 3: Install All MedRAX Dependencies

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/MedRAX

# Install the entire package (includes all dependencies)
pip3 install --break-system-packages -e .

# Or with virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

## Required Environment Variables

Before running, make sure you have a `.env` file in the MedRAX directory:

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/MedRAX

# Create .env file
cat > .env << EOF
OPENAI_API_KEY=your_openai_api_key_here
MODEL_DIR=~/medrax-models
OPENAI_MODEL=gpt-4o
EOF
```

## Run Commands

### Basic Run
```bash
python3 scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
```

### With Custom Model Directory
```bash
python3 scripts/run_case.py --image demo/chest/pneumonia1.jpg --output report.json --model-dir ~/medrax-models
```

### Available Test Images
- `demo/chest/normal1.jpg` through `normal6.jpg`
- `demo/chest/pneumonia1.jpg` through `pneumonia5.jpg`
- `demo/chest/effusion1.png`

## Expected Output

The script will:
1. Print the complete doctor report (markdown) to stdout
2. Print the pipeline timeline showing each step
3. Save a JSON file with all results

The JSON includes:
- Doctor report (all sections)
- Patient summary
- Differential diagnosis table
- Timeline
- Visualization data

## Troubleshooting

### If you get "ModuleNotFoundError: No module named 'dotenv'"
→ Install dependencies using one of the solutions above

### If you get "OPENAI_API_KEY not set"
→ Create a `.env` file with your API key

### If you get permission errors
→ Use `--break-system-packages` flag or create a virtual environment

