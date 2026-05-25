"""Tests for the research graph."""
from src.agent.graph import should_continue, MAX_ITERATIONS


def test_done_routes_to_write():
    state = {"critique": "DONE", "iteration": 0}
    assert should_continue(state) == "write"


def test_more_routes_to_refine():
    state = {"critique": "MORE", "iteration": 1}
    assert should_continue(state) == "refine"


def test_max_iterations_forces_write():
    state = {"critique": "MORE", "iteration": MAX_ITERATIONS}
    assert should_continue(state) == "write"
