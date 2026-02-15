# How to Run the OncoRAX Pipeline

## ✅ Recent Fixes

- **Fixed gradio import issue**: The `interface` import in `main.py` is now conditional, so it only loads when running the demo, not when importing `initialize_agent` for the pipeline.
- **Fixed Python 3.14 compatibility**: Removed `gdcm` from required dependencies (moved to optional) since it's not available for Python 3.14. DICOM processing works fine with `pydicom` alone.

## Quick Fix for Missing Dependencies

The pipeline requires several dependencies. Here are the solutions:

### Solution 1: Install with --break-system-packages (Quick)

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX

# Install core dependencies
pip3 install --break-system-packages python-dotenv langchain-openai langgraph scikit-image scikit-learn

# Then run
python3 scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
```

### Solution 2: Use Virtual Environment (Recommended)

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install python-dotenv langchain-openai langgraph scikit-image scikit-learn

# Run the pipeline
python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
```

### Solution 3: Install All OncoRAX Dependencies

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX

# Install the entire package (includes all dependencies)
pip3 install --break-system-packages -e .

# Or with virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

### Solution 4: Python 3.14 Compatible Installation (Recommended for Python 3.14)

If you're using Python 3.14, some packages (like `gdcm`) are not available. Use the Python 3.14 installation script:

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX

# Run the Python 3.14 installation script
./install_python314.sh

# Or install minimal requirements manually
pip3 install --break-system-packages -r requirements-minimal.txt
```

**Note**: `gdcm` is not available for Python 3.14, but DICOM processing works fine with `pydicom` alone. The pipeline will function normally without `gdcm`.

## Required Environment Variables

Before running, make sure you have a `.env` file in the OncoRAX directory:

```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX

# Create .env file
cat > .env << EOF
OPENAI_API_KEY=your_openai_api_key_here
MODEL_DIR=~/OncoRAX-models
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
python3 scripts/run_case.py --image demo/chest/pneumonia1.jpg --output report.json --model-dir ~/OncoRAX-models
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

### If you get "ModuleNotFoundError: No module named 'skimage'"
→ Install scikit-image: `pip3 install scikit-image --break-system-packages`

### If you get "ModuleNotFoundError: No module named 'gradio'"
→ This should be fixed now! The gradio import is conditional. If you still see this, install gradio: `pip3 install gradio --break-system-packages`

### If you get "OPENAI_API_KEY not set"
→ Create a `.env` file with your API key

### If you get SSL/Permission errors (PermissionError: [Errno 1] Operation not permitted)
→ This is a macOS system-level SSL certificate issue. Try:
  1. Use a virtual environment (recommended)
  2. Check your SSL certificates: `python3 -c "import ssl; print(ssl.get_default_verify_paths())"`
  3. Set SSL_CERT_FILE environment variable if needed
  4. Contact your system administrator if in a restricted environment

### If you get "ERROR: Could not find a version that satisfies the requirement gdcm>=1.0.0"
→ This is expected for Python 3.14. `gdcm` is not available for Python 3.14. Use the Python 3.14 installation script:
   ```bash
   ./install_python314.sh
   ```
   Or install minimal requirements:
   ```bash
   pip3 install --break-system-packages -r requirements-minimal.txt
   ```
   The pipeline works fine without `gdcm` - DICOM processing uses `pydicom` which is sufficient.

### If you get permission errors with pip
→ Use `--break-system-packages` flag or create a virtual environment

