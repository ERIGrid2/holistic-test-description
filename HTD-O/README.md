# HTD-O: Holistic Test Description ontology

HTD-O is the ontology of the ERIGrid Holistic Test Description. It describes a test from the test case to the
experiment specification, as the templates and the guideline in this repository do: intent and design, not what
happened in an experiment. With it, a test description can be written as RDF or as JSON/YAML, checked against the
rules of the guideline, and linked to other models (system configurations, experiment records) by IRI.

Version 0.2.0, released 2026-12-02 (git tag `htd-o-v0.2.0`; Python package `htd-o` 0.2.0). It replaces the draft
published with the OSMSES 2026 paper (https://doi.org/10.1109/OSMSES69376.2026.11457211; v0.1 in its dataset,
https://doi.org/10.5281/zenodo.18868542); v0.1 descriptions are migrated
with `htdo.migrate`. Changes are listed under [Changes](#changes).

| IRI | What |
|---|---|
| `https://w3id.org/htd-o#` | namespace of the terms (prefix `htd:`) |
| `https://w3id.org/htd-o` | the ontology (`ontology/htd-o.ttl`, imports the modules); version IRI `…/htd-o/0.2.0` |
| `https://w3id.org/htd-o/core`, `…/uncertainty` | the modules; their shapes `…/core/shapes`, `…/uncertainty/shapes` |
| `https://w3id.org/htd-o/schema/test-description` | the JSON/YAML schema for test descriptions; a description's `conforms_to` names its version, `…/test-description/0.2` |

The IRIs are w3id.org permanent identifiers. Their registration is prepared in `w3id/` and not yet submitted, so
they do not resolve yet.

## Contents

| Path | Content |
|---|---|
| `ontology/htd-o.ttl` | the ontology: metadata and imports of the modules |
| `ontology/htd-core.ttl` | Test Case, Purpose of Investigation, Function, Test Criterion, Target Metric, Variability and Quality Attributes, Qualification Strategy, Test and Experiment Specifications, RI mapping; field values (text first, per-field status); description status; artefact maturity (0.x concept, 1.x test design, 2.x post test); system configuration artefacts and types (UC-GSC, TC-GSC, TS-SC, E-SC, RI-SC, RI-GSC); deprecated v0.1 terms |
| `ontology/htd-core.shacl.ttl` | shapes H01–H08, H11–H13, H16–H19 |
| `ontology/htd-uncertainty.ttl`, `.shacl.ttl` | uncertainty factors (USAT) refining variability attributes; experiment-specification uncertainty fields; shape U01 |
| `schema/htd-test-description.yaml` | LinkML schema of a test description as JSON/YAML; `.schema.json` (JSON Schema) and `.context.jsonld` (JSON-LD context of the `to-jsonld` form) are generated from it |
| `htdo/` | Python tooling: validation, JSON/YAML ↔ RDF, migration |
| `examples/` | LightDimmer, GDRTS and MENB test descriptions (from `../Examples` and the HTD skill) |
| `tests/` | tests of the tooling and examples |
| `GAPS.md` | what the examples exposed in their sources |
| `w3id/` | the w3id.org registration of the IRIs (to submit) |

## Modelling

- **Templates and guideline.** Every term has the label of the template field and a `skos:definition` from the HTD
  guideline v2.0, or else the template wording.
- **References point from detail to parent.**
  - a test criterion `forPoI` its purpose of investigation;
  - a target metric `forCriterion` its criterion;
  - a quality attribute `forMetric` its metric;
  - a variability attribute `forPoI` its purpose of investigation;
  - a Test Specification is `dcterms:isPartOf` its Test Case;
  - an Experiment Specification `realizesTestSpecification` its Test Specification.
- **Template header.** A test case's header is Dublin Core where it fits: Test Case ID `dcterms:identifier`, Author
  `dcterms:creator` (one per author; RDF keeps no order, the JSON list does), Project `htd:project`, Version
  `htd:version`, Date `dcterms:date`. A description file itself carries `dcterms:conformsTo` (the schema version),
  `dcterms:created` and, in `dcterms:description`, how it was prepared; tools are not authors.
- **Text first.** Every template field takes a literal.
  - A field may instead point at a structured target, such as a component, region or domain of a system configuration
    model. It may also carry both, plus a status, as an `htd:FieldValue` (`rdf:value`, `htd:refersTo`,
    `htd:valueStatus`).
  - Validation first expands plain values into field values, so the shapes see one form.
- **System configurations.** HTD-O names the system configuration types and artefacts of the HTD, but no system
  configuration ontology.
  - A test case's system under test, objects and domains can be text, or IRIs into a configuration model. With SCM-O,
    for example, they are an `scm:Region`, components and domains.
  - Such an ontology links itself to HTD-O. Its checks that need both sides, such as H10 (the SuT figure agrees with
    the configuration), use the extension points of `htdo.validate.validate`.
- **Domains and ranges.** HTD-O documents them with `schema:domainIncludes` / `schema:rangeIncludes`, not
  `rdfs:domain` / `rdfs:range`. Validation runs with RDFS inference, and `rdfs:domain` / `rdfs:range` would type nodes
  by inference.

## Rules

| ID | Check | Severity |
|---|---|---|
| H01 | every PoI has exactly one `poiKind` | violation |
| H02 | every test criterion has exactly one `forPoI` | violation |
| H03 | every target metric has ≥1 `forCriterion`; every quality attribute exactly one `forMetric` | violation |
| H04 | every PoI has a test criterion | warning |
| H05 | no orphan target metric (used by a quality attribute or a Test Specification) or variability attribute (has `forPoI`) | warning |
| H06 | a verification PoI concerns a function with a specification | warning |
| H07 | the object under investigation is not a function | violation |
| H08 | every quality attribute states a threshold or a result quality; for a verification PoI an acceptance threshold (not checked when the metric also serves a characterization PoI). A validation PoI needs no pass/fail threshold: its result is interpreted by the user or engineer, and its quality attribute gives an end criterion (`htd:threshold` or `htd:resultQuality`) | warning |
| H09 | assumed thresholds yield no pass/fail (a rule for evaluations, outside the description) | – |
| H10 | the SuT figure agrees with the domains, functions and objects under investigation (needs the configuration model; checked by the configuration ontology's tooling) | warning |
| H11 | every test criterion is qualified, contributed to with a combination rule, or deferred | warning |
| H12 | every Test Specification qualifies or contributes to a test criterion | warning |
| H13 | prerequisites are explicit (`prerequisiteFor` with `precedes` and a test object) | warning |
| H14 | no two Test Specifications share object, system and approach (Python) | warning |
| H15 | no seed status at maturity ≥ 1.x (Python) | warning |
| H16 | a Test Specification is part of exactly one Test Case | violation |
| H17 | an Experiment Specification realizes exactly one Test Specification | violation |
| H18 | a field value has text, a target or a status | violation |
| H19 | `htd:version` has the form major.minor (exactly two numbers); other forms derive no maturity | warning |
| U01 | an uncertainty factor has at most one nature | violation |

## Tooling (`htdo`)

```bash
pip install "./HTD-O[schema]"        # in a checkout; [schema] adds JSON/YAML (LinkML runtime)
# without a checkout: pip install "htd-o[schema] @ git+https://github.com/ERIGrid2/holistic-test-description.git#subdirectory=HTD-O"
htdo-validate DESCRIPTION.ttl [MORE.ttl|.jsonld ...] [--modules core,uncertainty] [--report R.txt]
htdo-description to-rdf DESCRIPTION.json|yaml -o DESCRIPTION.ttl      # checks the JSON Schema first
htdo-description from-rdf DESCRIPTION.ttl --id ID -o DESCRIPTION.json     # lists values the schema has no slot for
htdo-description to-jsonld DESCRIPTION.json|yaml -o DESCRIPTION.jsonld  # the same RDF as JSON-LD
htdo-description context -o htd-test-description.context.jsonld
htdo-migrate V01.ttl|jsonld -o V02.ttl [--report R.txt]              # v0.1 -> v0.2
```

Without installing: `cd HTD-O && python -m htdo.validate …` (the same for `htdo.description` and `htdo.migrate`).
Tests: `cd HTD-O && python -m pytest`.

From Python:

```python
from htdo.validate import parse, validate
report = validate(parse(["examples/gdrts/gdrts-v0.2.ttl"]))
print(report.text())
```

**Extending.**
- `validate(data, modules, extra_ontology=…, extra_shapes=…, extra_rules=…)` lets another vocabulary add its
  ontology, shapes and rules.
- Another LinkML schema can import `schema/htd-test-description.yaml` and add lists. Its tree root is_a
  `TestDescription`. `htdo.description.Profile(path, importmap)` then reads and writes the extended form.

## Migration from v0.1

`htdo.migrate` makes these changes:
- retypes `HolisticTestCase` → `TestCase` and `TestCriteria` → `TestCriterion`;
- reverses `hasTestCriteria`, `hasTargetMetric`, `hasVariabilityAttribute`, `hasQualityAttribute` and
  `dcterms:hasPart`;
- renames `hasPoIType` → `poiKind`;
- maps literal statuses to individuals;
- moves `owl:versionInfo` on artefacts to `htd:version`;
- infers a missing PoI kind from the leading verb of its label, with a comment saying so.

Everything it does is listed in the report. The v0.1 terms remain in `htd-core.ttl` as `owl:deprecated` with
`dcterms:isReplacedBy`. Terms of a system configuration ontology in the same graph are left to that ontology's tooling.

## Examples

| Example | Source | Result |
|---|---|---|
| `examples/lightdimmer/` | JSON-LD export of the HTD skill `grill-test-case` (v0.1, migrated); the skill's current export (`../skills/grill-test-case/examples/`, test description and configurations) is tested in place by `tests/test_skill.py` | 0 violations; warnings are gaps of the export |
| `examples/gdrts/` | `../Examples/GDRTS_Time-Delay_Case` (DEMO2), text first; as RDF and as JSON (`gdrts-description.json`) | clean |
| `examples/menb/` | `../Examples/Multi-Energy-Benchmark` and the PreCISE documentation of the ERIGrid 2.0 multi-energy network benchmark | 0 violations, warnings in `GAPS.md` |

## Changes

### 0.2.0 (2026-12-02)

Since the OSMSES 2026 draft (v0.1, 2026, https://doi.org/10.5281/zenodo.18868542).

- **Namespace** `https://w3id.org/htd-o#` (v0.1: `https://w3id.org/erigrid/htd-o#`, never registered). `htdo.migrate`
  rewrites the old IRIs.

- **Modules.** The ontology `htd-o.ttl` imports `core` and `uncertainty` (USAT uncertainty factors refining
  variability attributes), each with SHACL shapes. Version IRIs `…/0.2.0`.
- **References point from detail to parent** (`forPoI`, `forCriterion`, `forMetric`, Test Specification
  `dcterms:isPartOf` Test Case). This reverses v0.1's `hasTestCriteria`, `hasTargetMetric`,
  `hasVariabilityAttribute`, `hasQualityAttribute` and `dcterms:hasPart`.
- **Renamed:** `HolisticTestCase` → `TestCase`, `TestCriteria` → `TestCriterion`, `hasPoIType` → `poiKind`.
- **Template header.** A test case's header is Dublin Core where it fits: Test Case ID `dcterms:identifier`, Author
  `dcterms:creator` (one per author; RDF keeps no order, the JSON list does), Project `htd:project`, Version
  `htd:version`, Date `dcterms:date`. A description file itself carries `dcterms:conformsTo` (the schema version),
  `dcterms:created` and, in `dcterms:description`, how it was prepared; tools are not authors.
- **Text first.** Every template field takes a literal. A field may also carry a structured target and a status
  through `htd:FieldValue`.
- **Statuses** are individuals (`htd:Seed` … `htd:Parked`). `htd:version` (major.minor) gives the artefact
  maturity: 0.x concept, 1.x test design, 2.x post test.
- **System configurations.** The SC types (UC-GSC … RI-GSC) and artefacts are kept. HTD-O names no system
  configuration ontology; SCM-O and similar ontologies link to HTD-O from their side.
- **Rules** H01–H19 and U01 (table above), as SHACL shapes and Python checks.
- **Domains and ranges** are documented with `schema:domainIncludes` / `schema:rangeIncludes`.
- **v0.1 terms** stay as `owl:deprecated` with `dcterms:isReplacedBy`.
- **Template header** on the Test Case: `author` (`dcterms:creator`) and `date` (`dcterms:date`) next to `identifier`,
  `project` and `version`.
- **JSON/YAML schema** for test descriptions (LinkML), with a generated JSON Schema and JSON-LD context;
  `conforms_to` `https://w3id.org/htd-o/schema/test-description/0.2`, which resolves to the schema at the tag
  `htd-o-v0.2.0`.
- **Imports are pinned:** `htd-o/0.2.0` imports the modules at `…/0.2.0`.
- **Tooling:** the `htdo` package (validate, JSON/YAML ↔ RDF and JSON-LD, v0.1 → v0.2 migration), installable with
  `pip install ./HTD-O`.
- **Examples:** LightDimmer, GDRTS and MENB. The export of the HTD skill `grill-test-case`
  (`../skills/grill-test-case/examples/`) is tested against the schema and rules.
- **w3id.org:** the registration of the IRIs is prepared in `w3id/`.

## License

Ontology, schema and examples: CC BY 4.0. Code (`htdo`): MIT. See the repository README.
