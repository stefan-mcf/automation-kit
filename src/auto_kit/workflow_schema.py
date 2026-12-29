"""Schema for Automation Kit's descriptive workflow manifests."""

from __future__ import annotations

from typing import Any, Self

from pydantic import BaseModel, Field, model_validator


class WorkflowNode(BaseModel):
    """A named step in the pattern."""

    name: str = Field(pattern=r"\S")
    type: str = Field(pattern=r"\S")
    position: list[int] = Field(default_factory=lambda: [0, 0])
    parameters: dict[str, Any] = Field(default_factory=dict)


class WorkflowConnection(BaseModel):
    """Connection between two nodes."""

    source: str
    target: str
    source_output: str = "main"
    target_input: str = "main"


class WorkflowJSON(BaseModel):
    """A graph of named steps and the connections between them."""

    name: str = Field(pattern=r"\S")
    description: str = ""
    nodes: list[WorkflowNode] = Field(min_length=1)
    connections: list[WorkflowConnection] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def check_node_references(self) -> Self:
        names = {node.name for node in self.nodes}
        if len(names) != len(self.nodes):
            raise ValueError("Node names must be unique")
        for edge in self.connections:
            for endpoint in (edge.source, edge.target):
                if endpoint not in names:
                    raise ValueError(f"Unknown workflow node: {endpoint!r}")
        return self

    def find_node(self, name: str) -> WorkflowNode | None:
        for node in self.nodes:
            if node.name == name:
                return node
        return None
