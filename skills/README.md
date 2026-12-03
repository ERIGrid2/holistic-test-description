# HTD agent skills

Agent skills that help write ERIGrid Holistic Test Descriptions (HTD) together with an AI coding agent such as Claude Code, GitHub Copilot or OpenAI Codex. Each skill is a folder with a `SKILL.md`, in the open Agent Skills format: the plugin install below is for Claude Code, and the manual copy works for any agent that reads skill folders.

| Skill | What it does |
|---|---|
| [`grill-test-case`](grill-test-case/SKILL.md) | Interviews you round by round to fill in a **Test Case**, top-down from a goal or bottom-up from an experiment (lifting the lab setup, E-SC, to the System under Test, TC-GSC): System under Test with a figure first, then typed PoIs, test criteria, metrics, variability and quality attributes. It then builds the **Qualification Strategy**: a mapping of every PoI and Test Criterion to outlined **Test Specifications**, with dependencies and sequencing. Output: one Markdown file with the Test Case, the mapping and seeded Test Specification templates, plus the same content machine-readable: an HTD-O test description (JSON, in the [HTD-O](https://github.com/ERIGrid2/holistic-test-description/tree/master/HTD-O) test-description schema) and its system configurations (SCM-O JSON-LD). |

## Install

### Claude Code (plugin marketplace)

This repository is a Claude Code plugin marketplace. In Claude Code 2.1.275 or later, one step:

```
/plugin install holistic-test-description --marketplace ERIGrid2/holistic-test-description
```

On older versions, add the marketplace first:

```
/plugin marketplace add ERIGrid2/holistic-test-description
/plugin install holistic-test-description@erigrid-htd
```

Then run the skill with `/holistic-test-description:grill-test-case`, optionally followed by a path to an existing test description (`.docx`) or notes.

To install from a branch other than the default (e.g. to try a branch before it is merged), add the marketplace by Git URL with the branch name in place of `<branch>`, in a Claude Code prompt or terminal:

```
/plugin marketplace add https://github.com/ERIGrid2/holistic-test-description.git#<branch>
/plugin install holistic-test-description@erigrid-htd
```

For a fork, use the fork's URL. The desktop app's "Add marketplace" dialog drops the `#branch` part and reads the default branch, so use the command for branches.

To update an installed copy: `/plugin marketplace update erigrid-htd`.

### Manual copy

Each skill is a self-contained folder. Copy it into your personal or project skills directory:

```bash
cp -r skills/grill-test-case ~/.claude/skills/
```

It is then available as `/grill-test-case`. For other agents that read `SKILL.md` folders (e.g. GitHub Copilot, OpenAI Codex), copy the same folder into that agent's skills directory; see its documentation for where that is.

## Checking the output

`grill-test-case` writes `<ID>.test-description.json` in the HTD-O test-description schema. Validate it with HTD-O's tooling, installed from this repository (no checkout needed; in a checkout, `pip install "./HTD-O[schema]"` does the same):

```bash
pip install "htd-o[schema] @ git+https://github.com/ERIGrid2/holistic-test-description.git#subdirectory=HTD-O"
htdo-description to-rdf <ID>.test-description.json -o <ID>.ttl   # checks the JSON Schema first
htdo-validate <ID>.ttl                                           # HTD-O rules H01–H19
```

The companion `<ID>.configurations.jsonld` uses SCM-O terms for the System under Test sketch; SCM-O's own tooling (not part of this repository) adds the configuration rules and the sketch check H10. SCM-O is not published yet, so its `scm:` and `scmd:` IRIs do not resolve; the files do not need them to (the context is inlined), and HTD-O's validation ignores SCM-O terms. See [`grill-test-case/EXPORT.md`](grill-test-case/EXPORT.md).

## Structure

```
.claude-plugin/
  marketplace.json     # repository-level marketplace; points at ./skills
skills/                # the plugin: only this folder is copied on install
  .claude-plugin/
    plugin.json        # plugin manifest; "skills": "./" discovers the skill folders here
  grill-test-case/
    SKILL.md           # the interview process
    TEMPLATE.md        # Test Case fields, order, SuT figure, focus checks
    QUALIFICATION.md   # Qualification Strategy steps, notation, mapping
    CONFIGURATIONS.md  # TC-GSC / TS-SC / E-SC / RI-SC levels, role vs RI component, bottom-up lift
    HANDOFF.md         # output format and Test Specification seeds
    EXPORT.md          # machine-readable export: HTD-O test description (JSON) + SCM-O configurations (JSON-LD)
    scm-o.context.jsonld  # JSON-LD context of the configurations file, inlined into each export
    examples/LightDimmer.test-description.json   # worked export: HTD-O test description
    examples/LightDimmer.configurations.jsonld   # worked export: TC-GSC sketch
HTD-O/                 # the ontology, schema and htdo tooling the export follows (not part of the plugin)
```

To add a skill, create a new folder with a `SKILL.md` next to `grill-test-case/`.
