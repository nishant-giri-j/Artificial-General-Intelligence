from capabilities.filesystem import FileSystem
import os

def test_file_ops():
    fs = FileSystem()
    test_file = "test_ops.txt"
    renamed_file = "test_ops_renamed.txt"
    
    # 1. Test Create/Write
    print("--- Testing Write ---")
    if fs.write_to_file(test_file, "Hello World"):
        print("✅ Write success")
    else:
        print("❌ Write failed")
        return

    # 2. Test Rename
    print("\n--- Testing Rename ---")
    if fs.rename_file(test_file, "test_ops_renamed.txt"):
        print("✅ Rename success")
    else:
        print("❌ Rename failed")
        
    # 3. Test Delete
    print("\n--- Testing Delete ---")
    if fs.delete_file(renamed_file):
        print("✅ Delete success")
    else:
        print("❌ Delete failed")

if __name__ == "__main__":
    test_file_ops()
