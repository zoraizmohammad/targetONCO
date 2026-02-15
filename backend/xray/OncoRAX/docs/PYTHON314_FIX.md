# Python 3.14 Compatibility Fix

## Problem

When trying to install OncoRAX dependencies on Python 3.14, you encountered:
```
ERROR: Could not find a version that satisfies the requirement gdcm>=1.0.0 (from OncoRAX) (from versions: none)
ERROR: No matching distribution found for gdcm>=1.0.0
```

## Root Cause

1. **Python 3.14 is very new**: Many packages haven't been updated to support Python 3.14 yet
2. **`gdcm` is not available for Python 3.14**: This DICOM library only supports up to Python 3.13
3. **Some numpy versions have restrictions**: Certain versions require Python <3.11 or <3.13

## Solution Applied

### 1. Made `gdcm` Optional
- **Why**: The code doesn't actually require `gdcm` - DICOM processing uses `pydicom` which is sufficient
- **Change**: Moved `gdcm` from required dependencies to `optional-dependencies` in `pyproject.toml`
- **Impact**: Installation will succeed without `gdcm`, and DICOM processing will work fine

### 2. Fixed Duplicate Dependencies
- Removed duplicate `gradio>=3.0.0` entry (kept `gradio>=5.0.0`)

### 3. Created Python 3.14 Installation Tools
- **`requirements-minimal.txt`**: Contains only essential packages that work on Python 3.14
- **`install_python314.sh`**: Automated installation script that handles Python 3.14 compatibility

## How to Install Now

### Option 1: Use the Installation Script (Recommended)
```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX
./install_python314.sh
```

### Option 2: Install Minimal Requirements
```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX
pip3 install --break-system-packages -r requirements-minimal.txt
```

### Option 3: Try Full Installation (May Still Fail)
```bash
cd /Users/mzoraiz/Desktop/targetONCO/backend/xray/OncoRAX
pip3 install --break-system-packages -e .
```
If this fails, use Option 1 or 2.

## What Works Without `gdcm`

✅ **DICOM file reading**: Works with `pydicom`  
✅ **DICOM to PNG conversion**: Works with `pydicom`  
✅ **Basic DICOM metadata extraction**: Works with `pydicom`  
❌ **Advanced DICOM compression formats**: May not work (rarely needed)

## Verification

After installation, verify it works:
```bash
python3 -c "from main import initialize_agent; print('✅ Import successful!')"
```

If you see the import error about `skimage`, install it:
```bash
pip3 install --break-system-packages scikit-image
```

## Alternative: Use Python 3.11 or 3.12

If you need full compatibility with all packages including `gdcm`, consider using Python 3.11 or 3.12:
```bash
# Install Python 3.12 via Homebrew
brew install python@3.12

# Create virtual environment with Python 3.12
python3.12 -m venv venv
source venv/bin/activate
pip install -e .
```

## Files Changed

- `pyproject.toml`: Removed `gdcm` from dependencies, added to optional-dependencies
- `requirements-minimal.txt`: New file (created)
- `install_python314.sh`: New script (created)
- `RUN_INSTRUCTIONS.md`: Updated with Python 3.14 instructions
- `FIXES_APPLIED.md`: Updated with Python 3.14 fix details

