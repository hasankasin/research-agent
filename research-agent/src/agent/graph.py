"""
The research agent state graph.

Nodes:
  plan       — break topic into sub-questions
  search     — web search for each sub-question
  summarize  — extract facts from results
  critique   — decide if we need more research
  refine     — reformulate questions for another loop
  write      — produce final report
"""
import json
from typing import List, TypedDict

from langchain.prompts import PromptTemplate
from langgraph.graph import END, StateGraph

from src.agent.llm import get_llm
from src.tools.search import web_search


class ResearchState(TypedDict):
    topic: str
    sub_questions: List[str]
    search_results: List[dict]
    facts: List[str]
    critique: str
    iteration: int
    final_report: str


MAX_ITERATIONS = 2


# ---------- Nodes ----------
def plan_node(state: ResearchState) -> dict:
    """Break the topic into 3-5 sub-questions."""
    prompt = f"""You are a research planner. Break this topic into 3-5 specific sub-questions
that, together, would give a comprehensive answer.

Topic: {state['topic']}

Return ONLY a JSON array of strings. Example: ["Q1?", "Q2?", "Q3?"]
"""
    llm = get_llm(temperature=0.2)
    response = llm.invoke(prompt).content
    
    try:
        questions = json.loads(response.strip())
    except json.JSONDecodeError:
        questions = [state['topic']]
    
    print(f"[plan] {len(questions)} sub-questions generated")
    return {"sub_questions": questions, "iteration": 0}


def search_node(state: ResearchState) -> dict:
    """Run web search for each sub-question."""
    all_results = []
    for q in state["sub_questions"]:
        print(f"[search] Querying: {q[:60]}...")
        results = web_search(q, max_results=3)
        all_results.extend(results)
    
    return {"search_results": state.get("search_results", []) + all_results}


def summarize_node(state: ResearchState) -> dict:
    """Extract factual statements from search results."""
    results_text = "\n\n".join([
        f"Source: {r['url']}\n{r['content']}"
        for r in state["search_results"]
    ])[:8000]
    
    prompt = f"""Extract specific factual statements from these search results.
Focus on facts that help answer: {state['topic']}

Search Results:
{results_text}

Return a JSON array of strings, where each string is one fact.
Include the source URL at the end of each fact in brackets.
Example: ["Iceberg supports ACID transactions [https://example.com]"]
"""
    llm = get_llm(temperature=0.0)
    response = llm.invoke(prompt).content
    
    try:
        facts = json.loads(response.strip())
    except json.JSONDecodeError:
        facts = [response]
    
    print(f"[summarize] {len(facts)} facts extracted")
    return {"facts": state.get("facts", []) + facts}


def critique_node(state: ResearchState) -> dict:
    """Decide if more research is needed."""
    facts_text = "\n".join(f"- {f}" for f in state["facts"])
    
    prompt = f"""You are critiquing research progress.

Original topic: {state['topic']}

Facts collected so far:
{facts_text}

Iteration: {state.get('iteration', 0)} of {MAX_ITERATIONS}

Decide: are these facts sufficient to write a complete answer? Reply with EXACTLY one word:
- "DONE" if we have enough
- "MORE" if we need additional research
"""
    llm = get_llm(temperature=0.0)
    response = llm.invoke(prompt).content.strip().upper()
    
    decision = "DONE" if "DONE" in response else "MORE"
    print(f"[critique] Decision: {decision}")
    return {"critique": decision, "iteration": state.get("iteration", 0) + 1}


def refine_node(state: ResearchState) -> dict:
    """Generate new sub-questions to fill gaps."""
    existing = "\n".join(state["sub_questions"])
    facts = "\n".join(state["facts"][-10:])
    
    prompt = f"""Given these existing questions and current facts, generate 2 NEW questions
that fill remaining gaps in answering: {state['topic']}

Existing questions:
{existing}

Current facts:
{facts}

Return JSON array of 2 new questions.
"""
    llm = get_llm(temperature=0.3)
    response = llm.invoke(prompt).content
    
    try:
        new_qs = json.loads(response.strip())
    except json.JSONDecodeError:
        new_qs = []
    
    print(f"[refine] {len(new_qs)} new questions")
    return {"sub_questions": new_qs}


def write_node(state: ResearchState) -> dict:
    """Write the final markdown report."""
    facts_text = "\n".join(f"- {f}" for f in state["facts"])
    
    prompt = f"""Write a comprehensive markdown report answering: {state['topic']}

Use these facts:
{facts_text}

Structure:
# {state['topic']}

## Summary
(2-3 sentence overview)

## Key Findings
(bulleted list of main points)

## Detailed Analysis
(2-3 paragraphs)

## Sources
(list URLs that appeared in facts)

Be concise. Cite sources inline as [URL] where relevant.
"""
    llm = get_llm(temperature=0.2)
    report = llm.invoke(prompt).content
    
    print(f"[write] Report complete ({len(report)} chars)")
    return {"final_report": report}


# ---------- Routing ----------
def should_continue(state: ResearchState) -> str:
    """Conditional edge: critique decides next step."""
    if state["critique"] == "DONE" or state["iteration"] >= MAX_ITERATIONS:
        return "write"
    return "refine"


# ---------- Build graph ----------
def build_graph():
    g = StateGraph(ResearchState)
    
    g.add_node("plan", plan_node)
    g.add_node("search", search_node)
    g.add_node("summarize", summarize_node)
    g.add_node("critique", critique_node)
    g.add_node("refine", refine_node)
    g.add_node("write", write_node)
    
    g.set_entry_point("plan")
    g.add_edge("plan", "search")
    g.add_edge("search", "summarize")
    g.add_edge("summarize", "critique")
    g.add_conditional_edges(
        "critique",
        should_continue,
        {"refine": "refine", "write": "write"},
    )
    g.add_edge("refine", "search")  # loop back
    g.add_edge("write", END)
    
    return g.compile()


def run_research(topic: str) -> dict:
    """Run a full research workflow."""
    graph = build_graph()
    initial_state = {
        "topic": topic,
        "sub_questions": [],
        "search_results": [],
        "facts": [],
        "critique": "",
        "iteration": 0,
        "final_report": "",
    }
    final_state = graph.invoke(initial_state)
    return {
        "topic": topic,
        "report": final_state["final_report"],
        "n_facts": len(final_state["facts"]),
        "n_iterations": final_state["iteration"],
    }
