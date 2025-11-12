#!/usr/bin/env python3
"""
Minecraft Username Sniper v1.0
Professional username sniping tool with NameMC integration
"""
import sys
import json
import time
import getpass
from datetime import datetime
from pathlib import Path
import os
import platform

# Ensure src module is importable
sys.path.insert(0, str(Path(__file__).parent))

from src.auth import MinecraftAuth
from src.sniper import MinecraftSniper
from src.logger import Logger
from src.utils import load_config, load_targets, format_countdown, clear_screen

# Try to import optional dependencies
try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False

try:
    import colorama
    colorama.init()
    HAS_COLORAMA = True
except ImportError:
    HAS_COLORAMA = False


# Login credentials
VALID_USERNAME = "admin"
VALID_PASSWORD = "password"
SESSION_FILE = "session.json"


def set_terminal_size(width=140, height=40):
    """Set terminal window size on startup"""
    try:
        if platform.system() == "Windows":
            # Windows CMD resize
            os.system(f'mode con: cols={width} lines={height}')
        elif platform.system() in ["Linux", "Darwin"]:
            # Unix-like systems
            sys.stdout.write(f"\x1b[8;{height};{width}t")
            sys.stdout.flush()
    except:
        pass


def get_terminal_width():
    """Get current terminal width (dynamic)"""
    try:
        return os.get_terminal_size().columns
    except:
        return 140  # Default fallback


def get_terminal_height():
    """Get current terminal height"""
    try:
        return os.get_terminal_size().lines
    except:
        return 40


def center_text(text):
    """Center text based on current terminal width"""
    width = get_terminal_width()
    text_len = len(text)
    
    # Strip ANSI color codes for accurate length calculation
    import re
    visible_text = re.sub(r'\x1b\[[0-9;]*m', '', text)
    visible_len = len(visible_text)
    
    if visible_len >= width:
        return text
    
    padding = (width - visible_len) // 2
    return ' ' * padding + text


def get_separator(length=None, char='═'):
    """Get a separator that adapts to terminal width"""
    width = get_terminal_width()
    
    if length is None:
        # Use 90% of terminal width
        length = int(width * 0.9)
    else:
        # Use minimum of requested length or 90% of width
        length = min(length, int(width * 0.9))
    
    return char * length


