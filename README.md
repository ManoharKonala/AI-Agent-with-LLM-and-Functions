# Agentic Calculator

An AI-powered calculator with intelligent function calling, featuring **dual-AI architecture** with automatic fallback from Google Gemini to Hugging Face.

## 🛠️ Tech Stack

- **Primary AI**: Google Gemini (gemini-2.0-flash-exp)
- **Fallback AI**: Hugging Face Inference API (Qwen/QwQ-32B-Preview)
- **Function Calling**: Gemini native function declarations
- **Parsing**: Regex-based mathematical expression parser
- **Language**: Python

## 📁 Project Structure

```
Agentic calculator/
├── agent20.py    # Dual-AI calculator with fallback
└── agent.py      # Original Gemini-only version
```

## 🧠 Architecture

### Dual-AI System

```
User Input
    ↓
Try Gemini (Primary)
    ├─→ Success → Execute Function → Return Result
    └─→ Failure
            ↓
        Fallback to Hugging Face
            ├─→ Parse with Regex
            ├─→ Execute Function
            └─→ Return Result
```

### Why Dual System?

- **Gemini**: Superior function calling, structured responses
- **Hugging Face**: Open-source, always available fallback
- **Automatic fallback**: Zero downtime on API failures

## 🔧 Available Calculator Functions

All operations implemented as Python functions:

```python
calculator_add(a: float, b: float) -> float
calculator_subtract(a: float, b: float) -> float
calculator_multiply(a: float, b: float) -> float
calculator_divide(a: float, b: float) -> float
```

## 💻 Implementation Details

### 1. Function Declarations (Gemini)

```python
tools = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="calculator_add",
                description="Add two numbers together.",
                parameters={
                    "type": "object",
                    "properties": {
                        "a": {"type": "number", "description": "First number"},
                        "b": {"type": "number", "description": "Second number"}
                    },
                    "required": ["a", "b"]
                }
            ),
            # ... other functions
        ]
    )
]
```

**How it works**:
1. User asks: "What is 25 + 17?"
2. Gemini identifies function: `calculator_add`
3. Extracts parameters: `a=25, b=17`
4. Agent executes function
5. Returns result: `42`

### 2. Regex Parser (Hugging Face Fallback)

```python
def parse_and_calculate(text: str):
    # Pattern: "number operator number"
    pattern = r'(\d+\.?\d*)\s*([\+\-\*\/])\s*(\d+\.?\d*)'
    match = re.search(pattern, text)
    
    if match:
        a, op, b = match.groups()
        if op == '+': return calculator_add(float(a), float(b))
        # ... other operators
```

Extracts mathematical expressions from natural language.

### 3. Agent Class

```python
class AICalculatorAgent:
    def __init__(self, gemini_key: str, hf_token: str):
        self.gemini_client = genai.Client(api_key=gemini_key)
        self.hf_client = InferenceClient(model="Qwen/QwQ-32B-Preview", token=hf_token)
    
    def calculate(self, user_input: str):
        try:
            return self.calculate_with_gemini(user_input)
        except:
            print("⚠️ Gemini unavailable, using HuggingFace...")
            return self.calculate_with_hf(user_input)
```

### 4. Function Execution Flow

**Gemini Path**:
```
Input → Gemini API → Function Call Response
         ↓
    Extract function_name + args
         ↓
    Execute: globals()[function_name](**args)
         ↓
    Return result to Gemini
         ↓
    Natural language response
```

**HuggingFace Path**:
```
Input → HF API → Text response
         ↓
    Regex parse expression
         ↓
    Execute function
         ↓
    Format result
```

## 🗄️ Data Structures

### Function Registry
```python
AVAILABLE_FUNCTIONS = {
    "calculator_add": calculator_add,
    "calculator_subtract": calculator_subtract,
    "calculator_multiply": calculator_multiply,
    "calculator_divide": calculator_divide
}
```

### Gemini Function Call Response
```python
{
    "name": "calculator_add",
    "args": {"a": 15.0, "b": 30.0}
}
```

### Message History
```python
history = [
    {"role": "user", "content": "What is 5 + 3?"},
    {"role": "model", "content": "The answer is 8"}
]
```

## 🚀 Setup & Installation

### Prerequisites
- Python 3.8+
- Google Gemini API key
- Hugging Face API token

### Installation

1. **Install dependencies**:
   ```bash
   pip install google-genai huggingface_hub
   ```

2. **Set API keys**:
   ```python
   GEMINI_KEY = "your_gemini_api_key"
   HF_TOKEN = "your_hf_token"
   ```

3. **Run the calculator**:
   ```bash
   python agent20.py
   ```

## 🎯 Usage Examples

### Basic Math
```
You: What is 25 + 17?
AI: The sum of 25 and 17 is 42.

You: Divide 100 by 4
AI: 100 divided by 4 equals 25.0.
```

### Complex Expressions
```
You: I have 50 apples, I give away 23, how many left?
AI: You have 27 apples remaining. (Uses calculator_subtract)
```

### Error Handling
```
You: Divide 10 by 0
AI: Error: Cannot divide by zero!
```

## 🔄 Fallback Mechanism

### When Gemini Fails:
1. Network error
2. API rate limit
3. Invalid API key
4. Service downtime

### Automatic Response:
1. Catch exception
2. Log fallback event
3. Switch to Hugging Face
4. Parse with regex
5. Execute calculation
6. Return result

## 🌟 Features

- ✅ Intelligent function calling (Gemini)
- ✅ Regex-based parsing (HuggingFace)
- ✅ Automatic fallback system
- ✅ Natural language understanding
- ✅ Error handling (division by zero)
- ✅ Conversation history
- ✅ Multiple AI backends

## 📊 Performance Comparison

| Feature | Gemini | HuggingFace |
|---------|--------|-------------|
| Function Calling | ✅ Native | ❌ Regex |
| Complex Queries | ✅ Excellent | ⚠️ Limited |
| Availability | ⚠️ API dependent | ✅ High |
| Speed | ⚡ Fast | ⚡ Fast |
| Accuracy | 🎯 High | 🎯 Moderate |

## 🔧 Customization

### Add New Operations
```python
def calculator_power(a: float, b: float) -> float:
    """Raise a to the power of b."""
    return a ** b

# Add to function declarations
types.FunctionDeclaration(
    name="calculator_power",
    description="Raise a number to a power.",
    parameters={...}
)

# Add to regex parser
elif op == '^': 
    return calculator_power(float(a), float(b))
```

### Change AI Models
```python
# Gemini
model_id="gemini-2.0-flash-exp"

# HuggingFace
model="meta-llama/Llama-2-70b-chat-hf"
```

## 💡 Key Insights

**Why Function Calling?**
- More reliable than parsing AI text
- Structured input/output
- Type safety
- Easier error handling

**Why Fallback?**
- No single point of failure
- Always available
- Cost optimization
- Resilience

## 📝 Notes

- agent20.py = Production version with fallback
- agent.py = Original Gemini-only version
- Regex parser supports basic operations only
- Gemini handles complex natural language better
