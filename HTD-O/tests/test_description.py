"""Test descriptions as JSON (schema/htd-test-description.yaml) <-> HTD-O v0.2 RDF."""
import json
from pathlib import Path

import pytest
from rdflib import Graph

from htdo.description import Profile, check, context, from_rdf, to_jsonld, to_rdf
from htdo.validate import validate

HERE = Path(__file__).resolve().parents[1]
GDRTS_TTL = HERE / "examples/gdrts/gdrts-v0.2.ttl"
GDRTS_JSON = HERE / "examples/gdrts/gdrts-description.json"
SKILL_JSON = HERE.parent / "skills/grill-test-case/examples/LightDimmer.test-description.json"


def _plain(g):
    return {(s, p, str(o)) for s, p, o in g}


def test_example_is_schema_valid():
    assert check(json.loads(GDRTS_JSON.read_text())) == []


def test_to_rdf_validates():
    rep = validate(to_rdf(json.loads(GDRTS_JSON.read_text())))
    assert rep.conforms, rep.text


def test_round_trip_is_exact_up_to_language_tags():
    g = Graph().parse(GDRTS_TTL)
    assert _plain(to_rdf(from_rdf(g, "gd:description-D2"))) == _plain(g)


@pytest.mark.parametrize("path", [GDRTS_JSON, SKILL_JSON], ids=["gdrts", "skill"])
def test_jsonld_export_gives_same_graph(path):
    """to_jsonld on an untouched example parses to exactly the RDF of to_rdf (types, prefixes, language tags)."""
    if not path.exists():
        pytest.skip("skills folder not present")
    doc = json.loads(path.read_text())
    g = Graph().parse(data=json.dumps(to_jsonld(doc)), format="json-ld")
    assert set(g) == set(to_rdf(doc))
    assert all((n, None, None) in g for n in {s for s, _, _ in to_rdf(doc)})


def test_context_has_no_list_groupings():
    """The lists are groupings of the file form only; the context's purposes is the Test Case slot."""
    ctx = context()["@context"]
    assert ctx["purposes"]["@id"] == "htd:hasPurposeOfInvestigation"
    assert not any(v == "@included" for v in ctx.values())


def test_from_rdf_keeps_linked_parameters_and_reports_the_rest():
    """MENB's TS01 links output parameters and uncertainty sources by IRI: the _ref slots keep them; a value no slot
    can hold (here an IRI as a Test Case narrative) is reported, not silently dropped."""
    from rdflib import URIRef
    from htdo.validate import parse
    g = parse([HERE / "examples/menb/menb-tc01-v0.2.ttl"])
    lost = []
    doc = from_rdf(g, "menb:description", lost=lost)
    ts = next(t for t in doc["test_specifications"] if t["id"].endswith("TS01"))
    assert len(ts["output_parameters_ref"]) == 4 and len(ts["uncertainty_sources_ref"]) == 5
    assert not lost, lost
    tc = next(g.subjects(URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#type"),
                         URIRef("https://w3id.org/erigrid/htd-o#TestCase")))
    g.add((tc, URIRef("https://w3id.org/erigrid/htd-o#narrative"), URIRef("https://example.org/not-text")))
    from_rdf(g, "menb:description", lost=lost)
    assert any("narrative" in m for m in lost)


def test_template_header_reaches_rdf():
    """The Test Case header of the template: Author (every author, dcterms:creator), Project, Version, Date."""
    from rdflib import DCTERMS, URIRef
    from htdo.graphs import HTD
    doc = json.loads(GDRTS_JSON.read_text())
    doc["test_cases"][0]["date"] = "2023-05-01"
    g = to_rdf(doc)
    tc = URIRef("https://w3id.org/erigrid/examples/gdrts/D2")
    assert {str(a) for a in g.objects(tc, DCTERMS.creator)} == set(doc["test_cases"][0]["author"])
    assert len(doc["test_cases"][0]["author"]) == 6
    assert str(g.value(tc, DCTERMS.date)) == "2023-05-01"
    assert str(g.value(tc, HTD.version)) == "0.1" and str(g.value(tc, HTD.project)) == "ERIGRID 2.0"
    back = from_rdf(g, "gd:description-D2")["test_cases"][0]
    assert set(back["author"]) == set(doc["test_cases"][0]["author"]) and back["date"] == "2023-05-01"


