import os
import sys
import math
import re
import speech_recognition as sr
import pyttsx3
from openai import OpenAI
import google.generativeai as genai

# ==========================================
# ⚙️ CONFIGURATION & KEYS
# ==========================================
# Set your keys here. 
# SECURITY NOTE: In a real app, use os.getenv("KEY_NAME")
OPENAI_KEY = "YOUR_OPENAI_API_KEY_HERE" 
GEMINI_KEY = "YOUR_GOOGLE_GEMINI_KEY_HERE" 

# Choose your default AI Brain: "openai" or "gemini"
DEFAULT_BRAIN = "gemini" 

# ==========================================
# 🧠 AI HANDLERS
# ==========================================
class Brain:
    def __init__(self, provider):
        self.provider = provider
        self.openai_client = None
        
        # Setup OpenAI
        if self.provider == "openai":
            if OPENAI_KEY == "YOUR_OPENAI_API_KEY_HERE":
                print("⚠️  ERROR: OpenAI Key missing.")
            else:
                self.openai_client = OpenAI(api_key=OPENAI_KEY)

        # Setup Gemini
        if self.provider == "gemini":
            if GEMINI_KEY == "YOUR_GOOGLE_GEMINI_KEY_HERE":
                print("⚠️  ERROR: Gemini Key missing.")
            else:
                genai.configure(api_key=GEMINI_KEY)
                self.gemini_model = genai.GenerativeModel('gemini-pro')

    def ask(self, prompt, system_instruction):
        """Sends the prompt to the selected AI provider."""
        try:
            if self.provider == "openai":
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0
                )
                return response.choices[0].message.content.strip()

            elif self.provider == "gemini":
                # Gemini doesn't use "system" roles the same way in the basic API, 
                # so we prepend the instruction to the user prompt.
                full_prompt = f"{system_instruction}\n\nUser Question: {prompt}"
                response = self.gemini_model.generate_content(full_prompt)
                return response.text.strip()
                
        except Exception as e:
            print(f"❌ Brain Error ({self.provider}): {e}")
            return "ERROR"

# ==========================================
# 🎓 THE AGENT CLASS
# ==========================================
class SonicSolverAgent:
    def __init__(self, brain_provider="gemini"):
        self.brain = Brain(brain_provider)
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 160)
        self.recognizer = sr.Recognizer()
        
        print(f"🎓 SonicSolver Agent Initialized using [{brain_provider.upper()}]")

    def speak(self, text):
        print(f"🤖 AI: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def get_input(self):
        """
        Hybrid Input: Defaults to voice, but allows typing if voice fails 
        or if the user prefers 'manual' entry.
        """
        print("\n" + "="*40)
        mode = input("🎤 Press ENTER to Speak, or type 'm' for Manual/Text input: ").strip().lower()
        
        if mode == 'm':
            return input("⌨️  Type your math question: ")
        
        # Voice Mode
        with sr.Microphone() as source:
            print("🎤 Listening...")
            self.recognizer.adjust_for_ambient_noise(source)
            try:
                audio = self.recognizer.listen(source, timeout=5)
                print("⏳ Processing voice...")
                command = self.recognizer.recognize_google(audio)
                print(f"👤 You said: '{command}'")
                return command
            except Exception:
                print("⚠️  Could not hear you.")
                return None

    def solve_manually_if_simple(self, text):
        """
        MANUAL CALCULATION:
        Checks if the input is simple arithmetic (e.g. "50 * 5") and solves it 
        locally without wasting AI tokens.
        """
        # Remove spaces and check if it only contains numbers and basic operators
        clean_text = text.replace(" ", "")
        # Regex to allow only numbers, +, -, *, /, (, ), and decimals
        if re.match(r'^[0-9+\-*/().]+$', clean_text):
            try:
                # Safe(ish) eval for numbers only
                return eval(clean_text)
            except:
                return None
        return None

    def parse_math_logic(self, user_text):
        """Uses AI to turn words into Python Math code."""
        system_prompt = """
        You are a Python math translator.
        1. Convert the user's Natural Language math question into executable Python code.
        2. Use the 'math' library for functions (math.sqrt, math.sin, math.pi).
        3. OUTPUT ONLY THE CODE. NO EXPLANATION.
        
        Examples:
        "Square root of 144" -> math.sqrt(144)
        "50 times 5" -> 50 * 5
        "Sine of 90 degrees" -> math.sin(math.radians(90))
        """
        return self.brain.ask(user_text, system_prompt)

    def calculate(self, expression):
        """Evaluates the code generated by the AI."""
        if not expression or "ERROR" in expression:
            return None
        try:
            # Cleaning code block markers if the AI adds them (common with Gemini)
            expression = expression.replace("```python", "").replace("```", "").strip()
            result = eval(expression, {"__builtins__": None}, {"math": math})
            return result
        except Exception as e:
            print(f"❌ Calculation Error: {e}")
            return None

    def run(self):
        self.speak("Sonic Solver ready. Do you want to use OpenAI or Gemini?")
        choice = input("Select Brain (openai/gemini): ").lower().strip()
        if choice in ["openai", "gemini"]:
            self.brain = Brain(choice)
            self.speak(f"Switched to {choice}.")
        
        while True:
            user_input = self.get_input()
            
            if not user_input:
                continue
                
            if user_input.lower() in ["exit", "quit", "bye"]:
                self.speak("Goodbye!")
                break

            # 1. Try Manual Calculation (Local) first
            # This saves API costs for simple things like "2 + 2"
            manual_result = self.solve_manually_if_simple(user_input)
            
            if manual_result is not None:
                print("⚡ Solved Locally (Manual Mode)")
                self.speak(f"The answer is {manual_result}")
            else:
                # 2. Use AI if it's complex (Word problems, Calculus, etc)
                print("🧠 Routing to AI...")
                math_code = self.parse_math_logic(user_input)
                print(f"🧮 Logic: {math_code}")
                
                answer = self.calculate(math_code)
                if answer is not None:
                    # Round floats for better speech
                    if isinstance(answer, float): answer = round(answer, 4)
                    self.speak(f"The answer is {answer}")
                else:
                    self.speak("I couldn't solve that one.")

# ==========================================
# 🚀 START
# ==========================================
if __name__ == "__main__":
    agent = SonicSolverAgent(DEFAULT_BRAIN)
    agent.run()

    