#!/bin/bash
# Quick dependency installer for OncoRAX pipeline

echo "Installing OncoRAX pipeline dependencies..."
echo ""

# Try with --break-system-packages first
if pip3 install --break-system-packages python-dotenv langchain-openai langgraph 2>/dev/null; then
    echo "✅ Dependencies installed successfully!"
    echo ""
    echo "You can now run:"
    echo "  python3 scripts/run_case.py --image demo/chest/normal1.jpg --output report.json"
    exit 0
fi

# If that fails, suggest virtual environment
echo "⚠️  System package installation failed. Creating virtual environment..."
echo ""

python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install python-dotenv langchain-openai langgraph

echo ""
echo "✅ Dependencies installed in virtual environment!"
echo ""
echo "To use, activate the virtual environment first:"
echo "  source venv/bin/activate"
echo ""
echo "Then run:"
echo "  python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json"

