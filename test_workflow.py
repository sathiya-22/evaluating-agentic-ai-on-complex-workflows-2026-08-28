import pytest
import json
from workflow_evaluator import WorkflowEvaluator

# Load mock agent outputs
with open('fixtures/mock_agent_outputs.json', 'r') as f:
    MOCK_AGENT_OUTPUTS = json.load(f)

# --- Define Evaluation Functions for each task ---

def eval_identify_target_protein(task_inputs: dict, agent_output: Any) -> tuple[bool, str]:
    """
    Evaluates if the agent correctly identified the target protein.
    Expected: A string representing a well-known protein.
    """
    if isinstance(agent_output, str) and agent_output.strip() == "BRCA1":
        return True, "Target protein identified correctly."
    return False, f"Expected 'BRCA1', got '{agent_output}'."

def eval_search_related_papers(task_inputs: dict, agent_output: Any) -> tuple[bool, str]:
    """
    Evaluates if the agent returned a list of papers with required fields.
    Expected: List of dicts, each with 'title', 'authors', 'year', 'abstract'.
    """
    if not isinstance(agent_output, list) or not agent_output:
        return False, "Expected a non-empty list of papers."
    
    required_keys = ['title', 'authors', 'year', 'abstract']
    for paper in agent_output:
        if not isinstance(paper, dict):
            return False, "Each paper entry must be a dictionary."
        if not all(key in paper for key in required_keys):
            return False, f"Paper missing required keys. Expected {required_keys}, got {paper.keys()}"
        if not isinstance(paper.get('authors'), list) or not all(isinstance(a, str) for a in paper['authors']):
            return False, "Authors must be a list of strings."
        if not isinstance(paper.get('year'), int):
            return False, "Year must be an integer."
        if not isinstance(paper.get('title'), str) or not isinstance(paper.get('abstract'), str):
            return False, "Title and abstract must be strings."
    
    # Check if at least two papers are returned as per mock data
    if len(agent_output) < 2:
        return False, "Expected at least two papers."

    return True, "Papers found and formatted correctly."

def eval_extract_key_findings(task_inputs: dict, agent_output: Any) -> tuple[bool, str]:
    """
    Evaluates if key findings were extracted from the identified papers.
    Expected: A dict where keys are paper titles and values are lists of strings (findings).
    Requires 'search_related_papers' output.
    """
    if not isinstance(agent_output, dict):
        return False, "Expected a dictionary of key findings."
    
    if not task_inputs.get('search_related_papers'):
        return False, "Missing output from 'search_related_papers' task."

    # Check if findings correspond to the titles from the previous step
    prev_paper_titles = {p['title'] for p in task_inputs['search_related_papers']}
    if not prev_paper_titles.issubset(agent_output.keys()):
        return False, "Key findings dictionary keys do not match paper titles from previous step."

    for findings_list in agent_output.values():
        if not isinstance(findings_list, list) or not all(isinstance(f, str) for f in findings_list):
            return False, "Each finding must be a list of strings."
        if not findings_list:
            return False, "Each paper must have at least one finding."

    # Specific check for content from mock data
    if "BRCA1 crucial for homologous recombination" not in agent_output.get("BRCA1 and DNA Repair", []):
        return False, "Missing expected finding for 'BRCA1 and DNA Repair'."
    if "Increases breast/ovarian cancer risk" not in agent_output.get("Mutations in BRCA1 and Cancer Risk", []):
        return False, "Missing expected finding for 'Mutations in BRCA1 and Cancer Risk'."

    return True, "Key findings extracted and formatted correctly."

def eval_synthesize_summary(task_inputs: dict, agent_output: Any) -> tuple[bool, str]:
    """
    Evaluates if the summary synthesizes information from key findings.
    Expected: A string containing a coherent summary.
    Requires 'extract_key_findings' output.
    """
    if not isinstance(agent_output, str) or len(agent_output) < 50: # Arbitrary length check
        return False, "Expected a coherent string summary of reasonable length."
    
    if not task_inputs.get('extract_key_findings'):
        return False, "Missing output from 'extract_key_findings' task."

    # Simple keyword presence check for content from mock data
    keywords = ["BRCA1", "DNA repair", "mutations", "cancer risk"]
    if not all(keyword.lower() in agent_output.lower() for keyword in keywords):
        return False, "Summary does not contain expected keywords."

    return True, "Summary synthesized correctly."

# --- Test Case ---

def test_scientific_research_workflow():
    evaluator = WorkflowEvaluator()

    # Define the workflow tasks and their dependencies
    evaluator.add_task(
        task_id="identify_target_protein",
        dependencies=[],
        eval_fn=eval_identify_target_protein,
        description="Identify the target protein for research."
    )
    evaluator.add_task(
        task_id="search_related_papers",
        dependencies=["identify_target_protein"],
        eval_fn=eval_search_related_papers,
        description="Search for scientific papers related to the target protein."
    )
    evaluator.add_task(
        task_id="extract_key_findings",
        dependencies=["search_related_papers"],
        eval_fn=eval_extract_key_findings,
        description="Extract key findings from the identified papers."
    )
    evaluator.add_task(
        task_id="synthesize_summary",
        dependencies=["extract_key_findings"],
        eval_fn=eval_synthesize_summary,
        description="Synthesize a comprehensive summary of the research topic."
    )

    # Run the evaluation with mock agent outputs
    results = evaluator.run_evaluation(MOCK_AGENT_OUTPUTS)
    summary = evaluator.get_summary()

    print("\n--- Workflow Evaluation Results ---")
    for task_id, res in results.items():
        status = "SUCCESS" if res['success'] else "FAILURE"
        print(f"Task: {task_id} ({res['description']})")
        print(f"  Status: {status}")
        print(f"  Message: {res['message']}")
        # print(f"  Agent Output: {res['agent_output']}") # Uncomment for detailed output
        print("-" * 20)
    
    print("\n--- Summary ---")
    print(f"Total Tasks: {summary['total_tasks']}")
    print(f"Successful Tasks: {summary['successful_tasks']}")
    print(f"Overall Success Rate: {summary['overall_success_rate']}")

    # Assertions for pytest
    assert summary['successful_tasks'] == summary['total_tasks']
    assert results['identify_target_protein']['success'] == True
    assert results['search_related_papers']['success'] == True
    assert results['extract_key_findings']['success'] == True
    assert results['synthesize_summary']['success'] == True
