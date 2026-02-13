from capabilities.web import Web
import tkinter as tk
from threading import Thread
import time

def test_web_direct():
    print("\n--- Testing Direct Web Read ---")
    web = Web()
    content = web.read_page("http://example.com")
    if "Example Domain" in content:
        print("✅ Direct read success")
    else:
        print("❌ Direct read failed")

def test_avatar():
    print("\n--- Testing Avatar Window ---")
    try:
        root = tk.Tk()
        root.overrideredirect(True) # Frameless
        root.geometry("200x200+100+100")
        root.wm_attributes("-topmost", True)
        root.wm_attributes("-transparentcolor", "white")
        
        label = tk.Label(root, text="👁️", font=("Arial", 100), bg="white", fg="#00ff00")
        label.pack()
        
        print("✅ Avatar window created (closing in 2s)")
        root.after(2000, root.destroy)
        root.mainloop()
    except Exception as e:
        print(f"❌ Avatar failed: {e}")

if __name__ == "__main__":
    test_web_direct()
    test_avatar()
