"""
Risk Agent - Risk and Blocker Identification
Uses Amazon Nova Pro to identify risks, blockers, and potential issues.
"""

from typing import Dict, Any, List
import json
from backend.services.nova_service import nova_service


class RiskAgent:
    """
    Identifies risks, blockers, and dependencies issues in action items.
    Provides mitigation suggestions.
    """

    def __init__(self):
        self.nova = nova_service

    def identify_risks(
        self,
        action_items: List[Dict[str, Any]],
        workflow: Dict[str, Any] = None,
        context: str = ""
    ) -> Dict[str, Any]:
        """
        Identify risks and blockers in the project.

        Args:
            action_items: List of action items
            workflow: Optional workflow diagram data
            context: Additional document context

        Returns:
            Dictionary with risks and blockers
        """
        prompt = self._build_risk_prompt(action_items, workflow, context)

        # Call Nova Pro - balanced for speed and quality
        response = self.nova.invoke_nova(
            prompt=prompt,
            model_type="pro",
            max_tokens=2000,  # Balanced for comprehensive analysis
            temperature=0.3  # Lower for more focused analysis
        )

        # Parse response
        risk_analysis = self._parse_risks(response['content'])

        # Log for debugging
        print(f"🔍 Risk Analysis: Found {len(risk_analysis['risks'])} risks, {len(risk_analysis['blockers'])} blockers")

        return {
            "risks": risk_analysis["risks"],
            "blockers": risk_analysis["blockers"],
            "recommendations": risk_analysis.get("recommendations", []),
            "risk_score": risk_analysis.get("risk_score", "medium"),
            "model_used": response.get('model'),
            "tokens_used": response.get('usage'),
            "success": True
        }

    def _build_risk_prompt(
        self,
        action_items: List[Dict[str, Any]],
        workflow: Dict[str, Any],
        context: str
    ) -> str:
        """Build prompt for risk identification"""
        items_text = json.dumps(action_items, indent=2)
        workflow_text = json.dumps(workflow, indent=2) if workflow else "No workflow data"

        return f"""You are an expert project risk analyst with deep experience in identifying potential issues, blockers, and risks.

**IMPORTANT**: Perform a COMPREHENSIVE and THOROUGH analysis. Read through ALL the information carefully and identify EVERY potential risk, blocker, and concern. Do not miss anything - your analysis must be exhaustive and complete.

Action Items:
{items_text}

Workflow:
{workflow_text}

Full Document Context:
{context if context else "None"}

Perform a DEEP analysis and identify ALL of the following:

1. **Risks** - Scan for EVERY potential issue:
   - Timeline/schedule risks (tight deadlines, dependencies, bottlenecks)
   - Resource risks (overloaded team members, skill gaps, availability)
   - Technical risks (complexity, unknowns, technology limitations)
   - Business risks (budget, stakeholder approval, market changes)
   - Integration risks (system dependencies, third-party services)
   - Quality risks (testing gaps, documentation issues)
   - Communication risks (unclear requirements, stakeholder alignment)
   - Scope risks (scope creep, unclear deliverables)

2. **Blockers** - Identify EVERY current obstacle:
   - Missing approvals or decisions
   - Pending resources or tools
   - External dependencies
   - Unresolved issues or conflicts
   - Incomplete prerequisites

3. **Hidden Issues** - Look for:
   - Implicit dependencies between tasks
   - Cascading impact scenarios
   - Single points of failure
   - Optimistic timelines that may be unrealistic

**CRITICAL INSTRUCTIONS**:
- Be thorough and comprehensive - identify EVERY potential risk
- If a document mentions multiple concerns, challenges, or potential problems, identify ALL of them
- Better to over-identify than miss critical risks
- Aim to identify AT LEAST 3-5 risks for a typical project (more if the project is complex or has many concerns mentioned)
- Look for both explicit risks (mentioned directly) and implicit risks (inferred from context)
- Don't stop at the obvious risks - dig deeper for hidden issues

Return ONLY valid JSON in this format:
{{
  "risks": [
    {{
      "id": "RISK-001",
      "description": "Budget approval delay may cascade to Q2",
      "severity": "high",
      "related_actions": ["ACT-001", "ACT-002"],
      "impact": "Could delay entire project by 2 weeks",
      "mitigation": "Request expedited approval process"
    }}
  ],
  "blockers": [
    {{
      "id": "BLOCK-001",
      "description": "Missing vendor contract",
      "affected_actions": ["ACT-003"],
      "resolution_needed": "Legal team must finalize contract",
      "status": "critical"
    }}
  ],
  "recommendations": [
    "Prioritize ACT-001 to unblock downstream tasks",
    "Consider parallel execution of ACT-004 and ACT-005"
  ],
  "risk_score": "medium"
}}

severity: high, medium, low
risk_score: critical, high, medium, low

JSON:"""

    def _parse_risks(self, response_text: str) -> Dict[str, Any]:
        """Parse Nova's response into risk structure"""
        try:
            # Remove markdown code blocks
            clean_text = response_text.strip()
            if clean_text.startswith('```'):
                lines = clean_text.split('\n')
                clean_text = '\n'.join(lines[1:-1])

            risk_data = json.loads(clean_text)

            # Normalize and validate
            normalized = {
                "risks": [],
                "blockers": [],
                "recommendations": risk_data.get("recommendations", []),
                "risk_score": risk_data.get("risk_score", "medium")
            }

            # Normalize risks
            for i, risk in enumerate(risk_data.get("risks", [])):
                normalized["risks"].append({
                    "id": risk.get("id", f"RISK-{i+1:03d}"),
                    "description": risk.get("description", ""),
                    "severity": risk.get("severity", "medium").lower(),
                    "related_actions": risk.get("related_actions", []),
                    "impact": risk.get("impact", ""),
                    "mitigation": risk.get("mitigation", "")
                })

            # Normalize blockers
            for i, blocker in enumerate(risk_data.get("blockers", [])):
                normalized["blockers"].append({
                    "id": blocker.get("id", f"BLOCK-{i+1:03d}"),
                    "description": blocker.get("description", ""),
                    "affected_actions": blocker.get("affected_actions", []),
                    "resolution_needed": blocker.get("resolution_needed", ""),
                    "status": blocker.get("status", "active")
                })

            return normalized

        except json.JSONDecodeError as e:
            print(f"Risk JSON parse error: {e}")
            return self._fallback_risk_analysis()

    def _fallback_risk_analysis(self) -> Dict[str, Any]:
        """Provide fallback risk analysis"""
        return {
            "risks": [{
                "id": "RISK-001",
                "description": "Unable to automatically analyze risks. Manual review recommended.",
                "severity": "low",
                "related_actions": [],
                "impact": "May miss potential issues",
                "mitigation": "Conduct manual risk assessment"
            }],
            "blockers": [],
            "recommendations": [
                "Review action items manually for dependencies",
                "Check for resource conflicts",
                "Validate all deadlines are realistic"
            ],
            "risk_score": "unknown"
        }
