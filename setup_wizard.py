#!/usr/bin/env python3
"""
First-time setup wizard
"""
import json
import os
from pathlib import Path


def create_directories():
    """Create required directories"""
    dirs = ['config', 'logs', 'data']
    for d in dirs:
        Path(d).mkdir(exist_ok=True)
    print("[✓] Created directories")


def create_config():
    """Create default config.json"""
    config = {
        "auth": {
            "client_id": "54fd49e4-2103-4044-9603-2b028c814ec3"
        },
        "sniper": {
            "early_offset_seconds": 10,
            "max_attempts": 100,
            "attempt_delay_ms": 10,
            "thread_count": 5
        },
        "network": {
            "timeout": 5,
            "use_http2": True,
            "retry_failed": True
        },
        "logging": {
            "level": "INFO",
            "save_to_file": True,
            "log_directory": "logs"
        }
    }
    
    filepath = "config/config.json"
    if not os.path.exists(filepath):
        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"[✓] Created {filepath}")
    else:
        print(f"[*] {filepath} already exists")


def create_targets():
    """Create default targets.json"""
    targets = {
        "targets": [
            {
                "username": "Example",
                "drop_time": "2025-12-31T23:59:59",
                "priority": 1,
                "enabled": False,
                "notes": "Example target - edit or remove this"
            }
        ]
    }
    
    filepath = "config/targets.json"
    if not os.path.exists(filepath):
        with open(filepath, 'w') as f:
            json.dump(targets, f, indent=2)
        print(f"[✓] Created {filepath}")
    else:
        print(f"[*] {filepath} already exists")


def create_gitignore():
    """Create .gitignore"""
    gitignore = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/

# Project specific
token.json
*.log
logs/
data/

# IDE
.vscode/
.idea/
*.swp
*.swo
"""
    
    if not os.path.exists(".gitignore"):
        with open(".gitignore", 'w') as f:
            f.write(gitignore)
        print("[✓] Created .gitignore")


def main():
    """Run setup wizard"""
    print("\n" + "="*60)
    print("  Minecraft Username Sniper - Setup Wizard")
    print("="*60 + "\n")
    
    print("Setting up your environment...\n")
    
    create_directories()
    create_config()
    create_targets()
    create_gitignore()
    
    print("\n" + "="*60)
    print("  ✓ Setup Complete!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Run: start.bat")
    print("  2. Authenticate with option 1")
    print("  3. Import targets with option 6")
    print("  4. Start sniping!")
    print()


if __name__ == "__main__":
    main()