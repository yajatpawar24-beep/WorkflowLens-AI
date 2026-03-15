"""
Summary Agent - Stakeholder-Specific Summaries
Uses Amazon Nova Lite to generate tailored summaries for different stakeholders.
"""

from typing import Dict, Any, List
import json
from backend.services.nova_service import nova_service


class SummaryAgent:
    """
    Generates stakeholder-specific summaries from action items.
    Uses Nova Lite for fast, cost-effective summarization.
    """

    def __init__(self):
        self.nova = nova_service

    def generate_summaries(
        self,
        action_items: List[Dict[str, Any]],
        risks: List[Dict[str, Any]] = None,
        context: str = ""
    ) -> Dict[str, Any]:
        """
        Generate stakeholder-specific summaries.

        Args:
            action_items: List of action items
            risks: Optional list of risks
            context: Additional context

        Returns:
            Dictionary with summaries for each stakeholder
        """
        # Identify unique stakeholders from action items
        stakeholders = self._identify_stakeholders(action_items)

        summaries = []
        for stakeholder in stakeholders:
            summary = self._generate_stakeholder_summary(
                stakeholder,
                action_items,
                risks,
                context
            )
            summaries.append(summary)

        return {
            "summaries": summaries,
            "count": len(summaries),
            "success": True
        }

    def _identify_stakeholders(self, action_items: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Extract unique stakeholders from action items"""
        stakeholder_map = {}

        for item in action_items:
            owner = item.get('owner', 'Unassigned')
            if owner != 'Unassigned' and owner not in stakeholder_map:
                # Infer role from name or context
                stakeholder_map[owner] = {
                    "name": owner,
                    "role": self._infer_role(owner, item)
                }

        # Add generic stakeholders if we have data
        if len(stakeholder_map) > 0:
            stakeholder_map["Executive"] = {
                "name": "Executive Team",
                "role": "Leadership"
            }

        return list(stakeholder_map.values())

    def _infer_role(self, name: str, item: Dict[str, Any]) -> str:
        """Infer role from context"""
        description = item.get('description', '').lower()

        if any(word in description for word in ['design', 'ui', 'ux']):
            return "Designer"
        elif any(word in description for word in ['code', 'develop', 'api', 'backend']):
            return "Developer"
        elif any(word in description for word in ['market', 'campaign', 'brand']):
            return "Marketing"
        elif any(word in description for word in ['budget', 'finance', 'cost']):
            return "Finance"
        else:
            return "Team Member"

    def _generate_stakeholder_summary(
        self,
        stakeholder: Dict[str, str],
        action_items: List[Dict[str, Any]],
        risks: List[Dict[str, Any]],
        context: str
    ) -> Dict[str, Any]:
        """Generate summary for specific stakeholder"""

        # Filter relevant actions
        relevant_actions = [
            item for item in action_items
            if item.get('owner') == stakeholder['name']
        ]

        # Build prompt
        prompt = self._build_summary_prompt(
            stakeholder,
            relevant_actions,
            action_items,
            risks,
            context
        )

        # Call Nova Lite (faster and cheaper for summaries)
        response = self.nova.invoke_nova(
            prompt=prompt,
            model_type="lite",  # Use Lite for summaries
            max_tokens=800,  # Increased for more detailed summaries
            temperature=0.4
        )

        # Parse response
        summary_data = self._parse_summary(response['content'], stakeholder, relevant_actions)

        return {
            "stakeholder_name": stakeholder['name'],
            "role": stakeholder['role'],
            "summary": summary_data['summary'],
            "key_points": summary_data['key_points'],
            "relevant_actions": [item['id'] for item in relevant_actions],
            "action_count": len(relevant_actions),
            "model_used": response.get('model')
        }

    def _build_summary_prompt(
        self,
        stakeholder: Dict[str, str],
        relevant_actions: List[Dict[str, Any]],
        all_actions: List[Dict[str, Any]],
        risks: List[Dict[str, Any]],
        context: str
    ) -> str:
        """Build prompt for summary generation"""

        relevant_text = json.dumps(relevant_actions, indent=2) if relevant_actions else "None assigned"
        all_actions_text = json.dumps(all_actions, indent=2)
        risks_text = json.dumps(risks, indent=2) if risks else "No risks identified"

        return f"""Generate a concise summary for {stakeholder['name']} ({stakeholder['role']}).

This person's assigned actions:
{relevant_text}

All project actions:
{all_actions_text}

Identified risks:
{risks_text}

Context:
{context if context else "None"}

Create a brief, actionable summary that includes:
1. What this person needs to do (their specific actions)
2. Key deadlines they should be aware of
3. How their work connects to the broader project
4. Any risks or blockers affecting their tasks
5. 3-5 key bullet points

Return as JSON:
{{
  "summary": "2-3 sentence executive summary",
  "key_points": [
    "First key point",
    "Second key point",
    "Third key point"
  ]
}}

JSON:"""

    def _parse_summary(
        self,
        response_text: str,
        stakeholder: Dict[str, str],
        relevant_actions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse summary response"""
        try:
            # Remove markdown
            clean_text = response_text.strip()
            if clean_text.startswith('```'):
                lines = clean_text.split('\n')
                clean_text = '\n'.join(lines[1:-1])

            summary_data = json.loads(clean_text)

            return {
                "summary": summary_data.get("summary", ""),
                "key_points": summary_data.get("key_points", [])
            }

        except json.JSONDecodeError:
            # Fallback: Use response as-is
            return {
                "summary": response_text[:200],
                "key_points": self._extract_key_points_fallback(relevant_actions)
            }

    def _extract_key_points_fallback(self, actions: List[Dict[str, Any]]) -> List[str]:
        """Generate key points from actions as fallback"""
        points = []
        for action in actions[:5]:  # Top 5 actions
            deadline = action.get('deadline', 'TBD')
            points.append(f"{action['description']} - Due: {deadline}")

        return points if points else ["Review assigned tasks", "Check project timeline", "Coordinate with team"]