def print_login_banner():
    """Display RED centered login banner"""
    if HAS_COLORAMA:
        from colorama import Fore, Style
        red = Fore.RED
        bright_red = Fore.LIGHTRED_EX
        yellow = Fore.YELLOW
        reset = Style.RESET_ALL
    else:
        red = bright_red = yellow = reset = ""
    
    creeper_lines = [
        "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣠⣤⣴⣶⣶⣾⣿⣿⣿⣿⣿⣿⣷⣶⣶⣦⣤⣄⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣠⣴⣾⣿⡿⠿⠛⠋⠉⠉⠁⠀⢸⣿⣿⡇⠀⠈⠉⠉⠙⠛⠿⢿⣿⣷⣦⣄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣤⣾⣿⠿⠛⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠛⠿⣿⣷⣤⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣾⣿⠟⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠻⣿⣷⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⣠⣾⡿⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⢿⣷⣄⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⣠⣾⣿⠏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣼⣧⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢿⣷⣄⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⣴⣿⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢹⡏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣦⠀⠀⠀⠀⠀",
        "⠀⠀⠀⢀⣾⣿⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⣿⣷⡀⠀⠀⠀",
        "⠀⠀⢀⣾⣿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣸⣇⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⣿⣷⡀⠀⠀",
        "⠀⠀⣾⣿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢹⡏⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⣿⣷⠀⠀",
        "⠀⣸⣿⡏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠸⣿⣧⠀",
        "⢀⣿⡿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣸⣇⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢿⣿⡄",
        "⢸⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢹⡏⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⡇",
        "⣾⣿⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿",
        "⣿⣿⣶⣶⣶⣶⣀⣀⣀⣀⣀⣴⣄⣀⣀⣀⣀⣰⣆⣀⣀⣀⣀⣰⣆⣀⣀⣀⣀⣸⣇⣀⣀⣀⣀⣰⣆⣀⣀⣀⣀⣠⣆⣀⣀⣀⣀⣀⣶⣀⣀⣀⣀⣀⣶⣶⣶⣶⣿⣿",
        "⣿⣿⠿⠿⠿⠿⠉⠉⠉⠉⠉⠻⠋⠉⠉⠉⠉⠹⠏⠉⠉⠉⠉⠹⠏⠉⠉⠉⠉⢹⡏⠉⠉⠉⠉⠹⠏⠉⠉⠉⠉⠹⠏⠉⠉⠉⠉⠉⠿⠉⠉⠉⠉⠉⠿⠿⠿⠿⣿⣿",
        "⢿⣿⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿",
        "⢸⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣸⣇⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⡇",
        "⠘⣿⣷⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢹⡏⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣾⣿⠃",
        "⠀⢹⣿⣇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⣿⡟⠀",
        "⠀⠀⢿⣿⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣸⣇⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣿⡿⠁⠀",
        "⠀⠀⠈⢿⣿⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢹⡏⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣿⡿⠁⠀⠀",
        "⠀⠀⠀⠈⢿⣿⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣿⡿⠁⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠻⣿⣦⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣴⣿⡟⠁⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠙⢿⣷⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⢻⡟⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣾⡿⠋⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⠙⢿⣷⣄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣠⣾⡿⠏⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢿⣿⣦⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣴⣿⡿⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠛⢿⣿⣶⣤⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣤⣶⣿⡿⠟⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⠻⢿⣿⣶⣦⣤⣄⣀⣀⠀⠀⢸⣿⣿⡇⠀⠀⣀⣀⣠⣤⣴⣶⣿⡿⠟⠋⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
        "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠛⠛⠿⠿⠿⣿⣿⣿⣿⣿⣿⣿⣿⠿⠿⠿⠛⠛⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀"
    ]
    
    separator = get_separator(100)
    
    print()
    print(center_text(f"{bright_red}{separator}{reset}"))
    print(center_text(f"{bright_red}MINECRAFT USERNAME SNIPER v1.0{reset}"))
    print(center_text(f"{bright_red}{separator}{reset}"))
    print()
    
    for line in creeper_lines:
        print(center_text(f"{red}{line}{reset}"))
    
    print()
    print(center_text(f"{bright_red}{separator}{reset}"))
    print(center_text(f"{yellow}LOGIN REQUIRED{reset}"))
    print(center_text(f"{bright_red}{separator}{reset}"))
    print()


def save_session():
    """Save login session"""
    session_data = {
        "logged_in": True,
        "timestamp": time.time()
    }
    try:
        with open(SESSION_FILE, 'w') as f:
            json.dump(session_data, f)
    except:
        pass


def load_session():
    """Load saved session"""
    try:
        if os.path.exists(SESSION_FILE):
            with open(SESSION_FILE, 'r') as f:
                session_data = json.load(f)
                return session_data.get('logged_in', False)
    except:
        pass
    return False


def clear_session():
    """Clear saved session"""
    try:
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)
    except:
        pass


def login_animation():
    """Show loading animation after successful login"""
    if HAS_COLORAMA:
        from colorama import Fore, Style
        green = Fore.GREEN
        cyan = Fore.CYAN
        reset = Style.RESET_ALL
    else:
        green = cyan = reset = ""
    
    steps = [
        "Verifying credentials",
        "Initializing system",
        "Loading configuration",
        "Preparing sniper modules",
        "Starting interface"
    ]
    
    import itertools
    spinner = itertools.cycle(['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'])
    
    print()
    
    for step in steps:
        start_time = time.time()
        duration = 0.8
        
        while time.time() - start_time < duration:
            msg = f'{cyan}{step} {next(spinner)}{reset}'
            print(center_text(msg), end='\r')
            sys.stdout.flush()
            time.sleep(0.1)
        
        print(center_text(f'{green}{step} ✓{reset}'))
    
    print()
    time.sleep(0.5)


