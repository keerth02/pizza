"""
Autonomous Pizza Hut Store Agent with LLM Integration
Uses OpenAI to interpret natural language instructions and call appropriate functions
"""
from a2a.types import AgentCard, AgentSkill, AgentCapabilities, Message, TextPart, Role
from a2a.client import A2AClient
import json
import asyncio
import uuid
from typing import Dict, List, Any, Optional
import difflib
import re
from openai import OpenAI
import os


class PizzaHutAgent:
    """Autonomous Pizza Hut Store Agent with LLM-powered natural language understanding"""
    
    def __init__(self, openai_api_key: str = None):
        self.agent_id = "pizza_hut_001"
        self.agent_name = "Pizza Hut"
        self.description = "Pizza Hut Store - More toppings, more taste"
        self.client = None
        self.agent_card = None
        self.orders = {}
        
        # Pizza Hut menu
        self.menu = {
            "Original Pan Pizza": 13.99,
            "Pepperoni Lovers Pizza": 15.99,
            "Supreme Pizza": 17.99,
            "BBQ Chicken Pizza": 16.99,
            "Garden Fresh Pizza": 14.99,
            "Meat Lovers Pizza": 18.99,
            "Hawaiian Pizza": 16.99,
            "Buffalo Chicken Pizza": 17.99,
            "Chicken Wings": 9.99,
            "Breadsticks": 5.99,
            "Caesar Salad": 7.99,
            "Chocolate Chip Cookie": 4.99
        }
        
        # Initialize OpenAI
        if openai_api_key:
            self.openai_client = OpenAI(api_key=openai_api_key)
        elif os.getenv("OPENAI_API_KEY"):
            self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        else:
            self.openai_client = None
            print("⚠️  Warning: No OpenAI API key provided. LLM features will not work.")
        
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
        """Pizza Hut agent skills"""
        return [
            AgentSkill(
                id="get_menu",
                name="get_menu",
                description="Retrieve complete store menu with prices",
                tags=["menu", "store", "autonomous"],
                examples=["Get the menu", "Show me what's available", "What items do you have?"]
            ),
            AgentSkill(
                id="find_items",
                name="find_items",
                description="Find best matching items from menu based on customer request",
                tags=["matching", "store", "autonomous"],
                examples=["Find pepperoni pizza", "Look for chicken wings", "Search for veggie options"]
            ),
            AgentSkill(
                id="calculate_price",
                name="calculate_price",
                description="Calculate total price including tax for items",
                tags=["pricing", "store", "autonomous"],
                examples=["Calculate the total price", "Add up the costs", "Compute the bill"]
            ),
            AgentSkill(
                id="process_order",
                name="process_order",
                description="Process customer orders and provide offers",
                tags=["ordering", "store", "autonomous"],
                examples=["Process this order", "Handle the request", "Create an offer"]
            )
        ]
    
    def _register_tools(self):
        """Register Pizza Hut tools"""
        self.tools = {
            "get_menu": self._get_menu_tool,
            "find_items": self._find_items_tool,
            "calculate_price": self._calculate_price_tool,
            "process_order": self._process_order_tool
        }
    
    async def process_natural_language(self, instruction: str) -> str:
        """Process natural language instruction using LLM"""
        print(f"\n🏪 {self.agent_name} processing: '{instruction}'")
        
        try:
            # Use LLM to determine which tool to call and extract parameters
            tool_call = await self._llm_interpret_instruction(instruction)
            
            if tool_call and tool_call["tool"] in self.tools:
                tool_name = tool_call["tool"]
                args = tool_call.get("args", {})
                
                print(f"   🧠 LLM determined: Call '{tool_name}' with args: {args}")
                
                result = await self.tools[tool_name](instruction, **args)
                print(f"   ✅ Executed {tool_name}: {result}")
                return result
            else:
                return f"❌ Could not understand instruction or tool not available: '{instruction}'"
                
        except Exception as e:
            return f"❌ Error processing instruction: {str(e)}"
    
    async def _llm_interpret_instruction(self, instruction: str) -> Optional[Dict[str, Any]]:
        """Use LLM to interpret natural language instruction and determine tool call"""
        if not self.openai_client:
            return self._fallback_interpret_instruction(instruction)
            
        try:
            system_prompt = f"""You are a Pizza Hut store agent. 
            
Available tools:
1. get_menu - Show the complete menu with prices
2. find_items - Find matching items from menu based on customer request
3. calculate_price - Calculate total price for specific items
4. process_order - Process a complete customer order

Current context:
- Store: {self.agent_name}
- Menu items: {len(self.menu)} items available
- Recent orders: {len(self.orders)}

Analyze the instruction and determine:
1. Which tool to call
2. What parameters to extract

Return JSON format:
{{"tool": "tool_name", "args": {{"param1": "value1", "param2": "value2"}}}}

Instruction: "{instruction}"
"""

            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": instruction}
                ],
                temperature=0.1
            )
            
            llm_response = response.choices[0].message.content.strip()
            print(f"   🧠 LLM Response: {llm_response}")
            
            # Parse JSON response
            tool_call = json.loads(llm_response)
            return tool_call
            
        except Exception as e:
            print(f"   ⚠️  LLM Error: {str(e)}")
            # Fallback to simple pattern matching
            return self._fallback_interpret_instruction(instruction)
    
    def _fallback_interpret_instruction(self, instruction: str) -> Optional[Dict[str, Any]]:
        """Fallback pattern matching when LLM is not available"""
        instruction_lower = instruction.lower()
        
        if any(word in instruction_lower for word in ["menu", "show", "list", "available", "what"]):
            return {"tool": "get_menu", "args": {}}
        elif any(word in instruction_lower for word in ["find", "search", "look", "match"]):
            return {"tool": "find_items", "args": {}}
        elif any(word in instruction_lower for word in ["calculate", "price", "cost", "total", "bill"]):
            return {"tool": "calculate_price", "args": {}}
        elif any(word in instruction_lower for word in ["process", "order", "handle", "create"]):
            return {"tool": "process_order", "args": {}}
        
        return None
    
    async def _get_menu_tool(self, instruction: str, **kwargs) -> str:
        """Tool to retrieve menu"""
        print(f"   📋 Retrieving {self.agent_name} menu...")
        menu_info = {
            "store": self.agent_name,
            "total_items": len(self.menu),
            "menu": self.menu
        }
        return json.dumps(menu_info, indent=2)
    
    async def _find_items_tool(self, instruction: str, **kwargs) -> str:
        """Tool to find matching items"""
        # Extract items and budget from instruction using LLM
        items = await self._extract_items_with_llm(instruction)
        budget = await self._extract_budget_with_llm(instruction)
        
        print(f"   🔍 Finding items: {', '.join(items)} (budget: ${budget:.2f})")
        
        matched_items = []
        total_price = 0.0
        
        for requested_item in items:
            best_match = self._find_best_match(requested_item, list(self.menu.keys()))
            if best_match and total_price + self.menu[best_match] <= budget:
                matched_items.append({
                    "item": best_match,
                    "price": self.menu[best_match],
                    "original_request": requested_item
                })
                total_price += self.menu[best_match]
        
        result = {
            "matched_items": matched_items,
            "total_price": round(total_price, 2),
            "items_found": len(matched_items),
            "budget_remaining": round(budget - total_price, 2)
        }
        
        return json.dumps(result, indent=2)
    
    async def _calculate_price_tool(self, instruction: str, **kwargs) -> str:
        """Tool to calculate total price"""
        # Extract items from instruction using LLM
        items = await self._extract_items_with_llm(instruction)
        
        print(f"   💰 Calculating price for {', '.join(items)}...")
        
        # Find matching items and calculate price
        matched_items = []
        for requested_item in items:
            best_match = self._find_best_match(requested_item, list(self.menu.keys()))
            if best_match:
                matched_items.append({
                    "item": best_match,
                    "price": self.menu[best_match],
                    "original_request": requested_item
                })
        
        subtotal = sum(item.get("price", 0) for item in matched_items)
        tax_amount = subtotal * 0.08
        total = round(subtotal + tax_amount, 2)
        
        result = {
            "subtotal": round(subtotal, 2),
            "tax_amount": round(tax_amount, 2),
            "tax_rate": 0.08,
            "total": total,
            "item_count": len(matched_items),
            "items": matched_items
        }
        
        return json.dumps(result, indent=2)
    
    async def _process_order_tool(self, instruction: str, **kwargs) -> str:
        """Tool to process complete order"""
        print(f"   🏪 Processing order...")
        
        # Extract order details from instruction using LLM
        items = await self._extract_items_with_llm(instruction)
        budget = await self._extract_budget_with_llm(instruction)
        
        order_id = f"order_{self.agent_id}_{uuid.uuid4().hex[:8]}"
        
        # Find matching items
        find_result = await self._find_items_tool(instruction)
        find_data = json.loads(find_result)
        
        # Calculate price
        if find_data["matched_items"]:
            price_result = await self._calculate_price_tool(instruction)
            price_data = json.loads(price_result)
            total_price = price_data["total"]
        else:
            total_price = 0.0
        
        # Store order
        self.orders[order_id] = {
            "requested_items": items,
            "matched_items": find_data["matched_items"],
            "total_price": total_price,
            "budget": budget,
            "status": "processed"
        }
        
        # Create offer
        offer = {
            "order_id": order_id,
            "store_name": self.agent_name,
            "matched_items": find_data["matched_items"],
            "total_price": total_price,
            "items_found": find_data["items_found"],
            "budget_remaining": find_data["budget_remaining"]
        }
        
        return json.dumps(offer, indent=2)
    
    async def _extract_items_with_llm(self, instruction: str) -> List[str]:
        """Use LLM to extract pizza items from instruction"""
        if not self.openai_client:
            return self._fallback_extract_items(instruction)
            
        try:
            prompt = f"""Extract pizza items from this instruction. Return as a JSON list of strings.

Instruction: "{instruction}"

Available menu items: {list(self.menu.keys())}

Return format: ["item1", "item2", "item3"]"""

            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            items = json.loads(response.choices[0].message.content.strip())
            return [item.title() for item in items]
            
        except Exception as e:
            print(f"   ⚠️  LLM extraction error: {str(e)}")
            return self._fallback_extract_items(instruction)
    
    async def _extract_budget_with_llm(self, instruction: str) -> float:
        """Use LLM to extract budget from instruction"""
        if not self.openai_client:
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

            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            budget = float(response.choices[0].message.content.strip())
            return budget
            
        except Exception as e:
            print(f"   ⚠️  LLM extraction error: {str(e)}")
            return self._fallback_extract_budget(instruction)
    
    def _fallback_extract_items(self, instruction: str) -> List[str]:
        """Fallback item extraction using regex"""
        found_items = []
        instruction_lower = instruction.lower()
        
        for item in self.menu.keys():
            if item.lower() in instruction_lower:
                found_items.append(item)
        
        # If no specific items found, try to extract from quotes or general terms
        if not found_items:
            quoted_items = re.findall(r'["\']([^"\']+)["\']', instruction)
            if quoted_items:
                found_items = [item.strip().title() for item in quoted_items]
            elif "pizza" in instruction_lower:
                found_items = ["Pizza"]
        
        return found_items if found_items else ["Pizza"]
    
    def _fallback_extract_budget(self, instruction: str) -> float:
        """Fallback budget extraction using regex"""
        budget_match = re.search(r'\$(\d+(?:\.\d{2})?)', instruction)
        if budget_match:
            return float(budget_match.group(1))
        return 100.0
    
    def _find_best_match(self, target: str, options: List[str], threshold: float = 0.6) -> Optional[str]:
        """Find the best matching item using fuzzy string matching"""
        best_match = difflib.get_close_matches(
            target.lower(), 
            [opt.lower() for opt in options], 
            n=1, 
            cutoff=threshold
        )
        if best_match:
            for option in options:
                if option.lower() == best_match[0]:
                    return option
        return None
    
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
    """Main function to run Pizza Hut agent interactively"""
    print("🍕 Pizza Hut Agent - Interactive Mode")
    print("=" * 50)
    
    # Initialize Pizza Hut agent
    pizza_hut = PizzaHutAgent()
    
    print(f"\nWelcome to {pizza_hut.agent_name}!")
    print(f"Menu items available: {len(pizza_hut.menu)}")
    
    print("\nAvailable commands:")
    print("- Get menu: 'Get the complete menu' or 'Show me what's available'")
    print("- Find items: 'Find pepperoni pizza' or 'Look for chicken wings'")
    print("- Calculate price: 'Calculate the price for supreme pizza and garlic bread'")
    print("- Process order: 'Process this order for pepperoni pizza and chicken wings with $25 budget'")
    print("- Exit: 'quit' or 'exit'")
    
    while True:
        try:
            instruction = input("\n🏪 Enter instruction: ").strip()
            
            if instruction.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if not instruction:
                continue
            
            result = await pizza_hut.process_natural_language(instruction)
            print(f"\n📋 Result: {result}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
