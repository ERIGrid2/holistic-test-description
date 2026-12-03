# Machine-readable export: HTD-O test description + SCM-O configurations

Beside the Markdown, write two files. Tools and later steps (completing the Test Specifications, grounding them in a research infrastructure) read them instead of the conversation, so they carry everything confirmed in the session and nothing that was not.

| File | Content | Format |
|---|---|---|
| `<TestCaseID>.test-description.json` | Test Case, functions, PoIs, criteria, metrics, VAs, QAs, Qualification Strategy, Test Specification seeds, Experiment Specifications (if settled) | **HTD-O test-description schema v0.2**: plain JSON; `htdo-description to-jsonld` or `to-rdf` makes it RDF |
| `<TestCaseID>.configurations.jsonld` | the SuT sketch (TC-GSC), TS-SCs, E-SCs and their artefacts | JSON-LD with SCM-O terms, context inlined from [`scm-o.context.jsonld`](scm-o.context.jsonld) |

The test description points into the configurations file through its `_ref` slots. HTD-O itself holds no system configuration model; the configuration file is the structured side. SCM-O is not published yet, so its `scm:` and `scmd:` IRIs do not resolve; the files do not need them to (the context is inlined), and HTD-O's validation ignores SCM-O terms.

**What goes in depends on the entry** (`SKILL.md`):

| Entry | Configurations file | Test description |
|---|---|---|
| Top-down, bottom-up (forward planning) | **TC-GSC only**: the SuT sketch and its region | Test Specification seeds with `test_system` as text (a cut of the sketch at most), no `test_system_ref`; no Experiment Specifications |
| From an experiment (phase 0) | TC-GSC **plus** the TS-SC(s) and E-SC(s) reconstructed in phase 0 | `test_system_ref` → the TS-SC, Experiment Specifications with `setup_ref` → the E-SC; every such node carries the material it was read from in `source`; `described_retrospectively: true` when the experiment has run |

In forward planning a TS-SC needs concrete values and an E-SC a lab, which are decided when the Test Specification is completed and grounded in a research infrastructure. Phase 0 does not design them: it records what the material shows was set up and tested.

Worked example (forward planning; its SuT has five subsystems, so its figure is Mermaid): [`examples/LightDimmer.test-description.json`](examples/LightDimmer.test-description.json) and [`examples/LightDimmer.configurations.jsonld`](examples/LightDimmer.configurations.jsonld). Read both before writing; they are the pattern for the test description and the TC-GSC. The TS-SC and E-SC patterns below apply to phase 0 only.

## The test description (`*.test-description.json`)

