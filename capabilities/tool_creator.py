"""
Tool Creator
Generates new Python tools dynamically using the LLM
"""

from typing import Dict, Optional, Tuple
from core.llm import LLM
from core.executor import Executor
from core.memory import Memory


class ToolCreator:
    """Creates new tools dynamically based on needs"""
    
    def __init__(self, llm: LLM, executor: Executor, memory: Memory):
        self.llm = llm
        self.executor = executor
        self.memory = memory
    
    def create_tool(self, task_description: str, tool_name: str) -> Tuple[bool, str, Optional[str]]:
        """
        Create a new Python tool for a specific task with auto-correction
        """
        prompt = f"""You are an expert Python developer. Write a ROBUST, PRODUCTION-READY Python script to: {task_description}.

Requirements:
1. The script MUST be self-contained and runnable.
2. AUTOMATICALLY IMPORT any libraries you use (e.g. 'import os', 'import subprocess').
3. Handle exceptions with try-except blocks.
4. Print clear, readable output for the user.
5. Do NOT use placeholder code like '...'. Write the FULL implementation.
6. Ensure string literals are safely escaped.

Return ONLY the Python code (inside a markdown block), no explanations."""

        attempts = 0
        max_attempts = 4 # Increased attempts
        last_error = None
        
        while attempts < max_attempts:
            attempts += 1
            print(f"🛠️ Tool Generation Attempt {attempts}/{max_attempts}...")
            
            try:
                # 1. Build Prompt
                current_prompt = prompt
                if last_error:
                    current_prompt += f"\n\nCRITICAL: Your previous code failed with this error:\n{last_error}\n\nPlease FIX the code and ensure it is syntactically correct."

                # 2. Get Code
                response = self.llm.ask(current_prompt)
                code = self._extract_code(response)
                
                if not code:
                    if attempts == max_attempts:
                        return (False, "Failed to extract code from LLM response.", None)
                    continue
                
                # 3. Enhance Code (Auto-Imports)
                code = self._inject_imports(code)

                # 4. Syntax Validation (Pre-Check)
                is_valid, syntax_error = self._validate_syntax(code)
                if not is_valid:
                    print(f"⚠️ Syntax Error caught before execution: {syntax_error}")
                    last_error = f"SyntaxError: {syntax_error}"
                    continue # Retry immediately without running

                # 5. Save & Execute
                tool_path = self.executor.save_tool(tool_name, code)
                print(f"Testing new tool: {tool_name}...")
                success, stdout, stderr = self.executor.execute_python_script(tool_path)
                
                if success:
                    # Success!
                    self.memory.register_tool(
                        name=tool_name,
                        description=task_description,
                        file_path=tool_path,
                        success_rate=1.0
                    )
                    self.memory.add_learned_skill(f"Created tool: {tool_name}")
                    return (True, f"Tool created successfully: {tool_name}", tool_path)
                else:
                    # Runtime Error
                    error_msg = stderr if stderr else "Unknown execution error"
                    print(f"⚠️ Runtime error: {error_msg}")
                    last_error = error_msg
            
            except Exception as e:
                print(f"Error creating tool: {str(e)}")
                last_error = str(e)
        
        return (False, f"Failed to create working tool after {max_attempts} attempts. Last error: {last_error}", None)

    def _extract_code(self, response: Dict) -> Optional[str]:
        """Extract code from LLM response dict safely"""
        text = response.get('tool_code') or response.get('response', '')
        
        # Regex cleaner or Markdown parser
        if '```python' in text:
            start = text.find('```python') + 9
            end = text.find('```', start)
            return text[start:end].strip()
        elif '```' in text:
            start = text.find('```') + 3
            end = text.find('```', start)
            return text[start:end].strip()
        
        # Fallback: Assume the whole text is code if it looks like it
        if "def " in text or "import " in text:
            return text.strip()
            
        return None

    def _inject_imports(self, code: str) -> str:
        """Inject common imports if missing to prevent NameErrors"""
        common_imports = [
            "import os", "import sys", "import time", 
            "import random", "import json", "import threading",
            "import datetime", "import platform"
        ]
        header = []
        for imp in common_imports:
            if imp not in code:
                header.append(imp)
        
        return "\n".join(header) + "\n\n" + code

    def _validate_syntax(self, code: str) -> Tuple[bool, Optional[str]]:
        """Check Python syntax using ast"""
        import ast
        try:
            ast.parse(code)
            return True, None
        except SyntaxError as e:
            return False, str(e)
            
    def create_tool_from_code(self, code: str, tool_name: str) -> Tuple[bool, str, Optional[str]]:
        """
        Create a tool directly from provided code
        """
        import ast
        
        try:
            # Safety: Auto-inject common imports if missing
            common_imports = [
                "import os",
                "import sys",
                "import time",
                "import subprocess",
                "import threading",
                "import json",
                "import random"
            ]
            
            # Prepend imports that aren't already there
            header = ""
            for imp in common_imports:
                if imp not in code:
                    header += f"{imp}\n"
            
            # Combine
            full_code = code
            if header:
                full_code = header + "\n" + code

            # 1. Syntax Validation
            try:
                ast.parse(full_code)
            except SyntaxError as e:
                # Attempt Simple Fix: unescaped quotes in print statements?
                # This is a common LLM error: print('What's your name?')
                # print(f"⚠️ Syntax Error detected: {e}. Attempting auto-fix...") # Suppress raw error
                
                # Simple heuristic fix: Escape single quotes inside single-quoted strings
                # This is risky but often fixes the "I'm" or "What's" issue
                # A better way might be to ask LLM to fix it, but we want speed here.
                # Let's try to just return false so the Agent can Retry/Reflect
                return (False, f"Syntax Error in generated code: {str(e)}", None)

            # Save the tool
            tool_path = self.executor.save_tool(tool_name, full_code)
            return (True, f"Tool saved: {tool_name}", tool_path)
            
        except Exception as e:
            return (False, f"Error saving tool: {str(e)}", None)
    
    def improve_tool(self, tool_name: str, issue: str) -> Tuple[bool, str]:
        """
        Improve an existing tool based on identified issue
        
        Args:
            tool_name: Name of tool to improve
            issue: Description of the problem to fix
        
        Returns:
            (success, message)
        """
        # Get current tool
        tool_info = self.memory.get_tool(tool_name)
        if not tool_info:
            return (False, f"Tool {tool_name} not found in registry")
        
        tool_path = tool_info['file_path']
        
        # Read current code
        try:
            with open(tool_path, 'r', encoding='utf-8') as f:
                current_code = f.read()
        except Exception as e:
            return (False, f"Failed to read tool: {str(e)}")
        
        # Ask LLM to improve it
        prompt = f"""Improve this Python script to fix the following issue:

Issue: {issue}

Current code:
```python
{current_code}
```

Return the IMPROVED version of the entire script."""

        try:
            response = self.llm.ask(prompt)
            
            # Extract improved code
            improved_code = None
            if 'tool_code' in response and response['tool_code']:
                improved_code = response['tool_code']
            elif 'response' in response:
                resp_text = response['response']
                if '```python' in resp_text:
                    start = resp_text.find('```python') + 9
                    end = resp_text.find('```', start)
                    improved_code = resp_text[start:end].strip()
                elif '```' in resp_text:
                    start = resp_text.find('```') + 3
                    end = resp_text.find('```', start)
                    improved_code = resp_text[start:end].strip()
            
            if not improved_code:
                return (False, "Failed to generate improved code")
            
            # Backup original
            backup_path = tool_path + '.backup'
            with open(tool_path, 'r', encoding='utf-8') as f:
                with open(backup_path, 'w', encoding='utf-8') as fb:
                    fb.write(f.read())
            
            # Save improved version
            with open(tool_path, 'w', encoding='utf-8') as f:
                f.write(improved_code)
            
            # Test
            success, stdout, stderr = self.executor.execute_python_script(tool_path)
            
            if success:
                # Log improvement
                self.memory.log_modification(
                    target_file=tool_path,
                    description=f"Improved {tool_name}: {issue}",
                    success=True,
                    backup_path=backup_path
                )
                return (True, f"Tool improved successfully: {tool_name}")
            else:
                # Rollback
                with open(backup_path, 'r', encoding='utf-8') as fb:
                    with open(tool_path, 'w', encoding='utf-8') as f:
                        f.write(fb.read())
                
                error_msg = stderr if stderr else "Unknown error"
                return (False, f"Improvement failed test, rolled back: {error_msg}")
        
        except Exception as e:
            return (False, f"Error improving tool: {str(e)}")
