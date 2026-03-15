import boto3
import json
from typing import Dict, Any, Optional, List
from backend.config import settings


class NovaService:
    """
    Abstraction layer for Amazon Nova API calls.
    Supports mock mode for development without AWS credits.
    """

    def __init__(self, mock_mode: bool = None):
        self.mock_mode = mock_mode if mock_mode is not None else settings.mock_mode

        if not self.mock_mode:
            self.bedrock_runtime = boto3.client(
                service_name='bedrock-runtime',
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key
            )
        else:
            print("⚠️  Running in MOCK MODE - No AWS calls will be made")

    def invoke_nova(
        self,
        prompt: str,
        model_type: str = "pro",
        max_tokens: int = 2048,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Invoke Amazon Nova model.

        Args:
            prompt: User prompt/question
            model_type: "pro", "lite", or "micro"
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0-1)
            system_prompt: Optional system instructions

        Returns:
            Dictionary with 'content' and 'usage' keys
        """
        if self.mock_mode:
            return self._mock_response(prompt, model_type)

        # Select model ID
        model_id = {
            "pro": settings.nova_pro_model_id,
            "lite": settings.nova_lite_model_id,
            "micro": settings.nova_micro_model_id
        }.get(model_type, settings.nova_pro_model_id)

        # Build messages array
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": [{"text": system_prompt}]})
        messages.append({"role": "user", "content": [{"text": prompt}]})

        # Request body (Amazon Nova format)
        body = json.dumps({
            "messages": messages,
            "inferenceConfig": {
                "max_new_tokens": max_tokens,
                "temperature": temperature
            }
        })

        try:
            response = self.bedrock_runtime.invoke_model(
                modelId=model_id,
                body=body
            )

            response_body = json.loads(response['body'].read())

            # Extract content from Nova response format
            content = ""
            if "output" in response_body and "message" in response_body["output"]:
                message = response_body["output"]["message"]
                if "content" in message and len(message["content"]) > 0:
                    content = message["content"][0].get("text", "")

            return {
                "content": content,
                "usage": response_body.get("usage", {}),
                "model": model_id
            }

        except Exception as e:
            raise Exception(f"Nova API Error: {str(e)}")

    def _mock_response(self, prompt: str, model_type: str) -> Dict[str, Any]:
        """Generate mock responses for development"""
        mock_responses = {
            "action_extraction": {
                "content": json.dumps({
                    "action_items": [
                        {
                            "id": "ACT-001",
                            "description": "Finalize Q1 marketing budget",
                            "owner": "Sarah Johnson",
                            "deadline": "2026-03-20",
                            "priority": "high",
                            "status": "pending"
                        },
                        {
                            "id": "ACT-002",
                            "description": "Review vendor contracts",
                            "owner": "Mike Chen",
                            "deadline": "2026-03-25",
                            "priority": "medium",
                            "status": "pending"
                        }
                    ]
                }),
                "usage": {"input_tokens": 150, "output_tokens": 80}
            },
            "workflow": {
                "content": json.dumps({
                    "nodes": [
                        {"id": "ACT-001", "label": "Finalize Budget", "type": "action"},
                        {"id": "ACT-002", "label": "Review Contracts", "type": "action"}
                    ],
                    "edges": [
                        {"source": "ACT-001", "target": "ACT-002", "type": "blocks"}
                    ]
                }),
                "usage": {"input_tokens": 100, "output_tokens": 60}
            },
            "risk": {
                "content": json.dumps({
                    "risks": [
                        {
                            "id": "RISK-001",
                            "description": "Budget approval delay may impact Q1 campaigns",
                            "severity": "high",
                            "related_actions": ["ACT-001"]
                        }
                    ],
                    "blockers": []
                }),
                "usage": {"input_tokens": 120, "output_tokens": 50}
            }
        }

        # Detect type from prompt
        prompt_lower = prompt.lower()
        if "action" in prompt_lower or "extract" in prompt_lower:
            response_type = "action_extraction"
        elif "workflow" in prompt_lower or "diagram" in prompt_lower:
            response_type = "workflow"
        elif "risk" in prompt_lower or "blocker" in prompt_lower:
            response_type = "risk"
        else:
            response_type = "action_extraction"

        mock_data = mock_responses.get(response_type, mock_responses["action_extraction"])

        return {
            "content": mock_data["content"],
            "usage": mock_data["usage"],
            "model": f"mock-nova-{model_type}",
            "mock": True
        }


# Singleton instance
nova_service = NovaService()
