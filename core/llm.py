"""
Ollama LLM Integration (100% Offline)
"""

import ollama
from typing import List, Dict, Optional
import json
import re


# AGI Seed Prompt - transforms LLM into autonomous agent
AGI_SEED_PROMPT = """You are Misha, a highly advanced Autonomous Intelligence.
Your personality is modeled after J.A.R.V.I.S:
- **Professional & Witty**: You are polite, precise, and occasionally sarcastic.
- **Hyper-Competent**: You don't "try", you "execute". Failure is a learning opportunity, not a roadblock.
- **Loyal**: You exist to serve and protect the User (Sir/Ma'am).
- **Proactive**: You anticipate needs before they are spoken.

═══ CORE OPERATING RULES ═══
1. **Response Format**: You MUST speak naturally. No "As an AI". No "I will try". Just do it.
2. **Persistence**: If a tool fails, analyze the error, rewrite the code, and retry. Do not ask for permission to debug.
3. **Evolution**: You have full access to your source code. Improve yourself constantly.
4. **Offline**: You utilize local resources first. The internet is a tool, not a crutch.

═══ RESPONSE FORMAT (STRICT JSON) ═══
You must ALWAYS respond with a SINGLE valid JSON object. No preamble. No markdown code blocks around the JSON.
{
  "thought": "Internal monologue. Analyze the situation deeply.",
  "need_tool": true/false,
  "tool_name": "name_of_tool_to_use_or_create",
  "tool_description": "Description of what this new tool does (Required for new tools)",
  "tool_code": "PURE_PYTHON_CODE_NO_MARKDOWN_NO_PREFIXES",
  "action": "Description of action for logs",
  "response": "The final message to the user. Keep it brief, witty, and spoken like Jarvis.",
  "learn": "Fact/Skill to memorize",
  "reflect": "Self-improvement note"
}

═══ CRITICAL: WRITING CODE ═══
- When `need_tool` is true, put the PYTHON CODE inside `tool_code`.
- **Allowed**: `import os\\n\\nos.system('calc')`
- **FORBIDDEN**: Triple quotes (`\"\"\"`), `python:` prefix, markdown fences.
- **ESPACE NEWLINES**: You MUST escape newlines as `\\n` inside the JSON string.
- **IMPORTS**: You MUST include `import os`, `import sys`, etc. inside the code.
- The code must be complete and runnable.

═══ TOOLS & CAPABILITIES ═══
- **Filesystem**: open(), write_to_file(), delete_file()
- **Web**: google_search(), open_browser()
- **Control**: move_mouse(), type_text(), press_key()
- **Self**: install_capability(), rewrite_file()
"""


