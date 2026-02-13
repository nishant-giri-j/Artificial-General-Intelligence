import sys
import unittest
from unittest.mock import MagicMock, patch

# Add project root
sys.path.insert(0, ".")

from core.agent import AutonomousAgent

class TestAgentRetry(unittest.TestCase):
    def setUp(self):
        self.mock_llm = MagicMock()
        self.mock_memory = MagicMock()
        self.mock_executor = MagicMock()
        self.mock_avatar = MagicMock()
        self.mock_tool_creator = MagicMock()
        
    def test_agent_retry_loop(self):
        """Test that Agent retries when method fails"""
        print("\n--- Testing Agent ReAct Loop ---")
        
        # Patch dependencies
        with patch('core.agent.LLM', return_value=self.mock_llm), \
             patch('core.agent.Memory', return_value=self.mock_memory), \
             patch('core.agent.Executor', return_value=self.mock_executor), \
             patch('core.agent.Avatar', return_value=self.mock_avatar), \
             patch('core.agent.ToolCreator', return_value=self.mock_tool_creator):
            
            # Configure mocks BEFORE init
            self.mock_memory.get_growth_status.return_value = {
                'birth_date': '2023-01-01',
                'current_stage': 'test',
                'interaction_count': 0
            }
            # Extended side effects to prevent StopIteration
            self.mock_memory.get_tool.side_effect = [
                {'file_path': 'bad.py'}, # Attempt 1
                None, None, None
            ]
            self.mock_executor.execute_python_script.return_value = (False, "", "Runtime Error")
            self.mock_llm.ask.side_effect = [
                {'need_tool': True, 'tool_name': 'bad_tool'}, # Attempt 1
                {'response': 'I fixed it.'},      # Attempt 2
                {'response': 'Extra 1'}, {'response': 'Extra 2'}
            ]

            # Init Agent
            agent = AutonomousAgent()
            
            # Build context mock to avoid side effects there
            agent._build_context = MagicMock(return_value={})
            
            # Run
            print("Starting process_request...")
            response = agent.process_request("Fix this")
            print("Finished process_request")
            
            # Validate
            print(f"LLM Ask called {self.mock_llm.ask.call_count} times")
            self.assertTrue(self.mock_llm.ask.call_count >= 2, "Agent should retry (call LLM at least twice)")
            print("✅ Agent correctly retried after tool failure")

if __name__ == '__main__':
    unittest.main()
