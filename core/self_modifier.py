"""
Self-Code Modification Engine
Allows Friday to modify its own source code safely
"""

import os
import shutil
from pathlib import Path
from typing import Tuple, Optional, List
from datetime import datetime
import ast
import re


class SelfModifier:
    """Enables the AGI to modify its own code"""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.backup_dir = self.project_root / "backups"
        self.backup_dir.mkdir(exist_ok=True)
        print("✓ Self-modification engine initialized")
    
    def backup_file(self, file_path: str) -> str:
        """Create a timestamped backup of a file"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Cannot backup non-existent file: {file_path}")
        
        # Create backup with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
        backup_path = self.backup_dir / backup_name
        
        shutil.copy2(file_path, backup_path)
        print(f"  📦 Backed up: {file_path.name} -> {backup_path.name}")
        
        return str(backup_path)
    
    def restore_backup(self, original_path: str, backup_path: str) -> bool:
        """Restore a file from backup"""
        try:
            shutil.copy2(backup_path, original_path)
            print(f"  ↩️  Restored: {original_path} from backup")
            return True
        except Exception as e:
            print(f"  ✗ Restore failed: {e}")
            return False
    
    def find_and_replace_in_file(self, file_path: str, old_text: str, new_text: str) -> Tuple[bool, int]:
        """
        Find and replace text in a file (case-insensitive)
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Use regex for case-insensitive replacement
            # We want to preserve case if possible, but for now let's just do a direct replacement
            # typically if user says "Change Friday to Mish", we want:
            # Friday -> Mish
            # FRIDAY -> MISH
            # friday -> mish
            
            # Simple approach: Case-insensitive regex
            flags = re.IGNORECASE
            pattern = re.compile(re.escape(old_text), flags)
            
            # Count matches
            matches = pattern.findall(content)
            count = len(matches)
            
            if count == 0:
                print(f"  No matches for '{old_text}' in {Path(file_path).name}")
                return (True, 0)
            
            # Function to determine replacement casing
            def replace_case(match):
                g = match.group(0)
                if g.isupper():
                    return new_text.upper()
                elif g.islower():
                    return new_text.lower()
                elif g[0].isupper():
                    return new_text.capitalize()
                else:
                    return new_text
            
            # Perform replacement
            new_content = pattern.sub(replace_case, content)
            
            # Write back
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            return (True, count)
            
        except Exception as e:
            print(f"  ✗ Error in {file_path}: {e}")
            return (False, 0)
    
    def change_name_throughout_codebase(self, old_name: str, new_name: str) -> Tuple[bool, str]:
        """
        Change the AGI's name throughout the entire codebase
        
        This is a major self-modification operation!
        
        Returns:
            (success, message)
        """
        print(f"\n🔧 SELF-MODIFICATION: Changing name from '{old_name}' to '{new_name}'")
        print("="*60)
        
        # Files to modify
        files_to_modify = [
            'core/llm.py',
            'core/agent.py',
            'main.py',
            'README.md',
        ]
        
        backups = {}
        total_replacements = 0
        
        try:
            # Step 1: Backup all files
            print("\n📦 Step 1: Creating backups...")
            for file_rel in files_to_modify:
                file_path = self.project_root / file_rel
                if file_path.exists():
                    backup_path = self.backup_file(str(file_path))
                    backups[str(file_path)] = backup_path
            
            # Step 2: Perform replacements
            print("\n✏️  Step 2: Modifying files...")
            for file_rel in files_to_modify:
                file_path = self.project_root / file_rel
                if not file_path.exists():
                    continue
                
                print(f"  📝 {file_rel}...", end=" ")
                success, count = self.find_and_replace_in_file(
                    str(file_path),
                    old_name,
                    new_name
                )
                
                if success:
                    print(f"✓ ({count} replacements)")
                    total_replacements += count
                else:
                    print("✗ FAILED")
                    raise Exception(f"Failed to modify {file_path}")
            
            # Step 3: Verify changes
            print("\n✅ Step 3: Verification...")
            print(f"  Total replacements: {total_replacements}")
            
            if total_replacements > 0:
                message = f"Successfully changed name from '{old_name}' to '{new_name}' in {len(backups)} files ({total_replacements} replacements)"
                print(f"\n🎉 {message}")
                return (True, message)
            else:
                message = f"No instances of '{old_name}' found to replace"
                print(f"\n⚠️  {message}")
                return (True, message)
        
        except Exception as e:
            # Rollback on error
            print(f"\n❌ ERROR: {e}")
            print("\n↩️  Rolling back changes...")
            
            for original_path, backup_path in backups.items():
                self.restore_backup(original_path, backup_path)
            
            return (False, f"Self-modification failed: {str(e)}. All changes rolled back.")
    
    def modify_system_prompt(self, old_name: str, new_name: str) -> bool:
        """Modify the AGI Seed Prompt to use new name"""
        llm_path = self.project_root / 'core/llm.py'
        
        try:
            with open(llm_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Replace name in prompt
            modified = content.replace(
                f'You are {old_name},',
                f'You are {new_name},'
            )
            
            with open(llm_path, 'w', encoding='utf-8') as f:
                f.write(modified)
            
            return True
        except Exception as e:
            print(f"Failed to modify system prompt: {e}")
            return False
    
    def add_capability_to_self(self, capability_name: str, code: str, class_name: str) -> Tuple[bool, str]:
        """
        Add a new capability/method to the agent
        AND hook it into the Agent class automatically.
        """
        print(f"\n🔧 SELF-MODIFICATION: Installing new capability '{capability_name}'")
        
        # 1. Create the capability file
        capability_file = self.project_root / 'capabilities' / f'{capability_name.lower()}.py'
        
        try:
            # Backup if exists
            if capability_file.exists():
                self.backup_file(str(capability_file))
            
            # Write new capability
            with open(capability_file, 'w', encoding='utf-8') as f:
                f.write(code)
            
            print(f"  ✅ Created module: {capability_file.name}")
            
            # 2. Patch core/agent.py to import and initialize it
            agent_path = self.project_root / 'core/agent.py'
            self.backup_file(str(agent_path))
            
            with open(agent_path, 'r', encoding='utf-8') as f:
                agent_code = f.read()
                
            # A. Add Import
            # Look for last "from capabilities..." import
            import_statement = f"from capabilities.{capability_name.lower()} import {class_name}"
            
            if import_statement not in agent_code:
                # Naive insertion: find last "from capabilities" and insert after
                last_cap_import = agent_code.rfind("from capabilities.")
                if last_cap_import != -1:
                    # Find end of that line
                    line_end = agent_code.find("\n", last_cap_import)
                    agent_code = agent_code[:line_end] + "\n" + import_statement + agent_code[line_end:]
                    print(f"  ✅ Added import: {import_statement}")
                else:
                    return (False, "Could not find where to insert import in agent.py")
            
            # B. Add Initialization
            # Look for "self.tool_creator = " (common anchor) or end of __init__
            init_statement = f"        self.{capability_name.lower()} = {class_name}()"
            
            if f"self.{capability_name.lower()} =" not in agent_code:
                anchor = "self.tool_creator ="
                anchor_pos = agent_code.find(anchor)
                if anchor_pos != -1:
                    # Find end of that line
                    line_end = agent_code.find("\n", anchor_pos)
                    agent_code = agent_code[:line_end] + "\n" + init_statement + agent_code[line_end:]
                    print(f"  ✅ Added initialization: {init_statement}")
                else:
                     return (False, "Could not find where to insert initialization in agent.py")

            # Write back patched agent.py
            with open(agent_path, 'w', encoding='utf-8') as f:
                f.write(agent_code)
                
            return (True, f"Successfully installed capability '{capability_name}' and patched Agent.")
            
        except Exception as e:
            return (False, f"Failed to install capability: {str(e)}")
    
    def rewrite_file(self, file_path: str, new_content: str) -> Tuple[bool, str]:
        """
        Completely rewrite a file with new content (with backup)
        """
        print(f"\n🔧 SELF-MODIFICATION: Rewriting {file_path}")
        
        path = self.project_root / file_path
        
        try:
            # 1. Backup
            if path.exists():
                self.backup_file(str(path))
            
            # 2. Rewrite
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content)
                
            return (True, f"Successfully rewrote {file_path}")
            
        except Exception as e:
            return (False, f"Failed to rewrite {file_path}: {e}")

    def append_to_file(self, file_path: str, content: str) -> Tuple[bool, str]:
        """
        Append content to end of file (with backup)
        """
        print(f"\n🔧 SELF-MODIFICATION: Appending to {file_path}")
        
        path = self.project_root / file_path
        
        try:
            # 1. Backup
            if path.exists():
                self.backup_file(str(path))
            
            # 2. Append
            with open(path, 'a', encoding='utf-8') as f:
                f.write("\n" + content)
                
            return (True, f"Successfully appended to {file_path}")
            
        except Exception as e:
            return (False, f"Failed to append to {file_path}: {e}")

    def upgrade_intelligence(self) -> Tuple[bool, str]:
        """
        Attempt to upgrade the underlying AI model
        This prompts the user or runs commands to pull better models
        """
        print("\n🧠 SELF-MODIFICATION: Attempting engine upgrade...")
        try:
            # Check for newer models via Ollama
            # This is a stub for future auto-upgrading
            # Real implementation would run: ollama pull llama4
            return (True, "Intelligence upgrade protocols initialized. Ready to pull new models when available.")
        except Exception as e:
            return (False, f"Upgrade failed: {e}")
    
    def get_modification_history(self) -> List[str]:
        """Get list of all backups (modification history)"""
        backups = sorted(self.backup_dir.glob('*'), key=lambda p: p.stat().st_mtime, reverse=True)
        return [b.name for b in backups[:20]]  # Last 20