def login_page():
    """Dedicated login page - completely separate"""
    if HAS_COLORAMA:
        from colorama import Fore, Style
        red = Fore.RED
        green = Fore.GREEN
        yellow = Fore.YELLOW
        reset = Style.RESET_ALL
    else:
        red = green = yellow = reset = ""
    
    # Check for saved session first
    if load_session():
        clear_screen()
        print_login_banner()
        print()
        print(center_text(f"{green}✓ Session found - Auto login{reset}"))
        login_animation()
        return True
    
    # Show fresh login page
    clear_screen()
    print_login_banner()
    
    max_attempts = 3
    attempts = 0
    
    while attempts < max_attempts:
        print(center_text(f"{yellow}Please enter your credentials{reset}"))
        print()
        
        # Get terminal width for input centering
        width = get_terminal_width()
        username_prompt = "Username: "
        password_prompt = "Password: "
        
        # Calculate padding for input
        padding = (width - len(username_prompt) - 20) // 2
        
        # Get username with centered prompt
        print(' ' * padding, end='')
        username = input(f"{yellow}{username_prompt}{reset}").strip()
        
        # Get password with centered prompt (hidden)
        print(' ' * padding, end='')
        sys.stdout.write(f"{yellow}{password_prompt}{reset}")
        sys.stdout.flush()
        password = getpass.getpass('')
        
        if username == VALID_USERNAME and password == VALID_PASSWORD:
            print()
            print(center_text(f"{green}✓ Login successful!{reset}"))
            
            # Save session
            save_session()
            
            # Show loading animation
            login_animation()
            
            return True
        else:
            attempts += 1
            remaining = max_attempts - attempts
            
            print()
            if remaining > 0:
                print(center_text(f"{red}✗ Invalid credentials. {remaining} attempt(s) remaining.{reset}"))
                print()
                time.sleep(1.5)
                
                # Clear and redraw login page for next attempt
                clear_screen()
                print_login_banner()
            else:
                print(center_text(f"{red}✗ Maximum login attempts exceeded.{reset}"))
                print(center_text(f"{red}Access denied.{reset}"))
                print()
                time.sleep(2)
                return False
    
    return False


def print_menu():
    """Display centered RED main menu (NO BANNER)"""
    if HAS_COLORAMA:
        from colorama import Fore, Style
        red = Fore.RED
        bright_red = Fore.LIGHTRED_EX
        reset = Style.RESET_ALL
    else:
        red = bright_red = reset = ""
    
    separator = get_separator(60)
    
    print()
    print(center_text(f"{bright_red}{separator}{reset}"))
    print(center_text(f"{bright_red}MAIN MENU{reset}"))
    print(center_text(f"{bright_red}{separator}{reset}"))
    print()
    print(center_text(f"{red}1. Authenticate with Microsoft{reset}"))
    print(center_text(f"{red}2. Check name availability{reset}"))
    print(center_text(f"{red}3. View targets{reset}"))
    print(center_text(f"{red}4. Start sniping{reset}"))
    print(center_text(f"{red}5. Test authentication{reset}"))
    print(center_text(f"{red}6. Import from NameMC{reset}"))
    print(center_text(f"{red}7. Settings{reset}"))
    print(center_text(f"{red}8. Logout{reset}"))
    print(center_text(f"{red}9. Exit{reset}"))
    print()


def loading_animation(message="Loading", duration=2):
    """Show centered loading animation"""
    import itertools
    spinner = itertools.cycle(['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'])
    end_time = time.time() + duration
    
    while time.time() < end_time:
        msg = f'{message} {next(spinner)} '
        print(center_text(msg), end='\r')
        sys.stdout.flush()
        time.sleep(0.1)
    
    # Clear the line
    width = get_terminal_width()
    print(' ' * width, end='\r')


