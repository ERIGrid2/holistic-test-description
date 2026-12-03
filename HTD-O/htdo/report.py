"""Validation results: a pyshacl report graph -> Result list -> Report."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from rdflib import Graph, Namespace
from rdflib.namespace import RDF

SH = Namespace("http://www.w3.org/ns/shacl#")
RULE_RE = re.compile(r"^\[([A-Z]\d{2})\]")      # rule id at the start of a shape message, e.g. "[C24] ..."


@dataclass
class Result:
    severity: str
    rule: str | None
    focus: str
    path: str | None
    message: str


@dataclass
class Report:
    conforms: bool
    results: list[Result] = field(default_factory=list)

    def count(self, severity: str) -> int:
        return sum(1 for r in self.results if r.severity == severity)

    def text(self) -> str:
        lines = [f"conforms: {self.conforms}; " + ", ".join(f"{s}: {self.count(s)}" for s in ("Violation", "Warning", "Info"))]
        for r in sorted(self.results, key=lambda r: (r.severity, r.rule or "", r.focus)):
            lines.append(f"{r.severity}\t{r.rule}\t{r.focus}\t{r.path or ''}\t{r.message}")
        return "\n".join(lines) + "\n"


def results_from_graph(report_graph: Graph) -> list[Result]:
    """The sh:ValidationResult nodes of a pyshacl report graph; the rule id is read from the message prefix."""
    out = []
    for node in report_graph.subjects(RDF.type, SH.ValidationResult):
        msg = str(report_graph.value(node, SH.resultMessage) or "")
        m = RULE_RE.match(msg)
        path = report_graph.value(node, SH.resultPath)
        out.append(Result(
            severity=str(report_graph.value(node, SH.resultSeverity)).rsplit("#", 1)[-1],
            rule=m.group(1) if m else None,
            focus=str(report_graph.value(node, SH.focusNode)),
            path=str(path) if path is not None else None,
            message=msg,
        ))
    return out


def report_of(results: list[Result]) -> Report:
    """A report that conforms when no result is a violation."""
    return Report(conforms=not any(r.severity == "Violation" for r in results), results=results)
