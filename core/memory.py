"""
Multi-Layer Memory System
Handles all persistent storage for the AGI's learning and growth
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from pathlib import Path
import threading


class Memory:
    """Thread-safe memory management for AGI persistence"""
    
    def __init__(self, memory_dir: str = "memory"):
        self.memory_dir = Path(memory_dir)
        self.lock = threading.Lock()
        
        # Memory file paths
        self.user_memory_path = self.memory_dir / "user_memory.json"
        self.tool_registry_path = self.memory_dir / "tool_registry.json"
        self.action_history_path = self.memory_dir / "action_history.json"
        self.knowledge_base_path = self.memory_dir / "knowledge_base.json"
        self.self_reflections_path = self.memory_dir / "self_reflections.json"
        self.improvement_log_path = self.memory_dir / "improvement_log.json"
        self.growth_journal_path = self.memory_dir / "growth_journal.json"
        
        self._ensure_memory_files()
    
    def _ensure_memory_files(self):
        """Ensure all memory files exist"""
        self.memory_dir.mkdir(parents=True, exist_ok=True)
    
    def _load_json(self, path: Path) -> Dict:
        """Thread-safe JSON loading"""
        with self.lock:
            try:
                if path.exists():
                    with open(path, 'r', encoding='utf-8') as f:
                        return json.load(f)
            except Exception as e:
                print(f"Error loading {path}: {e}")
            return {}
    
    def _save_json(self, path: Path, data: Dict):
        """Thread-safe JSON saving with backup"""
        with self.lock:
            try:
                # Backup existing file
                if path.exists():
                    backup_path = path.with_suffix('.json.backup')
                    # Remove old backup if it exists (Windows compatibility)
                    if backup_path.exists():
                        backup_path.unlink()
                    path.rename(backup_path)
                
                # Save new data
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                    
            except Exception as e:
                print(f"Error saving {path}: {e}")
    
    # ===== USER MEMORY =====
    
    def save_user_fact(self, key: str, value: Any):
        """Save a fact about the user"""
        data = self._load_json(self.user_memory_path)
        if 'facts' not in data:
            data['facts'] = {}
        data['facts'][key] = value
        data['last_updated'] = datetime.now().isoformat()
        self._save_json(self.user_memory_path, data)
    
    def recall_user_fact(self, key: str) -> Optional[Any]:
        """Recall a fact about the user"""
        data = self._load_json(self.user_memory_path)
        return data.get('facts', {}).get(key)
    
    def save_user_preference(self, key: str, value: Any):
        """Save a user preference"""
        data = self._load_json(self.user_memory_path)
        if 'preferences' not in data:
            data['preferences'] = {}
        data['preferences'][key] = value
        data['last_updated'] = datetime.now().isoformat()
        self._save_json(self.user_memory_path, data)
    
    def save_workflow(self, name: str, steps: List[str]):
        """Save a learned workflow"""
        data = self._load_json(self.user_memory_path)
        if 'workflows' not in data:
            data['workflows'] = {}
        data['workflows'][name] = {
            'steps': steps,
            'learned_at': datetime.now().isoformat()
        }
        data['last_updated'] = datetime.now().isoformat()
        self._save_json(self.user_memory_path, data)
    
    # ===== TOOL REGISTRY =====
    
    def register_tool(self, name: str, description: str, file_path: str, success_rate: float = 1.0):
        """Register a created tool"""
        data = self._load_json(self.tool_registry_path)
        if 'tools' not in data:
            data['tools'] = {}
        
        data['tools'][name] = {
            'description': description,
            'file_path': file_path,
            'created_at': datetime.now().isoformat(),
            'success_rate': success_rate,
            'usage_count': 0,
            'last_used': None
        }
        data['total_created'] = len(data['tools'])
        data['last_created'] = datetime.now().isoformat()
        self._save_json(self.tool_registry_path, data)
    
    def get_tool(self, name: str) -> Optional[Dict]:
        """Get tool information"""
        data = self._load_json(self.tool_registry_path)
        return data.get('tools', {}).get(name)
    
    def update_tool_usage(self, name: str, success: bool):
        """Update tool usage statistics"""
        data = self._load_json(self.tool_registry_path)
        if name in data.get('tools', {}):
            tool = data['tools'][name]
            tool['usage_count'] += 1
            tool['last_used'] = datetime.now().isoformat()
            
            # Update success rate (exponential moving average)
            alpha = 0.2
            new_success = 1.0 if success else 0.0
            tool['success_rate'] = alpha * new_success + (1 - alpha) * tool['success_rate']
            
            self._save_json(self.tool_registry_path, data)
    
    def list_tools(self) -> Dict[str, Dict]:
        """List all registered tools"""
        data = self._load_json(self.tool_registry_path)
        return data.get('tools', {})
    
    # ===== ACTION HISTORY =====
    
    def log_action(self, action_type: str, description: str, success: bool, details: Optional[Dict] = None):
        """Log an action taken by the AGI"""
        data = self._load_json(self.action_history_path)
        if 'actions' not in data:
            data['actions'] = []
        
        action = {
            'timestamp': datetime.now().isoformat(),
            'type': action_type,
            'description': description,
            'success': success,
            'details': details or {}
        }
        
        data['actions'].append(action)
        data['total_actions'] = len(data['actions'])
        data['successful_actions'] = sum(1 for a in data['actions'] if a['success'])
        
        # Keep only last 1000 actions
        if len(data['actions']) > 1000:
            data['actions'] = data['actions'][-1000:]
        
        self._save_json(self.action_history_path, data)

    def log_conversation(self, user_input: str, response: str):
        """Log a conversation exchange"""
        data = self._load_json(self.action_history_path)
        if 'conversation' not in data:
            data['conversation'] = []
            
        exchange = {
            'timestamp': datetime.now().isoformat(),
            'user': user_input,
            'mish': response
        }
        
        data['conversation'].append(exchange)
        
        # Keep only last 100 exchanges
        if len(data['conversation']) > 100:
            data['conversation'] = data['conversation'][-100:]
            
        self._save_json(self.action_history_path, data)

    def get_recent_conversation(self, limit: int = 5) -> List[Dict]:
        """Get recent conversation history"""
        data = self._load_json(self.action_history_path)
        return data.get('conversation', [])[-limit:]
    
    def get_recent_actions(self, limit: int = 10) -> List[Dict]:
        """Get recent actions"""
        data = self._load_json(self.action_history_path)
        actions = data.get('actions', [])
        return actions[-limit:]
    
    # ===== KNOWLEDGE BASE =====
    
    # ===== KNOWLEDGE BASE =====
    
    def add_knowledge_fact(self, fact: str, category: str = "general"):
        """Add a learned fact to knowledge base"""
        data = self._load_json(self.knowledge_base_path)
        if 'facts' not in data:
            data['facts'] = []
        
        data['facts'].append({
            'content': fact,
            'category': category,
            'learned_at': datetime.now().isoformat()
        })
        data['last_updated'] = datetime.now().isoformat()
        self._save_json(self.knowledge_base_path, data)
    
    def add_pattern(self, pattern: str, examples: List[str]):
        """Add a recognized pattern"""
        data = self._load_json(self.knowledge_base_path)
        if 'patterns' not in data:
            data['patterns'] = []
        
        data['patterns'].append({
            'description': pattern,
            'examples': examples,
            'identified_at': datetime.now().isoformat()
        })
        data['last_updated'] = datetime.now().isoformat()
        self._save_json(self.knowledge_base_path, data)

    def save_knowledge(self, key: str, value: Any):
        """Save a key-value knowledge association"""
        data = self._load_json(self.knowledge_base_path)
        if 'associations' not in data:
            data['associations'] = {}
        
        data['associations'][key] = {
            'value': value,
            'updated_at': datetime.now().isoformat()
        }
        data['last_updated'] = datetime.now().isoformat()
        self._save_json(self.knowledge_base_path, data)

    def get_knowledge(self, key: str) -> Optional[Any]:
        """Retrieve a key-value knowledge association"""
        data = self._load_json(self.knowledge_base_path)
        association = data.get('associations', {}).get(key)
        if association:
            return association.get('value')
        return None
    
    # ===== SELF-REFLECTION =====
    
    def add_reflection(self, question: str, answer: str, improvement_idea: Optional[str] = None):
        """Add a self-reflection"""
        data = self._load_json(self.self_reflections_path)
        if 'reflections' not in data:
            data['reflections'] = []
        
        reflection = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'answer': answer,
            'improvement_idea': improvement_idea
        }
        
        data['reflections'].append(reflection)
        
        if improvement_idea:
            if 'improvement_ideas' not in data:
                data['improvement_ideas'] = []
            data['improvement_ideas'].append({
                'idea': improvement_idea,
                'proposed_at': datetime.now().isoformat(),
                'implemented': False
            })
        
        data['last_reflection'] = datetime.now().isoformat()
        self._save_json(self.self_reflections_path, data)
    
    def update_performance_metrics(self, **metrics):
        """Update performance metrics"""
        data = self._load_json(self.self_reflections_path)
        if 'performance_metrics' not in data:
            data['performance_metrics'] = {}
        
        data['performance_metrics'].update(metrics)
        self._save_json(self.self_reflections_path, data)
    
    # ===== IMPROVEMENT LOG =====
    
    def log_modification(self, target_file: str, description: str, success: bool, backup_path: Optional[str] = None):
        """Log a self-modification"""
        data = self._load_json(self.improvement_log_path)
        if 'modifications' not in data:
            data['modifications'] = []
        
        modification = {
            'timestamp': datetime.now().isoformat(),
            'target_file': target_file,
            'description': description,
            'success': success,
            'backup_path': backup_path
        }
        
        data['modifications'].append(modification)
        data['total_modifications'] = len(data['modifications'])
        data['successful_modifications'] = sum(1 for m in data['modifications'] if m['success'])
        data['last_modification'] = datetime.now().isoformat()
        
        self._save_json(self.improvement_log_path, data)
    
    # ===== GROWTH JOURNAL =====
    
    def initialize_growth(self):
        """Initialize the growth journal (birth)"""
        data = self._load_json(self.growth_journal_path)
        if not data.get('birth_date'):
            data['birth_date'] = datetime.now().isoformat()
            data['interaction_count'] = 0
            self._save_json(self.growth_journal_path, data)
    
    def increment_interaction(self) -> Dict:
        """Increment interaction count and check for stage progression"""
        data = self._load_json(self.growth_journal_path)
        data['interaction_count'] = data.get('interaction_count', 0) + 1
        
        # Check for stage progression
        current_stage = data.get('current_stage', 'newborn')
        stages = data.get('stages', {})
        
        for stage_name, stage_info in stages.items():
            if data['interaction_count'] >= stage_info['threshold'] and not stage_info.get('achieved'):
                if stage_name != current_stage:
                    # Stage progression!
                    data['current_stage'] = stage_name
                    stage_info['achieved'] = True
                    stage_info['achieved_at'] = datetime.now().isoformat()
                    
                    milestone = {
                        'stage': stage_name,
                        'interaction_count': data['interaction_count'],
                        'timestamp': datetime.now().isoformat(),
                        'description': f"Progressed to {stage_name} stage"
                    }
                    
                    if 'milestones' not in data:
                        data['milestones'] = []
                    data['milestones'].append(milestone)
        
        self._save_json(self.growth_journal_path, data)
        return data
    
    def add_learned_skill(self, skill: str):
        """Add a newly learned skill"""
        data = self._load_json(self.growth_journal_path)
        if 'learned_skills' not in data:
            data['learned_skills'] = []
        
        data['learned_skills'].append({
            'skill': skill,
            'learned_at': datetime.now().isoformat(),
            'interaction_count': data.get('interaction_count', 0)
        })
        self._save_json(self.growth_journal_path, data)
    
    def get_growth_status(self) -> Dict:
        """Get current growth status"""
        return self._load_json(self.growth_journal_path)
    
    def add_personality_trait(self, trait: str):
        """Add an emerging personality trait"""
        data = self._load_json(self.growth_journal_path)
        if 'personality_traits' not in data:
            data['personality_traits'] = []
        
        if trait not in data['personality_traits']:
            data['personality_traits'].append(trait)
            self._save_json(self.growth_journal_path, data)