def check_availability(sniper, logger):
    """Check if a username is available"""
    username = input("\n" + center_text("Enter username to check: ")).strip()
    
    if not username:
        logger.warning("No username provided")
        return
    
    loading_animation(f"Checking '{username}'", 1)
    logger.info(f"Checking availability of '{username}'...")
    
    is_available = sniper.check_name_availability(username)
    
    print()
    if is_available:
        logger.success(f"'{username}' is AVAILABLE!")
    else:
        logger.warning(f"'{username}' is TAKEN or unavailable")
    
    print()
    loading_animation("Checking account status", 1)
    can_change = sniper.can_change_name()
    
    if can_change:
        logger.success("Your account CAN change its name")
    else:
        logger.warning("Your account CANNOT change its name yet")


def view_targets(targets, logger):
    """Display loaded targets"""
    if not targets:
        logger.warning("No targets loaded")
        print(center_text("\nTip: Use option 6 to import targets from NameMC"))
        return
    
    separator = get_separator(80)
    subseparator = get_separator(80, '─')
    
    print(center_text(separator))
    print(center_text("LOADED TARGETS"))
    print(center_text(separator))
    
    enabled = [t for t in targets if t.get('enabled', False)]
    disabled = [t for t in targets if not t.get('enabled', False)]
    
    print(center_text(f"\nEnabled: {len(enabled)} | Disabled: {len(disabled)} | Total: {len(targets)}\n"))
    
    if enabled:
        print(center_text(subseparator))
        print(center_text("ENABLED TARGETS"))
        print(center_text(subseparator))
        for i, target in enumerate(enabled, 1):
            priority = target.get('priority', 0)
            username = target.get('username', 'Unknown')
            drop_time = target.get('drop_time', 'Unknown')
            notes = target.get('notes', '')
            
            print(center_text(f"\n{i}. Priority {priority}"))
            print(center_text(f"Username: {username}"))
            print(center_text(f"Drop time: {drop_time}"))
            
            try:
                drop_dt = datetime.fromisoformat(drop_time.replace('Z', '+00:00'))
                now = datetime.now(drop_dt.tzinfo) if drop_dt.tzinfo else datetime.now()
                delta = (drop_dt - now).total_seconds()
                
                if delta > 0:
                    print(center_text(f"Time until drop: {format_countdown(int(delta))}"))
                else:
                    print(center_text(f"Drop time passed!"))
            except:
                pass
            
            if notes:
                print(center_text(f"Notes: {notes}"))
    
    if disabled:
        print(center_text(f"\n{subseparator}"))
        print(center_text("DISABLED TARGETS"))
        print(center_text(subseparator))
        for i, target in enumerate(disabled, 1):
            username = target.get('username', 'Unknown')
            drop_time = target.get('drop_time', 'Unknown')
            print(center_text(f"\n{i}. {username} - {drop_time}"))
    
    print(center_text(f"\n{separator}"))
    print(center_text("\nEdit config/targets.json to enable/disable targets"))


