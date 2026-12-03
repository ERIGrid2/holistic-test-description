"""Text first, structure second: expand field values into htd:FieldValue nodes before validation.

For every triple (x p v) where p is an htd:FieldProperty:
  v literal                 -> x p [a htd:FieldValue ; rdf:value v]
  v IRI, not a FieldValue    -> x p [a htd:FieldValue ; htd:refersTo v]
  v already a FieldValue     -> unchanged
"""
from __future__ import annotations

from rdflib import BNode, Graph, Literal

from .graphs import HTD, RDF, module_graph


def field_properties(ontology: Graph | None = None) -> set:
    o = ontology if ontology is not None else module_graph(["uncertainty"])
    return set(o.subjects(RDF.type, HTD.FieldProperty))


def expand(data: Graph, ontology: Graph | None = None) -> Graph:
    props = field_properties(ontology)
    out = Graph()
    for prefix, ns in data.namespaces():
        out.bind(prefix, ns)
    out += data
    for s, p, v in data:
        if p not in props:
            continue
        if (v, RDF.type, HTD.FieldValue) in data:
            continue
        if isinstance(v, BNode) and (v, RDF.value, None) in data:   # a value node written without its type
            out.add((v, RDF.type, HTD.FieldValue))
            continue
        fv = BNode()
        out.remove((s, p, v))
        out.add((s, p, fv))
        out.add((fv, RDF.type, HTD.FieldValue))
        out.add((fv, RDF.value if isinstance(v, Literal) else HTD.refersTo, v))
    return out


def text_of(g: Graph, fv) -> list[str]:
    return [str(t) for t in g.objects(fv, RDF.value)]


def targets(g: Graph, subject, prop) -> set:
    """Structured targets of a field (after expansion)."""
    return {t for fv in g.objects(subject, prop) for t in g.objects(fv, HTD.refersTo)}
