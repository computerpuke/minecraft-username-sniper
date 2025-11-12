import sys
import time
import itertools


def loading_animation(message="Loading", duration=3):
    """Show loading animation"""
    spinner = itertools.cycle(['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'])
    end_time = time.time() + duration
    
    while time.time() < end_time:
        sys.stdout.write(f'\r{message} {next(spinner)} ')
        sys.stdout.flush()
        time.sleep(0.1)
    
    sys.stdout.write('\r' + ' ' * (len(message) + 10) + '\r')
    sys.stdout.flush()


def countdown_display(seconds, prefix="Starting in"):
    """Animated countdown"""
    for i in range(seconds, 0, -1):
        sys.stdout.write(f'\r{prefix}: {i}s ')
        sys.stdout.flush()
        time.sleep(1)
    sys.stdout.write('\r' + ' ' * 50 + '\r')
    sys.stdout.flush()