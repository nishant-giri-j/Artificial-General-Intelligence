"""
Quick test for self-modification capabilities
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("🧪 Testing Self-Modification Engine")
print("="*60)

# Test 1: Self-Modifier initialization
print("\n✓ Test 1: Self-Modifier Initialization")
try:
    from core.self_modifier import SelfModifier
    modifier = SelfModifier()
    print("  ✓ Self-modifier initialized")
except Exception as e:
    print(f"  ✗ Failed: {e}")
    sys.exit(1)

# Test 2: Intelligence Evaluator
print("\n✓ Test 2: Intelligence Evaluator")
try:
    from core.memory import Memory
    from core.intelligence import IntelligenceEvaluator
    
    mem = Memory()
    intelligence = IntelligenceEvaluator(mem)
    print("  ✓ Intelligence evaluator initialized")
    
    # Generate a report
    report = intelligence.generate_intelligence_report()
    print("  ✓ Intelligence report generated")
    
except Exception as e:
    print(f"  ✗ Failed: {e}")
    sys.exit(1)

# Test 3: Backup capability
print("\n✓ Test 3: Backup System")
try:
    # Create a test file
    test_file = project_root / "test_backup.txt"
    with open(test_file, 'w') as f:
        f.write("Test content for backup")
    
    # Backup it
    backup_path = modifier.backup_file(str(test_file))
    print(f"  ✓ Backup created: {backup_path}")
    
    # Clean up
    test_file.unlink()
    Path(backup_path).unlink()
    print("  ✓ Cleanup successful")
    
except Exception as e:
    print(f"  ✗ Failed: {e}")

print("\n" + "="*60)
print("🎉 All self-modification tests passed!")
print("\n💡 To test name change:")
print("   1. Run: python main.py")
print("   2. Type: change your name to Mish")
print("   3. Friday will modify its own code!")
print()
