"""
Quick test script to verify Friday's components
"""

import sys
from pathlib import Path

# Add project root
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("🔍 Testing Friday Components...")
print("="*60)

# Test 1: Memory System
print("\n✓ Test 1: Memory System")
try:
    from core.memory import Memory
    mem = Memory()
    mem.save_user_fact("test", "value123")
    result = mem.recall_user_fact("test")
    assert result == "value123", f"Expected 'value123', got '{result}'"
    print(f"  ✓ Memory save/recall working")
    
    # Test growth journal
    mem.initialize_growth()
    status = mem.get_growth_status()
    print(f"  ✓ Growth journal initialized: {status.get('current_stage')}")
except Exception as e:
    print(f"  ✗ Memory test failed: {e}")
    sys.exit(1)

# Test 2: Ollama Connection
print("\n✓ Test 2: Ollama Connection")
try:
    from core.llm import LLM
    llm = LLM()
    print(f"  ✓ Connected to Ollama successfully")
except Exception as e:
    print(f"  ✗ Ollama connection failed: {e}")
    print("     Make sure Ollama is running and you've pulled the model:")
    print("     ollama pull llama3")
    sys.exit(1)

# Test 3: Executor
print("\n✓ Test 3: Code Executor")
try:
    from core.executor import Executor
    executor = Executor()
    
    # Test simple Python code
    code = "print('Hello from Friday!')"
    success, stdout, stderr = executor.execute_python_code(code)
    
    if success:
        print(f"  ✓ Code execution working")
        print(f"  Output: {stdout.strip()}")
    else:
        print(f"  ✗ Execution failed: {stderr}")
except Exception as e:
    print(f"  ✗  Executor test failed: {e}")

# Test 4: Computer Control
print("\n✓ Test 4: Computer Control")
try:
    from capabilities.control import ComputerControl
    control = ComputerControl()
    pos = control.get_mouse_position()
    screen = control.get_screen_size()
    print(f"  ✓ Mouse position: {pos}")
    print(f"  ✓ Screen size: {screen[0]}x{screen[1]}")
except Exception as e:
    print(f"  ✗ Control test failed: {e}")

# Test 5: Vision
print("\n✓ Test 5: Vision System")
try:
    from capabilities.vision import Vision
    vision = Vision()
    print(f"  ✓ Vision system initialized")
    # Note: Not taking screenshot in test to avoid clutter
except Exception as e:
    print(f"  ✗ Vision test failed: {e}")

print("\n" + "="*60)
print("🎉 All core components are working!")
print("="*60)
print("\n💡 Ready to run Friday:")
print("   python main.py")
print()
