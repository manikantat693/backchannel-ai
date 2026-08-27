#!/bin/bash
# Backchannel AI - Setup script

set -e

echo "🎙️  Backchannel AI - Setup"
echo "=========================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version || {
    echo "❌ Python 3 not found!"
    echo "Please install Python 3.9 or higher"
    exit 1
}

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env from example
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file..."
    cp .env.example .env
    echo "✅ Created .env file"
else
    echo ""
    echo "⚠️  .env file already exists, skipping..."
fi

# Make start script executable
chmod +x start.sh

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your ANTHROPIC_API_KEY (get from console.anthropic.com)"
echo "2. Install virtual audio device:"
echo "   - macOS: brew install blackhole-2ch"
echo "   - Windows: Download VB-Cable from vb-audio.com/Cable/"
echo "3. Configure your meeting app to use the virtual audio device"
echo "4. Run: ./start.sh"
echo ""
