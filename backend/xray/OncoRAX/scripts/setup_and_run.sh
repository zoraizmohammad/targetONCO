#!/bin/bash
# Setup script to install dependencies and run the OncoRAX pipeline

set -e

echo "=========================================="
echo "OncoRAX Pipeline Setup & Run"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip --quiet
pip install python-dotenv langchain-openai langgraph --quiet

# Check for .env file
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  WARNING: .env file not found!"
    echo "Please create a .env file with:"
    echo "  OPENAI_API_KEY=your_key_here"
    echo "  MODEL_DIR=~/OncoRAX-models  (optional)"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Run the pipeline
echo ""
echo "Running OncoRAX pipeline..."
echo "=========================================="
echo ""

IMAGE_PATH="${1:-demo/chest/normal1.jpg}"
OUTPUT_PATH="${2:-report.json}"

python3 scripts/run_case.py --image "$IMAGE_PATH" --output "$OUTPUT_PATH"

echo ""
echo "=========================================="
echo "✅ Pipeline complete! Check $OUTPUT_PATH for results."
echo "=========================================="

