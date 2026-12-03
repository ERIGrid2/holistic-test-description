"""Test descriptions as JSON/YAML (schema/htd-test-description.yaml) and their conversion to and from RDF (HTD-O v0.2).

  python -m htdo.description to-rdf  DESCRIPTION.json|yaml -o OUT.ttl   (validates against the JSON Schema first)
  python -m htdo.description from-rdf DESCRIPTION.ttl|jsonld --id ID -o OUT.json
  python -m htdo.description context -o htd-test-description.context.jsonld

The JSON-LD context makes a description JSON-LD by adding "@context": the same file then parses as RDF.
Mapping rules (from the LinkML schema): a slot's slot_uri is the property; a slot whose range is a class, or whose
name ends in `_ref`, holds IRIs; an enum slot holds individuals (the enum's `meaning`); other slots hold text.
Field values with both text and a target (htd:FieldValue in RDF) become the text slot plus the `_ref` slot.
The top-level lists are the multivalued, class-ranged slots of the schema's tree root; the root's other slots
(conforms_to, part_of, created, description) are properties of the description itself, the node with the root's id.

Another vocabulary can extend the schema: a LinkML schema that imports htd-test-description (resolve the import with
`importmap={"htd-test-description": str(SCHEMA / "htd-test-description")}`) and whose tree root is_a TestDescription.
Pass it as Profile(path, importmap); its JSON Schema is the file next to it with the suffix .schema.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF

from .graphs import HTD, SCHEMA

PROFILE = SCHEMA / "htd-test-description.yaml"
CONFORMS_TO = "https://w3id.org/erigrid/htd-o/schema/test-description/0.2"
# text slots written as plain literals (no language tag): names, dates, version numbers, identifiers
NO_LANG = {"version", "identifier", "author", "date", "created"}


class Profile:
    def __init__(self, path: Path = PROFILE, importmap: dict[str, str] | None = None):
        from linkml_runtime.utils.schemaview import SchemaView
        self.path = Path(path)
        self.importmap = {"htd-test-description": str(SCHEMA / "htd-test-description"), **(importmap or {})}
        self.sv = SchemaView(str(path), importmap=self.importmap)
        # the tree root of the schema itself wins over one it imports (an extension's root is_a TestDescription)
        roots = [c for c in self.sv.all_classes(imports=False).values() if c.tree_root] or \
            [c for c in self.sv.all_classes().values() if c.tree_root]
        root = roots[0]
        self.root = root.name
        self.lists = {s.name: s.range for s in self.sv.class_induced_slots(root.name)
                      if s.multivalued and s.range in self.sv.all_classes() and s.range != "PrefixDeclaration"}
        self.prefixes = {p: str(v.prefix_reference) for p, v in self.sv.schema.prefixes.items()}
        self.enums = {}
        for en, e in self.sv.all_enums().items():
            self.enums[en] = {pv: self.expand(v.meaning) for pv, v in e.permissible_values.items()}

    def expand(self, curie: str) -> str:
        p, _, local = str(curie).partition(":")
        return self.prefixes[p] + local if p in self.prefixes else str(curie)

    def compact(self, iri: str) -> str:
        best = None
        for p, ns in self.prefixes.items():
            if iri.startswith(ns) and (best is None or len(ns) > len(self.prefixes[best])):
                best = p
        return f"{best}:{iri[len(self.prefixes[best]):]}" if best else iri

    def class_uri(self, cname: str) -> URIRef:
        return URIRef(self.sv.get_uri(self.sv.get_class(cname), expand=True))

    def slots(self, cname: str):
        """(name, property IRI, kind, multivalued) for every slot of a class except id; kind: ref | enum:<E> | text."""
        out = []
        for s in self.sv.class_induced_slots(cname):
            if s.name == "id" or not s.slot_uri:
                continue
            if s.range in self.enums:
                kind = f"enum:{s.range}"
            elif s.range in self.sv.all_classes() or s.range in ("uri", "uriorcurie") or s.name.endswith("_ref"):
                kind = "ref"
            else:
                kind = "text"
            out.append((s.name, URIRef(self.expand(s.slot_uri)), kind, bool(s.multivalued)))
        return out

    def root_slots(self):
        """The slots of the description itself: the tree root's slots except the lists and the prefixes."""
        return [t for t in self.slots(self.root) if t[0] not in self.lists and t[0] != "prefixes"]


