# A2A Pizza Ordering System - Individual Agents

A multi-agent pizza ordering system using the official A2A (Agent-to-Agent) protocol with **individual autonomous AI agents** that can interpret natural language instructions and call appropriate functions using **multiple LLM providers** (OpenAI GPT and Google AI Gemini).

## 🎯 Features

- **Three Separate Agent Files**: Each agent can be run independently
- **Multiple LLM Providers**: OpenAI GPT-3.5-turbo and Google AI Gemini Pro
- **LLM-Powered Natural Language Understanding**: Uses LLMs to interpret instructions
- **Autonomous Tool Calling**: Agents call their own tools based on natural language
- **A2A Protocol Compliance**: Uses official A2A SDK for agent communication
- **Interactive Mode**: Each agent can be run interactively for testing
- **Fuzzy Menu Matching**: Intelligent matching of customer requests to menu items
- **Price Calculation**: Automatic tax calculation and pricing
- **Decision Making**: Autonomous decision making between offers
- **LLM Comparison**: Side-by-side comparison of different LLM providers

## 🏗️ Architecture

### Individual Agent Files

#### OpenAI-Powered Agents
1. **`customer_agent.py`** - OpenAI Customer Agent
   - **Skills**: `place_order`, `evaluate_offers`, `make_decision`
   - **Capabilities**: Places orders, evaluates offers, makes decisions
   - **LLM Integration**: OpenAI GPT-3.5-turbo

2. **`dominos_agent.py`** - OpenAI Domino's Store Agent
   - **Skills**: `get_menu`, `find_items`, `calculate_price`, `process_order`
   - **Capabilities**: Menu management, item matching, pricing, order processing
   - **LLM Integration**: OpenAI GPT-3.5-turbo

3. **`pizza_hut_agent.py`** - OpenAI Pizza Hut Store Agent
   - **Skills**: `get_menu`, `find_items`, `calculate_price`, `process_order`
   - **Capabilities**: Menu management, item matching, pricing, order processing
   - **LLM Integration**: OpenAI GPT-3.5-turbo

#### Google AI-Powered Agents
4. **`google_customer_agent.py`** - Google AI Customer Agent
   - **Skills**: `place_order`, `evaluate_offers`, `make_decision`
   - **Capabilities**: Places orders, evaluates offers, makes decisions
   - **LLM Integration**: Google AI Gemini Pro

5. **`google_dominos_agent.py`** - Google AI Domino's Store Agent
   - **Skills**: `get_menu`, `find_items`, `calculate_price`, `process_order`
   - **Capabilities**: Menu management, item matching, pricing, order processing
   - **LLM Integration**: Google AI Gemini Pro

### A2A Protocol Implementation

- **AgentCard**: Each agent has a proper AgentCard with skills and capabilities
- **AgentSkill**: Skills are defined with IDs, names, descriptions, and tags
- **Message**: A2A messages use proper structure with messageId, role, and parts
- **A2AClient**: Ready for real A2A communication (currently simulated locally)

## 📦 Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set API Keys** (optional, for LLM features):
   ```bash
   # For OpenAI agents
   export OPENAI_API_KEY="your-openai-api-key-here"
   
   # For Google AI agents
   export GOOGLE_API_KEY="your-google-api-key-here"
   ```

## 🚀 Usage

### Running Individual Agents

Each agent can be run independently with interactive mode:

#### OpenAI-Powered Agents
```bash
# Run OpenAI Customer Agent
python3 customer_agent.py

# Run OpenAI Domino's Agent
python3 dominos_agent.py

# Run OpenAI Pizza Hut Agent
python3 pizza_hut_agent.py
```

#### Google AI-Powered Agents
```bash
# Run Google AI Customer Agent
python3 google_customer_agent.py

# Run Google AI Domino's Agent
python3 google_dominos_agent.py
```

#### Comparison Testing
```bash
# Compare OpenAI vs Google AI agents
python3 test_google_ai_agents.py

# Test all individual agents
python3 test_individual_agents.py
```

### Natural Language Instructions

Each agent understands natural language instructions:

#### Customer Agent Examples:
```python
# Place an order
"Place an order for pepperoni pizza and chicken wings with $25 budget"

# Evaluate offers
"Evaluate the offers from both stores"

# Make decision
"Make a decision between the available offers"
```

#### Store Agent Examples:
```python
# Get menu
"Get the complete menu"
"Show me what's available"

# Find items
"Find pepperoni pizza and chicken wings under $30"
"Look for veggie pizza options under $20"

# Calculate price
"Calculate the price for supreme pizza and garlic bread"
"Add up the costs for meat lovers pizza and breadsticks"

# Process order
"Process this order for veggie pizza with $20 budget"
"Handle this order for hawaiian pizza and caesar salad with $25 budget"
```

