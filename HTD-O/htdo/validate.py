"""Validate test descriptions against HTD-O v0.2.

CLI: python -m htdo.validate FILE [FILE ...] [--modules core,uncertainty] [--report PATH]
A configuration ontology (e.g. SCM-O) can validate a test description together with its configuration through the
extension points of validate().
Files may be Turtle or JSON-LD. Exit code 1 if any violation.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable, Sequence

import pyshacl
from rdflib import Graph

from .report import Report, Result, report_of, results_from_graph

from . import graphs, rules
from .expand import expand

H_RULES = {"H14", "H15"}


def parse(paths: Sequence[str | Path]) -> Graph:
    g = Graph()
    for p in paths:
        fmt = "json-ld" if str(p).endswith((".jsonld", ".json")) else None
        g.parse(str(p), format=fmt)
    return g


def validate(data: Graph, modules: Sequence[str] = ("core", "uncertainty"), *,
             extra_ontology: Graph | None = None, extra_shapes: Graph | None = None,
             extra_rules: Sequence[Callable[[Graph], list[tuple]]] = ()) -> Report:
    """HTD-O validation. The extension points let another package add its vocabulary (ontology and shapes) and rules
    (callables on the expanded data graph returning (severity, rule, focus, path, message) tuples); HTD-O itself
    names no other package (SCM-O uses them)."""
    onto = graphs.module_graph(modules)
    if extra_ontology is not None:          # before expansion: an extension's htd:FieldProperty terms expand too
        onto += extra_ontology
    dg = expand(data, onto)
    dg += onto
    rules.derive_maturity(dg)
    shapes = graphs.shapes_graph(modules)
    if extra_shapes is not None:
        shapes += extra_shapes
    _, rg, _ = pyshacl.validate(dg, shacl_graph=shapes, inference="rdfs", advanced=True, allow_warnings=True)
    results = results_from_graph(rg)
    for rule, focus, msg in rules.all_rules(dg):
        results.append(Result("Warning", rule, str(focus), None, msg))
    for extra in extra_rules:
        results += [Result(*t) for t in extra(dg)]
    return report_of(results)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--modules", default="core,uncertainty")
    ap.add_argument("--report")
    a = ap.parse_args(argv)
    rep = validate(parse(a.files), a.modules.split(","))
    text = rep.text()
    if a.report:
        Path(a.report).parent.mkdir(parents=True, exist_ok=True)
        Path(a.report).write_text(text)
    print(text.splitlines()[0] if a.report else text, end="\n" if a.report else "")
    sys.exit(0 if rep.conforms else 1)


if __name__ == "__main__":
    main()
