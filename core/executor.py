"""
Code and Command Executor
Sandboxed execution environment for AGI-generated scripts
"""

import subprocess
import sys
import os
from pathlib import Path
from typing import Dict, Optional, Tuple
import time


class Executor:
    """Secure executor for running AGI-generated code and commands"""
    
    def __init__(self, tools_dir: str = "tools", timeout: int = 30):
        self.tools_dir = Path(tools_dir)
        self.timeout = timeout
        self.tools_dir.mkdir(parents=True, exist_ok=True)
    
    def execute_python_script(self, script_path: str) -> Tuple[bool, str, str]:
        """
        Execute a Python script safely
        
        Returns:
            (success, stdout, stderr)
        """
        try:
            # Run in subprocess with timeout
            result = subprocess.run(
                [sys.executable, script_path],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=os.getcwd()
            )
            
            success = result.returncode == 0
            return (success, result.stdout, result.stderr)
            
        except subprocess.TimeoutExpired:
            return (False, "", f"Script execution timed out after {self.timeout} seconds")
        except Exception as e:
            return (False, "", f"Execution error: {str(e)}")
    
    def execute_python_code(self, code: str, save_as: Optional[str] = None) -> Tuple[bool, str, str]:
        """
        Execute Python code string
        
        Args:
            code: Python code to execute
            save_as: Optional filename to save the code (in tools directory)
        
        Returns:
            (success, stdout, stderr)
        """
        # Save code to file
        if save_as:
            script_path = self.tools_dir / save_as
        else:
            # Generate temp name
            timestamp = int(time.time())
            script_path = self.tools_dir / f"temp_{timestamp}.py"
        
        try:
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(code)
            
            # Execute
            success, stdout, stderr = self.execute_python_script(str(script_path))
            
            # Clean up temp files
            if not save_as:
                script_path.unlink()
            
            return (success, stdout, stderr)
            
        except Exception as e:
            return (False, "", f"Failed to save/execute code: {str(e)}")
    
    def execute_command(self, command: str, shell: bool = True) -> Tuple[bool, str, str]:
        """
        Execute a terminal command
        
        Args:
            command: Command to execute
            shell: Whether to use shell execution
        
        Returns:
            (success, stdout, stderr)
        """
        try:
            result = subprocess.run(
                command,
                shell=shell,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            success = result.returncode == 0
            return (success, result.stdout, result.stderr)
            
        except subprocess.TimeoutExpired:
            return (False, "", f"Command timed out after {self.timeout} seconds")
        except Exception as e:
            return (False, "", f"Command execution error: {str(e)}")
    
    def save_tool(self, name: str, code: str) -> str:
        """
        Save a tool to the tools directory
        
        Returns:
            Path to saved tool
        """
        # Sanitize filename
        safe_name = "".join(c for c in name if c.isalnum() or c in ('_', '-'))
        if not safe_name.endswith('.py'):
            safe_name += '.py'
        
        tool_path = self.tools_dir / safe_name
        
        with open(tool_path, 'w', encoding='utf-8') as f:
            f.write(code)
        
        return str(tool_path)
    
    def get_tool_path(self, name: str) -> Optional[str]:
        """Get path to a tool by name"""
        safe_name = "".join(c for c in name if c.isalnum() or c in ('_', '-'))
        if not safe_name.endswith('.py'):
            safe_name += '.py'
        
        tool_path = self.tools_dir / safe_name
        
        if tool_path.exists():
            return str(tool_path)
        return None
    
    def list_tools(self) -> list:
        """List all tools in the tools directory"""
        return [f.name for f in self.tools_dir.glob('*.py')]
