from capabilities.web import Web

def test_web():
    print("--- Testing Web Capability ---")
    try:
        web = Web()
        
        # 1. Search
        print("\n1. Google Search:")
        results = web.google_search("Python programming", num_results=2)
        if results:
            print(f"✅ Found {len(results)} results: {results}")
        else:
            print("⚠️ Search returned no results (or failed)")
            
        # 2. Read (if we have a result)
        if results:
            print("\n2. Read Page:")
            content = web.read_page(results[0])
            if content and not content.startswith("Error"):
                print(f"✅ Read success ({len(content)} chars)")
            else:
                print("❌ Read failed")
                
    except ImportError:
        print("❌ Missing dependencies! Run: pip install requests beautifulsoup4 googlesearch-python")
    except Exception as e:
        print(f"❌ Verification failed: {e}")

if __name__ == "__main__":
    test_web()
