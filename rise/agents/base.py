"""Shared types for the RISE agent pipeline.

    Validator Agent  ->  Data Processor Agent  ->  Execution agents (5 domains)  ->  Recommendation Engine
Every agent returns an AgentResult so the dashboard can show what each stage did for each project."""
from __future__ import annotations
import time
from dataclasses import dataclass, field


@dataclass
class AgentResult:
    agent: str
    project_id: str
    status: str                      # Passed | Passed with gaps | Failed | Skipped | Completed
    message: str
    details: dict = field(default_factory=dict)
    seconds: float = 0.0

    def row(self, stage: int) -> dict:
        import json
        return dict(project_id=self.project_id, stage=stage, agent=self.agent, status=self.status, message=self.message,
                    details=json.dumps(self.details, default=str), seconds=round(self.seconds, 3))


class Timer:
    def __enter__(self):
        self.t = time.time(); return self

    def __exit__(self, *a):
        self.seconds = time.time() - self.t
