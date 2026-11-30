# HTD-O v0.2: gaps and source findings exposed by the fixtures

Warnings below are content gaps of the sources, not errors of the migration or conversion.

## LightDimmer (HTD skill JSON-LD export, commit a189a76)

| Rule | Finding |
|---|---|
| H05 | TM3 (flicker) has no quality attribute |
| H05 | VA2 (ambient light) is attached to no criterion in the export, so it has no PoI after migration |
| D05 | local domain `Photometric` has no parent domain (the skill's own JSONLD.md asks for one) |
| migration | status "illustrative" on the test case is not an HTD-O status (kept as comment); version "02" is not major.minor (no maturity derived) |

## MENB (from the HTD example and the benchmark's PreCISE documentation; SuT linked to an SCM-O v0.2 configuration)

| Rule | Finding |
|---|---|
| H05 | TM-Ehp, TM-LineLoading, TM-Qext have no quality attribute (PreCISE: "Acceptable test result: N/A") |
| H10 (with the configuration) | the SuT has measurement connections in `scmd:Monitoring`; the test case's DuI "Electrical; Heat; Control and ICT" maps to ElectricPower, Thermal, Control, Communication. Open question: does HTD's "ICT" mean the communication medium (`scmd:Communication`) or functional interaction (`scmd:FunctionalInteraction`: Control, Monitoring)? The converter maps it to Communication |
| VA | three screened USAT factors refine no variability attribute of the HTD example (thermal supply temperature, network parameters, tank size): the test case's VA list is incomplete relative to the USAT analysis |
| conversion | the experiment setup is given as text (no configuration model of it) |

## GDRTS (template example, text first)

No warnings. Structure not in the source (criterion split per PoI, QA for TM1, Qualification Strategy summary)
carries status `seed`. The source's Experiment Specification uses the earlier combined field "Precision of equipment
and measurement uncertainty"; mapped to `equipmentPrecision`.

## LightDimmer, skill v0.2 export (commit f33fec0)

| Rule | Finding |
|---|---|
| D05 | local domain `Photometric` (invented for the example) has no parent. Fix in the skill: parent `scmd:Radiation` (new in SCM-O) and `scm:hasDirection` on the photometric terminals (D01) |
| (gap) | no object-level link TS-SC → TC-GSC role; the skill reused the identifier `ss1`. Resolved in SCM-O: `scm:fillsRole` + G12; G09 refined: a GSC holds generic roles and no specific instances except objects under investigation (devices under test) |
