"""The w3id.org redirects (w3id/htd-o/.htaccess, the directory /htd-o/ of w3id.org) send each HTD-O IRI to a file
that exists in this folder.

A small emulation of the RewriteRules (RewriteCond on the Accept header, first matching rule wins)."""
import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
HTACCESS = HERE / "w3id" / "htd-o" / ".htaccess"
RAW = "https://raw.githubusercontent.com/ERIGrid2/holistic-test-description/"
DOC = "https://github.com/ERIGrid2/holistic-test-description/tree/master/HTD-O"


def rules():
    out, cond = [], None
    for line in HTACCESS.read_text().splitlines():
        line = line.strip()
        if line.startswith("RewriteCond"):
            cond = re.search(r"\((.*)\) \[NC\]", line).group(1)
        elif line.startswith("RewriteRule"):
            _, pattern, target, _ = line.split()
            out.append((cond, re.compile(pattern), target))
            cond = None
    return out


def resolve(path: str, accept: str) -> str:
    """path below w3id.org/ (e.g. htd-o/core); the .htaccess of the directory htd-o/ sees it without that prefix."""
    assert path == "htd-o" or path.startswith("htd-o/"), path
    path = path[len("htd-o"):].lstrip("/")
    for cond, pattern, target in rules():
        if cond and not re.search(cond, accept, re.I):
            continue
        m = pattern.match(path)
        if m:
            return re.sub(r"\$(\d)", lambda g: m.group(int(g.group(1))) or "", target)
    raise AssertionError(f"no rule for {path}")


def local(url: str) -> Path:
    branch, rest = url[len(RAW):].split("/", 1)
    assert rest.startswith("HTD-O/")
    return HERE / rest[len("HTD-O/"):], branch


TURTLE = "text/turtle"
HTML = "text/html,application/xhtml+xml"


@pytest.mark.parametrize("path,accept,file,branch", [
    ("htd-o", TURTLE, "ontology/htd-o.ttl", "master"),
    ("htd-o/0.2.0", TURTLE, "ontology/htd-o.ttl", "htd-o-v0.2.0"),
    ("htd-o/core", HTML, "ontology/htd-core.ttl", "master"),
    ("htd-o/core/0.2.0", TURTLE, "ontology/htd-core.ttl", "htd-o-v0.2.0"),
    ("htd-o/core/shapes", TURTLE, "ontology/htd-core.shacl.ttl", "master"),
    ("htd-o/uncertainty", TURTLE, "ontology/htd-uncertainty.ttl", "master"),
    ("htd-o/uncertainty/shapes", TURTLE, "ontology/htd-uncertainty.shacl.ttl", "master"),
    ("htd-o/uncertainty/0.2.0", TURTLE, "ontology/htd-uncertainty.ttl", "htd-o-v0.2.0"),
    ("htd-o/schema/test-description", HTML, "schema/htd-test-description.yaml", "master"),
    ("htd-o/schema/test-description/json-schema", HTML, "schema/htd-test-description.schema.json", "master"),
    ("htd-o/schema/test-description/context", HTML, "schema/htd-test-description.context.jsonld", "master"),
    ("htd-o/schema/test-description/0.2", HTML, "schema/htd-test-description.yaml", "htd-o-v0.2.0"),
    ("htd-o/schema/test-description/0.2/json-schema", HTML, "schema/htd-test-description.schema.json", "htd-o-v0.2.0"),
    ("htd-o/schema/test-description/0.2/context", HTML, "schema/htd-test-description.context.jsonld", "htd-o-v0.2.0"),
])
def test_iri_resolves_to_a_file_here(path, accept, file, branch):
    target = resolve(path, accept)
    p, b = local(target)
    assert p == HERE / file and p.exists() and b == branch


@pytest.mark.parametrize("path", ["htd-o", "htd-o/", "htd-o/0.2.0", "htd-o/anything/else"])
def test_browsers_get_the_documentation(path):
    assert resolve(path, HTML) == DOC


def test_every_ontology_iri_in_the_files_is_covered():
    """The owl:Ontology and owl:versionIRI of each file resolve to that file."""
    from rdflib import Graph, URIRef
    from rdflib.namespace import OWL, RDF
    for f in sorted((HERE / "ontology").glob("*.ttl")):
        g = Graph().parse(f)
        for o in g.subjects(RDF.type, OWL.Ontology):
            for iri in [o, *g.objects(o, OWL.versionIRI)]:
                path = str(iri).removeprefix("https://w3id.org/")
                p, _ = local(resolve(path, TURTLE))
                assert p == f, (iri, p)


def test_conforms_to_resolves_to_this_schema_version():
    """The conforms_to IRI that htdo.description writes resolves to the schema at the tag of its version."""
    import yaml
    from htdo.description import CONFORMS_TO
    major_minor = CONFORMS_TO.rsplit("/", 1)[-1]
    version = yaml.safe_load((HERE / "schema/htd-test-description.yaml").read_text())["version"]
    assert version.startswith(major_minor + ".")
    p, branch = local(resolve(CONFORMS_TO.removeprefix("https://w3id.org/"), TURTLE))
    assert p == HERE / "schema/htd-test-description.yaml" and branch == f"htd-o-v{major_minor}.0"
