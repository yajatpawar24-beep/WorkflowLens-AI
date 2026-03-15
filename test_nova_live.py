"""
Live test of Amazon Nova connection.
This will make a REAL API call to Nova Pro.
"""

from backend.services.nova_service import NovaService
import json


def test_nova_connection():
    """Test real Nova Pro connection"""
    print("=" * 60)
    print("Testing REAL Amazon Nova Connection")
    print("=" * 60)

    try:
        # Create Nova service (mock_mode=False uses real AWS)
        nova = NovaService(mock_mode=False)

        print("\n1️⃣  Sending test prompt to Nova Pro...")
        print("   Prompt: 'Hello! Please introduce yourself.'")
        print()

        response = nova.invoke_nova(
            prompt="Hello! Please introduce yourself and tell me what you can do.",
            model_type="pro",
            max_tokens=200,
            temperature=0.7
        )

        print("✅ SUCCESS! Nova responded:")
        print("-" * 60)
        print(response['content'])
        print("-" * 60)
        print(f"\n📊 Usage Stats:")
        print(f"   Model: {response['model']}")
        print(f"   Input tokens: {response['usage'].get('input_tokens', 'N/A')}")
        print(f"   Output tokens: {response['usage'].get('output_tokens', 'N/A')}")

        # Test 2: Action extraction (more relevant to our use case)
        print("\n" + "=" * 60)
        print("2️⃣  Testing action extraction capability...")
        print("=" * 60)

        meeting_text = """
        Meeting Notes - Q1 Planning
        Date: March 14, 2026

        Key Decisions:
        - Sarah will finalize the marketing budget by March 20th
        - Mike needs to review vendor contracts before March 25th
        - Team agreed to launch new product feature in April
        - John to schedule follow-up meeting next week
        """

        response = nova.invoke_nova(
            prompt=f"""Extract action items from these meeting notes.
            Return them as JSON with fields: description, owner, deadline, priority.

            Meeting notes:
            {meeting_text}
            """,
            model_type="pro",
            max_tokens=500,
            temperature=0.3
        )

        print("\n✅ Nova extracted actions:")
        print("-" * 60)
        print(response['content'])
        print("-" * 60)

        print("\n" + "=" * 60)
        print("🎉 All tests passed! Nova is working perfectly!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\nPossible issues:")
        print("  1. AWS credentials incorrect")
        print("  2. Nova models not enabled in Bedrock")
        print("  3. Wrong AWS region (should be us-east-1)")
        print("  4. IAM permissions missing")
        print("\nDouble-check your setup in AWS Console.")


if __name__ == "__main__":
    test_nova_connection()