def start_sniping(sniper, targets, config, logger):
    """Start the sniping process"""
    
    enabled_targets = [t for t in targets if t.get('enabled', False)]
    
    if not enabled_targets:
        logger.error("No enabled targets found!")
        print(center_text("\nEnable targets in config/targets.json or import from NameMC"))
        return
    
    enabled_targets.sort(key=lambda x: x.get('priority', 0), reverse=True)
    
    logger.info(f"Found {len(enabled_targets)} enabled target(s)")
    
    target = enabled_targets[0]
    username = target['username']
    drop_time_str = target['drop_time']
    priority = target.get('priority', 0)
    
    try:
        drop_time = datetime.fromisoformat(drop_time_str.replace('Z', '+00:00'))
        drop_timestamp = drop_time.timestamp()
    except Exception as e:
        logger.error(f"Invalid drop time format: {e}")
        logger.info("Expected format: YYYY-MM-DDTHH:MM:SS")
        return
    
    current_time = time.time()
    if drop_timestamp <= current_time:
        logger.error("Drop time is in the past!")
        return
    
    time_until = drop_timestamp - current_time
    
    separator = get_separator(70, '=')
    
    print(center_text(f"\n{separator}"))
    print(center_text("TARGET INFORMATION"))
    print(center_text(separator))
    print(center_text(f"\nUsername: {username}"))
    print(center_text(f"Priority: {priority}/10"))
    print(center_text(f"Drop time: {drop_time.strftime('%Y-%m-%d %H:%M:%S')}"))
    print(center_text(f"Time until drop: {format_countdown(int(time_until))}"))
    print(center_text(f"\nStrategy:"))
    print(center_text(f"Early start: {config['sniper']['early_offset_seconds']}s before drop"))
    print(center_text(f"Max attempts: {config['sniper']['max_attempts']}"))
    print(center_text(f"Delay: {config['sniper']['attempt_delay_ms']}ms"))
    print(center_text(f"Threads: {config['sniper']['thread_count']}"))
    print(center_text(f"\n{separator}\n"))
    
    confirm = input(center_text("Start sniping? (yes/no): ")).strip().lower()
    
    if confirm not in ['yes', 'y']:
        logger.info("Sniping cancelled")
        return
    
    if time_until > 10:
        print(center_text(f"\nWaiting until {config['sniper']['early_offset_seconds']}s before drop..."))
        print(center_text("Press Ctrl+C to cancel\n"))
    
    use_async = True
    
    try:
        logger.info("Starting sniper...")
        success = sniper.snipe(username, drop_timestamp, use_async=use_async)
        
        print()
        if success:
            logger.success(f"Successfully claimed '{username}'!")
            print(center_text("\nCONGRATULATIONS!\n"))
        else:
            logger.error(f"Failed to claim '{username}'")
            print(center_text("\nTips:"))
            print(center_text("Try increasing thread_count in config"))
            print(center_text("Reduce attempt_delay_ms for faster requests"))
            
    except KeyboardInterrupt:
        print(center_text("\n\nSniping cancelled by user"))
        logger.warning("Sniping interrupted")


def test_authentication(auth, logger):
    """Test if current authentication is valid"""
    logger.info("Testing authentication...")
    loading_animation("Checking token", 1)
    
    try:
        token = auth.load_token("token.json")
        
        if token:
            logger.success("Existing token is valid!")
            
            from src.sniper import MinecraftSniper
            temp_sniper = MinecraftSniper(token, {"network": {"timeout": 5}})
            
            loading_animation("Testing Minecraft API", 1)
            
            if temp_sniper.can_change_name():
                logger.success("Token works with Minecraft API!")
                logger.success("Account can change name!")
            else:
                logger.success("Token works but account can't change name yet")
                print(center_text("\nYou may need to wait 30 days after last name change"))
        else:
            logger.warning("No valid token found - authentication required")
            print(center_text("\nUse option 1 to authenticate"))
            
    except Exception as e:
        logger.error(f"Authentication test failed: {e}")


