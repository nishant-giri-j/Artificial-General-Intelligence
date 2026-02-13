"""
File System Capabilities
Robust file search and management
"""

import os
import subprocess
from typing import List, Dict, Optional
from pathlib import Path
import platform

class FileSystem:
    """Provides file system capabilities to the AGI"""
    
    def __init__(self):
        self.os_type = platform.system()
        print(f"✓ File system capabilities initialized ({self.os_type})")
        
    def search_file(self, filename: str, search_path: str = "C:\\") -> List[str]:
        """
        Search for a file in the entire system or specific path
        Uses native OS commands for speed
        """
        print(f"🔍 Searching for '{filename}' in {search_path}...")
        results = []
        
        try:
            if self.os_type == "Windows":
                # Use 'where /r' command for recursive search
                # This is much faster than os.walk
                cmd = f'where /r "{search_path}" "{filename}"'
                
                # Run command, suppressing stderr
                process = subprocess.Popen(
                    cmd, 
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.PIPE,
                    shell=True,
                    text=True
                )
                
                stdout, stderr = process.communicate()
                
                if stdout:
                    results = stdout.strip().split('\n')
            
            else: # Linux/Mac
                # Use find command
                cmd = ['find', search_path, '-name', filename]
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                stdout, stderr = process.communicate()
                
                if stdout:
                    results = stdout.strip().split('\n')
                    
            # Filter results (remove duplicates, normalize paths)
            results = [os.path.abspath(p) for p in results if p.strip()]
            
            if len(results) > 10:
                print(f"  Found {len(results)} matches, returning top 10")
                return results[:10]
            elif results:
                print(f"  Found {len(results)} matches")
                return results
            else:
                print("  No matches found")
                return []
                
        except Exception as e:
            print(f"Error searching for file: {e}")
            return []

    def open_file(self, path: str, application: Optional[str] = None) -> bool:
        """
        Open a file, OR launch an application if path is an app name.
        """
        import shutil
        
        try:
            # 1. Check if 'path' is actually a command/app (e.g. "notepad", "calc")
            if not application and not os.path.exists(path) and "." not in path:
                # Check PATH for executable
                app_path = shutil.which(path)
                if app_path:
                     print(f"🚀 Launching application: {path}...")
                     subprocess.Popen(path, shell=True)
                     return True
                
                # Check common Windows apps manually if not in PATH
                if self.os_type == "Windows":
                    common_apps = {
                        "notepad": "notepad.exe",
                        "calc": "calc.exe",
                        "calculator": "calc.exe",
                        "paint": "mspaint.exe",
                        "cmd": "start cmd.exe",
                        "explorer": "explorer.exe",
                        "chrome": "start chrome"
                    }
                    if path.lower() in common_apps:
                        print(f"🚀 Launching application: {path}...")
                        subprocess.Popen(common_apps[path.lower()], shell=True)
                        return True

            # 2. Open file normally
            if application:
                print(f"📂 Opening '{path}' with '{application}'...")
                if self.os_type == "Windows":
                    # Use start command with specific app
                    # format: start "title" "app" "file"
                    cmd = f'start "" "{application}" "{path}"'
                    subprocess.Popen(cmd, shell=True)
                else:
                    subprocess.Popen([application, path])
            else:
                print(f"📂 Opening '{path}' (default app)...")
                if self.os_type == "Windows":
                    os.startfile(path)
                else:
                    if platform.system() == "Darwin":  # macOS
                        subprocess.Popen(['open', path])
                    else:  # Linux
                        subprocess.Popen(['xdg-open', path])
            return True
        except Exception as e:
            print(f"Error opening file/app: {e}")
            return False

    def get_file_info(self, path: str) -> Dict:
        """Get detailed info about a file"""
        try:
            p = Path(path)
            if not p.exists():
                return {"error": "File not found"}
                
            stats = p.stat()
            return {
                "name": p.name,
                "path": str(p.absolute()),
                "size_bytes": stats.st_size,
                "modified": stats.st_mtime,
                "is_dir": p.is_dir(),
                "extension": p.suffix
            }
        except Exception as e:
            return {"error": str(e)}

    def list_dir(self, path: str) -> List[str]:
        """List contents of a directory"""
        try:
            return os.listdir(path)
        except Exception as e:
            print(f"Error listing directory: {e}")
            return []

    def delete_file(self, path: str) -> bool:
        """Delete a file securely"""
        try:
            p = Path(path)
            if not p.exists():
                print(f"❌ File not found: {path}")
                return False
            
            # TODO: Implement recycle bin logic for safety
            os.remove(path)
            print(f"🗑️  Deleted: {path}")
            return True
        except Exception as e:
            print(f"❌ Error deleting file: {e}")
            return False

    def rename_file(self, old_path: str, new_name: str) -> bool:
        """Rename a file"""
        try:
            old_p = Path(old_path)
            if not old_p.exists():
                print(f"❌ File not found: {old_path}")
                return False
            
            new_p = old_p.parent / new_name
            os.rename(old_p, new_p)
            print(f"🏷️  Renamed: {old_p.name} -> {new_name}")
            return True
        except Exception as e:
            print(f"❌ Error renaming file: {e}")
            return False

    def write_to_file(self, path: str, content: str) -> bool:
        """Write content to a file (overwrites!)"""
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"💾 Written to: {path}")
            return True
        except Exception as e:
            print(f"❌ Error writing to file: {e}")
            return False
