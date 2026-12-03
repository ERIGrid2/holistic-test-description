"""Rules SHACL cannot express well: H14 distinct subjects, H15 status by maturity. (H10, the SuT figure
against the system configuration, needs the configuration model: it belongs to the configuration ontology, e.g. SCM-O.)
Also derives htd:maturity from htd:version. All functions take an expanded data graph that includes the
module ontologies (for subclass and domain-taxonomy lookups)."""
from __future__ import annotations

import re
from collections import defaultdict

from rdflib import Graph, Literal, URIRef

from .expand import targets
from .graphs import DCTERMS, HTD, RDF

MATURITY = {0: HTD.Concept, 1: HTD.TestDesignStage, 2: HTD.PostTest}


VERSION = re.compile(r"^([0-9]+)\.[0-9]+$")     # major.minor (H19)


def major(version: str) -> int | None:
    """The major number of a major.minor version; None for anything else (H19 reports it)."""
    m = VERSION.match(str(version))
    return int(m.group(1)) if m else None


def derive_maturity(g: Graph) -> Graph:
    """Add htd:maturity from htd:version; a 3.x or later version counts as post test."""
    for a, v in list(g.subject_objects(HTD.version)):
        m = major(v)
        if m is not None:
            g.add((a, HTD.maturity, MATURITY[min(m, 2)]))
    return g


def h14(g: Graph) -> list[tuple[str, URIRef, str]]:
    """No two Test Specifications of one test case share test object, test system and testing approach."""
    groups = defaultdict(list)
    for ts in g.subjects(RDF.type, HTD.TestSpecification):
        tc = g.value(ts, DCTERMS.isPartOf)
        def key(p):
            vals = set()
            for fv in g.objects(ts, p):
                vals |= set(g.objects(fv, HTD.refersTo)) | {str(x).strip().lower() for x in g.objects(fv, RDF.value)}
            return frozenset(vals)
        k = (tc, key(HTD.hasTestObject), key(HTD.hasTestSystem), key(HTD.testingApproach))
        if any(k[1:]):
            groups[k].append(ts)
    return [("H14", ts, f"[H14] Test Specifications {sorted(map(str, same))} share test object, test system and approach; merge them or move the difference to Experiment Specifications.")
            for same in groups.values() if len(same) > 1 for ts in same[:1]]


def _tc_nodes(g: Graph, tc) -> set:
    pois = set(g.objects(tc, HTD.hasPurposeOfInvestigation))
    nodes = {tc} | pois | set(g.objects(tc, HTD.hasFunctionUnderTest)) | \
        set(g.objects(tc, HTD.hasFunctionUnderInvestigation)) | set(g.objects(tc, HTD.hasQualificationStrategy))
    vas = {v for v in g.subjects(RDF.type, HTD.VariabilityAttribute) if set(g.objects(v, HTD.forPoI)) & pois}
    tcrs = {c for c in g.subjects(HTD.forPoI, None) if g.value(c, HTD.forPoI) in pois}
    tms = {m for m in g.subjects(HTD.forCriterion, None) if set(g.objects(m, HTD.forCriterion)) & tcrs}
    qas = {q for q in g.subjects(HTD.forMetric, None) if g.value(q, HTD.forMetric) in tms}
    return nodes | vas | tcrs | tms | qas


def h15(g: Graph) -> list[tuple[str, URIRef, str]]:
    """A test case at maturity 1.x or later has no seed-status values in its fields."""
    out = []
    for tc in g.subjects(RDF.type, HTD.TestCase):
        if g.value(tc, HTD.maturity) in (None, HTD.Concept):
            continue
        for n in _tc_nodes(g, tc):
            seeds = [n] if (n, HTD.descriptionStatus, HTD.Seed) in g else []
            seeds += [fv for _, fv in g.predicate_objects(n) if (fv, HTD.valueStatus, HTD.Seed) in g]
            if seeds:
                out.append(("H15", n, f"[H15] The test case is at maturity {g.value(tc, HTD.version)} but this element still has seed values."))
    return out


def all_rules(g: Graph) -> list[tuple[str, URIRef, str]]:
    return h14(g) + h15(g)