def import_from_namemc(logger):
    """Import targets from NameMC"""
    try:
        from src.namemc_scraper import NameMCScraper
    except ImportError:
        logger.error("NameMC scraper not available")
        logger.info("Install dependencies: pip install beautifulsoup4 lxml")
        return
    
    logger.info("Starting NameMC import...")
    
    separator = get_separator(70)
    
    print(center_text(f"\n{separator}"))
    print(center_text("NAMEMC TARGET IMPORTER"))
    print(center_text(separator))
    
    scraper = NameMCScraper()
    
    print(center_text("\nSearch options:"))
    print(center_text("1. Short names (3-4 characters)"))
    print(center_text("2. Custom search query"))
    print(center_text("3. All upcoming drops"))
    
    search_choice = input("\n" + center_text("Select option (1-3): ")).strip()
    
    query = ""
    if search_choice == "1":
        query = "zzz"
        logger.info("Searching for short names...")
    elif search_choice == "2":
        query = input(center_text("Enter search query: ")).strip()
        logger.info(f"Searching for '{query}'...")
    else:
        logger.info("Searching all upcoming drops...")
    
    pages_input = input("\n" + center_text("How many pages to scan? (1-10, default=3): ")).strip()
    max_pages = int(pages_input) if pages_input.isdigit() and 1 <= int(pages_input) <= 10 else 3
    
    print()
    logger.info(f"Scanning {max_pages} page(s) from NameMC...")
    loading_animation("Fetching data from NameMC", 2)
    
    usernames = scraper.get_upcoming_drops(max_pages=max_pages, query=query)
    
    if not usernames:
        logger.warning("No usernames found")
        return
    
    logger.success(f"Found {len(usernames)} total usernames")
    
    print(center_text("\nFilters (press Enter for defaults):"))
    
    min_len_input = input(center_text("Min length (3-16, default=3): ")).strip()
    min_len = int(min_len_input) if min_len_input.isdigit() else 3
    
    max_len_input = input(center_text("Max length (3-16, default=16): ")).strip()
    max_len = int(max_len_input) if max_len_input.isdigit() else 16
    
    hours_input = input(center_text("Only drops within X hours (0=all, default=168): ")).strip()
    hours = int(hours_input) if hours_input.isdigit() else 168
    
    min_searches_input = input(center_text("Min searches/popularity (default=0): ")).strip()
    min_searches = int(min_searches_input) if min_searches_input.isdigit() else 0
    
    print()
    loading_animation("Applying filters", 1)
    
    usernames = scraper.filter_by_criteria(
        usernames,
        min_length=min_len,
        max_length=max_len,
        hours_ahead=hours,
        min_searches=min_searches
    )
    
    logger.info(f"{len(usernames)} username(s) after filtering")
    
    if not usernames:
        logger.warning("No usernames match your criteria")
        return
    
    usernames = scraper.assign_priorities(usernames)
    
    preview_count = min(10, len(usernames))
    
    table_separator = get_separator(95)
    table_subsep = get_separator(95, '─')
    
    print(center_text(f"\n{table_separator}"))
    print(center_text(f"TOP {preview_count} TARGETS"))
    print(center_text(table_separator))
    
    header = f"{'Name':<20} {'Drop Time':<25} {'Priority':<12} {'Len':<6} {'Searches'}"
    print(center_text(header))
    print(center_text(table_subsep))
    
    for user in usernames[:preview_count]:
        drop_time = datetime.fromisoformat(user['drop_time']).strftime('%Y-%m-%d %H:%M:%S')
        row = f"{user['username']:<20} {drop_time:<25} {user['priority']:<12} {user['length']:<6} {user['searches']}"
        print(center_text(row))
    
    if len(usernames) > preview_count:
        print(center_text(f"\n... and {len(usernames) - preview_count} more"))
    
    print(center_text(table_separator))
    
    print()
    confirm = input(center_text("Export to targets.json? (yes/no): ")).strip().lower()
    
    if confirm not in ['yes', 'y']:
        logger.info("Export cancelled")
        return
    
    enable_input = input(center_text("Enable all imported targets? (yes/no, default=no): ")).strip().lower()
    enabled = enable_input in ['yes', 'y']
    
    try:
        loading_animation("Exporting targets", 1)
        
        count = scraper.export_to_targets(
            usernames,
            filepath="config/targets.json",
            merge=True,
            enabled=enabled
        )
        
        print()
        logger.success(f"Successfully imported {count} new target(s)!")
        
        if not enabled:
            logger.info("Targets imported as disabled - edit targets.json to enable them")
        
    except Exception as e:
        logger.error(f"Failed to export targets: {e}")


