"""
Utility functions for Minecraft Username Sniper
"""
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path


def load_config(filepath="config/config.json"):
    """
    Load configuration from JSON file
    
    Args:
        filepath: Path to config file
        
    Returns:
        Dictionary with configuration
        
    Raises:
        Exception: If config file is invalid or missing
    """
    try:
        with open(filepath, 'r') as f:
            config = json.load(f)
        
        # Validate required fields
        if 'auth' not in config:
            raise ValueError("Missing 'auth' section in config")
        
        if 'client_id' not in config['auth']:
            raise ValueError("Missing 'client_id' in auth config")
        
        return config
        
    except FileNotFoundError:
        raise Exception(f"Config file not found: {filepath}")
    except json.JSONDecodeError as e:
        raise Exception(f"Invalid JSON in config file: {e}")


def load_targets(filepath="config/targets.json"):
    """
    Load target usernames from JSON file
    
    Args:
        filepath: Path to targets file
        
    Returns:
        List of target dictionaries
    """
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        targets = data.get('targets', [])
        
        # Validate each target
        for i, target in enumerate(targets):
            if 'username' not in target:
                print(f"[!] Warning: Target {i+1} missing 'username' field")
            
            if 'drop_time' not in target:
                print(f"[!] Warning: Target {i+1} missing 'drop_time' field")
        
        return targets
        
    except FileNotFoundError:
        print(f"[!] Targets file not found: {filepath}")
        return []
    except json.JSONDecodeError as e:
        print(f"[!] Invalid JSON in targets file: {e}")
        return []


def save_config(config, filepath="config/config.json"):
    """
    Save configuration to JSON file
    
    Args:
        config: Configuration dictionary
        filepath: Path to save config
    """
    try:
        # Create config directory if it doesn't exist
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2)
        
        return True
        
    except Exception as e:
        print(f"[!] Error saving config: {e}")
        return False


def save_targets(targets, filepath="config/targets.json"):
    """
    Save targets to JSON file
    
    Args:
        targets: List of target dictionaries
        filepath: Path to save targets
    """
    try:
        # Create config directory if it doesn't exist
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        data = {"targets": targets}
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        return True
        
    except Exception as e:
        print(f"[!] Error saving targets: {e}")
        return False


def format_countdown(seconds):
    """
    Format seconds into human-readable countdown
    
    Args:
        seconds: Number of seconds
        
    Returns:
        Formatted string like "2h 15m 30s"
    """
    if seconds < 0:
        return "PAST DUE"
    
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    
    parts = []
    
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 or not parts:
        parts.append(f"{secs}s")
    
    return " ".join(parts)


def format_timestamp(timestamp):
    """
    Format Unix timestamp into readable date/time
    
    Args:
        timestamp: Unix timestamp
        
    Returns:
        Formatted string
    """
    dt = datetime.fromtimestamp(timestamp)
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def validate_username(username):
    """
    Validate Minecraft username format
    
    Args:
        username: Username to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not username:
        return False, "Username cannot be empty"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    
    if len(username) > 16:
        return False, "Username cannot be longer than 16 characters"
    
    # Check for valid characters (alphanumeric and underscore only)
    if not all(c.isalnum() or c == '_' for c in username):
        return False, "Username can only contain letters, numbers, and underscores"
    
    return True, None


def parse_drop_time(time_string):
    """
    Parse various time string formats into Unix timestamp
    
    Args:
        time_string: Time in various formats
        
    Returns:
        Unix timestamp (float)
    """
    try:
        # Try ISO format first (YYYY-MM-DDTHH:MM:SS)
        dt = datetime.fromisoformat(time_string.replace('Z', '+00:00'))
        return dt.timestamp()
    except:
        pass
    
    try:
        # Try common formats
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y/%m/%d %H:%M:%S",
            "%d-%m-%Y %H:%M:%S",
            "%m/%d/%Y %H:%M:%S"
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(time_string, fmt)
                return dt.timestamp()
            except:
                continue
        
        raise ValueError("Could not parse time string")
        
    except Exception as e:
        raise ValueError(f"Invalid time format: {e}")


def time_until(target_timestamp):
    """
    Calculate time remaining until target timestamp
    
    Args:
        target_timestamp: Unix timestamp
        
    Returns:
        Seconds remaining (can be negative if past)
    """
    return target_timestamp - time.time()


def create_default_config(filepath="config/config.json"):
    """
    Create default configuration file
    
    Args:
        filepath: Path to create config file
    """
    default_config = {
        "auth": {
            "client_id": "00000000402b5328"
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
    
    return save_config(default_config, filepath)


def create_default_targets(filepath="config/targets.json"):
    """
    Create default targets file
    
    Args:
        filepath: Path to create targets file
    """
    default_targets = {
        "targets": [
            {
                "username": "Example",
                "drop_time": "2025-12-31T23:59:59",
                "priority": 1,
                "enabled": False,
                "notes": "This is an example target - edit or remove this"
            }
        ]
    }
    
    try:
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(default_targets, f, indent=2)
        
        return True
        
    except Exception as e:
        print(f"[!] Error creating default targets: {e}")
        return False


def ensure_directories():
    """Create required directories if they don't exist"""
    directories = [
        "config",
        "logs",
        "data"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)


def get_timestamp():
    """Get current timestamp in ISO format"""
    return datetime.now().isoformat()


def wait_with_countdown(seconds, message="Waiting"):
    """
    Wait with a countdown display
    
    Args:
        seconds: Number of seconds to wait
        message: Message to display
    """
    for remaining in range(seconds, 0, -1):
        print(f"\r{message}: {remaining}s ", end="", flush=True)
        time.sleep(1)
    print("\r" + " " * 50 + "\r", end="", flush=True)


def pretty_print_dict(data, indent=2):
    """
    Pretty print a dictionary
    
    Args:
        data: Dictionary to print
        indent: Indentation level
    """
    print(json.dumps(data, indent=indent))


def file_exists(filepath):
    """Check if file exists"""
    return Path(filepath).exists()


def get_file_age(filepath):
    """
    Get age of file in seconds
    
    Args:
        filepath: Path to file
        
    Returns:
        Age in seconds or None if file doesn't exist
    """
    try:
        path = Path(filepath)
        if path.exists():
            mtime = path.stat().st_mtime
            return time.time() - mtime
        return None
    except:
        return None


def is_valid_uuid(uuid_string):
    """
    Validate UUID format
    
    Args:
        uuid_string: UUID string to validate
        
    Returns:
        True if valid UUID format
    """
    import re
    uuid_pattern = re.compile(
        r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
        re.IGNORECASE
    )
    return bool(uuid_pattern.match(uuid_string))


def sanitize_filename(filename):
    """
    Remove invalid characters from filename
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    import re
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    return filename


def format_file_size(bytes):
    """
    Format bytes into human-readable size
    
    Args:
        bytes: Number of bytes
        
    Returns:
        Formatted string like "1.5 MB"
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes < 1024.0:
            return f"{bytes:.1f} {unit}"
        bytes /= 1024.0
    return f"{bytes:.1f} PB"