def _add(g: Graph, pr: Profile, s: URIRef, slots, node: dict) -> None:
    for name, prop, kind, multi in slots:
        if name not in node or node[name] in (None, "", []):
            continue
        for v in (node[name] if isinstance(node[name], list) else [node[name]]):
            if kind == "ref":
                g.add((s, prop, URIRef(pr.expand(v))))
            elif kind.startswith("enum:"):
                g.add((s, prop, URIRef(pr.enums[kind[5:]][v])))
            elif isinstance(v, bool):
                g.add((s, prop, Literal(v)))
            else:
                g.add((s, prop, Literal(str(v)) if name in NO_LANG else Literal(str(v), lang="en")))


def to_rdf(doc: dict, profile: Profile | None = None) -> Graph:
    pr = profile or Profile()
    for p, ns in (doc.get("prefixes") or {}).items():
        pr.prefixes[p] = ns if isinstance(ns, str) else ns["namespace"]
    g = Graph()
    for p, ns in pr.prefixes.items():
        g.bind(p, ns)
    if doc.get("id"):
        _add(g, pr, URIRef(pr.expand(doc["id"])), pr.root_slots(), doc)
    for lst, cname in pr.lists.items():
        for node in doc.get(lst, []) or []:
            s = URIRef(pr.expand(node["id"]))
            g.add((s, RDF.type, pr.class_uri(cname)))
            _add(g, pr, s, pr.slots(cname), node)
    return g


def _read(g: Graph, pr: Profile, s, slots, rev_enum: dict) -> dict:
    node = {}
    by_prop = {}
    for name, prop, kind, multi in slots:
        by_prop.setdefault(prop, []).append((name, kind, multi))
    for prop, variants in by_prop.items():
        for v in g.objects(s, prop):
            texts, refs = [], []
            if (v, RDF.type, HTD.FieldValue) in g or (v, RDF.value, None) in g:
                texts += [str(t) for t in g.objects(v, RDF.value)]
                refs += [r for r in g.objects(v, HTD.refersTo)]
            elif isinstance(v, Literal):
                texts.append(v.toPython() if isinstance(v.toPython(), bool) else str(v))
            else:
                refs.append(v)
            for name, kind, multi in variants:
                vals = []
                if kind == "text":
                    vals = texts
                elif kind == "ref":
                    vals = [pr.compact(str(r)) for r in refs]
                elif kind.startswith("enum:"):
                    vals = [rev_enum[str(r)][1] for r in refs if str(r) in rev_enum and rev_enum[str(r)][0] == kind[5:]]
                for val in vals:
                    if multi:
                        node.setdefault(name, []).append(val)
                    elif name not in node:
                        node[name] = val
    return node


def from_rdf(g: Graph, description_id: str, profile: Profile | None = None, extra_prefixes: dict | None = None) -> dict:
    pr = profile or Profile()
    if extra_prefixes:
        pr.prefixes.update(extra_prefixes)
    for p, ns in g.namespaces():                      # the description's own prefixes (e.g. menb:, tc:)
        if p and p not in pr.prefixes and str(ns) not in pr.prefixes.values():
            pr.prefixes[p] = str(ns)
    profile_ns = {str(v.prefix_reference) for v in pr.sv.schema.prefixes.values()}
    rev_enum = {iri: (en, pv) for en, m in pr.enums.items() for pv, iri in m.items()}
    root = _read(g, pr, URIRef(pr.expand(description_id)), pr.root_slots(), rev_enum)
    doc = {"id": description_id, "conforms_to": root.pop("conforms_to", CONFORMS_TO), **root}

    for lst, cname in pr.lists.items():
        nodes = []
        for s in sorted(set(g.subjects(RDF.type, pr.class_uri(cname))), key=str):
            node = {"id": pr.compact(str(s)), **_read(g, pr, s, pr.slots(cname), rev_enum)}
            nodes.append(node)
        if nodes:
            doc[lst] = nodes
    used = set()
    def walk(x):
        if isinstance(x, dict):
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
        elif isinstance(x, str) and ":" in x and " " not in x:
            used.add(x.split(":", 1)[0])
    walk({k: v for k, v in doc.items() if k != "prefixes"})
    own = {p: pr.prefixes[p] for p in sorted(used) if p in pr.prefixes and pr.prefixes[p] not in profile_ns}
    if own:
        doc = {**{k: v for k, v in doc.items() if k not in pr.lists}, "prefixes": own,
               **{k: v for k, v in doc.items() if k in pr.lists}}
    return doc


