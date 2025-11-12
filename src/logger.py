"""
Logging module for Minecraft Username Sniper
"""
import sys
import os
from datetime import datetime
from pathlib import Path


class Logger:
    """
    Simple logger with color support and file output
    """
    
    # ANSI color codes
    COLORS = {
        'RESET': '\033[0m',
        'RED': '\033[91m',
        'GREEN': '\033[92m',
        'YELLOW': '\033[93m',
        'BLUE': '\033[94m',
        'MAGENTA': '\033[95m',
        'CYAN': '\033[96m',
        'WHITE': '\033[97m',
        'GRAY': '\033[90m'
    }
    
    # Log level priorities
    LEVELS = {
        'DEBUG': 0,
        'INFO': 1,
        'SUCCESS': 2,
        'WARNING': 3,
        'ERROR': 4,
        'CRITICAL': 5
    }
    
    def __init__(self, level="INFO", save_to_file=True, log_directory="logs", use_colors=True):
        """
        Initialize logger
        
        Args:
            level: Minimum log level to display (DEBUG, INFO, SUCCESS, WARNING, ERROR, CRITICAL)
            save_to_file: Whether to save logs to file
            log_directory: Directory to save log files
            use_colors: Whether to use colored output (disable on Windows if issues)
        """
        self.min_level = self.LEVELS.get(level.upper(), 1)
        self.save_to_file = save_to_file
        self.log_directory = log_directory
        self.use_colors = use_colors and self._supports_color()
        self.log_file = None
        
        # Create log directory and file if needed
        if self.save_to_file:
            self._init_log_file()
    
    def _supports_color(self):
        """Check if terminal supports color"""
        # Windows 10+ supports ANSI colors
        if os.name == 'nt':
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
                return True
            except:
                return False
        # Unix-like systems usually support color
        return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()
    
    def _init_log_file(self):
        """Initialize log file"""
        try:
            # Create directory if it doesn't exist
            Path(self.log_directory).mkdir(parents=True, exist_ok=True)
            
            # Create log file with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sniper_{timestamp}.log"
            self.log_file = os.path.join(self.log_directory, filename)
            
            # Write header
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write(f"Minecraft Username Sniper Log\n")
                f.write(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("="*70 + "\n\n")
                
        except Exception as e:
            print(f"[!] Could not create log file: {e}")
            self.save_to_file = False
    
    def _format_message(self, level, message, use_color=True):
        """Format log message with timestamp and level"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        
        # Color mapping
        level_colors = {
            'DEBUG': 'GRAY',
            'INFO': 'CYAN',
            'SUCCESS': 'GREEN',
            'WARNING': 'YELLOW',
            'ERROR': 'RED',
            'CRITICAL': 'MAGENTA'
        }
        
        if use_color and self.use_colors:
            color = self.COLORS.get(level_colors.get(level, 'WHITE'), '')
            reset = self.COLORS['RESET']
            return f"[{timestamp}] {color}[{level}]{reset} {message}"
        else:
            return f"[{timestamp}] [{level}] {message}"
    
    def _log(self, level, message):
        """Internal logging method"""
        level_priority = self.LEVELS.get(level, 1)
        
        # Check if we should log this level
        if level_priority < self.min_level:
            return
        
        # Format and print message
        formatted = self._format_message(level, message, use_color=True)
        print(formatted)
        
        # Save to file if enabled
        if self.save_to_file and self.log_file:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    # Write without colors to file
                    plain = self._format_message(level, message, use_color=False)
                    f.write(plain + "\n")
            except Exception as e:
                print(f"[!] Could not write to log file: {e}")
    
    def debug(self, message):
        """Log debug message"""
        self._log('DEBUG', message)
    
    def info(self, message):
        """Log info message"""
        self._log('INFO', message)
    
    def success(self, message):
        """Log success message"""
        self._log('SUCCESS', message)
    
    def warning(self, message):
        """Log warning message"""
        self._log('WARNING', message)
    
    def error(self, message):
        """Log error message"""
        self._log('ERROR', message)
    
    def critical(self, message):
        """Log critical message"""
        self._log('CRITICAL', message)
    
    def log(self, message, level='INFO'):
        """Generic log method"""
        self._log(level.upper(), message)
    
    def separator(self, char='=', length=70):
        """Print a separator line"""
        print(char * length)
        if self.save_to_file and self.log_file:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(char * length + "\n")
            except:
                pass
    
    def header(self, text, char='='):
        """Print a header with text"""
        self.separator(char)
        centered = text.center(70)
        print(centered)
        self.separator(char)
        
        if self.save_to_file and self.log_file:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(centered + "\n")
                    f.write(char * 70 + "\n")
            except:
                pass


class SniperLogger(Logger):
    """
    Extended logger specifically for sniping operations
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.attempt_count = 0
        self.start_time = None
    
    def start_sniping(self, username, drop_time):
        """Log start of sniping"""
        self.start_time = datetime.now()
        self.attempt_count = 0
        
        self.header(f"SNIPING: {username}")
        self.info(f"Target drop time: {drop_time}")
        self.info(f"Started at: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        self.separator()
    
    def attempt(self, attempt_num, total_attempts):
        """Log snipe attempt"""
        self.attempt_count = attempt_num
        if attempt_num % 10 == 0:  # Log every 10th attempt
            self.debug(f"Attempt {attempt_num}/{total_attempts}")
    
    def snipe_result(self, success, username, response=None):
        """Log result of snipe attempt"""
        elapsed = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        
        self.separator()
        
        if success:
            self.success(f"Successfully claimed '{username}'!")
            self.success(f"Total attempts: {self.attempt_count}")
            self.success(f"Time elapsed: {elapsed:.3f} seconds")
        else:
            self.error(f"Failed to claim '{username}'")
            self.error(f"Total attempts: {self.attempt_count}")
            self.error(f"Time elapsed: {elapsed:.3f} seconds")
            
            if response:
                self.debug(f"Response: {response}")
        
        self.separator()
    
    def network_error(self, error, attempt_num):
        """Log network error"""
        self.warning(f"Network error on attempt {attempt_num}: {error}")
    
    def rate_limit(self, retry_after=None):
        """Log rate limiting"""
        if retry_after:
            self.warning(f"Rate limited - retry after {retry_after}s")
        else:
            self.warning("Rate limited")


# Convenience function for quick logging
def get_logger(level="INFO", save_to_file=True):
    """Get a configured logger instance"""
    return Logger(level=level, save_to_file=save_to_file)