Schema: `https://w3id.org/erigrid/htd-o/schema/test-description`, i.e. [`HTD-O/schema/htd-test-description.yaml`](https://github.com/ERIGrid2/holistic-test-description/blob/master/HTD-O/schema/htd-test-description.yaml) in the ERIGrid2 HTD repository, with the JSON Schema and JSON-LD context next to it. HTD-O's own examples ([`HTD-O/examples/`](https://github.com/ERIGrid2/holistic-test-description/tree/master/HTD-O/examples)) follow the same schema. When installed, this skill folder has no copy of HTD-O: the field rules below and the worked examples are enough to write the file. The schema forbids keys it does not define, so the file has no `@context`; when RDF is needed, `htdo-description to-jsonld` (JSON-LD) or `to-rdf` (Turtle) converts it.

- **Root:** `id` (`<p>:description`), `conforms_to` `https://w3id.org/erigrid/htd-o/schema/test-description/0.2`, `created` (today's date), `description` (how the file was prepared, e.g. "Written in an interview with the grill-test-case agent skill"; the agent is never an author), `prefixes` (`<p>` = `urn:erigrid-htd:<TestCaseID>:`, plus `scmd` and any prefix used in a `_ref`), then the flat lists `test_cases`, `functions`, `purposes`, `criteria`, `target_metrics`, `variability_attributes`, `quality_attributes`, `qualification_strategies`, `test_specifications`, `experiment_specifications`.
- **Test Case header** (`TEMPLATE.md`): `identifier`, `name`, `author` (a list, one entry per person, first author first, as the user named them), `project`, `version`, `date`. The authors are the people; the skill and the agent are not authors or contributors.
- **Ids** are CURIEs with the local labels of the Markdown (`<p>:PoI1`, `<p>:TCR1a`, `<p>:TS3`); the label also goes in `identifier`. Nodes link to each other by these ids.
- **Text first.** Every field is text. Where a field points at the configuration model, write the text slot **and** its `_ref` slot (`objects_under_investigation` + `objects_under_investigation_ref`, `system_under_test` + `system_under_test_ref`, `domains_under_investigation(_ref)`, `realised_by(_ref)`, `acts_on(_ref)`, `test_object(_ref)`, `test_system(_ref)`, `input_parameters(_ref)`, `output_parameters(_ref)`, `uncertainty_sources(_ref)`, `setup_ref`). Fields without a `_ref` slot (`concerns_object`, `judges_property_of`) name components as text (`ss2: Light dimmer`).
- **References point back:** `for_poi` (criterion, VA), `for_criterion` (metric), `for_metric` (QA), `test_case` (TS), `test_specification` (ES). The Test Case lists its own parts: `functions_under_investigation`, `functions_under_test`, `purposes`, `qualification_strategy`.
- **Enums:** PoI `kind` `characterization` / `verification` / `validation`; `controllability` `controllable` / `uncontrollable`; `threshold_provenance` `stated_in_source` / `assumed`; `status` `seed` / `draft` / `settled` / `deferred` (+ `reason`) / `parked`; ES `realisation` `simulation` … `mixed`.
- **Quality attributes:** verification PoIs get `threshold` + `threshold_provenance`; validation PoIs get their end criterion in `result_quality` (a `threshold` + `threshold_provenance` only where the use case states one), as the user or engineer interprets the result; characterization PoIs get `result_quality` only.
- **Qualification Strategy:** the free text in `description` of the `qualification_strategies` node. The matrix lives on the Test Specifications: `qualifies` (Q), `contributes_to` (C, with `combination_rule` on the criterion), `prerequisite_for` (P, always with `precedes` and `test_object`), `precedes` (sequencing); PoI dependencies as `depends_on` on the dependent PoI.
- **Test Specifications** are seeds (`status` `seed`, `version` `0.1`), plus every seed field the session produced (`testing_approach`, `rationale`, `target_measures`, `varies_attribute`, `input_parameters`, `output_parameters`, `test_design`, `initial_state`, `state_evolution`, `temporal_resolution`, `uncertainty_sources`, `stopping_criteria`, `ri_mapping`).
- **Experiment Specifications** only after phase 0, from the material: `test_specification`, `research_infrastructure`, `realisation`, `setup` (text) + `setup_ref` (the E-SC container), `experiment_design`, `setup_uncertainties`, `equipment_precision`, `measurement_uncertainty`, `uncertainty_management`, `planned_data_storage`.
- **Versions** `major.minor` on Test Case, Qualification Strategy, TS and ES: `0.x` concept, `1.x` test design, `2.x` post test. `described_retrospectively: true` after phase 0 on an experiment that has run.
- **Control functions.** When the user supplies a machine-readable control function description (an SCM-O `scm:ControlFunction`, the structured form of the ERIGrid2 Control Function template), use its IRI as the `id` of the function node (`scm:ControlFunction` is a kind of `htd:Function`), add its prefix to `prefixes`, and put its identifier in `specification`. Its inputs, outputs and update rates matter when the Test Specification is completed; this file only names the function.

Leave out fields that are `—` or open, unless the session deferred them (`status` `deferred` + `reason` on the node).

## The configurations (`*.configurations.jsonld`)

A JSON-LD graph: `@context` = the object in `scm-o.context.jsonld` plus the prefix `<p>`, and `graph` = flat nodes, each with `id` and `type`. Ids share the description's prefix, so `_ref` values resolve.

**Per configuration level** (`CONFIGURATIONS.md`): one artefact (`htd:GenericSystemConfigurationArtifact` for the TC-GSC, `htd:SpecificSystemConfigurationArtifact` for TS-SC and E-SC; `scType`; for a TS-SC `conformsToGSC` → the TC-GSC artefact) with `representations`: a figure (`htd:SCRepresentation`, `representationFormat` `htd:Diagram`, the figure as drawn in the session: ASCII art in `value` with `format` `text/plain`, or Mermaid text in `value` with `format` `text/vnd.mermaid`, either with a title line naming the level; or an SVG or user image by `source` path, with `format` `image/svg+xml`, `image/png`, …) and a container (also `scm:SystemConfigurationContainer`, `representationFormat` `htd:RDF_OWL`, `containerSCType`, `representsArtifact`; a TS-SC container `containerConformsTo` → the TC-GSC container; an E-SC container `allocatedFrom` → the RI-SC, when there is one).

**TC-GSC (the SuT sketch):**
- One `scm:Component` per `ssN` (`scmIdentifier`), generic roles only; actors and environment with `sutRole` `htd:Actor` / `htd:Environment`.
- Per figure edge one `scm:ConnectionPoint` (`name` = edge label) joining one `scm:Terminal` per side, both with the edge's `domain`. One-way couplings (signals, light, radiation) get `direction` `scm:Outwards` on the emitter and `scm:Inwards` on the receiver.
- Domains: an `scmd:` domain where one fits; else a local `scm:Domain` with `parentDomain` from `scmd:` (e.g. photometric → `scmd:Radiation`, haptic → `scmd:Mechanical`). Every edge domain is in the test case's `domains_under_investigation_ref`.
- One `scm:Region` (`name` "System under Test", `members` = every component): the test case's `system_under_test_ref`.
- The container `contains` the region, components, terminals, connection points and local domains.

**TS-SC (phase 0 only):** the same structure with concrete values; every component `fillsRole` → the TC-GSC role it instantiates. The TS's `test_system_ref` → its container.

**E-SC (phase 0 only):** lab names; per realising element one `scm:Realization` (`realiser` → E-SC component, `realised` → TS-SC component, `realizationMode` `scm:Physical` / `scm:Emulated` / `scm:Simulated`); RI components typed also `scm:InterfacingComponent`, with their job in `description`. The ES's `setup_ref` → its container.

## Check

Install the tooling with `pip install "htd-o[schema] @ git+https://github.com/ERIGrid2/holistic-test-description.git#subdirectory=HTD-O"` (no checkout needed; in a checkout of the repository, `pip install "./HTD-O[schema]"`). If pip or the network is not available, skip to check 4.

1. The description validates against the HTD-O JSON Schema and converts to RDF: `python -m htdo.description to-rdf <ID>.test-description.json -o <ID>.ttl` (it checks the schema first).
2. `python -m htdo.validate <ID>.ttl`: HTD-O rules H01–H19 (the skill's focus checks).
3. With SCM-O's tooling, where available (not part of this repository): `python -m scmo.htd_alignment validate <ID>.ttl <ID>.configurations.jsonld --scm core,domains,gsc,realisation`, which adds the configuration rules and H10 (the SuT sketch agrees with OuI, functions and DuI).
4. Without the tooling: both files parse as JSON (the configurations as JSON-LD), every `_ref` and every id link resolves, and every label of the Markdown has its node.

Fix every violation; report the warnings that remain and why, and which checks ran.