def settings_menu(config, logger):
    """Settings configuration menu"""
    while True:
        clear_screen()
        
        separator = get_separator(60)
        subsep = get_separator(60, '─')
        
        print()
        print(center_text(separator))
        print(center_text("SETTINGS"))
        print(center_text(separator))
        
        print(center_text("\nCurrent Configuration:"))
        print(center_text(f"\nSniper Settings:"))
        print(center_text(f"Early start offset: {config['sniper']['early_offset_seconds']}s"))
        print(center_text(f"Max attempts: {config['sniper']['max_attempts']}"))
        print(center_text(f"Delay: {config['sniper']['attempt_delay_ms']}ms"))
        print(center_text(f"Thread count: {config['sniper']['thread_count']}"))
        
        print(center_text(f"\nNetwork Settings:"))
        print(center_text(f"Timeout: {config['network']['timeout']}s"))
        
        print(center_text(f"\nLogging:"))
        print(center_text(f"Level: {config['logging']['level']}"))
        
        print(center_text(f"\n{subsep}"))
        print(center_text("\nOptions:"))
        print(center_text("1. Change early offset"))
        print(center_text("2. Change max attempts"))
        print(center_text("3. Change delay"))
        print(center_text("4. Change thread count"))
        print(center_text("5. Change timeout"))
        print(center_text("6. Save configuration"))
        print(center_text("7. Back to main menu"))
        
        choice = input("\n" + center_text("Select option: ")).strip()
        
        if choice == "1":
            try:
                val = int(input(center_text("Enter early offset (1-60): ")))
                if 1 <= val <= 60:
                    config['sniper']['early_offset_seconds'] = val
                    logger.success(f"Set early offset to {val}s")
            except ValueError:
                logger.error("Invalid number")
        
        elif choice == "2":
            try:
                val = int(input(center_text("Enter max attempts (10-1000): ")))
                if 10 <= val <= 1000:
                    config['sniper']['max_attempts'] = val
                    logger.success(f"Set max attempts to {val}")
            except ValueError:
                logger.error("Invalid number")
        
        elif choice == "3":
            try:
                val = int(input(center_text("Enter delay in ms (1-1000): ")))
                if 1 <= val <= 1000:
                    config['sniper']['attempt_delay_ms'] = val
                    logger.success(f"Set delay to {val}ms")
            except ValueError:
                logger.error("Invalid number")
        
        elif choice == "4":
            try:
                val = int(input(center_text("Enter thread count (1-20): ")))
                if 1 <= val <= 20:
                    config['sniper']['thread_count'] = val
                    logger.success(f"Set thread count to {val}")
            except ValueError:
                logger.error("Invalid number")
        
        elif choice == "5":
            try:
                val = int(input(center_text("Enter timeout (1-30): ")))
                if 1 <= val <= 30:
                    config['network']['timeout'] = val
                    logger.success(f"Set timeout to {val}s")
            except ValueError:
                logger.error("Invalid number")
        
        elif choice == "6":
            try:
                with open("config/config.json", 'w') as f:
                    json.dump(config, f, indent=2)
                logger.success("Configuration saved!")
                time.sleep(1)
            except Exception as e:
                logger.error(f"Failed to save: {e}")
        
        elif choice == "7":
            break
        
        if choice != "7":
            input("\n" + center_text("Press Enter to continue..."))


