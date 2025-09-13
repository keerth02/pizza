"""
Test script to demonstrate A2A + Google AI agents vs OpenAI agents
"""
import asyncio
import os
from customer_agent import CustomerAgent
from dominos_agent import DominosAgent
from google_customer_agent import GoogleCustomerAgent
from google_dominos_agent import GoogleDominosAgent


async def test_openai_agents():
    """Test OpenAI-powered agents"""
    print("🤖 Testing OpenAI-Powered A2A Agents")
    print("=" * 50)
    
    # Initialize OpenAI agents
    customer = CustomerAgent()
    dominos = DominosAgent()
    
    # Test Customer Agent
    print("\n🎯 Testing OpenAI Customer Agent")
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
    print("\n🎯 Testing OpenAI Domino's Agent")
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


async def test_google_ai_agents():
    """Test Google AI-powered agents"""
    print("\n\n🧠 Testing Google AI-Powered A2A Agents")
    print("=" * 50)
    
    # Initialize Google AI agents
    google_customer = GoogleCustomerAgent()
    google_dominos = GoogleDominosAgent()
    
    # Test Google AI Customer Agent
    print("\n🎯 Testing Google AI Customer Agent")
    print("-" * 30)
    
    customer_instructions = [
        "Place an order for pepperoni pizza and chicken wings with $25 budget",
        "Evaluate the offers from both stores",
        "Make a decision between the available offers"
    ]
    
    for instruction in customer_instructions:
        print(f"\nInstruction: {instruction}")
        result = await google_customer.process_natural_language(instruction)
        print(f"Result: {result}")
    
    # Test Google AI Domino's Agent
    print("\n🎯 Testing Google AI Domino's Agent")
    print("-" * 30)
    
    dominos_instructions = [
        "Get the complete menu",
        "Find pepperoni pizza and chicken wings under $30",
        "Calculate the price for supreme pizza and garlic bread",
        "Process this order for veggie pizza with $20 budget"
    ]
    
    for instruction in dominos_instructions:
        print(f"\nInstruction: {instruction}")
        result = await google_dominos.process_natural_language(instruction)
        print(f"Result: {result}")


async def compare_agents():
    """Compare OpenAI vs Google AI agents side by side"""
    print("\n\n⚖️  Comparing OpenAI vs Google AI Agents")
    print("=" * 60)
    
    # Initialize both types of agents
    openai_dominos = DominosAgent()
    google_dominos = GoogleDominosAgent()
    
    test_instructions = [
        "Get the menu",
        "Find pepperoni pizza under $20",
        "Calculate the price for supreme pizza and garlic bread"
    ]
    
    for instruction in test_instructions:
        print(f"\n📝 Instruction: '{instruction}'")
        print("-" * 40)
        
        # Test OpenAI agent
        print("🤖 OpenAI Agent:")
        openai_result = await openai_dominos.process_natural_language(instruction)
        print(f"   Result: {openai_result[:100]}...")
        
        # Test Google AI agent
        print("\n🧠 Google AI Agent:")
        google_result = await google_dominos.process_natural_language(instruction)
        print(f"   Result: {google_result[:100]}...")
        
        print("-" * 40)


async def interactive_comparison():
    """Interactive mode to test both agent types"""
    print("\n\n🎮 Interactive Agent Comparison")
    print("=" * 40)
    
    # Initialize agents
    openai_dominos = DominosAgent()
    google_dominos = GoogleDominosAgent()
    
    print("\nAvailable agents:")
    print("- openai: OpenAI-powered Domino's agent")
    print("- google: Google AI-powered Domino's agent")
    print("- compare: Compare both agents with same instruction")
    print("- quit: Exit")
    
    while True:
        try:
            choice = input("\nSelect agent (openai/google/compare/quit): ").strip().lower()
            
            if choice == "quit":
                print("👋 Goodbye!")
                break
            
            if choice not in ["openai", "google", "compare"]:
                print("❌ Invalid choice")
                continue
            
            instruction = input("Enter instruction: ").strip()
            
            if not instruction:
                continue
            
            if choice == "openai":
                print(f"\n🤖 OpenAI Agent Result:")
                result = await openai_dominos.process_natural_language(instruction)
                print(f"Result: {result}")
            
            elif choice == "google":
                print(f"\n🧠 Google AI Agent Result:")
                result = await google_dominos.process_natural_language(instruction)
                print(f"Result: {result}")
            
            elif choice == "compare":
                print(f"\n📝 Comparing both agents with: '{instruction}'")
                print("-" * 40)
                
                print("🤖 OpenAI Agent:")
                openai_result = await openai_dominos.process_natural_language(instruction)
                print(f"Result: {openai_result}")
                
                print("\n🧠 Google AI Agent:")
                google_result = await google_dominos.process_natural_language(instruction)
                print(f"Result: {google_result}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")


async def main():
    """Main function"""
    print("🍕 A2A + LLM Agent Comparison System")
    print("=" * 50)
    print("This system demonstrates A2A protocol with different LLM providers:")
    print("- OpenAI (GPT-3.5-turbo)")
    print("- Google AI (Gemini Pro)")
    print("=" * 50)
    
    print("\nChoose testing mode:")
    print("1. Test OpenAI agents only")
    print("2. Test Google AI agents only")
    print("3. Compare both agent types")
    print("4. Interactive comparison mode")
    
    choice = input("Enter choice (1/2/3/4): ").strip()
    
    if choice == "1":
        await test_openai_agents()
    elif choice == "2":
        await test_google_ai_agents()
    elif choice == "3":
        await compare_agents()
    elif choice == "4":
        await interactive_comparison()
    else:
        print("❌ Invalid choice")


if __name__ == "__main__":
    asyncio.run(main())
