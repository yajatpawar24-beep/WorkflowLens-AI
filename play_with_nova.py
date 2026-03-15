"""
Interactive Nova Playground
Run this and type your prompts to chat with Nova!
"""

from backend.services.nova_service import NovaService

def chat_with_nova():
    print("=" * 60)
    print("🚀 Amazon Nova Playground")
    print("=" * 60)
    print("\nConnecting to Nova Pro...")

    nova = NovaService(mock_mode=False)

    print("✅ Connected! Type your prompts below.")
    print("   Commands: 'quit' to exit, 'lite' or 'pro' to switch models")
    print("=" * 60)

    model_type = "pro"

    while True:
        print(f"\n[Nova {model_type.upper()}] ", end="")
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == 'quit':
            print("\n👋 Goodbye!")
            break

        if user_input.lower() == 'lite':
            model_type = "lite"
            print("✅ Switched to Nova Lite (faster, cheaper)")
            continue

        if user_input.lower() == 'pro':
            model_type = "pro"
            print("✅ Switched to Nova Pro (smarter, more capable)")
            continue

        try:
            print("\n🤔 Nova is thinking...\n")
            response = nova.invoke_nova(
                prompt=user_input,
                model_type=model_type,
                max_tokens=1000,
                temperature=0.7
            )

            print("Nova:", response['content'])
            print(f"\n📊 Tokens used: {response['usage']}")

        except Exception as e:
            print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    chat_with_nova()
