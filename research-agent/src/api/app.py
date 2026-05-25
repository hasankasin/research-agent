"""FastAPI server for the research agent."""
from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.agent.graph import run_research

app = FastAPI(
    title="Research Agent",
    description="LangGraph-powered multi-step research workflow",
    version="1.0.0",
)


class ResearchRequest(BaseModel):
    topic: str = Field(..., min_length=10, max_length=500)


class ResearchResponse(BaseModel):
    topic: str
    report: str
    n_facts: int
    n_iterations: int


@app.get("/")
def root():
    return {"status": "ok", "service": "research-agent"}


@app.post("/research", response_model=ResearchResponse)
def research(request: ResearchRequest):
    result = run_research(request.topic)
    return ResearchResponse(**result)
