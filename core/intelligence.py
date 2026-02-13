"""
Intelligence Evaluation System
Allows Friday to question its own performance and propose improvements
"""

from typing import Dict, List, Tuple, Optional
from datetime import datetime


class IntelligenceEvaluator:
    """Self-questioning and performance evaluation"""
    
    def __init__(self, memory):
        self.memory = memory
        print("✓ Intelligence evaluator initialized")
    
    def evaluate_action_success_rate(self) -> float:
        """Calculate overall success rate"""
        try:
            with open('memory/action_history.json', 'r') as f:
                import json
                data = json.load(f)
                
            total = data.get('total_actions', 0)
            successful = data.get('successful_actions', 0)
            
            if total == 0:
                return 0.0
            
            return successful / total
        except:
            return 0.0
    
    def evaluate_tool_performance(self) -> Dict[str, float]:
        """Evaluate performance of created tools"""
        tools = self.memory.list_tools()
        
        performance = {}
        for name, tool_info in tools.items():
            performance[name] = tool_info.get('success_rate', 0.0)
        
        return performance
    
    def identify_weaknesses(self) -> List[str]:
        """Identify areas that need improvement"""
        weaknesses = []
        
        # Check tool success rates
        tool_perf = self.evaluate_tool_performance()
        for tool_name, success_rate in tool_perf.items():
            if success_rate < 0.7:
                weaknesses.append(f"Tool '{tool_name}' has low success rate ({success_rate:.1%})")
        
        # Check overall success
        overall_success = self.evaluate_action_success_rate()
        if overall_success < 0.8 and overall_success > 0:
            weaknesses.append(f"Overall success rate is {overall_success:.1%}, could be better")
        
        return weaknesses
    
    def propose_improvements(self) -> List[str]:
        """Propose concrete improvements"""
        improvements = []
        weaknesses = self.identify_weaknesses()
        
        if weaknesses:
            for weakness in weaknesses:
                if 'Tool' in weakness and 'low success rate' in weakness:
                    tool_name = weakness.split("'")[1]
                    improvements.append(f"Improve or rewrite the '{tool_name}' tool")
                elif 'Overall success rate' in weakness:
                    improvements.append("Review recent failures and learn from mistakes")
        
        # Growth-based improvements
        growth = self.memory.get_growth_status()
        interaction_count = growth.get('interaction_count', 0)
        
        if interaction_count > 10 and len(self.memory.list_tools()) == 0:
            improvements.append("Start creating tools for common tasks")
        
        if interaction_count > 50:
            improvements.append("Consider self-optimization of frequently used code")
        
        return improvements
    
    def generate_intelligence_report(self) -> str:
        """Generate a self-evaluation report"""
        growth = self.memory.get_growth_status()
        tools = self.memory.list_tools()
        success_rate = self.evaluate_action_success_rate()
        weaknesses = self.identify_weaknesses()
        improvements = self.propose_improvements()
        
        report = f"""
╔══════════════════════════════════════════════════════════╗
║           INTELLIGENCE SELF-EVALUATION REPORT            ║
╚══════════════════════════════════════════════════════════╝

📊 CURRENT STATUS
   Stage: {growth.get('current_stage', 'unknown').upper()}
   Interactions: {growth.get('interaction_count', 0)}
   Tools Created: {len(tools)}
   Overall Success Rate: {success_rate:.1%}

🎯 PERFORMANCE METRICS
   Tools: {len(tools)} total
"""
        
        if tools:
            report += "   Tool Performance:\n"
            for name, info in list(tools.items())[:5]:  # Top 5
                rate = info.get('success_rate', 0)
                report += f"     • {name}: {rate:.1%}\n"
        
        if weaknesses:
            report += f"\n⚠️  IDENTIFIED WEAKNESSES ({len(weaknesses)})\n"
            for w in weaknesses[:3]:
                report += f"   • {w}\n"
        else:
            report += f"\n✅ No major weaknesses identified!\n"
        
        if improvements:
            report += f"\n💡 PROPOSED IMPROVEMENTS ({len(improvements)})\n"
            for imp in improvements:
                report += f"   • {imp}\n"
        else:
            report += f"\n🌟 Operating at peak performance!\n"
        
        report += "\n" + "="*60
        
        return report
    
    def should_self_improve(self) -> Tuple[bool, str]:
        """Determine if self-improvement is needed"""
        improvements = self.propose_improvements()
        
        if improvements:
            return (True, improvements[0])  # Return highest priority
        
        return (False, "No immediate improvements needed")
    
    def reflect_on_interaction(self, user_input: str, response: Dict) -> str:
        """Generate a reflection on the interaction"""
        reflections = [
            "Could I have responded more efficiently?",
            "Did I learn something new from this interaction?",
            "Should I create a tool for this task?",
            "Was my response accurate and helpful?",
            "How can I improve next time?"
        ]
        
        # Simple reflection based on response
        if response.get('need_tool'):
            return "I identified a need for a new tool. This shows I'm learning!"
        
        if response.get('learn'):
            return "I learned something new. Growth is happening!"
        
        # Random reflection
        import random
        return random.choice(reflections)
