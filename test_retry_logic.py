import sys
import unittest
from unittest.mock import MagicMock, patch

# Add project root
sys.path.insert(0, ".")

from core.agent import AutonomousAgent
from capabilities.tool_creator import ToolCreator

class TestRetryLogic(unittest.TestCase):
    def setUp(self):
        # Mock dependencies to avoid actual LLM calls
        self.mock_llm = MagicMock()
        self.mock_memory = MagicMock()
        self.mock_executor = MagicMock()
        
    def test_tool_creator_retry(self):
        """Test that ToolCreator retries when tool fails"""
        print("\n--- Testing Tool Creator Retry Logic ---")
        creator = ToolCreator(self.mock_llm, self.mock_executor, self.mock_memory)
        
        # Setup mocks
        # 1st call: returns code
        self.mock_llm.ask.return_value = {"tool_code": "print('fail')"}
        
        # 1st execution: FAILS
        self.mock_executor.save_tool.return_value = "dummy_path.py"
        self.mock_executor.execute_python_script.side_effect = [
            (False, "", "Syntax Error: Unexpected EOF"), # 1st attempt fails
            (True, "Success", "")                         # 2nd attempt succeeds
        ]
        
        # Run
        result = creator.create_tool("test tool", "test_tool")
        
        # Initial call + Retry call = 2 calls to ask()
        self.assertTrue(self.mock_llm.ask.call_count >= 2, "Should have retried LLM call")
        print("✅ ToolCreator correctly retried on failure")

if __name__ == '__main__':
    unittest.main()
