# ERIGrid

Persistent identifiers for ontologies and schemas of the ERIGrid research infrastructure projects (ERIGrid, ERIGrid
2.0) on smart energy systems testing.

| IRI | Resolves to |
|---|---|
| `https://w3id.org/erigrid/htd-o` (namespace `https://w3id.org/erigrid/htd-o#`) | HTD-O, the Holistic Test Description ontology: Turtle for RDF clients, documentation for browsers |
| `https://w3id.org/erigrid/htd-o/<version>` | HTD-O at that version (git tag `htd-o-v<version>`) |
| `https://w3id.org/erigrid/htd-o/core`, `/uncertainty` (`/shapes`, `/<version>`) | the HTD-O modules, their SHACL shapes, a version |
| `https://w3id.org/erigrid/htd-o/schema/test-description` (`/json-schema`, `/context`) | the JSON/YAML schema for test descriptions (LinkML), its JSON Schema and JSON-LD context |
| `https://w3id.org/erigrid/htd-o/schema/test-description/<major.minor>` (`/json-schema`, `/context`) | that schema version, as named in a description's `conforms_to` (git tag `htd-o-v<major.minor>.0`) |

Source: https://github.com/ERIGrid2/holistic-test-description (folder `HTD-O`).

## Contacts

- GitHub: @heukai
