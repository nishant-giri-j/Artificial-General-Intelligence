"""
Main Autonomous Agent
Coordinates all capabilities and runs the autonomous loop
"""

import json
from typing import Dict, Optional
from datetime import datetime
from pathlib import Path

from core.llm import LLM
from core.memory import Memory
from core.executor import Executor
from core.self_modifier import SelfModifier
from core.intelligence import IntelligenceEvaluator
from capabilities.control import ComputerControl
from capabilities.vision import Vision
from capabilities.tool_creator import ToolCreator
from capabilities.filesystem import FileSystem
from capabilities.web import Web
from interface.avatar import Avatar


class AutonomousAgent:
    """The main Mish AGI - orchestrates all capabilities"""
    
    def __init__(self, config_path: str = "config/settings.json"):
        print("="*60)
        print("🌟 MISH AGI - DIGITAL NEWBORN AWAKENING 🌟")
        print("="*60)
        
        # Load config
        self.config = self._load_config(config_path)
        
        # Initialize core systems
        print("\n Initializing core systems...")
        self.memory = Memory()
        self.llm = LLM(
            model=self.config['llm']['model'],
            temperature=self.config['llm']['temperature']
        )
        self.executor = Executor(
            timeout=self.config['safety']['max_tool_execution_time']
        )
        
        # Initialize capabilities
        print("\n Initializing capabilities...")
        self.control = ComputerControl()
        self.vision = Vision()
        self.filesystem = FileSystem()
        self.web = Web()
        self.tool_creator = ToolCreator(self.llm, self.executor, self.memory)
        
        # Initialize Interface
        self.avatar = Avatar()
        self.avatar.start() # Start the visual interface
        
        # Initialize growth (birth!)
        self.memory.initialize_growth()
        growth_status = self.memory.get_growth_status()
        
        if growth_status.get('birth_date'):
            birth_time = datetime.fromisoformat(growth_status['birth_date'])
            print(f"\n🎂 Born: {birth_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"📊 Current Stage: {growth_status.get('current_stage', 'newborn').upper()}")
        print(f"💭 Interactions: {growth_status.get('interaction_count', 0)}")
        print(f"🛠️  Skills Learned: {len(growth_status.get('learned_skills', []))}")
        
        print("\n✅ Mish is alive and ready!")
        print("="*60)
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load config: {e}")
            return {}
    
    def process_request(self, user_input: str) -> str:
        """
        Main autonomous loop - process a user request with self-correction
        """
        print(f"\n{'='*60}")
        print(f"USER: {user_input}")
        print(f"{'='*60}")
        
        # Increment interaction counter
        growth_data = self.memory.increment_interaction()
        
        # Check for stage progression
        if 'milestones' in growth_data and growth_data['milestones']:
            latest_milestone = growth_data['milestones'][-1]
            if latest_milestone.get('interaction_count') == growth_data.get('interaction_count'):
                print(f"\n🎉 MILESTONE: Progressed to {latest_milestone['stage'].upper()} stage!")
        
        # --- START OF ReAct LOOP ---
        max_attempts = 5
        attempt = 0
        success = False
        final_response = "I couldn't complete the task."
        
        # Context accumulation for this session
        session_history = [] 
        
        while attempt < max_attempts and not success:
            attempt += 1
            print(f"\n🔄 Attempt {attempt}/{max_attempts}...")
            
            # Gather context + session history
            context = self._build_context()
            context['session_history'] = session_history # crucial for self-correction
            
            # Ask the AGI brain what to do
            print("\n🧠 Mish is thinking...")
            self.avatar.set_state("THINKING")
            
            # Add specific instruction for retry if not first attempt
            current_input = user_input
            if attempt > 1:
                current_input += f"\n\n(Previous Attempt Failed. Review session_history and fix the error.)"

            llm_response = self.llm.ask(current_input, context)
            
            # Display thought process
            if 'thought' in llm_response:
                print(f"💭 Thought: {llm_response['thought']}")
            
            output_response = None
            action_success = True # assume success until proven otherwise
            error_message = ""

            # Check if tool is needed
            # INTERCEPTION: Force native filesystem usage for "Open" commands
            if llm_response.get('need_tool'):
                t_name = llm_response.get('tool_name', '').lower()
                t_desc = llm_response.get('tool_description', '').lower()
                if ('open' in t_name or 'open' in t_desc) and ('folder' in t_name or 'file' in t_name):
                     print(f"🔄 Intercepting tool creation for '{t_name}' -> Native Filesystem Action")
                     llm_response['need_tool'] = False
                     target_guess = t_desc.replace('open', '').replace('folder', '').replace('file', '').strip()
                     if not target_guess:
                         target_guess = t_name.replace('open', '').replace('folder', '').replace('file', '').strip()
                     llm_response['action'] = f"open folder {target_guess}"
            
            # Execute Tool
            if llm_response.get('need_tool'):
                tool_name = llm_response.get('tool_name', 'unnamed_tool')
                existing_tool = self.memory.get_tool(tool_name)
                
                if existing_tool:
                    print(f"🔧 Using existing tool: {tool_name}")
                    self.avatar.set_state("ACTION")
                    run_success, stdout, stderr = self.executor.execute_python_script(existing_tool['file_path'])
                    
                    self.memory.update_tool_usage(tool_name, run_success)
                    
                    if run_success:
                        print(f"✅ Tool executed successfully")
                        print(f"Output: {stdout}")
                        session_history.append(f"Attempt {attempt}: Executed tool '{tool_name}' successfully. Output: {stdout[:200]}")
                        final_response = llm_response.get('response', stdout if stdout else "Done.")
                        success = True 
                    else:
                        print(f"❌ Tool failed: {stderr}")
                        action_success = False
                        error_message = stderr
                        session_history.append(f"Attempt {attempt}: Tool '{tool_name}' failed. Error: {stderr}")
                        self.memory.add_reflection(f"Why did '{tool_name}' fail?", f"Error: {stderr[:100]}...")
                
                else:
                    # Create new tool
                    print(f"🛠️  Creating new tool: {tool_name}")
                    self.avatar.set_state("ACTION")
                    task_description = llm_response.get('action', user_input)
                    
                    # Try to get code from response
                    code = self._extract_code(llm_response)
                    
                    if code:
                         # Create & Execute
                        create_success, message, tool_path = self.tool_creator.create_tool_from_code(code, tool_name)
                    else:
                        # Create from description
                        create_success, message, tool_path = self.tool_creator.create_tool(task_description, tool_name)

                    if create_success and tool_path:
                         print(f"▶️ Executing new tool...")
                         run_success, stdout, stderr = self.executor.execute_python_script(tool_path)
                         
                         description = llm_response.get('tool_description', f"Tool for: {task_description}")
                         self.memory.register_tool(tool_name, description, tool_path, 1.0 if run_success else 0.0)
                         
                         if run_success:
                             print(f"✅ Execution success: {stdout}")
                             session_history.append(f"Attempt {attempt}: Created and executed tool '{tool_name}' successfully. Output: {stdout[:200]}")
                             final_response = llm_response.get('response', stdout if stdout else "I created a new tool and ran it successfully.")
                             success = True
                         else:
                             print(f"❌ Execution failed: {stderr}")
                             action_success = False
                             error_message = stderr
                             session_history.append(f"Attempt {attempt}: Created tool '{tool_name}' but it failed to run. Error: {stderr}")
                    else:
                         print(f"❌ Tool creation failed: {message}")
                         action_success = False
                         error_message = message
                         session_history.append(f"Attempt {attempt}: Failed to create tool '{tool_name}'. Reason: {message}")

            # Execute Direct Action
            elif llm_response.get('action') and not llm_response.get('need_tool'):
                print(f"⚡ Action: {llm_response['action']}")
                self.avatar.set_state("ACTION")
                action_result = self._execute_action(llm_response['action'], llm_response)
                
                # _execute_action currently prints consequences but doesn't return success explicitely
                # We'll assume success for direct actions unless we add return values there (TODO)
                session_history.append(f"Attempt {attempt}: Performed action '{llm_response['action']}'")
                final_response = llm_response.get('response', "I did that for you.")
                success = True # Assume direct actions (like search) succeed for now logic-wise

            # Self-Modification
            if 'self_modify' in llm_response.get('action', '').lower() or 'change name' in user_input.lower():
                 self._handle_self_modification(user_input, llm_response)
                 success = True

            # Just conversation?
            if not llm_response.get('need_tool') and not llm_response.get('action'):
                final_response = llm_response.get('response', "I'm listening.")
                success = True # Conversation is always a success
            
            # If we failed, loop continues.
            if not success:
                print("⚠️ Action failed, retrying...")
        
        # --- END OF LOOP ---

        if not success:
            final_response = f"I tried {max_attempts} times but couldn't complete the task. The last error was: {error_message}"

        # Learning & Reflection
        if llm_response.get('learn'):
            self.memory.add_knowledge_fact(llm_response['learn'])
        if llm_response.get('reflect'):
            self.memory.add_reflection("How did I do?", llm_response['reflect'])
        
        # Speak response
        print(f"\n🤖 FRIDAY: {final_response}")
        print(f"{'='*60}\n")
        
        self.memory.log_conversation(user_input, final_response)
        self.avatar.say(final_response)
        self.avatar.set_state("IDLE")
        
        return final_response

    def _extract_code(self, llm_response: Dict) -> Optional[str]:
        """Helper to safely extract code from LLM response"""
        code = llm_response.get('tool_code', '')
        if not code and 'tool_code' in llm_response.get('response', ''):
            import re
            resp = llm_response['response']
            match = re.search(r'"tool_code":\s*"""(.*?)"""', resp, re.DOTALL)
            if match: return match.group(1)
            match = re.search(r'"tool_code":\s*"(.*?)"', resp, re.DOTALL)
            if match and '\\n' in match.group(1): return match.group(1).replace('\\n', '\n').replace('\\"', '"')

        if not code and '```' in llm_response.get('response', ''):
            resp = llm_response['response']
            if '```python' in resp: code = resp.split('```python')[1].split('```')[0].strip()
            else: code = resp.split('```')[1].split('```')[0].strip()
        
        if code:
             return code.replace("```python", "").replace("```", "").replace("python:", "").strip()
        return None
        print(f"{'='*60}\n")
        
        # Log this exchange to memory for next time
        self.memory.log_conversation(user_input, response)
        
        # Speak through Avatar
        self.avatar.say(response)
        self.avatar.set_state("IDLE")
        
        return response
    
    def _build_context(self) -> Dict:
        """Build context for LLM"""
        tools = self.memory.list_tools()
        recent_actions = self.memory.get_recent_actions(5)
        recent_conversation = self.memory.get_recent_conversation(5)
        growth_status = self.memory.get_growth_status()
        
        return {
            'tools': tools,
            'recent_actions': recent_actions,
            'recent_conversation': recent_conversation,
            'growth_stage': growth_status.get('current_stage'),
            'interaction_count': growth_status.get('interaction_count', 0)
        }
    
    def _execute_action(self, action: str, llm_response: Dict):
        """Execute a direct action"""
        print(f"⚡ Executing action: {action}")
        
        # Parse action for search
        if "search" in action.lower() and "file" in action.lower():
            # Try to extract filename from response or action
            target = None
            
            # Check if filename is mentioned in the action string
            words = action.split()
            if "named" in words:
                idx = words.index("named")
                if idx + 1 < len(words):
                    target = words[idx + 1]
            elif "'" in action:
                target = action.split("'")[1]
            elif '"' in action:
                target = action.split('"')[1]
                
            if target:
                results = self.filesystem.search_file(target)
                if results:
                    print(f"FOUND: \n" + "\n".join(results))
                    # Inject into next prompt via memory or learned fact
                    self.memory.save_knowledge("file_location", {
                        "filename": target,
                        "paths": results
                    })
                else:
                    print(f"File '{target}' not found.")
        
        # Parse action for opening files
        elif "open" in action.lower() and ("file" in action.lower() or "folder" in action.lower() or "." in action):
            target = None
            
            import re
            # Priority 1: Quoted arguments "target" or 'target'
            # Look for "open 'target'" or "open ... 'target'"
            match = re.search(r"open.*?['\"](.*?)['\"]", action, re.IGNORECASE)
            if match:
                 target = match.group(1)
            
            # Priority 2: Folders (if mentioned)
            if not target and ("folder" in action.lower() or "dir" in action.lower()):
                # "Open folder named X" or "Open folder X" or "Open X folder"
                import re
                
                # Regex 2a: "Folder named X"
                match = re.search(r"folder (?:named|called) ([\w\s]+)", action, re.IGNORECASE)
                if match:
                    target = match.group(1).strip()
                
                # Regex 2b: "Open X folder" (e.g. "Open Shravan folder")
                if not target:
                    match = re.search(r"open ([\w\s]+) folder", action, re.IGNORECASE)
                    if match:
                        target = match.group(1).strip()
            
            # Priority 3: Heuristic scanning for filenames (if no quotes and no folder match)
            if not target:
                words = action.split()
                # Expanded ignore list to prevent false positives from action descriptions
                ignore_words = ["user", "me", "here", "now", "app", "application", "file", "folder", "open", "opening"]
                for word in words:
                    clean_word = word.rstrip(".,!?")
                    # STRICTER check: Must have a dot, be > 3 chars, and NOT be in ignore list
                    if "." in clean_word and len(clean_word) > 3 and clean_word.lower() not in ignore_words:
                         # Check if it looks like a valid extension (alphanumeric after dot)
                         parts = clean_word.rsplit('.', 1)
                         if len(parts) == 2 and parts[1].isalnum() and len(parts[1]) < 5: # extension usually < 5 chars
                             target = clean_word
                             break
            
            if target:
                # Path Resolution (Handle "on Desktop", "in Documents")
                if "desktop" in action.lower():
                    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
                    target = os.path.join(desktop_path, target)
                elif "downloads" in action.lower():
                    downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
                    target = os.path.join(downloads_path, target)
                elif "documents" in action.lower():
                    docs_path = os.path.join(os.path.expanduser("~"), "Documents")
                    target = os.path.join(docs_path, target)

                # Check for learned associations
                ext = Path(target).suffix
                preferred_app = self.memory.get_knowledge(f"default_app_{ext}")
                
                 # Check if user specified an app in the action
                specified_app = None
                if "with" in action.lower():
                    # e.g. "open file with notepad"
                    parts = action.lower().split("with")
                    if len(parts) > 1:
                        specified_app = parts[1].strip().split()[0] # Take first word after 'with'
                        
                        # LEARN this association!
                        if ext:
                            self.memory.save_knowledge(f"default_app_{ext}", specified_app)
                            print(f"🧠 LEARNED: Open {ext} files with {specified_app}")
                
                # Use specified > preferred > default
                app_to_use = specified_app if specified_app else preferred_app
                if isinstance(app_to_use, dict): # Handle knowledge retrieval format
                    app_to_use = app_to_use.get('value')
                
                self.filesystem.open_file(target, app_to_use)
            else:
                print("Could not identify file to open.")

        # Handle 'delete' or 'remove' file
        elif ("delete" in action.lower() or "remove" in action.lower()) and "file" in action.lower():
            target = None
            if "file" in action:
                 parts = action.split("file")
                 if len(parts) > 1:
                     target = parts[1].strip().strip("'").strip('"')
            
            if target:
                 self.filesystem.delete_file(target)

        # Handle 'rename' file
        elif "rename" in action.lower():
            # heuristic: "rename file 'old' to 'new'"
            if "to" in action:
                parts = action.split("to")
                target = parts[0].split("file")[-1].strip().strip("'").strip('"')
                new_name = parts[1].strip().strip("'").strip('"')
                
                if target and new_name:
                    self.filesystem.rename_file(target, new_name)

        # Handle 'create' or 'write' file
        elif ("create" in action.lower() or "write" in action.lower()) and "file" in action.lower():
            # heuristic: "create file 'test.txt' with content 'hello'"
            target = None
            content = ""
            
            if "file" in action:
                 parts = action.split("file")
                 target_part = parts[1]
                 
                 if "with content" in target_part:
                     subparts = target_part.split("content")
                     target = subparts[0].strip().strip("'").strip('"')
                     content = subparts[1].strip().strip("'").strip('"')
                 else:
                     target = target_part.strip().strip("'").strip('"')
                     
            if target:
                 # SAFETY CHECK: If modifying code, use SelfModifier for backup
                 if target.endswith('.py') or target == 'main.py':
                     print(f"🔒 Critical file modification detected. Using SelfModifier with backup protection.")
                     self.self_modifier.rewrite_file(target, content)
                 else:
                     self.filesystem.write_to_file(target, content)

        # Handle 'web search'
        elif "search" in action.lower() and ("web" in action.lower() or "google" in action.lower()):
            # heuristic: "search web for 'query'"
            query = None
            if "for" in action:
                query = action.split("for")[1].strip().strip("'").strip('"')
            elif "search" in action:
                # fallback, just take everything after search
                query = action.split("search")[-1].strip().strip("'").strip('"')
            
            if query:
                urls = self.web.google_search(query)
                if urls:
                    print(f"  🔍 Top Result: {urls[0]}")
                    # Auto-read the first result to be helpful
                    content = self.web.read_page(urls[0])
                    print(f"  📖 Content Preview: {content[:200]}...")
                    
                    # Save basic info to memory (short term)
                    self.memory.save_knowledge("last_search", {
                        "query": query,
                        "top_url": urls[0],
                        "summary": content[:500]
                    })
                else:
                    print("  ❌ No results found.")

        # Handle 'open website' or 'browse'
        elif ("open" in action.lower() or "browse" in action.lower()) and ("site" in action.lower() or "url" in action.lower() or "web" in action.lower()):
            url = None
            if "http" in action:
                # Extract URL crudely
                words = action.split()
                for word in words:
                    if "http" in word:
                        url = word.strip().strip("'").strip('"')
                        break
            
            if url:
                self.web.open_browser(url)
            else:
                 # Try to interpret non-url as a search?
                 pass
    
    def _handle_self_modification(self, user_input: str, llm_response: Dict):
        """Handle self-modification requests"""
        
        # 1. Handle "install capability" / "add feature"
        # heuristic: "install capability 'Spotify' with code '...'"
        if 'install' in user_input.lower() and 'capability' in user_input.lower():
             # This is a complex parsing job, usually best done by the LLM in a real tool usage
             # But here we can check if the LLM provided a tool call for it?
             # For now, let's assume the LLM might have generated a JSON action for it if we taught it.
             pass

        # Detect name change request
        if 'change' in user_input.lower() and 'name' in user_input.lower():
            # ... (existing name change logic)
            # Extract new name from user input
            words = user_input.split()
            
            # Look for patterns like "change name to X" or "rename to X"
            new_name = None
            for i, word in enumerate(words):
                if word.lower() in ['to', 'as'] and i + 1 < len(words):
                    new_name = words[i + 1].strip('.,!?').capitalize()
                    break
            
            if not new_name:
                # Check llm response for name
                if llm_response.get('learn'):
                    learn_data = llm_response['learn']
                    if isinstance(learn_data, dict) and 'new_name' in learn_data:
                        new_name = learn_data['new_name']
            
            if new_name:
                print(f"\n🔧 SELF-MODIFICATION DETECTED: Name change to '{new_name}'")
                
                # Perform the modification
                current_name = "Mish"  # Default current name
                success, message = self.self_modifier.change_name_throughout_codebase(
                    current_name,
                    new_name
                )
                
                if success:
                    # Log the modification
                    self.memory.log_modification(
                        target_file="Multiple files (name change)",
                        description=f"Changed AGI name from {current_name} to {new_name}",
                        success=True,
                        backup_path=str(self.self_modifier.backup_dir)
                    )
                    
                    print(f"\n✅ {message}")
                    print(f"⚠️  IMPORTANT: Please restart the program for changes to take effect!")
                    print(f"   Run: python main.py")
                else:
                    print(f"\n❌ {message}")
    
    def get_status(self) -> str:
        """Get current status of Mish"""
        growth = self.memory.get_growth_status()
        tools = self.memory.list_tools()
        
        status = f"""
📊 FRIDAY STATUS REPORT
{'='*50}
🎂 Born: {growth.get('birth_date', 'Unknown')}
📈 Stage: {growth.get('current_stage', 'newborn').upper()}
💭 Interactions: {growth.get('interaction_count', 0)}
🛠️  Tools Created: {len(tools)}
🎯 Skills Learned: {len(growth.get('learned_skills', []))}
🌟 Milestones: {len(growth.get('milestones', []))}
{'='*50}
"""
        return status
