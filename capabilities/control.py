"""
Computer Control Capabilities
Full OS control via keyboard, mouse, and window management
"""

import pyautogui
import time
from typing import Tuple, Optional
import subprocess
import os


# Configure PyAutoGUI
pyautogui.PAUSE = 0.1
pyautogui.FAILSAFE = True  # Move mouse to corner to abort


class ComputerControl:
    """Provides computer control capabilities to the AGI"""
    
    def __init__(self):
        self.screen_size = pyautogui.size()
        print(f"✓ Computer control initialized (Screen: {self.screen_size[0]}x{self.screen_size[1]})")
    
    # ===== MOUSE CONTROL =====
    
    def move_mouse(self, x: int, y: int, duration: float = 0.5):
        """Move mouse to position"""
        try:
            pyautogui.moveTo(x, y, duration=duration)
            return True
        except Exception as e:
            print(f"Error moving mouse: {e}")
            return False
    
    def click(self, x: Optional[int] = None, y: Optional[int] = None, button: str = 'left', clicks: int = 1):
        """Click mouse at position or current position"""
        try:
            if x is not None and y is not None:
                pyautogui.click(x, y, button=button, clicks=clicks)
            else:
                pyautogui.click(button=button, clicks=clicks)
            return True
        except Exception as e:
            print(f"Error clicking: {e}")
            return False
    
    def double_click(self, x: Optional[int] = None, y: Optional[int] = None):
        """Double click"""
        return self.click(x, y, clicks=2)
    
    def right_click(self, x: Optional[int] = None, y: Optional[int] = None):
        """Right click"""
        return self.click(x, y, button='right')
    
    def get_mouse_position(self) -> Tuple[int, int]:
        """Get current mouse position"""
        return pyautogui.position()
    
    # ===== KEYBOARD CONTROL =====
    
    def type_text(self, text: str, interval: float = 0.05):
        """Type text with natural delay"""
        try:
            pyautogui.write(text, interval=interval)
            return True
        except Exception as e:
            print(f"Error typing: {e}")
            return False
    
    def press_key(self, key: str):
        """Press a single key"""
        try:
            pyautogui.press(key)
            return True
        except Exception as e:
            print(f"Error pressing key: {e}")
            return False
    
    def hotkey(self, *keys):
        """Press a hotkey combination (e.g., 'ctrl', 'c')"""
        try:
            pyautogui.hotkey(*keys)
            return True
        except Exception as e:
            print(f"Error pressing hotkey: {e}")
            return False
    
    # ===== APPLICATION CONTROL =====
    
    def open_application(self, app_name: str) -> Tuple[bool, str]:
        """
        Open an application.
        Returns (success, message)
        """
        print(f"🖥️  Opening application: {app_name}")
        
        try:
            if os.name == 'nt':  # Windows
                # Try simple launch first
                try:
                    subprocess.Popen(f'start {app_name}', shell=True)
                except Exception as e:
                    return (False, f"Failed to launch '{app_name}': {e}")
                
                # Check verification
                time.sleep(2)
                
                # Naive check - if we have a mapping logic, it should be in the Agent level
                # This capability just tries to execute what it's told
                
                # However, for common windows apps, we might need a basic 'start'
                return (True, f"Launched '{app_name}'")

            else:
                # Linux/Mac
                subprocess.Popen([app_name])
                time.sleep(2)
                return (True, f"Launched '{app_name}'")
                
        except Exception as e:
            return (False, f"Error opening application: {e}")
    
    def search_and_open(self, query: str) -> bool:
        """
        Search and open application using Windows search
        """
        try:
            # Press Windows key
            pyautogui.press('win')
            time.sleep(0.5)
            
            # Type search query
            pyautogui.write(query, interval=0.05)
            time.sleep(0.5)
            
            # Press Enter
            pyautogui.press('enter')
            time.sleep(1)
            
            return True
        except Exception as e:
            print(f"Error in search_and_open: {e}")
            return False
    
    def alt_tab(self, count: int = 1):
        """Switch windows using Alt+Tab"""
        try:
            pyautogui.keyDown('alt')
            for _ in range(count):
                pyautogui.press('tab')
                time.sleep(0.2)
            pyautogui.keyUp('alt')
            return True
        except Exception as e:
            print(f"Error in alt_tab: {e}")
            return False
    
    def close_window(self):
        """Close current window (Alt+F4)"""
        return self.hotkey('alt', 'f4')
    
    # ===== SHORTCUTS =====
    
    def copy(self):
        """Ctrl+C"""
        return self.hotkey('ctrl', 'c')
    
    def paste(self):
        """Ctrl+V"""
        return self.hotkey('ctrl', 'v')
    
    def cut(self):
        """Ctrl+X"""
        return self.hotkey('ctrl', 'x')
    
    def undo(self):
        """Ctrl+Z"""
        return self.hotkey('ctrl', 'z')
    
    def select_all(self):
        """Ctrl+A"""
        return self.hotkey('ctrl', 'a')
    
    def save(self):
        """Ctrl+S"""
        return self.hotkey('ctrl', 's')
    
    # ===== UTILITY =====
    
    def scroll(self, clicks: int):
        """Scroll (positive=up, negative=down)"""
        try:
            pyautogui.scroll(clicks)
            return True
        except Exception as e:
            print(f"Error scrolling: {e}")
            return False
    
    def get_screen_size(self) -> Tuple[int, int]:
        """Get screen resolution"""
        return self.screen_size
