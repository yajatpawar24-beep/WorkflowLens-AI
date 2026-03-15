"""
Test the complete WorkflowLens AI pipeline
All 5 agents working together with real Nova!
"""

from backend.agents.orchestrator import orchestrator
import json


def test_complete_pipeline():
    print("=" * 80)
    print("🚀 WorkflowLens AI - Complete Pipeline Test")
    print("=" * 80)
    print("\nThis will run all 5 agents:")
    print("  1. Ingestion Agent - Extract text")
    print("  2. Analysis Agent - Extract action items (Nova Pro)")
    print("  3. Workflow Agent - Generate dependencies (Nova Pro)")
    print("  4. Risk Agent - Identify risks (Nova Pro)")
    print("  5. Summary Agent - Create summaries (Nova Lite)")
    print("\n" + "=" * 80)

    # Process the test document
    result = orchestrator.process_document(
        file_path="test_meeting_notes.txt",
        document_id="TEST-001"
    )

    if not result['success']:
        print(f"\n❌ Pipeline failed: {result.get('error')}")
        return

    print("\n" + "=" * 80)
    print("📊 RESULTS")
    print("=" * 80)

    # Display action items
    print(f"\n✅ ACTION ITEMS ({result['action_count']} found):")
    print("-" * 80)
    for item in result['action_items']:
        print(f"  [{item['id']}] {item['description']}")
        print(f"       Owner: {item['owner']} | Deadline: {item['deadline']} | Priority: {item['priority']}")

    # Display workflow
    print(f"\n✅ WORKFLOW:")
    print("-" * 80)
    print(f"  Nodes: {len(result['workflow']['nodes'])}")
    print(f"  Dependencies: {len(result['workflow']['edges'])}")
    if result['workflow'].get('critical_path'):
        print(f"  Critical Path: {' → '.join(result['workflow']['critical_path'][:5])}")

    # Display risks
    print(f"\n✅ RISKS ({len(result['risks'])} identified):")
    print("-" * 80)
    for risk in result['risks']:
        print(f"  [{risk['id']}] {risk['description']}")
        print(f"       Severity: {risk['severity']} | Impact: {risk.get('impact', 'N/A')[:60]}...")

    # Display blockers
    if result['blockers']:
        print(f"\n✅ BLOCKERS ({len(result['blockers'])} found):")
        print("-" * 80)
        for blocker in result['blockers']:
            print(f"  [{blocker['id']}] {blocker['description']}")
            print(f"       Affects: {', '.join(blocker.get('affected_actions', []))}")

    # Display summaries
    print(f"\n✅ STAKEHOLDER SUMMARIES ({len(result['summaries'])} created):")
    print("-" * 80)
    for summary in result['summaries']:
        print(f"\n  {summary['stakeholder_name']} ({summary['role']}):")
        print(f"  {summary['summary']}")
        print(f"  Actions assigned: {summary['action_count']}")

    # Display metadata
    print(f"\n✅ METADATA:")
    print("-" * 80)
    print(f"  Document: {result['document_name']}")
    print(f"  Processed: {result['processed_at']}")
    print(f"  Word count: {result['ingestion']['word_count']}")
    print(f"  Models used: {json.dumps(result['metadata']['models_used'], indent=4)}")

    # Save results
    output_file = "test_pipeline_results.json"
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"\n💾 Full results saved to: {output_file}")

    print("\n" + "=" * 80)
    print("🎉 Pipeline test complete!")
    print("=" * 80)


if __name__ == "__main__":
    test_complete_pipeline()
