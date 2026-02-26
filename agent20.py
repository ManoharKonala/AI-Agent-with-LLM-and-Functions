"""
AI Calculator Agent - With Hugging Face Fallback
Primary: Gemini API
Fallback: Hugging Face (open source models)
"""
import os
from google import genai
from google.genai import types
from huggingface_hub import InferenceClient
import re

# ==========================================
# CALCULATOR TOOLS (The Agent's Actions)
# ==========================================

def calculator_add(a: float, b: float) -> float:
    """Add two numbers together."""
    result = a + b
    print(f"   🔢 TOOL: add({a}, {b}) = {result}")
    return result

def calculator_subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    result = a - b
    print(f"   🔢 TOOL: subtract({a}, {b}) = {result}")
    return result

def calculator_multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    result = a * b
    print(f"   🔢 TOOL: multiply({a}, {b}) = {result}")
    return result

def calculator_divide(a: float, b: float) -> float:
    """Divide a by b."""
    if b == 0:
        return "Error: Cannot divide by zero"
    result = a / b
    print(f"   🔢 TOOL: divide({a}, {b}) = {result}")
    return result

# ==========================================
# SIMPLE CALCULATOR PARSER (For HF Fallback)
# ==========================================

def parse_and_calculate(text: str) -> str:
    """
    Simple parser to extract math operations from text
    Used when Gemini is unavailable
    """
    text = text.lower()
    
    # Extract numbers
    numbers = re.findall(r'\d+\.?\d*', text)
    if len(numbers) < 2:
        return "Need at least 2 numbers to calculate"
    
    nums = [float(n) for n in numbers]
    
    # Detect operations
    operations = []
    if 'add' in text or 'plus' in text or 'sum' in text:
        operations.append('add')
    if 'subtract' in text or 'minus' in text:
        operations.append('subtract')
    if 'multiply' in text or 'times' in text or 'product' in text:
        operations.append('multiply')
    if 'divide' in text or 'divided' in text:
        operations.append('divide')
    
    # Execute operations
    result = nums[0]
    for i, op in enumerate(operations):
        if i + 1 < len(nums):
            if op == 'add':
                result = calculator_add(result, nums[i + 1])
            elif op == 'subtract':
                result = calculator_subtract(result, nums[i + 1])
            elif op == 'multiply':
                result = calculator_multiply(result, nums[i + 1])
            elif op == 'divide':
                result = calculator_divide(result, nums[i + 1])
    
    # If no operations detected, try to add all numbers
    if not operations:
        result = nums[0]
        for n in nums[1:]:
            result = calculator_add(result, n)
    
    return str(result)

# ==========================================
# AI CALCULATOR AGENT WITH FALLBACK
# ==========================================