def main():
    """Main program loop"""
    
    # Set larger terminal window on startup
    set_terminal_size(140, 40)
    
    # LOGIN PAGE - Completely separate and isolated
    if not login_page():
        return
    
    # Clear everything and start fresh with main menu
    clear_screen()
    
    logger = Logger(level="INFO", save_to_file=True)
    
    config = None
    targets = []
    auth = None
    token = None
    sniper = None
    
    while True:
        print_menu()
        choice = input(center_text("Select option: ")).strip()
        
        if choice == "1":
            if config is None:
                try:
                    config = load_config("config/config.json")
                    logger.success("Configuration loaded")
                except Exception as e:
                    logger.error(f"Failed to load config: {e}")
                    logger.info("Run setup.bat or create config/config.json")
                    input("\n" + center_text("Press Enter to continue..."))
                    clear_screen()
                    continue
            
            if auth is None:
                auth = MinecraftAuth(
                    client_id=config['auth']['client_id'],
                    redirect_uri=config['auth'].get('redirect_uri')
                )
            
            logger.info("Starting authentication...")
            print()
            try:
                token = auth.full_authenticate()
                auth.save_token("token.json")
                
                sniper = MinecraftSniper(token, config, logger)
                logger.success("Ready to snipe!")
                
            except Exception as e:
                logger.error(f"Authentication failed: {e}")
        
        elif choice == "2":
            if config is None:
                config = load_config("config/config.json")
                logger.success("Configuration loaded")
            
            if auth is None:
                auth = MinecraftAuth(
                    client_id=config['auth']['client_id'],
                    redirect_uri=config['auth'].get('redirect_uri')
                )
            
            if token is None:
                token = auth.load_token("token.json")
            
            if not token:
                logger.error("Please authenticate first (option 1)")
                input("\n" + center_text("Press Enter to continue..."))
                clear_screen()
                continue
            
            if not sniper:
                sniper = MinecraftSniper(token, config, logger)
            
            check_availability(sniper, logger)
        
        elif choice == "3":
            try:
                targets = load_targets("config/targets.json")
                logger.success(f"Loaded {len(targets)} target(s)")
                view_targets(targets, logger)
            except Exception as e:
                logger.error(f"Failed to load targets: {e}")
        
        elif choice == "4":
            if config is None:
                config = load_config("config/config.json")
                logger.success("Configuration loaded")
            
            if auth is None:
                auth = MinecraftAuth(
                    client_id=config['auth']['client_id'],
                    redirect_uri=config['auth'].get('redirect_uri')
                )
            
            if token is None:
                token = auth.load_token("token.json")
            
            if not token:
                logger.error("Please authenticate first (option 1)")
                input("\n" + center_text("Press Enter to continue..."))
                clear_screen()
                continue
            
            if not sniper:
                sniper = MinecraftSniper(token, config, logger)
            
            try:
                targets = load_targets("config/targets.json")
                logger.success(f"Loaded {len(targets)} target(s)")
                start_sniping(sniper, targets, config, logger)
            except Exception as e:
                logger.error(f"Failed to load targets: {e}")
        
        elif choice == "5":
            if auth is None:
                config = load_config("config/config.json")
                auth = MinecraftAuth(
                    client_id=config['auth']['client_id'],
                    redirect_uri=config['auth'].get('redirect_uri')
                )
            
            test_authentication(auth, logger)
        
        elif choice == "6":
            try:
                import_from_namemc(logger)
                
                targets = load_targets("config/targets.json")
                logger.info(f"Total targets now: {len(targets)}")
                
            except ImportError:
                logger.error("NameMC scraper not available")
                logger.info("Install: pip install beautifulsoup4 lxml")
            except Exception as e:
                logger.error(f"Import failed: {e}")
        
        elif choice == "7":
            if config is None:
                try:
                    config = load_config("config/config.json")
                    logger.success("Configuration loaded")
                except Exception as e:
                    logger.error(f"Failed to load config: {e}")
                    input("\n" + center_text("Press Enter to continue..."))
                    clear_screen()
                    continue
            
            settings_menu(config, logger)
        
        elif choice == "8":
            # Logout - clear session and return to login page
            if HAS_COLORAMA:
                from colorama import Fore, Style
                yellow = Fore.YELLOW
                green = Fore.GREEN
                reset = Style.RESET_ALL
            else:
                yellow = green = reset = ""
            
            confirm = input("\n" + center_text(f"{yellow}Are you sure you want to logout? (yes/no): {reset}")).strip().lower()
            if confirm in ['yes', 'y']:
                clear_session()
                logger.info("Logging out...")
                print()
                print(center_text(f"{green}Logged out successfully{reset}"))
                time.sleep(1)
                
                # Return to login page
                main()
                return
        
        elif choice == "9":
            # Exit
            logger.info("Exiting...")
            print(center_text("\nThank you for using MC Sniper!\n"))
            break
        
        else:
            logger.warning("Invalid option")
        
        input("\n" + center_text("Press Enter to continue..."))
        clear_screen()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(center_text("\n\nInterrupted by user"))
        print(center_text("Goodbye!\n"))
        sys.exit(0)
    except Exception as e:
        print(center_text(f"\nFatal error: {e}"))
        import traceback
        traceback.print_exc()
        input(center_text("\nPress Enter to exit..."))
        sys.exit(1)