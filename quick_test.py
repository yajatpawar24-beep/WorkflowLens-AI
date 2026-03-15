"""
Quick Nova Test - Edit this file and run it!
Change the prompt variable to test different things.
"""

from backend.services.nova_service import NovaService

# Initialize Nova
nova = NovaService(mock_mode=False)

# ========================================
# EDIT YOUR PROMPT HERE 👇
# ========================================

prompt = """
Explain how transformers work in AI in simple terms.
"""

# You can also test action extraction:
# prompt = """
# Extract action items from this text:
# "John needs to review the contract by Friday.
# Sarah will present the slides next Monday.
# Team should test the new feature ASAP."
# Return as JSON.
# """

# ========================================
# Settings
# ========================================

model = "pro"        # Options: "pro", "lite", "micro"
max_tokens = 500     # Max response length
temperature = 0.7    # 0.0 = factual, 1.0 = creative

# ========================================
# Run the test
# ========================================

print(f"🚀 Testing Nova {model.upper()}")
print(f"📝 Prompt: {prompt[:100]}...")
print("\n" + "=" * 60)

response = nova.invoke_nova(
    prompt=prompt,
    model_type=model,
    max_tokens=max_tokens,
    temperature=temperature
)

print("\n✅ Nova Response:")
print("-" * 60)
print(response['content'])
print("-" * 60)
print(f"\n📊 Usage: {response['usage']}")
print(f"🏷️  Model: {response['model']}")
