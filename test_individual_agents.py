"""
Test script to demonstrate individual agent usage with natural language instructions
"""
import asyncio
import os
from customer_agent import CustomerAgent
from dominos_agent import DominosAgent
from pizza_hut_agent import PizzaHutAgent


async def test_individual_agents():
    """Test each agent individually with natural language instructions"""
    
    print("🍕 Testing Individual A2A Agents with Natural Language")
    print("=" * 60)
    
    # Initialize agents
    customer = CustomerAgent()
    dominos = DominosAgent()
    pizza_hut = PizzaHutAgent()
    
    # Test Customer Agent
    print("\n🎯 Testing Customer Agent")
    print("-" * 30)
    
    customer_instructions = [
        "Place an order for pepperoni pizza and chicken wings with $25 budget",
        "Evaluate the offers from both stores",
        "Make a decision between the available offers"
    ]
    
    for instruction in customer_instructions:
        print(f"\nInstruction: {instruction}")
        result = await customer.process_natural_language(instruction)
        print(f"Result: {result}")
    
    # Test Domino's Agent
    print("\n🎯 Testing Domino's Agent")
    print("-" * 30)
    
    dominos_instructions = [
        "Get the complete menu",
        "Find pepperoni pizza and chicken wings under $30",
        "Calculate the price for supreme pizza and garlic bread",
        "Process this order for veggie pizza with $20 budget"
    ]
    
    for instruction in dominos_instructions:
        print(f"\nInstruction: {instruction}")
        result = await dominos.process_natural_language(instruction)
        print(f"Result: {result}")
    
    # Test Pizza Hut Agent
    print("\n🎯 Testing Pizza Hut Agent")
    print("-" * 30)
    
    pizza_hut_instructions = [
        "Show me what's available on the menu",
        "Look for veggie pizza options under $20",
        "Calculate the total cost for meat lovers pizza and breadsticks",
        "Handle this order for hawaiian pizza and caesar salad with $25 budget"
    ]
    
    for instruction in pizza_hut_instructions:
        print(f"\nInstruction: {instruction}")
        result = await pizza_hut.process_natural_language(instruction)
        print(f"Result: {result}")


async def interactive_mode():
    """Interactive mode to test agents with custom instructions"""
    
    print("\n🍕 Interactive Agent Testing")
    print("=" * 40)
    
    # Initialize agents
    customer = CustomerAgent()
    dominos = DominosAgent()
    pizza_hut = PizzaHutAgent()
    
    agents = {
        "customer": customer,
        "dominos": dominos,
        "pizza_hut": pizza_hut
    }
    
    print("\nAvailable agents:")
    print("- customer: Customer Agent")
    print("- dominos: Domino's Pizza Agent")
    print("- pizza_hut: Pizza Hut Agent")
    print("- quit: Exit")
    
    while True:
        try:
            agent_choice = input("\nSelect agent (customer/dominos/pizza_hut/quit): ").strip().lower()
            
            if agent_choice == "quit":
                print("👋 Goodbye!")
                break
            
            if agent_choice not in agents:
                print("❌ Invalid agent choice")
                continue
            
            agent = agents[agent_choice]
            instruction = input(f"Enter instruction for {agent.agent_name}: ").strip()
            
            if not instruction:
                continue
            
            result = await agent.process_natural_language(instruction)
            print(f"\n📋 Result: {result}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")


async def main():
    """Main function"""
    print("Choose testing mode:")
    print("1. Run predefined tests")
    print("2. Interactive mode")
    
    choice = input("Enter choice (1/2): ").strip()
    
    if choice == "1":
        await test_individual_agents()
    elif choice == "2":
        await interactive_mode()
    else:
        print("❌ Invalid choice")


if __name__ == "__main__":
    asyncio.run(main())
