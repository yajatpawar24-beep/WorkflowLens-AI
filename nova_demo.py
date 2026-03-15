"""
Nova Demo - See different capabilities in action!
"""

from backend.services.nova_service import NovaService
import time

def demo_nova():
    print("=" * 70)
    print("🚀 Amazon Nova Demo - Multiple Capabilities")
    print("=" * 70)

    nova = NovaService(mock_mode=False)

    demos = [
        {
            "title": "💬 Natural Conversation",
            "prompt": "Hi! What makes you different from other AI models?",
            "model": "pro",
            "temp": 0.7
        },
        {
            "title": "📊 Structured Data Extraction",
            "prompt": """Extract action items as JSON:

Meeting: Product Launch
- Sarah will finalize designs by March 20
- Mike needs to review marketing budget ASAP
- Team launches beta on April 1st
- John schedules client demo next week

Format: [{"description": "...", "owner": "...", "deadline": "...", "priority": "..."}]""",
            "model": "pro",
            "temp": 0.3
        },
        {
            "title": "🧠 Complex Reasoning",
            "prompt": "If a meeting has 5 action items, 2 depend on budget approval, and budget approval is delayed 2 weeks, what risks should we be aware of?",
            "model": "pro",
            "temp": 0.5
        },
        {
            "title": "💡 Creative Generation",
            "prompt": "Generate 3 creative names for an AI tool that analyzes meeting notes and creates workflow diagrams. Make them catchy and professional.",
            "model": "pro",
            "temp": 0.9
        },
        {
            "title": "⚡ Nova Lite Speed Test",
            "prompt": "What are the top 3 benefits of using AI for meeting analysis?",
            "model": "lite",
            "temp": 0.7
        }
    ]

    for i, demo in enumerate(demos, 1):
        print(f"\n\n{'='*70}")
        print(f"Demo {i}/5: {demo['title']}")
        print(f"Model: Nova {demo['model'].upper()} | Temperature: {demo['temp']}")
        print("=" * 70)
        print(f"\n📝 Prompt:")
        print("-" * 70)
        print(demo['prompt'])
        print("-" * 70)

        print("\n🤔 Nova is thinking...")
        start_time = time.time()

        try:
            response = nova.invoke_nova(
                prompt=demo['prompt'],
                model_type=demo['model'],
                max_tokens=500,
                temperature=demo['temp']
            )

            elapsed = time.time() - start_time

            print(f"\n✅ Response (took {elapsed:.2f}s):")
            print("-" * 70)
            print(response['content'])
            print("-" * 70)

            if response.get('usage'):
                usage = response['usage']
                print(f"📊 Tokens: Input={usage.get('inputTokens', 'N/A')}, Output={usage.get('outputTokens', 'N/A')}")

        except Exception as e:
            print(f"❌ Error: {str(e)}")

        if i < len(demos):
            print("\n⏳ Next demo in 2 seconds...")
            time.sleep(2)

    print("\n\n" + "=" * 70)
    print("🎉 Demo Complete! Try the interactive chat:")
    print("   python3 play_with_nova.py")
    print("=" * 70)


if __name__ == "__main__":
    demo_nova()