def test_description_fields_reach_rdf_and_back():
    """conforms_to (an IRI), part_of, created and description are properties of the description node."""
    from rdflib import DCTERMS, Literal, URIRef
    doc = json.loads(GDRTS_JSON.read_text())
    doc["part_of"] = "gd:benchmark"
    g = to_rdf(doc)
    d = URIRef("https://w3id.org/erigrid/examples/gdrts/description-D2")
    assert g.value(d, DCTERMS.conformsTo) == URIRef(doc["conforms_to"])
    assert g.value(d, DCTERMS.isPartOf) == URIRef("https://w3id.org/erigrid/examples/gdrts/benchmark")
    assert g.value(d, DCTERMS.created) == Literal(doc["created"])
    assert str(g.value(d, DCTERMS.description)).startswith("Converted from the HTD template")
    back = from_rdf(g, "gd:description-D2")
    assert {k: back[k] for k in ("conforms_to", "part_of", "created", "description")} == \
        {k: doc[k] for k in ("conforms_to", "part_of", "created", "description")}
    assert validate(g).conforms


def test_schema_has_no_contributor_and_rejects_it():
    doc = json.loads(GDRTS_JSON.read_text())
    doc["contributor"] = "Claude Code"
    assert any("contributor" in e for e in check(doc))


def test_schema_rejects_bad_enum_and_missing_poi():
    doc = json.loads(GDRTS_JSON.read_text())
    doc["purposes"][0]["kind"] = "testing"
    del doc["criteria"][0]["for_poi"]
    errors = check(doc)
    assert any("kind" in e for e in errors) and any("for_poi" in e for e in errors)


def test_lists_come_from_the_schema():
    assert set(Profile().lists) == {"test_cases", "functions", "purposes", "criteria", "target_metrics",
                                    "variability_attributes", "quality_attributes", "qualification_strategies",
                                    "test_specifications", "experiment_specifications"}


def test_stored_json_schema_and_context_are_current():
    """schema/*.schema.json and *.context.jsonld are generated: gen-json-schema and python -m htdo.description context."""
    from htdo.graphs import SCHEMA
    assert json.loads((SCHEMA / "htd-test-description.context.jsonld").read_text()) == json.loads(json.dumps(context()))
    try:
        from linkml.generators.jsonschemagen import JsonSchemaGenerator
    except ImportError:
        pytest.skip("linkml not installed")
    gen = json.loads(JsonSchemaGenerator(str(SCHEMA / "htd-test-description.yaml")).serialize())
    assert gen == json.loads((SCHEMA / "htd-test-description.schema.json").read_text())


EXTENSION = """id: https://example.org/ext
name: ext
prefixes:
  linkml: https://w3id.org/linkml/
  ex: https://example.org/ns#
default_prefix: ex
default_range: string
imports: [linkml:types, htd-test-description]
classes:
  ExtendedDescription:
    is_a: TestDescription
    tree_root: true
    attributes:
      extras: {range: Extra, multivalued: true, inlined_as_list: true}
  Extra:
    is_a: Node
    class_uri: ex:Extra
    attributes:
      about_ref: {range: uriorcurie, slot_uri: ex:about}
"""


def test_an_extending_schema_adds_lists(tmp_path):
    """Another vocabulary imports the schema and adds a list; to_rdf writes its nodes with its terms."""
    path = tmp_path / "ext.yaml"
    path.write_text(EXTENSION)
    pr = Profile(path)
    assert "extras" in pr.lists and "test_cases" in pr.lists
    doc = json.loads(GDRTS_JSON.read_text())
    doc["extras"] = [{"id": "gd:x1", "name": "an extra", "about_ref": "gd:D2"}]
    g = to_rdf(doc, pr)
    from rdflib import RDF, URIRef
    x = URIRef("https://w3id.org/erigrid/examples/gdrts/x1")
    assert (x, RDF.type, URIRef("https://example.org/ns#Extra")) in g
    assert (x, URIRef("https://example.org/ns#about"), URIRef("https://w3id.org/erigrid/examples/gdrts/D2")) in g
    # inherited fields keep their full IRIs: the extension declares only its own prefixes
    from rdflib import DCTERMS
    from htdo.graphs import HTD
    tc = URIRef("https://w3id.org/erigrid/examples/gdrts/D2")
    assert (tc, RDF.type, HTD.TestCase) in g and g.value(tc, HTD.narrative) is not None
    assert g.value(tc, DCTERMS.identifier) is not None
    assert all(str(p).startswith(("http://", "https://")) for _, p, _ in g)
