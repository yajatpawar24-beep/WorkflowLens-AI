"""
Analysis Agent - Action Item Extraction
Uses Amazon Nova Pro to extract action items from meeting text.
"""

from typing import Dict, Any, List
import json
from backend.services.nova_service import nova_service
from backend.models.schemas import ActionItem, Priority, Status


class AnalysisAgent:
    """
    Extracts action items from meeting notes using Nova Pro.
    Returns structured action items with owners, deadlines, and priorities.
    """

    def __init__(self):
        self.nova = nova_service

    def analyze(self, text: str, document_id: str = None) -> Dict[str, Any]:
        """
        Extract action items from document text.

        Args:
            text: Raw document text
            document_id: Optional document identifier

        Returns:
            Dictionary with action items and metadata
        """
        print(f"   Analyzing {len(text)} characters, {len(text.split())} words")
        prompt = self._build_extraction_prompt(text)

        # Call Nova Pro - balanced for speed and quality
        response = self.nova.invoke_nova(
            prompt=prompt,
            model_type="pro",
            max_tokens=3000,  # Sufficient for large documents
            temperature=0.3  # Slightly higher for better extraction
        )

        # Parse response
        action_items = self._parse_action_items(response['content'])

        # Log for debugging
        print(f"📋 Analysis: Extracted {len(action_items)} action items")
        if action_items:
            priorities = {}
            for item in action_items:
                p = item.get('priority', 'unknown')
                priorities[p] = priorities.get(p, 0) + 1
            print(f"   Priority breakdown: {priorities}")

        return {
            "action_items": action_items,
            "count": len(action_items),
            "document_id": document_id,
            "model_used": response.get('model'),
            "tokens_used": response.get('usage'),
            "success": True
        }

    def _build_extraction_prompt(self, text: str) -> str:
        """Build the prompt for Nova Pro"""
        return f"""You are an expert at analyzing meeting notes and extracting action items with extreme attention to detail.

**CRITICAL**: Read through the ENTIRE document carefully and extract EVERY SINGLE action item, task, commitment, or deliverable mentioned. Do not skip or miss anything - your extraction must be exhaustive and complete.

Analyze the following meeting notes and extract ALL action items, including:

Look for:
- Explicit action items (e.g., "John will complete...", "We need to...")
- Implicit commitments (e.g., "The API should be ready...", "Documentation is required...")
- Follow-up tasks (e.g., "Schedule follow-up meeting...", "Review and provide feedback...")
- Dependencies and prerequisites (e.g., "Before launch, we must...", "Once approved, then...")
- Decisions that require action (e.g., "Decide on hosting provider...", "Approve budget...")

For each action item, identify:
- description: What needs to be done (be specific and clear)
- owner: Who is responsible (name or role) - if multiple people, pick primary owner
- deadline: When it's due (YYYY-MM-DD format or relative like "next week", "ASAP", "before Q2")
- priority: Determine based on these criteria:
  * HIGH: Urgent deadlines (within 1-2 days), critical blockers, CEO/exec requests, production issues, hard deadlines with business consequences, dependencies blocking other work
  * MEDIUM: Standard tasks with normal timelines (within 1-2 weeks), regular project work, important but not immediately urgent
  * LOW: Nice-to-have features, long-term goals (2+ weeks), optional improvements, research tasks, low business impact
- status: pending (default for new actions)

**IMPORTANT**:
- Carefully assess the urgency, business impact, and complexity of each task
- Most tasks should be MEDIUM priority
- Reserve HIGH priority only for truly critical, time-sensitive items
- Don't artificially inflate priorities - be realistic

Return ONLY a valid JSON array in this exact format:
[
  {{
    "id": "ACT-001",
    "description": "action description",
    "owner": "person name",
    "deadline": "2026-03-20",
    "priority": "medium",
    "status": "pending"
  }}
]

If a field is unclear, make your best inference. If no deadline is mentioned, use "TBD".
Default priority should be "medium" unless there are clear indicators for high or low.

Meeting Notes:
{text}

JSON Array:"""

    def _parse_action_items(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse Nova's response into structured action items"""
        try:
            # Remove markdown code blocks if present
            clean_text = response_text.strip()
            if clean_text.startswith('```'):
                # Remove ```json or ``` at start and ``` at end
                lines = clean_text.split('\n')
                clean_text = '\n'.join(lines[1:-1])

            # Parse JSON
            items = json.loads(clean_text)

            # Validate and normalize
            normalized_items = []
            for i, item in enumerate(items):
                normalized = {
                    "id": item.get("id", f"ACT-{i+1:03d}"),
                    "description": item.get("description", ""),
                    "owner": item.get("owner", "Unassigned"),
                    "deadline": item.get("deadline", "TBD"),
                    "priority": item.get("priority", "medium").lower(),
                    "status": item.get("status", "pending").lower(),
                    "dependencies": item.get("dependencies", []),
                    "metadata": {}
                }
                normalized_items.append(normalized)

            return normalized_items

        except json.JSONDecodeError as e:
            # Fallback: Try to extract anything that looks like actions
            print(f"JSON parse error: {e}")
            print(f"Response was: {response_text}")
            return self._fallback_extraction(response_text)

    def _fallback_extraction(self, text: str) -> List[Dict[str, Any]]:
        """Fallback if JSON parsing fails"""
        # Simple heuristic extraction as backup
        actions = []
        lines = text.split('\n')

        for i, line in enumerate(lines):
            line = line.strip()
            # Look for common action indicators
            if any(keyword in line.lower() for keyword in ['will', 'needs to', 'should', 'must', 'todo', 'action']):
                actions.append({
                    "id": f"ACT-{i+1:03d}",
                    "description": line,
                    "owner": "Unassigned",
                    "deadline": "TBD",
                    "priority": "medium",
                    "status": "pending",
                    "dependencies": [],
                    "metadata": {"extraction_method": "fallback"}
                })

        return actions if actions else [{
            "id": "ACT-001",
            "description": "No clear actions found. Please review document manually.",
            "owner": "Unassigned",
            "deadline": "TBD",
            "priority": "low",
            "status": "pending",
            "dependencies": [],
            "metadata": {"note": "Fallback response"}
        }]
