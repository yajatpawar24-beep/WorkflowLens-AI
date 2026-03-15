# AWS Bedrock Setup Guide for Amazon Nova

## Step 1: AWS Account Setup

1. Go to [AWS Console](https://console.aws.amazon.com/)
2. Sign in or create an account
3. Navigate to **IAM** (Identity and Access Management)

## Step 2: Create IAM User with Bedrock Access

1. In IAM, click **Users** → **Create user**
2. User name: `bedrock-nova-user`
3. Select: **Provide user access to the AWS Management Console** (optional)
4. Click **Next**

### Attach Permissions:
1. Click **Attach policies directly**
2. Search and select: `AmazonBedrockFullAccess`
3. Click **Next** → **Create user**

### Get Access Keys:
1. Click on the newly created user
2. Go to **Security credentials** tab
3. Scroll to **Access keys**
4. Click **Create access key**
5. Select: **Application running outside AWS**
6. Click **Next** → **Create access key**
7. **⚠️ IMPORTANT:** Copy both:
   - Access key ID
   - Secret access key
   - Store them securely!

## Step 3: Enable Amazon Nova Models

1. Navigate to **Amazon Bedrock** in AWS Console
2. Make sure you're in `us-east-1` region (top right)
3. Click **Model access** in left sidebar
4. Click **Manage model access** button
5. Find and enable:
   - ✅ Amazon Nova Pro
   - ✅ Amazon Nova Lite
   - ✅ Amazon Nova Micro
6. Click **Request model access**
7. Wait 1-2 minutes for approval (usually instant)

## Step 4: Verify Access

1. In Bedrock console, go to **Playgrounds** → **Chat**
2. Select **Amazon Nova Pro** model
3. Send a test message: "Hello"
4. If you get a response, you're all set!

## Step 5: Update .env File

```bash
# Open .env and add your credentials:
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=AKIA...your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here

# Change mock mode to false when ready
MOCK_MODE=False
```

## Testing

```bash
# Test with mock mode first
python test_nova.py

# Then test real connection (choose 'y' when prompted)
```

## Troubleshooting

### Error: "Model not found"
- Make sure Nova models are enabled in Bedrock
- Check you're in `us-east-1` region
- Wait a few minutes after requesting access

### Error: "Access Denied"
- Verify IAM user has `AmazonBedrockFullAccess` policy
- Check access keys are correct in .env
- Ensure no trailing spaces in credentials

### Error: "Region not supported"
- Nova is only available in certain regions
- Use `us-east-1` for guaranteed access

## Cost Estimate

Amazon Nova pricing (us-east-1):
- **Nova Pro**: $0.80 per 1M input tokens, $3.20 per 1M output tokens
- **Nova Lite**: $0.06 per 1M input tokens, $0.24 per 1M output tokens
- **Nova Micro**: $0.035 per 1M input tokens, $0.14 per 1M output tokens

For this hackathon (estimated):
- ~100 API calls during development
- ~2M tokens total
- **Estimated cost: $5-10**

## Need Help?

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Amazon Nova Guide](https://aws.amazon.com/bedrock/nova/)
- Check that model IDs in .env match Bedrock console
