#!/bin/bash
# Backchannel AI - Quick start script

set -e

echo "🎙️  Starting Backchannel AI..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "Copying .env.example to .env..."
    cp .env.example .env
    echo ""
    echo "📝 Please edit .env and add your ANTHROPIC_API_KEY"
    echo "Then run this script again."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Get local IP
LOCAL_IP=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}' | head -n 1)

echo "✅ Configuration looks good!"
echo ""
echo "Tip: ./list_devices.sh  — confirm CABLE Output / BlackHole"
echo "📱 Connect your phone to: http://${LOCAL_IP}:8000"
echo ""
echo "Starting LIVE server (system audio)..."
echo ""

# Start the LIVE server (not demo)
cd backend && python3 main.py
