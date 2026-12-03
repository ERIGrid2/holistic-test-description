"""v0.1 -> v0.2 migration of HTD-O descriptions (the HTD skill's v0.1 JSON-LD export)."""
from pathlib import Path

from rdflib import Graph
from rdflib.namespace import RDF

from htdo.graphs import HTD
from htdo.migrate import migrate
from htdo.validate import validate

from .conftest import BASE, graph

SKILL = Path(__file__).resolve().parents[1] / "examples/lightdimmer/skill-export-v0.1.jsonld"


def _skill():
    g, notes = migrate(Graph().parse(str(SKILL), format="json-ld"))
    return g, notes


def test_skill_export_migrates_and_conforms():
    g, notes = _skill()
    rep = validate(g)
    assert rep.conforms, rep.text()
    assert not (None, RDF.type, HTD.HolisticTestCase) in g and not (None, RDF.type, HTD.TestCriteria) in g
    assert not list(g.triples((None, HTD.hasTestCriteria, None))) and not list(g.triples((None, HTD.hasTargetMetric, None)))


def test_skill_export_directions_are_reversed():
    g, _ = _skill()
    tc = "urn:erigrid-htd:LightDimmer:"
    from rdflib import URIRef
    assert (URIRef(tc + "TCR1a"), HTD.forPoI, URIRef(tc + "PoI1")) in g
    assert (URIRef(tc + "TM1"), HTD.forCriterion, URIRef(tc + "TCR1a")) in g
    assert (URIRef(tc + "VA3"), HTD.forPoI, URIRef(tc + "PoI1")) in g          # via TCR1a
    assert (URIRef(tc + "TS1"), HTD.descriptionStatus, HTD.Seed) in g


def test_unmappable_values_are_reported_not_invented():
    g, notes = _skill()
    assert any("illustrative" in n for n in notes) and any("'02'" in n for n in notes)
    assert not list(g.triples((None, HTD.version, None)))                       # "02" is not major.minor


def test_v02_graph_is_unchanged_by_migration():
    g = graph(BASE)
    m, notes = migrate(Graph() + g)
    assert m.isomorphic(g) or len(m) == len(g)
    assert not notes


def test_scm_v01_terms_are_reported_not_migrated():
    """System configuration terms of the v0.1 drafts (SCM-O v0.1) are left to that ontology's migration."""
    g = graph(BASE)
    g.parse(data="@prefix scm: <https://w3id.org/erigrid/scm-o#> . <http://example.org/a> scm:connects <http://example.org/b> .",
            format="turtle")
    _, notes = migrate(g)
    assert any("SCM-O v0.1 terms" in n for n in notes)


def test_every_status_conversion_is_in_the_report():
    """Recognised literal statuses become individuals and are listed, like unmappable ones."""
    g, notes = _skill()
    seeds = {str(s) for s in g.subjects(HTD.descriptionStatus, HTD.Seed)}
    listed = {n.split()[1] for n in notes if n.startswith("status: ")}
    assert seeds and seeds <= listed


def test_v01_namespace_is_rewritten():
    """v0.1 used https://w3id.org/erigrid/htd-o#; after migration no IRI is left under that base."""
    raw = Graph().parse(str(SKILL), format="json-ld")
    assert any(str(x).startswith("https://w3id.org/erigrid/htd-o") for t in raw for x in t)
    g, notes = _skill()
    assert not any(str(x).startswith("https://w3id.org/erigrid/htd-o") for t in g for x in t)
    assert notes and notes[0].startswith("namespace: ")
    assert (None, RDF.type, HTD.TestCase) in g
