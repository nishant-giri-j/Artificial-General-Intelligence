import sys
import subprocess
import importlib

packages = ["requests", "beautifulsoup4", "googlesearch-python"]

def install(package):
    print(f"Installing {package}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

def check_and_install():
    print(f"Python Executable: {sys.executable}")
    
    for package in packages:
        try:
            # Map import name to package name
            import_name = package
            if package == "beautifulsoup4":
                import_name = "bs4"
            elif package == "googlesearch-python":
                import_name = "googlesearch"
                
            importlib.import_module(import_name)
            print(f"✅ {package} is installed")
        except ImportError:
            print(f"❌ {package} missing. Installing...")
            try:
                install(package)
                print(f"✅ {package} installed successfully")
            except Exception as e:
                print(f"❌ Failed to install {package}: {e}")

if __name__ == "__main__":
    check_and_install()