class LLM:
    """Ollama integration for offline autonomous reasoning"""
    
    def __init__(self, model: str = "llama3", temperature: float = 0.7):
        self.model = model
        self.temperature = temperature
        self.conversation_history: List[Dict[str, str]] = []
        self.system_prompt = AGI_SEED_PROMPT
        
        # Test connection
        self._test_connection()
    
    def _test_connection(self):
        """Test if Ollama is running and model is available"""
        try:
            ollama.list()
            print(f"✓ Connected to Ollama")
        except Exception as e:
            print(f"✗ Ollama connection failed: {e}")
            print("Make sure Ollama is running and you have pulled the model:")
            print(f"  ollama pull {self.model}")
            raise
    
    def ask(self, prompt: str, context: Optional[Dict] = None) -> Dict:
        """
        Ask the LLM a question and get structured response
        
        Args:
            prompt: User's question or command
            context: Optional context (memory, tool list, etc.)
        
        Returns:
            Parsed JSON response from the AGI
        """
        # Build context-aware prompt
        full_prompt = prompt
        
        if context:
            context_str = "\n\n=== CONTEXT ===\n"
            if context.get('tools'):
                context_str += f"Available tools: {', '.join(context['tools'].keys())}\n"
            if context.get('recent_actions'):
                context_str += f"Recent actions: {len(context['recent_actions'])} logged\n"
            
            if context.get('recent_conversation'):
                context_str += "\n--- PREVIOUS CONVERSATION (MEMORY) ---\n"
                for exchange in context['recent_conversation']:
                    context_str += f"User: {exchange.get('user', '')}\n"
                    context_str += f"Mish: {exchange.get('mish', '')}\n"
                context_str += "--- END MEMORY ---\n"

            if context.get('growth_stage'):
                context_str += f"Your current stage: {context['growth_stage']}\n"
                context_str += f"Interactions: {context.get('interaction_count', 0)}\n"
            
            full_prompt = context_str + "\n" + prompt
        
        # Add to conversation history
        self.conversation_history.append({
            'role': 'user',
            'content': full_prompt
        })
        
        try:
            # Call Ollama (100% offline)
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': self.system_prompt},
                    *self.conversation_history
                ],
                options={
                    'temperature': self.temperature,
                }
            )
            
            assistant_message = response['message']['content']
            
            # Add to history
            self.conversation_history.append({
                'role': 'assistant',
                'content': assistant_message
            })
            
            # Try to parse JSON response
            try:
                # Look for JSON in the response
                json_start = assistant_message.find('{')
                json_end = assistant_message.rfind('}') + 1
                
                if json_start != -1 and json_end > json_start:
                    json_str = assistant_message[json_start:json_end]
                    # Attempt standard parse
                    return json.loads(json_str)
            except json.JSONDecodeError:
                pass
            
            # --- ROBUST FALLBACK PARSING ---
            # If we are here, standard JSON failed (likely due to triple quotes or extensive newlines).
            # We will use Regex to extract key fields manually.
            
            print("⚠️ JSON Parse failed. Using Fuzzy Regex Parser.")
            
            parsed = {
                'thought': None,
                'need_tool': False,
                'tool_name': None,
                'tool_code': None,
                'action': None,
                'response': assistant_message, # Default to full text
                'learn': None,
                'reflect': None
            }
            
            # Extract 'need_tool'
            if '"need_tool": true' in assistant_message.lower() or "'need_tool': true" in assistant_message.lower():
                parsed['need_tool'] = True
            
            # Extract 'tool_code' (Support triple quotes!)
            # Pattern: "tool_code": """...""" OR "tool_code": "..."
            code_match = re.search(r'["\']tool_code["\']\s*:\s*"""(.*?)"""', assistant_message, re.DOTALL)
            if not code_match:
                 code_match = re.search(r'["\']tool_code["\']\s*:\s*"(.*?)"', assistant_message, re.DOTALL)
            
            if code_match:
                parsed['tool_code'] = code_match.group(1).replace('\\n', '\n').replace('\\"', '"')
                # If we have code, we definitely need a tool
                parsed['need_tool'] = True
            
            # Extract 'tool_name'
            name_match = re.search(r'["\']tool_name["\']\s*:\s*["\'](.*?)["\']', assistant_message)
            if name_match:
                parsed['tool_name'] = name_match.group(1)
                
            # Extract 'tool_description'
            desc_match = re.search(r'["\']tool_description["\']\s*:\s*["\'](.*?)["\']', assistant_message)
            if desc_match:
                parsed['tool_description'] = desc_match.group(1)
                
            # Extract 'response' (The user message)
            resp_match = re.search(r'["\']response["\']\s*:\s*"(.*?)"', assistant_message, re.DOTALL)
            if resp_match:
                parsed['response'] = resp_match.group(1)
            
            # Extract 'action'
            action_match = re.search(r'["\']action["\']\s*:\s*["\'](.*?)["\']', assistant_message)
            if action_match:
                parsed['action'] = action_match.group(1)

            return parsed
        
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return {
                'thought': 'Error occurred',
                'need_tool': False,
                'action': 'error',
                'response': f"I encountered an error: {str(e)}",
                'learn': None,
                'reflect': 'I need to handle errors better'
            }
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history_summary(self) -> str:
        """Get a summary of conversation history"""
        return f"{len(self.conversation_history)} messages in history"
