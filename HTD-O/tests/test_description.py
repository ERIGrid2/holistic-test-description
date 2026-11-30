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
    nodes = [{**n, "type": cname} for lst, cname in Profile().lists.items() for n in doc.get(lst, [])]
    g = Graph().parse(data=json.dumps({"@context": ctx, "@graph": nodes}), format="json-ld")
    assert _plain(g) == _plain(to_rdf(doc))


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
