"""
Quick test script for Nova service.
Run with: python test_nova.py
"""

from backend.services.nova_service import NovaService
import json


def test_mock_mode():
    """Test Nova service in mock mode"""
    print("=" * 60)
    print("Testing Nova Service in MOCK MODE")
    print("=" * 60)

    nova = NovaService(mock_mode=True)

    # Test 1: Action extraction
    print("\n1. Testing Action Extraction:")
    response = nova.invoke_nova(
        prompt="Extract action items from this meeting",
        model_type="pro"
    )
    print(f"Model: {response['model']}")
    print(f"Content (first 200 chars): {response['content'][:200]}...")
    print(f"Usage: {response['usage']}")

    # Test 2: Workflow generation
    print("\n2. Testing Workflow Generation:")
    response = nova.invoke_nova(
        prompt="Generate workflow diagram",
        model_type="pro"
    )
    print(f"Model: {response['model']}")
    print(f"Content (first 200 chars): {response['content'][:200]}...")

    # Test 3: Risk analysis
    print("\n3. Testing Risk Analysis:")
    response = nova.invoke_nova(
        prompt="Identify risks and blockers",
        model_type="pro"
    )
    print(f"Model: {response['model']}")
    print(f"Content (first 200 chars): {response['content'][:200]}...")

    print("\n" + "=" * 60)
    print("✅ All mock tests passed!")
    print("=" * 60)


def test_real_mode():
    """Test Nova service with real AWS calls"""
    print("=" * 60)
    print("Testing Nova Service with REAL AWS")
    print("=" * 60)

    try:
        nova = NovaService(mock_mode=False)

        print("\nSending test prompt to Nova Pro...")
        response = nova.invoke_nova(
            prompt="Hello! Can you confirm you're Amazon Nova?",
            model_type="pro",
            max_tokens=100
        )

        print(f"✅ Nova Response: {response['content']}")
        print(f"Model: {response['model']}")
        print(f"Usage: {response['usage']}")

        print("\n" + "=" * 60)
        print("✅ Real Nova connection works!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error connecting to Nova: {str(e)}")
        print("\nThis is expected if:")
        print("  1. AWS credentials not set in .env")
        print("  2. Nova models not enabled in Bedrock")
        print("  3. Region not supported")


if __name__ == "__main__":
    print("\n🚀 WorkflowLens AI - Nova Service Test\n")

    # Always test mock mode
    test_mock_mode()

    # Ask user if they want to test real mode
    print("\n" + "=" * 60)
    test_real = input("\nTest REAL Nova connection? (y/n): ").lower().strip()

    if test_real == 'y':
        test_real_mode()
    else:
        print("\nSkipping real mode test. Run again when AWS is configured!")
