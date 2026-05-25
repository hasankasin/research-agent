# Research Agent (LangGraph)

> A stateful multi-step research agent built with LangGraph. Plans research questions, searches the web, summarizes findings, criticizes its own work, and writes a final report with citations.

![Architecture](docs/images/architecture.png)

---

## What This Project Demonstrates

The most advanced AI agent pattern in production: **stateful graph-based agents**. Demonstrates:

- **LangGraph** — the framework that's overtaking LangChain for complex agents
- **State machines** — explicit nodes and edges, not opaque chains
- **Conditional branching** — agent decides which path to take
- **Self-criticism** — agent evaluates its own work and iterates
- **Tool use** — calls Tavily/Serper for web search
- **Streaming output** — see the agent's thinking in real time

## The Business Problem

Research is expensive human work. Examples:

- A consultant prepares a market analysis: 6 hours of Googling, reading, summarizing
- A founder researches competitors: 4 hours of comparing feature lists
- A student writes a literature review: days of finding papers

A research agent automates the mechanical parts: query formulation, web searching, summarization, synthesis. Humans focus on judgment and decisions.

## Why LangGraph (Not Plain LangChain)?

LangChain's agents are a black box: you give a goal, the agent loops until done. It's fast for simple cases but:

- **Hard to debug** — what did it try? Why?
- **Hard to constrain** — can't say "always do step X before Y"
- **Hard to add human review** — no natural pause point

**LangGraph fixes this** by making the agent an explicit state machine:

- **Nodes** are functions (plan, search, summarize, etc.)
- **Edges** are transitions, possibly conditional
- **State** is shared across nodes
- **Human-in-the-loop** is a first-class concept (pause for approval at any node)

For anything more complex than a one-shot Q&A, LangGraph beats plain LangChain.

## The Agent Graph

The agent runs as a 7-node state machine:

1. **Plan** — break the topic into sub-questions
2. **Web Search** — call Tavily for each sub-question
3. **Summarize** — extract key facts from search results
4. **Critique** — evaluate: are we done? Any gaps?
5. **Refine Query** — (if gaps) reformulate questions, loop back to search
6. **Write Report** — synthesize all facts into a markdown report
7. **Output** — return the report with sources

The critique node has a **conditional edge**: it routes back to refine (if iteration < 3 and gaps exist) or forward to write (otherwise).

## Tool Selection

### LangGraph

The state-machine framework. Built by the LangChain team. Native streaming, native human-in-the-loop, native checkpointing.

### Anthropic Claude (or OpenAI GPT-4)

For research-heavy work, Claude tends to produce more nuanced summaries with better source attribution. The project supports both.

### Tavily / Serper

Tavily is the LLM-optimized search API: returns clean text instead of HTML, ranked for relevance. ~$0.005 per query.

Alternative: Serper (Google results). Cheaper, less clean.

For local-only demo, you can swap in DuckDuckGo via `duckduckgo-search` library (free, lower quality).

## State Shape

The state passed between nodes:

```python
class ResearchState(TypedDict):
    topic: str
    sub_questions: list[str]
    search_results: list[dict]
    facts: list[str]
    critique: str
    iteration: int
    final_report: str
```

Every node reads from state and writes back updates. LangGraph handles merging.

## How to Run It

```bash
git clone https://github.com/YOUR_USERNAME/research-agent.git
cd research-agent
cp .env.example .env
# Set ANTHROPIC_API_KEY (or OPENAI_API_KEY) and TAVILY_API_KEY

docker compose up -d

# Try the API
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{"topic": "What are the main differences between Apache Iceberg and Delta Lake?"}'
```

You'll get a structured markdown report with sources, after ~30-60 seconds of agent work.

## Example: Watching the Agent Think

Run with streaming:

```bash
curl -N -X POST http://localhost:8000/research/stream \
  -d '{"topic": "..."}'
```

Output (streaming):
```
[plan] Breaking down topic into 3 sub-questions:
  1. What is Apache Iceberg's architecture?
  2. What is Delta Lake's architecture?
  3. How do they compare on key features?

[search] Searching for sub-question 1...
[search] Got 5 results

[summarize] Key facts extracted (8 facts)

[critique] Coverage looks good. Moving to write.

[write] Writing final report (1247 tokens)

[output] Done.
```

The visibility is the win. Stakeholders trust agents they can see thinking.

## What Would Be Different in Production

- **Persistent checkpointing** — save state to Postgres, resume interrupted runs
- **Human approval gates** — pause before web search ("approve $0.30 spend?")
- **Cost tracking** — log tokens and search API costs per run
- **Source diversity** — require minimum N different domains
- **Citation verification** — re-check that claims match sources
- **Memory across runs** — remember what's been researched before
- **Specialized agents** — different graphs for different research types

## License

MIT.

---

**Built by Hasan · Part of a 5-project AI Agent portfolio.**
