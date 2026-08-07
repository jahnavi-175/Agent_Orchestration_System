"""
Orchestrator: coordinates the 3 agents for the "research -> summarize -> save"
use case, and logs each handoff so you can see/demo the flow.

Design choice: routing is a fixed, deterministic pipeline (research -> summarize
-> write) rather than an LLM deciding what to do next. For a narrow use case
like this, deterministic routing is far more reliable to demo than letting a
model freelance the control flow — and it still satisfies "route tasks between
agents and handle handoffs", since each stage's output becomes the next
stage's input, with explicit logging in between.

Stretch goal (see README): swap `run()`'s fixed sequence for `route_dynamic()`,
which asks Claude to pick the next agent given the task state. The scaffolding
for that is included below, disabled by default.
"""
from agents.research_agent import build_research_agent
from agents.summarizer_agent import build_summarizer_agent
from agents.writer_agent import build_writer_agent


class Orchestrator:
    def __init__(self, verbose: bool = True, on_event=None):
        """
        on_event: optional callback(stage: str, message: str), fired on every
        handoff. Used by the web layer (web/app.py) to stream live progress
        to the browser. The CLI (main.py) doesn't need it — leave as None.
        """
        self.verbose = verbose
        self.on_event = on_event
        self.research_agent = build_research_agent()
        self.summarizer_agent = build_summarizer_agent()
        self.writer_agent = build_writer_agent()
        self.history = []  # record of every handoff, useful for a demo/debug view

    def _log(self, stage: str, message: str):
        self.history.append({"stage": stage, "output": message})
        if self.verbose:
            preview = message if len(message) <= 2000 else message[:2000] + "..."
            print(f"\n=== [{stage}] ===\n{preview}")
        if self.on_event:
            self.on_event(stage, message)

    def run(self, topic: str) -> str:
        """Fixed pipeline: research -> summarize -> write."""
        self._log("ORCHESTRATOR", f"Starting pipeline for topic: {topic!r}")

        research_findings = self.research_agent.run(
            f"Research the following topic and compile raw findings with sources: {topic}",
            verbose=self.verbose,
        )
        self._log("ResearchAgent -> SummarizerAgent (handoff)", research_findings)

        summary = self.summarizer_agent.run(
            f"Summarize the following research findings on '{topic}':\n\n{research_findings}",
            verbose=self.verbose,
        )
        self._log("SummarizerAgent -> WriterAgent (handoff)", summary)

        confirmation = self.writer_agent.run(
            f"Save this summary about '{topic}' as a note:\n\n{summary}",
            verbose=self.verbose,
        )
        self._log("WriterAgent -> DONE", confirmation)

        return confirmation

    # --- Stretch goal scaffolding -------------------------------------
    # A dynamic router that asks Claude which agent should run next, given
    # the current state. Left here as an extension point if you have spare
    # time after the fixed pipeline works end-to-end. Not wired into run()
    # by default because non-deterministic routing is riskier to demo.
    def route_dynamic(self, topic: str):
        raise NotImplementedError(
            "Optional stretch goal — see README 'Extending the orchestrator'."
        )
