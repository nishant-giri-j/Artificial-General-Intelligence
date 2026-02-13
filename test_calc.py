import subprocess
import time
import os

def test_launch(cmd_name):
    print(f"Testing launch with: {cmd_name}")
    try:
        # Use shell=True for 'start' command
        subprocess.Popen(f'start {cmd_name}', shell=True)
        print("Command executed. Waiting 3 seconds...")
        time.sleep(3)
        
        # Check if process is running
        # On windows, tasklist is useful
        output = subprocess.check_output('tasklist', shell=True).decode()
        
        if "CalculatorApp.exe" in output or "calc.exe" in output:
            print(f"SUCCESS: Calculator appears to be running!")
            return True
        else:
            print("FAILURE: Calculator process not found in tasklist.")
            return False
            
    except Exception as e:
        print(f"Exception: {e}")
        return False

print("--- Test 1: 'calculator' ---")
if not test_launch("calculator"):
    print("\n--- Test 2: 'calc' ---")
    test_launch("calc")
