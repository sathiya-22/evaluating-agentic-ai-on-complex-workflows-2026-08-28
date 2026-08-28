## Problem: Evaluating Agentic AI on Complex Workflows

**The Problem:** Developers and researchers building AI agents for specialized domains (e.g., scientific research, drug discovery, materials science) struggle to rigorously evaluate their agents' performance on complex, real-world workflows. Existing benchmarks often fall short, failing to capture the intricate dependencies, multi-step reasoning, and domain-specific challenges inherent in these tasks. This leads to difficulties in comparing agents, identifying failure modes, and ensuring reliability in critical applications.

**Who it Affects:**
*   **AI Researchers:** Developing new agent architectures or reasoning strategies.
*   **Domain Experts (e.g., Scientists):** Building AI assistants for their research.
*   **AI Engineers:** Deploying and maintaining agentic systems in production.

## Why this Project Shape/Stack

This prototype is a **Python package** providing a framework for defining and evaluating agentic workflows as directed acyclic graphs (DAGs). Python is chosen for its widespread adoption in the AI/ML community, its rich ecosystem for data processing and graph manipulation, and its readability for defining complex workflows. The DAG structure naturally represents scientific research workflows, where steps have clear dependencies.

The core idea is to:
1.  **Define a workflow:** As a series of interconnected "tasks," each representing a step an agent might take or a sub-problem it solves.
2.  **Define evaluation criteria:** For each task, specifying how its output should be validated (e.g., against a ground truth, by checking format, or even by a human judge).
3.  **Execute an agent against the workflow:** Simulating the agent's actions and capturing its outputs at each task.
4.  **Report on performance:** Summarizing success/failure rates and providing detailed logs for debugging.

This approach offers a structured way to break down complex evaluation into manageable, testable units, suitable for specialized domains.

## Setup and Usage (Zero API Keys Required)

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-name>
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the example evaluation:**
    The project includes a `test_workflow.py` example that defines a simple scientific research workflow and uses fixture data to simulate agent outputs. This runs completely locally without any LLM API keys.

    ```bash
    python -m pytest test_workflow.py
    ```

    You will see output indicating the success or failure of each task in the workflow, based on the provided mock agent outputs and evaluation criteria.

## Optional Real-LLM Adapter

This prototype does **not** include an optional real-LLM adapter. The core problem addresses the *evaluation framework itself*, not the generation of agent outputs. The framework is designed to accept *any* agent's output, whether it comes from a mock, a local model, or a remote LLM API. The focus is on providing the infrastructure for structured evaluation, independent of the agent's underlying intelligence source.
