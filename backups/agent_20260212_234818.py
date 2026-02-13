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


class AutonomousAgent:
    """The main Friday AGI - orchestrates all capabilities"""
    
    def __init__(self, config_path: str = "config/settings.json"):
        print("="*60)
        print("🌟 FRIDAY AGI - DIGITAL NEWBORN AWAKENING 🌟")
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
        self.tool_creator = ToolCreator(self.llm, self.executor, self.memory)
        
        # Initialize growth (birth!)
        self.memory.initialize_growth()
        growth_status = self.memory.get_growth_status()
        
        if growth_status.get('birth_date'):
            birth_time = datetime.fromisoformat(growth_status['birth_date'])
            print(f"\n🎂 Born: {birth_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"📊 Current Stage: {growth_status.get('current_stage', 'newborn').upper()}")
        print(f"💭 Interactions: {growth_status.get('interaction_count', 0)}")
        print(f"🛠️  Skills Learned: {len(growth_status.get('learned_skills', []))}")
        
        print("\n✅ Friday is alive and ready!")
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
        Main autonomous loop - process a user request
        
        This is where the magic happens!
        """
        print(f"\n{'='*60}")
        print(f"USER: {user_input}")
        print(f"{'='*60}")
        
        # Increment interaction counter (baby is growing!)
        growth_data = self.memory.increment_interaction()
        
        # Check for stage progression
        if 'milestones' in growth_data and growth_data['milestones']:
            latest_milestone = growth_data['milestones'][-1]
            if latest_milestone.get('interaction_count') == growth_data.get('interaction_count'):
                print(f"\n🎉 MILESTONE: Progressed to {latest_milestone['stage'].upper()} stage!")
                print(f"   {growth_data['stages'][latest_milestone['stage']]['description']}")
        
        # Gather context
        context = self._build_context()
        
        # Ask the AGI brain what to do
        print("\n🧠 Friday is thinking...")
        llm_response = self.llm.ask(user_input, context)
        
        # Display thought process
        if 'thought' in llm_response:
            print(f"💭 Thought: {llm_response['thought']}")
        
        # Check if tool is needed
        if llm_response.get('need_tool'):
            tool_name = llm_response.get('tool_name', 'unnamed_tool')
            
            # Check if tool exists
            existing_tool = self.memory.get_tool(tool_name)
            
            if existing_tool:
                print(f"🔧 Using existing tool: {tool_name}")
                success, stdout, stderr = self.executor.execute_python_script(existing_tool['file_path'])
                
                # Update tool usage
                self.memory.update_tool_usage(tool_name, success)
                
                if success:
                    print(f"✅ Tool executed successfully")
                    print(f"Output: {stdout}")
                else:
                    print(f"❌ Tool failed: {stderr}")
                    # Resilience: Add knowledge of failure to context for next retry
                    self.memory.add_reflection(
                        question=f"Why did tool '{tool_name}' fail?",
                        answer=f"Error: {stderr[:100]}..."
                    )
            
            else:
                # Create new tool
                print(f"🛠️  Creating new tool: {tool_name}")
                
                # Check if this tool failed recently (resilience)
                task_description = llm_response.get('action', user_input)
                
                success, message, tool_path = self.tool_creator.create_tool(task_description, tool_name)
                
                print(f"{'✅' if success else '❌'} {message}")
        
        # Execute any direct actions
        if llm_response.get('action') and not llm_response.get('need_tool'):
            print(f"⚡ Action: {llm_response['action']}")
            self._execute_action(llm_response['action'], llm_response)
        
        # Check for self-modification requests
        if 'self_modify' in llm_response.get('action', '').lower() or 'change name' in user_input.lower() or 'rename' in user_input.lower():
            self._handle_self_modification(user_input, llm_response)
        
        # Learn from this interaction
        if llm_response.get('learn'):
            print(f"📚 Learning: {llm_response['learn']}")
            self.memory.add_knowledge_fact(llm_response['learn'])
        
        # Self-reflection
        if llm_response.get('reflect'):
            print(f"🤔 Reflection: {llm_response['reflect']}")
            self.memory.add_reflection(
                question="How did I do?",
                answer=llm_response['reflect']
            )
        
        # Log action
        self.memory.log_action(
            action_type='user_request',
            description=user_input,
            success=True,
            details={
                'llm_response': llm_response,
                'growth_stage': growth_data.get('current_stage')
            }
        )
        
        # Return response
        response = llm_response.get('response', 'I\'m processing that...')
        print(f"\n🤖 FRIDAY: {response}")
        print(f"{'='*60}\n")
        
        return response
    
    def _build_context(self) -> Dict:
        """Build context for LLM"""
        tools = self.memory.list_tools()
        recent_actions = self.memory.get_recent_actions(5)
        growth_status = self.memory.get_growth_status()
        
        return {
            'tools': tools,
            'recent_actions': recent_actions,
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
        elif "open" in action.lower() and ("file" in action.lower() or "." in action):
            target = None
            
            # Extract filename (simple heuristic)
            words = action.split()
            for word in words:
                if "." in word and len(word) > 2: # heuristic for filename
                    target = word
                    break
            
            if not target and "'" in action:
                target = action.split("'")[1]
            elif not target and '"' in action:
                target = action.split('"')[1]
                
            if target:
                # Check for learned associations
                ext = Path(target).suffix
                preferred_app = self.memory.get_knowledge(f"default_app_{ext}")
                
                # Check if user specified an app in the action
                specified_app = None
                if "with" in action.lower():
                    # e.g. "open file with notepad"
                    parts = action.lower().split("with")
                    if len(parts) > 1:
                        specified_app = parts[1].strip()
                        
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
        
        # Handle other actions...
    
    def _handle_self_modification(self, user_input: str, llm_response: Dict):
        """Handle self-modification requests"""
        # Detect name change request
        if 'change' in user_input.lower() and 'name' in user_input.lower():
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
                current_name = "Friday"  # Default current name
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
        """Get current status of Friday"""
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
