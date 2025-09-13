"""
Improved Autonomous A2A Pizza Ordering System with Proper Tool Calling
Based on the A2A quickstart notebook: https://colab.research.google.com/github/a2aproject/a2a-samples/blob/main/notebooks/a2a_quickstart.ipynb
"""
from a2a.types import AgentCard, AgentSkill, AgentCapabilities, Message, TextPart, Role, Task
from a2a.client import A2AClient
import json
import asyncio
import uuid
from typing import Dict, List, Any, Optional
import difflib
import re


class ImprovedA2AAgent:
    """Improved autonomous A2A agent with proper tool calling"""
    
    def __init__(self, agent_id: str, agent_name: str, description: str):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.description = description
        self.client = None
        self.agent_card = None
        self.tools = {}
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
        """Get agent skills - to be implemented by subclasses"""
        return []
    
    def _register_tools(self):
        """Register tools that can be called by natural language"""
        pass
    
    async def execute_skill(self, skill_name: str, instruction: str, **kwargs) -> str:
        """Execute a specific skill with natural language instruction"""
        print(f"\n🤖 {self.agent_name} executing skill '{skill_name}': '{instruction}'")
        
        if skill_name in self.tools:
            try:
                result = await self.tools[skill_name](instruction, **kwargs)
                print(f"   ✅ Skill '{skill_name}' completed successfully")
                return result
            except Exception as e:
                error_msg = f"❌ Error executing skill '{skill_name}': {str(e)}"
                print(f"   {error_msg}")
                return error_msg
        else:
            error_msg = f"❌ Skill '{skill_name}' not available"
            print(f"   {error_msg}")
            return error_msg
    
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


class ImprovedCustomerAgent(ImprovedA2AAgent):
    """Improved autonomous customer agent"""
    
    def __init__(self):
        super().__init__(
            agent_id="customer_001",
            agent_name="Customer Agent",
            description="Autonomous customer that can place orders and make decisions"
        )
        self.received_offers = []
        self.current_order = None
        self.store_agents = []
    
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
    
    async def _place_order_tool(self, instruction: str, **kwargs) -> str:
        """Tool to place orders with multiple stores"""
        # Extract items and budget from instruction
        items = self._extract_items_from_instruction(instruction)
        budget = self._extract_budget_from_instruction(instruction)
        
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
    
    def _extract_items_from_instruction(self, instruction: str) -> List[str]:
        """Extract pizza items from natural language instruction"""
        # Common pizza items to look for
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
        
        # If no specific items found, try to extract from quotes or general terms
        if not found_items:
            # Look for quoted items
            quoted_items = re.findall(r'["\']([^"\']+)["\']', instruction)
            if quoted_items:
                found_items = [item.strip().title() for item in quoted_items]
            else:
                # Look for general pizza terms
                if "pizza" in instruction_lower:
                    found_items = ["Pizza"]
        
        return found_items if found_items else ["Pizza"]
    
    def _extract_budget_from_instruction(self, instruction: str) -> float:
        """Extract budget from natural language instruction"""
        budget_match = re.search(r'\$(\d+(?:\.\d{2})?)', instruction)
        if budget_match:
            return float(budget_match.group(1))
        return 100.0  # Default budget
    
    async def receive_offer(self, offer: Dict[str, Any]):
        """Receive offer from pizza store"""
        self.received_offers.append(offer)
        print(f"   📋 Received offer from {offer.get('store_name', 'Unknown Store')}: ${offer.get('total_price', 0):.2f}")


class ImprovedPizzaStoreAgent(ImprovedA2AAgent):
    """Improved autonomous pizza store agent"""
    
    def __init__(self, agent_id: str, agent_name: str, description: str, menu: Dict[str, float]):
        super().__init__(agent_id, agent_name, description)
        self.menu = menu
        self.orders = {}
    
    def _get_skills(self) -> List[AgentSkill]:
        """Pizza store agent skills"""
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
        """Register store tools"""
        self.tools = {
            "get_menu": self._get_menu_tool,
            "find_items": self._find_items_tool,
            "calculate_price": self._calculate_price_tool,
            "process_order": self._process_order_tool
        }
    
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
        # Extract items from instruction
        items = self._extract_items_from_instruction(instruction)
        budget = self._extract_budget_from_instruction(instruction)
        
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
        # Extract items from instruction
        items = self._extract_items_from_instruction(instruction)
        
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
        
        # Extract order details from instruction
        items = self._extract_items_from_instruction(instruction)
        budget = self._extract_budget_from_instruction(instruction)
        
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
    
    def _extract_items_from_instruction(self, instruction: str) -> List[str]:
        """Extract pizza items from natural language instruction"""
        # Common pizza items to look for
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
        
        # If no specific items found, try to extract from quotes or general terms
        if not found_items:
            # Look for quoted items
            quoted_items = re.findall(r'["\']([^"\']+)["\']', instruction)
            if quoted_items:
                found_items = [item.strip().title() for item in quoted_items]
            else:
                # Look for general pizza terms
                if "pizza" in instruction_lower:
                    found_items = ["Pizza"]
        
        return found_items if found_items else ["Pizza"]
    
    def _extract_budget_from_instruction(self, instruction: str) -> float:
        """Extract budget from natural language instruction"""
        budget_match = re.search(r'\$(\d+(?:\.\d{2})?)', instruction)
        if budget_match:
            return float(budget_match.group(1))
        return 100.0  # Default budget
    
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


