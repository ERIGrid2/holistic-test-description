"""Migrate HTD-O v0.1 graphs (OSMSES 2026 draft, and the HTD skill's JSON-LD written against it) to HTD-O v0.2.

CLI: python -m htdo.migrate INPUT [INPUT ...] -o OUTPUT.ttl [--report REPORT.txt]

Changes, each listed in the report:
  - namespace https://w3id.org/erigrid/htd-o (v0.1) -> https://w3id.org/htd-o, for every term and module IRI
  - classes   htd:HolisticTestCase -> htd:TestCase, htd:TestCriteria -> htd:TestCriterion
  - reversed  PoI htd:hasTestCriteria TCR  -> TCR htd:forPoI PoI
              TCR htd:hasTargetMetric TM   -> TM htd:forCriterion TCR
              TCR htd:hasVariabilityAttribute VA -> VA htd:forPoI (the TCR's PoI)
              TCR htd:hasQualityAttribute QA -> dropped where QA htd:forMetric exists (else QA forMetric from the TCR's metric)
              TC dcterms:hasPart TS        -> TS dcterms:isPartOf TC
  - renamed   htd:hasPoIType -> htd:poiKind, htd:refinesCriteria -> htd:refinesCriterion; owl:versionInfo on an artefact -> htd:version (when major.minor)
  - statuses  literal "seed"/"draft"/"settled"/"deferred"/"parked" -> htd:Seed …; other literals kept as comments
  - inferred  a PoI without kind gets one from the leading verb of its label (verify / characterize / validate),
              with an rdfs:comment saying so
Terms of a system configuration ontology in the same graph (the SCM-O v0.1 terms of the OSMSES 2026 drafts, or a SuT
artefact represented by a configuration model) are not changed here: SCM-O v0.1 terms are only reported. The
configuration ontology's own tooling migrates them (first) and turns a SuT artefact into a region (after).
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Sequence

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from rdflib import Namespace

from .graphs import DCTERMS, HTD

STATUS = {"seed": HTD.Seed, "draft": HTD.Draft, "settled": HTD.Settled, "deferred": HTD.Deferred, "parked": HTD.Parked}
VERBS = {"verify": HTD.Verification, "verification": HTD.Verification,
         "characterize": HTD.Characterization, "characterise": HTD.Characterization, "characterization": HTD.Characterization,
         "validate": HTD.Validation, "validation": HTD.Validation}
ARTEFACTS = (HTD.TestCase, HTD.TestSpecification, HTD.ExperimentSpecification, HTD.QualificationStrategy)
VERSION_RE = re.compile(r"^\d+\.\d+$")       # major.minor, as H19
V01_BASE = "https://w3id.org/erigrid/htd-o"              # the v0.1 (OSMSES 2026 draft) base of every HTD-O IRI
V02_BASE = str(HTD)[:-1]                                   # https://w3id.org/htd-o
_SCM = Namespace("https://w3id.org/erigrid/scm-o#")     # only to recognise SCM-O v0.1 terms (in their v0.1 namespace)
SCM_V01 = (_SCM.Connection, _SCM.SubSystem, _SCM.connects, _SCM.belongsToDomain, _SCM.hasSubSystem)


def _retype(g, old, new, notes):
    for s in list(g.subjects(RDF.type, old)):
        g.remove((s, RDF.type, old)); g.add((s, RDF.type, new))
        notes.append(f"class {s}: {old.n3(g.namespace_manager)} -> {new.n3(g.namespace_manager)}")


def has_scm_v01(g: Graph) -> bool:
    """SCM-O v0.1 terms in the graph (migrated by SCM-O's own tooling, not here)."""
    return any((None, RDF.type, t) in g for t in (_SCM.Connection, _SCM.SubSystem)) or \
        any((None, p, None) in g for p in (_SCM.connects, _SCM.belongsToDomain, _SCM.hasSubSystem))


def _rebase(g: Graph, notes: list[str]) -> Graph:
    """Every IRI under the v0.1 base moves to the v0.2 base (terms, module and version IRIs)."""
    def move(x):
        return URIRef(V02_BASE + str(x)[len(V01_BASE):]) if isinstance(x, URIRef) and str(x).startswith(V01_BASE) else x
    moved = {x for t in g for x in t if move(x) is not x}
    if not moved:
        return g
    out = Graph()
    for p, ns in g.namespaces():
        out.bind(p, URIRef(move(URIRef(ns))), override=True, replace=True)
    for t in g:
        out.add(tuple(move(x) for x in t))
    notes.append(f"namespace: {len(moved)} IRI(s) moved from {V01_BASE} to {V02_BASE}")
    return out


def migrate(g: Graph) -> tuple[Graph, list[str]]:
    notes: list[str] = []
    g = _rebase(g, notes)
    if has_scm_v01(g):
        notes.append("SCM-O v0.1 terms found and left as they are: migrate them with SCM-O's tooling")

    _retype(g, HTD.HolisticTestCase, HTD.TestCase, notes)
    _retype(g, HTD.TestCriteria, HTD.TestCriterion, notes)

    for poi, tcr in list(g.subject_objects(HTD.hasTestCriteria)):
        g.remove((poi, HTD.hasTestCriteria, tcr)); g.add((tcr, HTD.forPoI, poi))
        notes.append(f"reversed: {tcr} forPoI {poi}")
    for tcr, tm in list(g.subject_objects(HTD.hasTargetMetric)):
        g.remove((tcr, HTD.hasTargetMetric, tm)); g.add((tm, HTD.forCriterion, tcr))
        notes.append(f"reversed: {tm} forCriterion {tcr}")
    for tcr, va in list(g.subject_objects(HTD.hasVariabilityAttribute)):
        g.remove((tcr, HTD.hasVariabilityAttribute, va))
        for poi in g.objects(tcr, HTD.forPoI):
            if (va, HTD.forPoI, poi) not in g:
                g.add((va, HTD.forPoI, poi)); notes.append(f"moved: {va} forPoI {poi} (via {tcr})")
    for tcr, qa in list(g.subject_objects(HTD.hasQualityAttribute)):
        g.remove((tcr, HTD.hasQualityAttribute, qa))
        if g.value(qa, HTD.forMetric) is None:
            tms = list(g.subjects(HTD.forCriterion, tcr))
            if len(tms) == 1:
                g.add((qa, HTD.forMetric, tms[0])); notes.append(f"moved: {qa} forMetric {tms[0]} (via {tcr})")
            else:
                notes.append(f"QA {qa}: no forMetric and {len(tms)} metrics on {tcr}; left without metric (H03 will report it)")
    for tc, ts in list(g.subject_objects(DCTERMS.hasPart)):
        if (tc, RDF.type, HTD.TestCase) in g and (ts, RDF.type, HTD.TestSpecification) in g:
            g.remove((tc, DCTERMS.hasPart, ts)); g.add((ts, DCTERMS.isPartOf, tc))
            notes.append(f"reversed: {ts} isPartOf {tc}")

    for old, new in ((HTD.hasPoIType, HTD.poiKind), (HTD.refinesCriteria, HTD.refinesCriterion)):
        for s, o in list(g.subject_objects(old)):
            g.remove((s, old, o)); g.add((s, new, o))
            notes.append(f"renamed: {s} {old.fragment} -> {new.fragment}")

    for s, v in list(g.subject_objects(HTD.descriptionStatus)):
        if isinstance(v, Literal):
            g.remove((s, HTD.descriptionStatus, v))
            if str(v).lower() in STATUS:
                g.add((s, HTD.descriptionStatus, STATUS[str(v).lower()]))
                notes.append(f"status: {s} '{v}' -> {STATUS[str(v).lower()].n3(g.namespace_manager)}")
            else:
                g.add((s, RDFS.comment, Literal(f"status: {v}")))
                notes.append(f"status '{v}' of {s} is not an HTD-O status; kept as a comment")

    for s, v in list(g.subject_objects(OWL.versionInfo)):
        if any((s, RDF.type, t) in g for t in ARTEFACTS):
            if VERSION_RE.match(str(v)):
                g.remove((s, OWL.versionInfo, v)); g.add((s, HTD.version, Literal(str(v))))
                notes.append(f"version: {s} owl:versionInfo -> htd:version {v}")
            else:
                notes.append(f"version '{v}' of {s} is not major.minor; kept as owl:versionInfo (maturity not derived)")

    for poi in list(g.subjects(RDF.type, HTD.PurposeOfInvestigation)):
        if g.value(poi, HTD.poiKind) is not None:
            continue
        label = str(g.value(poi, RDFS.label) or "")
        words = re.sub(r"^\s*PoI\w*\s*:\s*", "", label).strip().lower().split()
        kind = VERBS.get(words[0].strip(".,:;")) if words else None
        if kind is not None:
            g.add((poi, HTD.poiKind, kind))
            g.add((poi, RDFS.comment, Literal("poiKind inferred by the v0.1 -> v0.2 migration from the label's leading verb")))
            notes.append(f"inferred: {poi} poiKind {kind.n3(g.namespace_manager)} from label '{label}'")
        else:
            notes.append(f"PoI {poi}: no kind and no leading verb in its label; H01 will report it")

    g.bind("htd", HTD)
    return g, notes


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m htdo.migrate", description=__doc__.splitlines()[0])
    ap.add_argument("inputs", nargs="+", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("--report", type=Path)
    a = ap.parse_args(argv)
    g = Graph()
    for p in a.inputs:
        g.parse(str(p), format="json-ld" if p.suffix in (".jsonld", ".json") else None)
    g, notes = migrate(g)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(str(a.output), format="turtle")
    text = f"migrated {', '.join(map(str, a.inputs))} -> {a.output}: {len(notes)} change(s)\n" + "\n".join(notes) + "\n"
    if a.report:
        a.report.write_text(text)
    print(text.splitlines()[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
