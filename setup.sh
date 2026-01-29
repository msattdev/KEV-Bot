#!/bin/bash
# setup.sh - Setup script for KEV Bot

echo "🤖 Setting up KEV Bot..."

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file from template
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file - please update with your email credentials"
else
    echo "ℹ️  .env file already exists"
fi

echo "✅ Setup complete! Next steps:"
echo "1. Edit .env with your email configuration"
echo "2. Run: python kevbot.py (for single execution)"
echo "3. Or set up a cron job for scheduled runs"