class ImprovedDominosAgent(ImprovedPizzaStoreAgent):
    """Improved Domino's Pizza Store Agent"""
    
    def __init__(self):
        dominos_menu = {
            "Margherita Pizza": 12.99,
            "Pepperoni Pizza": 14.99,
            "Supreme Pizza": 16.99,
            "BBQ Chicken Pizza": 15.99,
            "Veggie Pizza": 13.99,
            "Meat Lovers Pizza": 17.99,
            "Hawaiian Pizza": 15.99,
            "Buffalo Chicken Pizza": 16.99,
            "Chicken Wings": 8.99,
            "Garlic Bread": 4.99,
            "Caesar Salad": 6.99,
            "Chocolate Lava Cake": 5.99
        }
        super().__init__(
            agent_id="dominos_001",
            agent_name="Domino's Pizza",
            description="Domino's Pizza Store - Fast delivery, great prices",
            menu=dominos_menu
        )


class ImprovedPizzaHutAgent(ImprovedPizzaStoreAgent):
    """Improved Pizza Hut Store Agent"""
    
    def __init__(self):
        pizza_hut_menu = {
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
        super().__init__(
            agent_id="pizza_hut_001",
            agent_name="Pizza Hut",
            description="Pizza Hut Store - More toppings, more taste",
            menu=pizza_hut_menu
        )


class ImprovedA2APizzaSystem:
    """Main improved A2A pizza ordering system"""
    
    def __init__(self):
        self.customer = ImprovedCustomerAgent()
        self.dominos = ImprovedDominosAgent()
        self.pizza_hut = ImprovedPizzaHutAgent()
        self.store_agents = [self.dominos, self.pizza_hut]
        self.customer.store_agents = self.store_agents
    
    async def demonstrate_autonomous_agents(self):
        """Demonstrate autonomous agents with natural language tool calling"""
        print(f"\n🍕 AUTONOMOUS A2A PIZZA SYSTEM DEMONSTRATION")
        print(f"{'='*70}")
        
        # Test 1: Customer places order
        print(f"\n🎯 Test 1: Customer places order")
        print(f"{'='*50}")
        order_result = await self.customer.execute_skill(
            "place_order", 
            "Place an order for pepperoni pizza and chicken wings with $25 budget"
        )
        print(f"Result: {order_result}")
        
        # Test 2: Store agents process orders
        print(f"\n🎯 Test 2: Store agents process orders")
        print(f"{'='*50}")
        
        # Domino's processes order
        dominos_result = await self.dominos.execute_skill(
            "process_order",
            "Process this order for pepperoni pizza and chicken wings with $25 budget"
        )
        print(f"Domino's Result: {dominos_result}")
        
        # Parse and send offer to customer
        try:
            dominos_offer = json.loads(dominos_result)
            await self.customer.receive_offer(dominos_offer)
        except:
            pass
        
        # Pizza Hut processes order
        pizza_hut_result = await self.pizza_hut.execute_skill(
            "process_order",
            "Process this order for pepperoni pizza and chicken wings with $25 budget"
        )
        print(f"Pizza Hut Result: {pizza_hut_result}")
        
        # Parse and send offer to customer
        try:
            pizza_hut_offer = json.loads(pizza_hut_result)
            await self.customer.receive_offer(pizza_hut_offer)
        except:
            pass
        
        # Test 3: Customer evaluates offers
        print(f"\n🎯 Test 3: Customer evaluates offers")
        print(f"{'='*50}")
        evaluation_result = await self.customer.execute_skill(
            "evaluate_offers",
            "Evaluate the offers from both stores"
        )
        print(f"Evaluation Result: {evaluation_result}")
        
        # Test 4: Customer makes decision
        print(f"\n🎯 Test 4: Customer makes decision")
        print(f"{'='*50}")
        decision_result = await self.customer.execute_skill(
            "make_decision",
            "Make a decision between the available offers"
        )
        print(f"Decision Result: {decision_result}")
        
        # Test 5: Store agents demonstrate individual tools
        print(f"\n🎯 Test 5: Store agents demonstrate individual tools")
        print(f"{'='*50}")
        
        # Get menu from Domino's
        dominos_menu = await self.dominos.execute_skill(
            "get_menu",
            "Get the complete menu"
        )
        print(f"Domino's Menu: {dominos_menu[:200]}...")
        
        # Find items at Pizza Hut
        pizza_hut_find = await self.pizza_hut.execute_skill(
            "find_items",
            "Find veggie pizza options under $20"
        )
        print(f"Pizza Hut Find: {pizza_hut_find}")
        
        # Calculate price at Domino's
        dominos_price = await self.dominos.execute_skill(
            "calculate_price",
            "Calculate the price for supreme pizza and garlic bread"
        )
        print(f"Domino's Price: {dominos_price}")


async def main():
    """Main function to demonstrate improved autonomous A2A system"""
    system = ImprovedA2APizzaSystem()
    await system.demonstrate_autonomous_agents()


if __name__ == "__main__":
    asyncio.run(main())