def context(profile: Profile | None = None) -> dict:
    """JSON-LD context: profile JSON + this context = RDF identical to to_rdf (up to language tags)."""
    pr = profile or Profile()
    ctx = {"@version": 1.1, **{p: ns for p, ns in pr.prefixes.items() if p != "linkml"}, "id": "@id"}
    # top-level lists are just groupings: the nodes inside carry "type"
    for lst in pr.lists:
        ctx[lst] = "@included"
    ctx["type"] = "@type"
    for cname in pr.lists.values():
        ctx[cname] = pr.compact(str(pr.class_uri(cname)))
        for name, prop, kind, multi in pr.slots(cname):
            entry = {"@id": pr.compact(str(prop))}
            if kind == "ref":
                entry["@type"] = "@id"
            elif kind.startswith("enum:"):
                entry["@type"] = "@vocab"
            if multi:
                entry["@container"] = "@set"
            ctx[name] = entry
    for name, prop, kind, multi in pr.root_slots():
        entry = {"@id": pr.compact(str(prop))}
        if kind == "ref":
            entry["@type"] = "@id"
        ctx.setdefault(name, entry)
    for m in pr.enums.values():
        for pv, iri in m.items():
            ctx.setdefault(pv, pr.compact(iri))
    return {"@context": ctx}


def load(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    return json.loads(text) if path.suffix == ".json" else yaml.safe_load(text)


def check(doc: dict, profile: Profile | None = None) -> list[str]:
    """JSON Schema findings (the .schema.json next to the profile)."""
    import jsonschema
    path = (profile.path if profile else PROFILE).with_suffix(".schema.json")
    schema = json.loads(path.read_text())
    return [f"/{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in jsonschema.Draft201909Validator(schema).iter_errors(doc)]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m htdo.description", description=__doc__.splitlines()[0])
    ap.add_argument("--profile", type=Path, help="an extending LinkML schema (default: htd-test-description.yaml)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("to-rdf"); a1.add_argument("input"); a1.add_argument("-o", "--output", required=True)
    a2 = sub.add_parser("from-rdf"); a2.add_argument("inputs", nargs="+"); a2.add_argument("--id", required=True); a2.add_argument("-o", "--output", required=True)
    a3 = sub.add_parser("context"); a3.add_argument("-o", "--output", required=True)
    a = ap.parse_args(argv)
    pr = Profile(a.profile) if a.profile else Profile()
    if a.cmd == "to-rdf":
        doc = load(Path(a.input))
        errors = check(doc, pr)
        if errors:
            raise SystemExit("not a valid test description:\n" + "\n".join(errors[:20]))
        g = to_rdf(doc, pr); g.serialize(a.output, format="turtle"); print(f"wrote {len(g)} triples to {a.output}")
    elif a.cmd == "from-rdf":
        from .validate import parse
        doc = from_rdf(parse(a.inputs), a.id, pr)
        errors = check(doc, pr)
        Path(a.output).write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {a.output}" + (f" ({len(errors)} schema findings, first: {errors[0]})" if errors else " (valid)"))
    else:
        Path(a.output).write_text(json.dumps(context(pr), indent=2), encoding="utf-8"); print(f"wrote {a.output}")


if __name__ == "__main__":
    main()
