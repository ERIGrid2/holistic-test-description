"""Load HTD-O v0.2 modules (ontologies and shapes). Self-contained: names no other ontology or package."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS

PKG = Path(__file__).resolve().parent


def _data_dir(name: str) -> Path:
    """`ontology` or `schema`: inside the installed package, else next to the package in a checkout (HTD-O/)."""
    installed = PKG / name
    return installed if installed.is_dir() else PKG.parent / name


ONTO = _data_dir("ontology")
SCHEMA = _data_dir("schema")

HTD = Namespace("https://w3id.org/erigrid/htd-o#")
DCTERMS = Namespace("http://purl.org/dc/terms/")

MODULES: dict[str, tuple[Path, Path | None]] = {
    "core": (ONTO / "htd-core.ttl", ONTO / "htd-core.shacl.ttl"),
    "uncertainty": (ONTO / "htd-uncertainty.ttl", ONTO / "htd-uncertainty.shacl.ttl"),
}
IMPLIES = {"uncertainty": ["core"]}

__all__ = ["ONTO", "SCHEMA", "HTD", "DCTERMS", "RDF", "RDFS", "MODULES", "load", "expand_modules", "module_graph", "shapes_graph"]


def load(paths: Iterable[Path | str]) -> Graph:
    g = Graph()
    for p in paths:
        g.parse(str(p))
    return g


def expand_modules(names: Sequence[str]) -> list[str]:
    out: list[str] = []
    todo = list(names)
    while todo:
        n = todo.pop(0)
        if n not in MODULES:
            raise KeyError(f"unknown HTD-O module: {n}")
        if n not in out:
            out.append(n)
            todo.extend(IMPLIES.get(n, []))
    return out


def module_graph(names: Sequence[str] = ("core",)) -> Graph:
    return load([MODULES[n][0] for n in expand_modules(names)])


def shapes_graph(names: Sequence[str] = ("core",)) -> Graph:
    return load([MODULES[n][1] for n in expand_modules(names) if MODULES[n][1] is not None])
