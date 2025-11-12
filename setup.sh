#!/bin/bash

echo "================================"
echo "Minecraft Sniper Setup"
echo "================================"

# Check Python version
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python 3.8+ required"
    exit 1
fi

echo "✓ Python version OK"

# Create virtual environment
echo "\n[*] Creating virtual environment..."
python3 -m venv venv

# Activate venv
source venv/bin/activate

# Upgrade pip
echo "\n[*] Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "\n[*] Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "\n[*] Creating directories..."
mkdir -p logs config

# Create default config if not exists
if [ ! -f "config/config.json" ]; then
    echo "\n[*] Creating default config..."
    cat > config/config.json << 'EOF'
{
  "auth": {
    "client_id": "YOUR_CLIENT_ID_HERE",
    "redirect_uri": "http://localhost:8080/callback"
  },
  "sniper": {
    "early_offset_seconds": 10,
    "max_attempts": 100,
    "attempt_delay_ms": 10,
    "thread_count": 5
  },
  "network": {
    "timeout": 5,
    "use_http2": true,
    "retry_failed": true
  },
  "logging": {
    "level": "INFO",
    "save_to_file": true,
    "log_directory": "logs"
  }
}
EOF
fi

# Create default targets if not exists
if [ ! -f "config/targets.json" ]; then
    echo "[*] Creating default targets file..."
    cat > config/targets.json << 'EOF'
{
  "targets": [
    {
      "username": "Example",
      "drop_time": "2025-12-01T12:00:00",
      "priority": 1,
      "enabled": false
    }
  ]
}
EOF
fi

echo "\n================================"
echo "Setup Complete!"
echo "================================"
echo "\nNext steps:"
echo "1. Edit config/config.json and add your Azure Client ID"
echo "2. Edit config/targets.json and add your target usernames"
echo "3. Run: source venv/bin/activate"
echo "4. Run: python3 main.py"