class AICalculatorAgent:
    """
    AI-powered calculator with automatic fallback
    Primary: Gemini (smart function calling)
    Fallback: Hugging Face (open source LLM + simple parser)
    """
    
    def __init__(self, gemini_key: str, hf_token: str):
        print("🤖 Initializing AI Calculator Agent...")
        
        # Primary: Gemini
        try:
            self.gemini_client = genai.Client(api_key=gemini_key)
            self.gemini_tools = [
                calculator_add,
                calculator_subtract,
                calculator_multiply,
                calculator_divide
            ]
            self.gemini_available = True
            print("   ✅ Primary Brain: Gemini (ready)")
        except Exception as e:
            self.gemini_available = False
            print(f"   ⚠️  Primary Brain: Gemini (unavailable - {e})")
        
        # Fallback: Hugging Face
        try:
            self.hf_client = InferenceClient(token=hf_token)
            self.hf_available = True
            print("   ✅ Fallback Brain: Hugging Face (ready)")
        except Exception as e:
            self.hf_available = False
            print(f"   ⚠️  Fallback Brain: Hugging Face (unavailable - {e})")
        
        print("\n✅ Agent ready! I can add, subtract, multiply, and divide.")
        print("   Will automatically switch between Gemini and HuggingFace.\n")
    
    def calculate_with_gemini(self, user_input: str) -> str:
        """Use Gemini with function calling"""
        response = self.gemini_client.models.generate_content(
            model='gemini-2.0-flash',
            contents=user_input,
            config=types.GenerateContentConfig(
                tools=self.gemini_tools,
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    disable=False
                )
            )
        )
        return response.text
    
    def calculate_with_hf(self, user_input: str) -> str:
        """Use Hugging Face with simple parser"""
        # Use HF LLM to understand the query
        prompt = f"""You are a calculator assistant. Extract the mathematical operation from this request:
"{user_input}"

Respond with ONLY the mathematical expression using these operations: add, subtract, multiply, divide
Example: "add 5 and 3" or "multiply 10 by 2 then add 5"
"""
        
        try:
            # Get LLM response
            messages = [{"role": "user", "content": prompt}]
            response = self.hf_client.chat.completions.create(
                model="meta-llama/Llama-3.2-3B-Instruct",
                messages=messages,
                max_tokens=100
            )
            
            llm_output = response.choices[0].message.content
            print(f"   🧠 HF Brain understood: {llm_output}")
            
            # Parse and calculate
            result = parse_and_calculate(llm_output)
            return result
            
        except Exception as e:
            # If HF LLM fails, use direct parsing
            print(f"   ⚠️  HF LLM failed, using direct parsing")
            return parse_and_calculate(user_input)
    
    def calculate(self, user_input: str) -> str:
        """
        Process calculation with automatic fallback
        """
        print(f"💭 You asked: '{user_input}'")
        
        # Try Gemini first
        if self.gemini_available:
            try:
                print("🧠 Using Primary Brain (Gemini)...")
                result = self.calculate_with_gemini(user_input)
                print(f"✅ Result: {result}\n")
                return result
            except Exception as e:
                error_str = str(e)
                # Check if it's a quota error
                if '429' in error_str or 'quota' in error_str.lower():
                    print(f"   ⚠️  Gemini quota exceeded!")
                    self.gemini_available = False  # Disable for this session
                else:
                    print(f"   ⚠️  Gemini error: {e}")
                
                print("   🔄 Switching to Fallback Brain (HuggingFace)...")
        
        # Fallback to Hugging Face
        if self.hf_available:
            try:
                print("🧠 Using Fallback Brain (HuggingFace)...")
                result = self.calculate_with_hf(user_input)
                print(f"✅ Result: {result}\n")
                return result
            except Exception as e:
                print(f"   ❌ HuggingFace error: {e}")
                # Last resort: direct parsing
                print("   🔧 Using direct calculation parser...")
                result = parse_and_calculate(user_input)
                print(f"✅ Result: {result}\n")
                return result
        else:
            # No HF available, use direct parser
            print("🔧 Using direct calculation parser...")
            result = parse_and_calculate(user_input)
            print(f"✅ Result: {result}\n")
            return result

# ==========================================
# INTERACTIVE LOOP
# ==========================================

def main():
    """Run the interactive calculator"""
    
    # API Keys
    GEMINI_API_KEY = "[ENCRYPTION_KEY]"
    HF_TOKEN =  "hf_token"
    
    # Create agent
    agent = AICalculatorAgent(GEMINI_API_KEY, HF_TOKEN)
    
    # Welcome message
    print("=" * 60)
    print("   🧮 AI CALCULATOR AGENT (WITH FALLBACK)")
    print("=" * 60)
    print("\nHow to use:")
    print("  • Type natural language: 'add 5 and 3'")
    print("  • Complex expressions: 'multiply 10 by 2 then add 5'")
    print("  • Chain operations: 'subtract 3 from 10 and divide by 2'")
    print("  • Type 'quit' or 'exit' to stop")
    print("\n" + "=" * 60 + "\n")
    
    # Interactive loop
    while True:
        try:
            # Get user input
            user_input = input("🧮 Enter calculation (or 'quit'): ").strip()
            
            # Check for exit
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye! Thanks for using AI Calculator!")
                break
            
            # Skip empty input
            if not user_input:
                continue
            
            # Process calculation
            agent.calculate(user_input)
            
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}\n")

if __name__ == "__main__":
    main()