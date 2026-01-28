#!/bin/bash
# Install dependencies for the web interface

echo "📦 Installing web interface dependencies..."

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install Python 3 first."
    exit 1
fi

# Install Flask
echo "Installing Flask..."
pip3 install flask

# Install requests (if not already installed)
echo "Installing requests..."
pip3 install requests

echo ""
echo "✅ Dependencies installed successfully!"
echo ""
echo "To run the web interface:"
echo ""
echo "1. Start the Eeyore model server in one terminal:"
echo "   python3 code/deploy_eeyore.py --model data/models/dpo_round2 --host 127.0.0.1 --port 6416"
echo ""
echo "2. Start the web server in another terminal:"
echo "   python3 code/web_interface.py"
echo ""
echo "3. Open your browser to: http://localhost:5000"
echo ""
