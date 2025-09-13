"""
Autonomous Customer Agent with Google AI (Gemini) Integration
Uses Google's Generative AI SDK to interpret natural language instructions and call appropriate functions
"""
from a2a.types import AgentCard, AgentSkill, AgentCapabilities, Message, TextPart, Role
from a2a.client import A2AClient
import json
import asyncio
import uuid
from typing import Dict, List, Any, Optional
import re
import google.generativeai as genai
import os


class GoogleCustomerAgent:
    """Autonomous customer agent with Google AI (Gemini) powered natural language understanding"""
    
    def __init__(self, google_api_key: str = None):
        self.agent_id = "customer_001"
        self.agent_name = "Customer Agent"
        self.description = "Autonomous customer that can place orders and make decisions using natural language"
        self.client = None
        self.agent_card = None
        self.received_offers = []
        self.current_order = None
        self.store_agents = []
        
        # Initialize Google AI
        if google_api_key:
            genai.configure(api_key=google_api_key)
            self.model = genai.GenerativeModel('gemini-pro')
        elif os.getenv("GOOGLE_API_KEY"):
            genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
            self.model = genai.GenerativeModel('gemini-pro')
        else:
            self.model = None
            print("⚠️  Warning: No Google API key provided. LLM features will not work.")
        
        self._create_agent_card()
        self._register_tools()
    
    def _create_agent_card(self):
        """Create agent card for A2A protocol"""
        self.agent_card = AgentCard(
            name=self.agent_name,
            description=self.description,
            skills=self._get_skills(),
            capabilities=AgentCapabilities(
                streaming=True,
                state_transition_history=True
            ),
            default_input_modes=["text"],
            default_output_modes=["text"],
            url=f"https://localhost:8000/a2a/v1/{self.agent_id}",
            version="1.0.0"
        )
    
    def _get_skills(self) -> List[AgentSkill]:
        """Customer agent skills"""
        return [
            AgentSkill(
                id="place_order",
                name="place_order",
                description="Place pizza orders with specific items and budget",
                tags=["ordering", "customer", "autonomous"],
                examples=["Place an order for pepperoni pizza and chicken wings with $25 budget"]
            ),
            AgentSkill(
                id="evaluate_offers",
                name="evaluate_offers",
                description="Evaluate and compare offers from different pizza stores",
                tags=["evaluation", "customer", "autonomous"],
                examples=["Evaluate the offers from Domino's and Pizza Hut"]
            ),
            AgentSkill(
                id="make_decision",
                name="make_decision",
                description="Make informed decisions about which store to choose",
                tags=["decision", "customer", "autonomous"],
                examples=["Make a decision between the available offers"]
            )
        ]
    
    def _register_tools(self):
        """Register customer tools"""
        self.tools = {
            "place_order": self._place_order_tool,
            "evaluate_offers": self._evaluate_offers_tool,
            "make_decision": self._make_decision_tool
        }
    
    async def process_natural_language(self, instruction: str) -> str:
        """Process natural language instruction using Google AI (Gemini)"""
        print(f"\n🤖 {self.agent_name} processing: '{instruction}'")
        
        try:
            # Use Google AI to determine which tool to call and extract parameters
            tool_call = await self._google_ai_interpret_instruction(instruction)
            
            if tool_call and tool_call["tool"] in self.tools:
                tool_name = tool_call["tool"]
                args = tool_call.get("args", {})
                
                print(f"   🧠 Google AI determined: Call '{tool_name}' with args: {args}")
                
                result = await self.tools[tool_name](instruction, **args)
                print(f"   ✅ Executed {tool_name}: {result}")
                return result
            else:
                return f"❌ Could not understand instruction or tool not available: '{instruction}'"
                
        except Exception as e:
            return f"❌ Error processing instruction: {str(e)}"
    
    async def _google_ai_interpret_instruction(self, instruction: str) -> Optional[Dict[str, Any]]:
        """Use Google AI (Gemini) to interpret natural language instruction and determine tool call"""
        if not self.model:
            return self._fallback_interpret_instruction(instruction)
            
        try:
            system_prompt = f"""You are a customer agent for a pizza ordering system. 
            
Available tools:
1. place_order - Place pizza orders with items and budget
2. evaluate_offers - Evaluate received offers from stores
3. make_decision - Make final decision between offers

Current context:
- Received offers: {len(self.received_offers)}
- Current order: {self.current_order}

Analyze the instruction and determine:
1. Which tool to call
2. What parameters to extract

Return JSON format:
{{"tool": "tool_name", "args": {{"param1": "value1", "param2": "value2"}}}}

Instruction: "{instruction}"
"""

            response = self.model.generate_content(system_prompt + "\n\n" + instruction)
            llm_response = response.text.strip()
            print(f"   🧠 Google AI Response: {llm_response}")
            
            # Parse JSON response
            tool_call = json.loads(llm_response)
            return tool_call
            
        except Exception as e:
            print(f"   ⚠️  Google AI Error: {str(e)}")
            # Fallback to simple pattern matching
            return self._fallback_interpret_instruction(instruction)
    
    def _fallback_interpret_instruction(self, instruction: str) -> Optional[Dict[str, Any]]:
        """Fallback pattern matching when Google AI is not available"""
        instruction_lower = instruction.lower()
        
        if any(word in instruction_lower for word in ["place", "order", "buy", "purchase"]):
            return {"tool": "place_order", "args": {}}
        elif any(word in instruction_lower for word in ["evaluate", "compare", "review", "analyze"]):
            return {"tool": "evaluate_offers", "args": {}}
        elif any(word in instruction_lower for word in ["decide", "choose", "select", "pick"]):
            return {"tool": "make_decision", "args": {}}
        
        return None
    
    async def _place_order_tool(self, instruction: str, **kwargs) -> str:
        """Tool to place orders with multiple stores"""
        # Extract items and budget from instruction using Google AI
        items = await self._extract_items_with_google_ai(instruction)
        budget = await self._extract_budget_with_google_ai(instruction)
        
        self.current_order = {
            "items": items,
            "budget": budget,
            "order_id": f"order_{self.agent_id}_{uuid.uuid4().hex[:8]}"
        }
        self.received_offers = []
        
        print(f"   📝 Placing order: {', '.join(items)} with budget ${budget:.2f}")
        
        # Send order to all store agents
        for store_agent in self.store_agents:
            await self.send_message(
                store_agent.agent_id,
                "order_request",
                {
                    "order_id": self.current_order["order_id"],
                    "items": items,
                    "budget": budget,
                    "customer_id": self.agent_id,
                    "instruction": f"Process this order for {', '.join(items)} with budget ${budget:.2f}"
                }
            )
        
        return f"Order placed with {len(self.store_agents)} stores for {', '.join(items)} with budget ${budget:.2f}"
    
    async def _evaluate_offers_tool(self, instruction: str, **kwargs) -> str:
        """Tool to evaluate received offers"""
        if not self.received_offers:
            return "No offers to evaluate"
        
        print(f"   📊 Evaluating {len(self.received_offers)} offers...")
        
        evaluation = {
            "total_offers": len(self.received_offers),
            "offers_within_budget": 0,
            "best_value_offer": None,
            "cheapest_offer": None,
            "offers": []
        }
        
        best_value = float('inf')
        cheapest_price = float('inf')
        
        for offer in self.received_offers:
            evaluation["offers"].append({
                "store": offer.get("store_name", "Unknown"),
                "total_price": offer.get("total_price", 0),
                "items_found": offer.get("items_found", 0)
            })
            
            if offer["total_price"] <= self.current_order["budget"]:
                evaluation["offers_within_budget"] += 1
                
                # Best value (price per item)
                items = offer.get("matched_items", [])
                if items:
                    value_per_item = offer["total_price"] / len(items)
                    if value_per_item < best_value:
                        best_value = value_per_item
                        evaluation["best_value_offer"] = offer
                
                # Cheapest offer
                if offer["total_price"] < cheapest_price:
                    cheapest_price = offer["total_price"]
                    evaluation["cheapest_offer"] = offer
        
        return json.dumps(evaluation, indent=2)
    
    async def _make_decision_tool(self, instruction: str, **kwargs) -> str:
        """Tool to make final decision"""
        if not self.received_offers:
            return "No offers to decide between"
        
        print(f"   🤔 Making decision between {len(self.received_offers)} offers...")
        
        # Find best offer within budget
        best_offer = None
        best_value_score = float('inf')
        
        for offer in self.received_offers:
            if offer["total_price"] <= self.current_order["budget"]:
                items = offer.get("matched_items", [])
                if items:
                    value_score = offer["total_price"] / len(items)
                    if value_score < best_value_score:
                        best_value_score = value_score
                        best_offer = offer
        
        if best_offer:
            decision = {
                "decision": "accepted",
                "chosen_store": best_offer["store_name"],
                "chosen_offer": best_offer,
                "reasoning": "Selected based on best value criteria"
            }
            print(f"   ✅ Chosen: {best_offer['store_name']} (${best_offer['total_price']:.2f})")
        else:
            decision = {
                "decision": "rejected",
                "reason": "No offers within budget"
            }
            print(f"   ❌ No suitable offers within budget")
        
        return json.dumps(decision, indent=2)
    
    async def _extract_items_with_google_ai(self, instruction: str) -> List[str]:
        """Use Google AI to extract pizza items from instruction"""
        if not self.model:
            return self._fallback_extract_items(instruction)
            
        try:
            prompt = f"""Extract pizza items from this instruction. Return as a JSON list of strings.

Instruction: "{instruction}"

Common pizza items: pepperoni pizza, margherita pizza, supreme pizza, veggie pizza, bbq chicken pizza, hawaiian pizza, meat lovers pizza, buffalo chicken pizza, chicken wings, garlic bread, caesar salad, breadsticks, chocolate lava cake, chocolate chip cookie

Return format: ["item1", "item2", "item3"]"""

            response = self.model.generate_content(prompt)
            items = json.loads(response.text.strip())
            return [item.title() for item in items]
            
        except Exception as e:
            print(f"   ⚠️  Google AI extraction error: {str(e)}")
            return self._fallback_extract_items(instruction)
    
    async def _extract_budget_with_google_ai(self, instruction: str) -> float:
        """Use Google AI to extract budget from instruction"""
        if not self.model:
            return self._fallback_extract_budget(instruction)
            
        try:
            prompt = f"""Extract the budget amount from this instruction. Return only the number as a float.

Instruction: "{instruction}"

Examples:
- "with $25 budget" -> 25.0
- "under $20" -> 20.0
- "budget of $30" -> 30.0
- "around $15" -> 15.0

If no budget mentioned, return 100.0"""

            response = self.model.generate_content(prompt)
            budget = float(response.text.strip())
            return budget
            
        except Exception as e:
            print(f"   ⚠️  Google AI extraction error: {str(e)}")
            return self._fallback_extract_budget(instruction)
    
    def _fallback_extract_items(self, instruction: str) -> List[str]:
        """Fallback item extraction using regex"""
        pizza_items = [
            "pepperoni pizza", "margherita pizza", "supreme pizza", "veggie pizza",
            "bbq chicken pizza", "hawaiian pizza", "meat lovers pizza", "buffalo chicken pizza",
            "chicken wings", "garlic bread", "caesar salad", "breadsticks",
            "chocolate lava cake", "chocolate chip cookie"
        ]
        
        found_items = []
        instruction_lower = instruction.lower()
        
        for item in pizza_items:
            if item in instruction_lower:
                found_items.append(item.title())
        
        return found_items if found_items else ["Pizza"]
    
    def _fallback_extract_budget(self, instruction: str) -> float:
        """Fallback budget extraction using regex"""
        budget_match = re.search(r'\$(\d+(?:\.\d{2})?)', instruction)
        if budget_match:
            return float(budget_match.group(1))
        return 100.0
    
    async def receive_offer(self, offer: Dict[str, Any]):
        """Receive offer from pizza store"""
        self.received_offers.append(offer)
        print(f"   📋 Received offer from {offer.get('store_name', 'Unknown Store')}: ${offer.get('total_price', 0):.2f}")
    
    async def send_message(self, target_agent_id: str, message_type: str, content: Dict[str, Any]):
        """Send message to another agent using A2A protocol"""
        message = Message(
            message_id=str(uuid.uuid4()),
            role=Role.user,
            parts=[TextPart(text=json.dumps({
                "message_type": message_type,
                "content": content,
                "from_agent": self.agent_id,
                "instruction": content.get("instruction", "")
            }))]
        )
        
        if self.client:
            # Real A2A communication
            response = await self.client.send_message(target_agent_id, message)
            return response
        else:
            # Local simulation
            print(f"[A2A] {self.agent_id} -> {target_agent_id}: {message_type}")
            return message


async def main():
    """Main function to run customer agent interactively"""
    print("🍕 Google AI Customer Agent - Interactive Mode")
    print("=" * 50)
    
    # Initialize customer agent
    customer = GoogleCustomerAgent()
    
    # Add some mock store agents for testing
    customer.store_agents = [
        {"agent_id": "dominos_001", "agent_name": "Domino's Pizza"},
        {"agent_id": "pizza_hut_001", "agent_name": "Pizza Hut"}
    ]
    
    print("\nAvailable commands:")
    print("- Place an order: 'Place an order for pepperoni pizza and chicken wings with $25 budget'")
    print("- Evaluate offers: 'Evaluate the offers from both stores'")
    print("- Make decision: 'Make a decision between the available offers'")
    print("- Exit: 'quit' or 'exit'")
    
    while True:
        try:
            instruction = input("\n🤖 Enter instruction: ").strip()
            
            if instruction.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if not instruction:
                continue
            
            result = await customer.process_natural_language(instruction)
            print(f"\n📋 Result: {result}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
