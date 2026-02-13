"""
Vision Capabilities
Screenshot capture and visual verification
"""

import mss
import mss.tools
from PIL import Image
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple


class Vision:
    """Provides vision capabilities to the AGI"""
    
    def __init__(self, screenshots_dir: str = "screenshots"):
        self.screenshots_dir = Path(screenshots_dir)
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        self.sct = mss.mss()
        print(f"✓ Vision system initialized")
    
    def capture_screen(self, save: bool = True, filename: Optional[str] = None) -> Optional[Image.Image]:
        """
        Capture full screen
        
        Args:
            save: Whether to save the screenshot
            filename: Optional filename (auto-generated if None)
        
        Returns:
            PIL Image object
        """
        try:
            # Capture primary monitor
            screenshot = self.sct.grab(self.sct.monitors[1])
            
            # Convert to PIL Image
            img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
            
            if save:
                if not filename:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"screenshot_{timestamp}.png"
                
                save_path = self.screenshots_dir / filename
                img.save(save_path)
                print(f"Screenshot saved: {save_path}")
            
            return img
            
        except Exception as e:
            print(f"Error capturing screen: {e}")
            return None
    
    def capture_region(self, x: int, y: int, width: int, height: int, save: bool = False) -> Optional[Image.Image]:
        """
        Capture specific region of screen
        
        Args:
            x, y: Top-left coordinates
            width, height: Region dimensions
            save: Whether to save
        
        Returns:
            PIL Image object
        """
        try:
            monitor = {
                "top": y,
                "left": x,
                "width": width,
                "height": height
            }
            
            screenshot = self.sct.grab(monitor)
            img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
            
            if save:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"region_{timestamp}.png"
                save_path = self.screenshots_dir / filename
                img.save(save_path)
                print(f"Region screenshot saved: {save_path}")
            
            return img
            
        except Exception as e:
            print(f"Error capturing region: {e}")
            return None
    
    def get_latest_screenshot(self) -> Optional[str]:
        """Get path to most recent screenshot"""
        try:
            screenshots = sorted(self.screenshots_dir.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
            if screenshots:
                return str(screenshots[0])
            return None
        except Exception as e:
            print(f"Error getting latest screenshot: {e}")
            return None
    
    def compare_images(self, img1_path: str, img2_path: str) -> float:
        """
        Compare two images and return similarity score (0-1)
        Simple pixel-based comparison
        """
        try:
            img1 = Image.open(img1_path).resize((100, 100))
            img2 = Image.open(img2_path).resize((100, 100))
            
            # Convert to RGB
            img1 = img1.convert('RGB')
            img2 = img2.convert('RGB')
            
            # Simple pixel difference
            pixels1 = list(img1.getdata())
            pixels2 = list(img2.getdata())
            
            differences = sum(abs(p1[i] - p2[i]) for p1, p2 in zip(pixels1, pixels2) for i in range(3))
            max_differences = 255 * 3 * len(pixels1)
            
            similarity = 1 - (differences / max_differences)
            return similarity
            
        except Exception as e:
            print(f"Error comparing images: {e}")
            return 0.0
