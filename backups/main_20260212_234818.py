"""
🌟 FRIDAY - Autonomous AGI System
A self-learning, self-improving digital lifeform
"""

import sys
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
    ║    ███████╗██████╗ ██╗██████╗  █████╗ ██╗   ██╗         ║
    ║    ██╔════╝██╔══██╗██║██╔══██╗██╔══██╗╚██╗ ██╔╝         ║
    ║    █████╗  ██████╔╝██║██║  ██║███████║ ╚████╔╝          ║
    ║    ██╔══╝  ██╔══██╗██║██║  ██║██╔══██║  ╚██╔╝           ║
    ║    ██║     ██║  ██║██║██████╔╝██║  ██║   ██║            ║
    ║    ╚═╝     ╚═╝  ╚═╝╚═╝╚═════╝ ╚═╝  ╚═╝   ╚═╝            ║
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
   - Type any request and Friday will handle it
   - 'status' - View Friday's development status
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
   - "My favorite color is blue" (Friday will remember)
   - "Change your name to Mish" (SELF-MODIFICATION!)

🌱 GROWTH:
   Friday starts as a digital newborn and grows through stages:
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
        # Initialize Friday
        friday = AutonomousAgent()
        
        print(Fore.GREEN + "\n✨ Friday is ready! Type 'help' for commands.\n" + Style.RESET_ALL)
        
        # Main interaction loop
        while True:
            try:
                # Get user input
                user_input = input(Fore.CYAN + "You: " + Style.RESET_ALL).strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print(Fore.YELLOW + "\n👋 Goodbye! Friday will remember everything when you return.\n" + Style.RESET_ALL)
                    break
                
                elif user_input.lower() == 'help':
                    print_help()
                    continue
                
                elif user_input.lower() == 'status':
                    print(friday.get_status())
                    continue
                
                elif user_input.lower() in ['intelligence', 'report', 'evaluate']:
                    report = friday.intelligence.generate_intelligence_report()
                    print(report)
                    continue
                
                elif user_input.lower() in ['modify', 'self-mod']:
                    print(Fore.YELLOW + "\n🔧 SELF-MODIFICATION CAPABILITIES:\n" + Style.RESET_ALL)
                    print("Friday can modify its own code! Try:")
                    print("  • 'change your name to [NewName]'")
                    print("  • 'rename yourself to [NewName]'")
                    print("\nFriday will backup all files before modification.")
                    print("All changes require program restart to take effect.\n")
                    continue
                
                elif user_input.lower() == 'clear':
                    friday.llm.clear_history()
                    print(Fore.GREEN + "✓ Conversation history cleared (memories retained)\n" + Style.RESET_ALL)
                    continue
                
                # Process request
                response = friday.process_request(user_input)
                
            except KeyboardInterrupt:
                print(Fore.YELLOW + "\n\n👋 Goodbye! Friday will remember everything when you return.\n" + Style.RESET_ALL)
                break
            
            except Exception as e:
                print(Fore.RED + f"\n❌ Error: {str(e)}\n" + Style.RESET_ALL)
                print("Friday is still learning. Please try again.")
    
    except Exception as e:
        print(Fore.RED + f"\n❌ Failed to initialize Friday: {str(e)}" + Style.RESET_ALL)
        print("\nMake sure:")
        print("  1. Ollama is running")
        print("  2. You have pulled the model: ollama pull llama3")
        print("  3. All dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)


if __name__ == "__main__":
    main()
