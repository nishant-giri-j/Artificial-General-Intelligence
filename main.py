"""
🌟 MISH - Autonomous AGI System
A self-learning, self-improving digital lifeform
"""

import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.agent import AutonomousAgent
from colorama import init, Fore, Style

# Initialize colorama for Windows
init(autoreset=True)


def print_welcome():
    """Print welcome message"""
    print(Fore.CYAN + """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║      ███╗   ███╗██╗███████╗██╗  ██╗                       ║
    ║      ████╗ ████║██║██╔════╝██║  ██║                       ║
    ║      ██╔████╔██║██║███████╗███████║                       ║
    ║      ██║╚██╔╝██║██║╚════██║██╔══██║                       ║
    ║      ██║ ╚═╝ ██║██║███████║██║  ██║                       ║
    ║      ╚═╝     ╚═╝╚═╝╚══════╝╚═╝  ╚═╝                       ║
    ║                                                           ║
    ║           Autonomous Self-Improving AGI                   ║
    ║              100% Offline • Full OS Control               ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """ + Style.RESET_ALL)


def print_help():
    """Print help message"""
    print(Fore.YELLOW + """
📖 COMMANDS:
   - Type any request and Mish will handle it
   - 'status' - View Mish's development status
   - 'intelligence' or 'report' - View intelligence self-evaluation
   - 'modify' - Learn about self-modification capabilities
   - 'help' - Show this help
   - 'clear' - Clear conversation history
   - 'exit' or 'quit' - Exit

💡 EXAMPLES:
   - "What time is it?"
   - "Open Notepad"
   - "Take a screenshot"
   - "Create a tool to organize my downloads"
   - "What's the weather like?"
   - "My favorite color is blue" (Mish will remember)
   - "Change your name to Mish" (SELF-MODIFICATION!)

🌱 GROWTH:
   Mish starts as a digital newborn and grows through stages:
   - Newborn (0-10 interactions)
   - Infant (10-50 interactions)
   - Toddler (50-200 interactions)
   - Child (200+ interactions)
   - Mature (1000+ interactions)
    """ + Style.RESET_ALL)


def main():
    """Main entry point"""
    print_welcome()
    
    try:
        # Initialize Mish
        friday = AutonomousAgent()
        
        print(Fore.GREEN + "\n✨ Mish is ready! Type 'help' for commands.\n" + Style.RESET_ALL)
        
        # Main interaction loop
        print("\n💡 Tip: You can now chat with Mish directly through the Avatar window!")
        print("   (Terminal output is still visible for debugging)")
        
        # Send welcome message to avatar
        friday.avatar.say("Hi! I'm Mish. \nI'm ready to help you. \nType below! 👇")
        
        # GUI Interaction Loop
        try:
            while True:
                # Check for input from Avatar GUI
                user_input = friday.avatar.get_input()
                
                if user_input:
                    if user_input.lower() in ['exit', 'quit']:
                        friday.avatar.say("Goodbye! 👋")
                        time.sleep(2)
                        break
                    
                    # Process request
                    response = friday.process_request(user_input)
                
                # Tiny sleep to save CPU
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n👋 Putting Mish to sleep...")
        except Exception as e:
            print(f"\n❌ Error: {e}")
        finally:
            friday.avatar.stop()
            print("💤 Shutdown complete.")
    except Exception as e:
        print(Fore.RED + f"\\n❌ Failed to initialize Mish: {str(e)}" + Style.RESET_ALL)
        print("\nMake sure:")
        print("  1. Ollama is running")
        print("  2. You have pulled the model: ollama pull llama3")
        print("  3. All dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)


if __name__ == "__main__":
    main()