### Testing All Agents

Use the test scripts to run predefined tests or interactive mode:

```bash
# Test individual agents (OpenAI)
python3 test_individual_agents.py

# Compare OpenAI vs Google AI agents
python3 test_google_ai_agents.py
```

## 📁 File Structure

```
pizza/
├── customer_agent.py              # OpenAI Customer Agent (standalone)
├── dominos_agent.py               # OpenAI Domino's Agent (standalone)
├── pizza_hut_agent.py             # OpenAI Pizza Hut Agent (standalone)
├── google_customer_agent.py       # Google AI Customer Agent (standalone)
├── google_dominos_agent.py        # Google AI Domino's Agent (standalone)
├── test_individual_agents.py      # Test script for OpenAI agents
├── test_google_ai_agents.py       # Test script for Google AI agents
├── a2a_improved_agents.py         # Original combined system
├── a2a_analysis.md               # A2A implementation analysis
├── requirements.txt              # Python dependencies
└── README.md                    # This file
```

## 🔧 Key Components

### LLM Integration
- **OpenAI GPT-3.5-turbo** for natural language understanding
- **Google AI Gemini Pro** for alternative natural language understanding
- **Instruction parsing** to determine which tool to call
- **Parameter extraction** from natural language
- **Fallback pattern matching** when LLM is not available
- **LLM comparison** capabilities for testing different providers

### Autonomous Agent Base Class
- **Natural language processing** for tool calling
- **A2A protocol compliance** with proper message structure
- **Skill-based architecture** with defined capabilities
- **Tool registration** and execution system

### Individual Agent Capabilities

#### Customer Agent
- **Order placement** with budget and item extraction
- **Offer evaluation** and comparison
- **Decision making** based on value criteria
- **A2A communication** with store agents

#### Store Agents (Domino's & Pizza Hut)
- **Menu retrieval** and management
- **Fuzzy item matching** using difflib
- **Price calculation** with tax computation
- **Order processing** and offer creation

## 🧪 Testing

### Interactive Mode
Each agent can be run interactively:

```bash
python3 customer_agent.py
# Enter natural language instructions interactively
```

### Predefined Tests
Run comprehensive tests:

```bash
python3 test_individual_agents.py
# Choose between predefined tests or interactive mode
```

### Example Test Output

```
🍕 Testing Individual A2A Agents with Natural Language
============================================================

🎯 Testing Customer Agent
------------------------------

Instruction: Place an order for pepperoni pizza and chicken wings with $25 budget
🤖 Customer Agent processing: 'Place an order for pepperoni pizza and chicken wings with $25 budget'
   🧠 LLM determined: Call 'place_order' with args: {}
   📝 Placing order: Pepperoni Pizza, Chicken Wings with budget $25.00
   ✅ Executed place_order: Order placed with 2 stores for Pepperoni Pizza, Chicken Wings with budget $25.00
Result: Order placed with 2 stores for Pepperoni Pizza, Chicken Wings with budget $25.00
```

## 🎯 A2A Protocol Compliance

This implementation follows the A2A protocol as specified in the [A2A quickstart notebook](https://colab.research.google.com/github/a2aproject/a2a-samples/blob/main/notebooks/a2a_quickstart.ipynb#scrollTo=a8a1d8d5055d):

- **Agent Cards** with proper skill definitions
- **Message structure** with required fields
- **Asynchronous communication** between agents
- **Tool calling** through skill execution
- **Natural language** instruction processing

## 🤖 Autonomous AI Features

- **Self-directed tool calling**: Agents decide which tools to call based on LLM interpretation
- **Natural language understanding**: Parse complex instructions into actionable tool calls
- **Independent operation**: Each agent operates autonomously with its own capabilities
- **A2A communication**: Proper agent-to-agent messaging protocol
- **Skill-based architecture**: Modular skills that can be combined and executed
- **LLM fallback**: Pattern matching when LLM is not available

## 🔑 Key Benefits

1. **Modular Design**: Each agent is a separate file that can be run independently
2. **LLM Integration**: Natural language understanding using OpenAI
3. **A2A Compliance**: Proper agent-to-agent protocol implementation
4. **Autonomous Operation**: Agents make their own decisions about tool calling
5. **Interactive Testing**: Easy to test individual agents with custom instructions
6. **Fallback Support**: Works even without LLM when using pattern matching

This system demonstrates true **agentic AI** behavior with **individual autonomous agents** that can **interpret natural language instructions** and **call their own tools** using the **official A2A protocol**!