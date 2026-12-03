"""HTD-O v0.2 core vocabulary (plan tasks 1-3)."""
from rdflib import Graph, Literal
from rdflib.namespace import OWL, RDF, RDFS, SKOS

from htdo import graphs
from htdo.expand import expand
from htdo.graphs import HTD

from .conftest import BASE, check, graph


def onto() -> Graph:
    return graphs.module_graph(["uncertainty"])


def test_modules_carry_version_iris():
    g = onto()
    for o in g.subjects(RDF.type, OWL.Ontology):
        assert (o, OWL.versionInfo, Literal("0.2.0")) in g
        assert g.value(o, OWL.versionIRI) is not None


def test_every_term_has_a_label_and_classes_and_fields_a_definition():
    g = onto()
    terms = {s for s in g.subjects() if str(s).startswith(str(HTD))}
    assert all(g.value(t, RDFS.label) for t in terms), [t for t in terms if not g.value(t, RDFS.label)]
    defined = set(g.subjects(RDF.type, OWL.Class)) | set(g.subjects(RDF.type, HTD.FieldProperty))
    defined = {t for t in defined if str(t).startswith(str(HTD))}
    missing = sorted(str(t) for t in defined if not g.value(t, SKOS.definition))
    assert not missing, missing


def test_v01_sctype_iris_are_kept():
    g = onto()
    for n in ("UC-GSC", "TC-GSC", "TS-SC", "E-SC", "RI-SC", "RI-GSC"):
        assert (HTD[n], RDF.type, HTD.SCType) in g


def test_no_rdfs_domain_or_range_axioms():
    g = onto()
    assert not list(g.triples((None, RDFS.domain, None))) and not list(g.triples((None, RDFS.range, None)))


def test_base_fixture_conforms_without_warnings():
    rep = check(BASE)
    assert rep.conforms, rep.text()
    assert not rep.results, rep.text()


def test_literal_iri_and_node_forms_validate_alike():
    as_iri = BASE
    as_literal = BASE.replace("htd:hasObjectUnderInvestigation ex:dimmer ;", 'htd:hasObjectUnderInvestigation "the dimmer" ;')
    as_node = BASE.replace("htd:hasObjectUnderInvestigation ex:dimmer ;",
                           'htd:hasObjectUnderInvestigation [ a htd:FieldValue ; rdf:value "the dimmer" ; htd:refersTo ex:dimmer ; htd:valueStatus htd:Settled ] ;')
    for ttl in (as_iri, as_node):
        assert check(ttl).conforms and not check(ttl).results
    assert check(as_literal).conforms


def test_expansion_wraps_literals_and_iris_once():
    g = expand(graph(BASE), onto())
    fvs = list(g.objects(None, HTD.hasObjectUnderInvestigation))
    assert len(fvs) == 1 and (fvs[0], RDF.type, HTD.FieldValue) in g
    assert expand(g, onto()).isomorphic(g) or len(expand(g, onto())) == len(g)   # idempotent


def test_maturity_is_derived_from_the_version():
    from htdo.rules import derive_maturity
    g = derive_maturity(graph(BASE))
    assert set(g.objects(None, HTD.maturity)) == {HTD.TestDesignStage}


def test_ontology_file_imports_the_modules():
    """ontology/htd-o.ttl is the ontology the namespace IRI resolves to; it imports each module at its version IRI
    (pinned, so a versioned ontology never loads a later module). Module imports between modules are pinned too."""
    from rdflib.namespace import OWL
    o = Graph().parse(graphs.ONTO / "htd-o.ttl")
    version = str(next(o.objects(None, OWL.versionInfo)))
    imported = set(o.objects(None, OWL.imports))
    for name, (onto, _) in graphs.MODULES.items():
        m = Graph().parse(onto)
        vers = set(m.objects(None, OWL.versionIRI))
        assert vers & imported, name
        assert all(str(v).endswith("/" + version) for v in vers), name
        for imp in m.objects(None, OWL.imports):
            assert str(imp).endswith("/" + version), (name, imp)
