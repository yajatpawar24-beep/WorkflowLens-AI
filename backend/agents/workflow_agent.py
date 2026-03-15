"""
Workflow Agent - Dependency Graph Generation
Uses Amazon Nova Pro to analyze dependencies between action items.
"""

from typing import Dict, Any, List
import json
from backend.services.nova_service import nova_service


class WorkflowAgent:
    """
    Analyzes action items and generates workflow dependency graphs.
    Identifies which tasks block others, parallel paths, and critical path.
    """

    def __init__(self):
        self.nova = nova_service

    def generate_workflow(self, action_items: List[Dict[str, Any]], context: str = "") -> Dict[str, Any]:
        """
        Generate workflow diagram from action items.

        Args:
            action_items: List of action items from Analysis Agent
            context: Optional additional context from document

        Returns:
            Dictionary with nodes and edges for workflow visualization
        """
        prompt = self._build_workflow_prompt(action_items, context)

        # Call Nova Pro - optimized for speed
        response = self.nova.invoke_nova(
            prompt=prompt,
            model_type="pro",
            max_tokens=1200,  # Reduced for faster processing
            temperature=0.3  # Lower for more consistent results
        )

        # Parse response
        workflow = self._parse_workflow(response['content'], action_items)

        return {
            "nodes": workflow["nodes"],
            "edges": workflow["edges"],
            "critical_path": workflow.get("critical_path", []),
            "parallel_paths": workflow.get("parallel_paths", []),
            "model_used": response.get('model'),
            "tokens_used": response.get('usage'),
            "success": True
        }

    def _build_workflow_prompt(self, action_items: List[Dict[str, Any]], context: str) -> str:
        """Build prompt for workflow generation"""
        items_text = json.dumps(action_items, indent=2)

        return f"""You are an expert at analyzing project workflows and dependencies.

Given these action items, determine which tasks depend on others and create a workflow diagram.

Action Items:
{items_text}

Additional Context:
{context if context else "None"}

Analyze:
1. Which tasks MUST be completed before others can start (blocking dependencies)
2. Which tasks can be done in parallel
3. What is the critical path (longest sequence)

Return ONLY valid JSON in this format:
{{
  "nodes": [
    {{
      "id": "ACT-001",
      "label": "Task name",
      "type": "action",
      "priority": "high",
      "estimated_duration": "2 days"
    }}
  ],
  "edges": [
    {{
      "source": "ACT-001",
      "target": "ACT-002",
      "type": "blocks",
      "label": "blocks"
    }}
  ],
  "critical_path": ["ACT-001", "ACT-002", "ACT-003"],
  "parallel_paths": [
    ["ACT-004", "ACT-005"],
    ["ACT-006"]
  ]
}}

Rules:
- Only create edges where there's a real dependency
- type can be: "blocks", "enables", "depends_on"
- Don't create circular dependencies

JSON:"""

    def _parse_workflow(self, response_text: str, action_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Parse Nova's response into workflow structure"""
        try:
            # Remove markdown code blocks
            clean_text = response_text.strip()
            if clean_text.startswith('```'):
                lines = clean_text.split('\n')
                clean_text = '\n'.join(lines[1:-1])

            workflow = json.loads(clean_text)

            # Ensure all action items are represented as nodes
            existing_node_ids = {node['id'] for node in workflow.get('nodes', [])}
            for item in action_items:
                if item['id'] not in existing_node_ids:
                    workflow.setdefault('nodes', []).append({
                        "id": item['id'],
                        "label": item['description'][:50],
                        "type": "action",
                        "priority": item.get('priority', 'medium')
                    })

            # Validate edges reference valid nodes
            valid_node_ids = {node['id'] for node in workflow.get('nodes', [])}
            valid_edges = []
            for edge in workflow.get('edges', []):
                if edge['source'] in valid_node_ids and edge['target'] in valid_node_ids:
                    valid_edges.append(edge)

            workflow['edges'] = valid_edges

            return workflow

        except json.JSONDecodeError as e:
            print(f"Workflow JSON parse error: {e}")
            return self._fallback_workflow(action_items)

    def _fallback_workflow(self, action_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create simple linear workflow as fallback"""
        nodes = []
        edges = []

        # Create nodes for all items
        for item in action_items:
            nodes.append({
                "id": item['id'],
                "label": item['description'][:50],
                "type": "action",
                "priority": item.get('priority', 'medium')
            })

        # Create simple sequential edges based on priority
        high_priority = [n for n in nodes if n['priority'] == 'high']
        medium_priority = [n for n in nodes if n['priority'] == 'medium']
        low_priority = [n for n in nodes if n['priority'] == 'low']

        ordered_nodes = high_priority + medium_priority + low_priority

        # Link high priority items sequentially
        for i in range(len(ordered_nodes) - 1):
            edges.append({
                "source": ordered_nodes[i]['id'],
                "target": ordered_nodes[i + 1]['id'],
                "type": "depends_on",
                "label": "then"
            })

        return {
            "nodes": nodes,
            "edges": edges,
            "critical_path": [n['id'] for n in ordered_nodes],
            "parallel_paths": []
        }
