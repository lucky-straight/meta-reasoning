"""Exercise the SDK integrations without credentials or optional provider packages."""

import json
import runpy
from importlib.resources import files

import pytest

from meta_reasoning.integrations.claude.tools import CLAUDE_TOOLS, execute_tool
from meta_reasoning.integrations.codex.api import AnalyzeMetricsInput, MetaReasoningAPI
from meta_reasoning.integrations.openclaw.plugin import MetaReasoningPlugin


def test_integrations_agree_on_metrics():
    moves = ["deduction", "deduction", "analogy"]
    result = MetaReasoningAPI().analyze_metrics(AnalyzeMetricsInput(moves=moves))
    assert result.dominant_move == "deduction"
    assert execute_tool("analyze_metrics", {"moves": moves}) == result.model_dump()
    response = MetaReasoningPlugin().execute("analyze_metrics", {"moves": moves})
    assert response["status"] == "success"
    assert response["result"] == result.model_dump()


def test_claude_schemas_are_available_as_package_data():
    schema = files("meta_reasoning.integrations.claude").joinpath("schemas").joinpath("tools.json")
    tools = json.loads(schema.read_text(encoding="utf-8"))["tools"]
    assert "analyze_metrics" in {tool["name"] for tool in tools}
    assert {tool["name"] for tool in tools} <= {tool["name"] for tool in CLAUDE_TOOLS}


def test_openclaw_discovers_the_bundled_capabilities():
    plugin = MetaReasoningPlugin()
    assert "analyze_metrics" in {cap["id"] for cap in plugin.discover()}
    assert "moves" in plugin.inspect("analyze_metrics")["input_schema"]
    assert plugin.execute("analyze_metrics", {"moves": ["invalid"]})["status"] == "error"


@pytest.mark.parametrize("example", ["simple", "advanced", "failure_handling"])
def test_codex_examples(example):
    runpy.run_module(f"meta_reasoning.integrations.codex.examples.{example}", run_name="__main__")
