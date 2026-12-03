"""Test descriptions as JSON (schema/htd-test-description.yaml) <-> HTD-O v0.2 RDF."""
import json
from pathlib import Path

import pytest
from rdflib import Graph

from htdo.description import Profile, check, context, from_rdf, to_rdf
from htdo.validate import validate

HERE = Path(__file__).resolve().parents[1]
GDRTS_TTL = HERE / "examples/gdrts/gdrts-v0.2.ttl"
GDRTS_JSON = HERE / "examples/gdrts/gdrts-description.json"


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


def test_jsonld_context_gives_same_graph():
    doc = json.loads(GDRTS_JSON.read_text())
    ctx = context()["@context"] | doc["prefixes"]
    # every node carries its class name; the lists are only groupings
    pr = Profile()
    nodes = [{**n, "type": cname} for lst, cname in pr.lists.items() for n in doc.get(lst, [])]
    nodes.append({k: v for k, v in doc.items() if k not in pr.lists and k != "prefixes"})   # the description itself
    g = Graph().parse(data=json.dumps({"@context": ctx, "@graph": nodes}), format="json-ld")
    assert _plain(g) == _plain(to_rdf(doc))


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
