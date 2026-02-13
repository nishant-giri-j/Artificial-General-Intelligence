"""
Test File Search Capability
"""
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from capabilities.filesystem import FileSystem

print("Testing FileSystem Capability...")
fs = FileSystem()

# Create a dummy file to find
test_file = Path("friday_test_search.txt")
with open(test_file, 'w') as f:
    f.write("test")

try:
    print(f"\n1. Searching for '{test_file.name}'...")
    results = fs.search_file(test_file.name, search_path=str(project_root))
    
    if results:
        print(f"✅ Found {len(results)} matches:")
        for r in results:
            print(f"   - {r}")
    else:
        print("❌ No matches found")

finally:
    # Cleanup
    if test_file.exists():
        test_file.unlink()
