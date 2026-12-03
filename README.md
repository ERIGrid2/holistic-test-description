# Holistic Test Description (HTD)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.3256157.svg)](https://doi.org/10.5281/zenodo.3256157)

Templates and guidelines relating to the ERIGrid Holistic Test Description (HTD). 

## Recommended use
For _introductory use_, read the ![guidelines](https://github.com/ERIGrid2/holistic-test-description/blob/master/Guidelines/ERIGrid_Holistic_Test_Description_and_Procedure_Guideline_wUncertainty.pdf). Here you find concept definitions, explanations of the template fields, step-by-step instructions and a few examples. Better even, read the paper [1]. Further guidelines explaining the approach and the different fields in the Test Description templates are in ![this subfolder](https://github.com/ERIGrid2/holistic-test-description/tree/master/Guidelines).

For _regular use_, refer to the ![templates](https://github.com/ERIGrid2/holistic-test-description/tree/master/Templates):
 * ![Test Case "canvas"](https://github.com/ERIGrid2/holistic-test-description/blob/master/Templates/ERIGrid_Test_Case_Canvas_v3.pdf) -- for initial drafting of test cases; e.g. print out as A3 format and fill out during face-to-face meetings. The canvas also serves as single-page pdf presentation format of a test case.  
 * Test Description Templates -- typical use: one document per test cases, then adding test specifications and experiment specification tables, which can appear multiple times.
 
In order to get more insights about the approach please have a look into the _examples_ which are provided in the ![Examples subfolder](https://github.com/ERIGrid2/holistic-test-description/tree/master/Examples). Additional _examples_ are provided also in the linked *Documents for further reading* below. 

### Uncertainty Structure Analysis Template (USAT)

An extended use for experiment planning in case of multiple uncertainty sources was developed in ERIGrid 2.0. The _Uncertainty Structure Analysis Template_ (USAT), found in ![USAT subfolder](https://github.com/ERIGrid2/holistic-test-description/tree/master/UncertaintyStructureAnalysis) is an excel-based template that is based on component-oriented structure of the System-under-test. 
The template facilitates parameter screening and prioritization, but also the anticipation of uncertainty sources in different experiment implementations strategies.  
The method is further described and exemplified in [11], which also should be referenced in case of future publications to reference its use.

### Extended Description Templates

System configurations and control functions can be documented in a more detailed and structured manner via dedicated templates (also available in the ![templates](https://github.com/ERIGrid2/holistic-test-description/tree/master/Templates) folder).
This structured, platform-independent description format offers significant benefits, including the ability to generate both simulation models and real laboratory tests from the same specifications.
This format improves test reproducibility by enabling seamless conversion between simulation tools or lab environments.
The use of these additional templates is documented in [12].

### Ontology and machine-readable test descriptions (HTD-O)

The ![HTD-O subfolder](https://github.com/ERIGrid2/holistic-test-description/tree/master/HTD-O) holds HTD-O, the Holistic Test Description ontology (`https://w3id.org/erigrid/htd-o`), with SHACL shapes for the rules of the guideline, a JSON/YAML schema for test descriptions, worked examples, and a small Python package (`htdo`) to validate, convert and migrate descriptions.
It lets a test description written with the templates be stored, checked and linked to system configuration models and experiment records.
HTD-O was introduced in [13]; its first draft (v0.1) is published with the paper's dataset [14], and the current version (0.2.0) replaces it.
Install the `htdo` tooling with:

```
pip install "htd-o[schema] @ git+https://github.com/ERIGrid2/holistic-test-description.git#subdirectory=HTD-O"
```

See the [HTD-O README](HTD-O/README.md) for the modelling, the validation rules, the tooling and the changes since v0.1.

### Agent skills

The ![skills subfolder](skills) contains agent skills for AI coding agents (e.g. Claude Code, GitHub Copilot, OpenAI Codex). `grill-test-case` interviews you round by round to write a Test Case and its Qualification Strategy, top-down from a goal or bottom-up from an experiment, and outlines the resulting Test Specifications. It writes the result as Markdown and as an HTD-O test description (JSON, in the HTD-O schema above). In Claude Code, install the skills with:

```
/plugin install holistic-test-description --marketplace ERIGrid2/holistic-test-description
```

See the [skills README](skills/README.md) for other installation options and for validating the output with `htdo`.

## License
_Documents_: [![License: CC BY 4.0](https://licensebuttons.net/l/by/4.0/80x15.png)](https://creativecommons.org/licenses/by/4.0/)
The documents in this project are licensed under the [Creative Commons Attribution 4.0 International license](https://creativecommons.org/licenses/by/4.0/). Depending on usage, different forms of attribution are suitable. For scientific publications, we suggest to cite the paper [1] for scientific background and the latest Zenodo release [3]; for purely technical work, refer directly to this repository, ensuring it has the most current templates and guidelines.  

_Code_: [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
Any source code within documents, source code and document sources (in case of Latex) are licensed under the [MIT license](LICENSE).

## References
*Documents recommended for attribution:*

[1] Kai Heussen, Cornelius Steinbrink, Ibrahim F. Abdulhadi, Hao Guo,Van Hoa Nguyen, Merkebu Z. Degefa, Julia Merino, Tue V. Jensen, Oliver Gehrke, Daniel Esteban Morales Bondy, Davood Babazadeh, Filip Pröstl Andrén, Thomas I. Strasser, "ERIGrid Holistic Test Description for Validating Cyber-Physical Energy Systems", Energies, 2019. (https://doi.org/10.3390/en12142722)

[2] Kai Heussen, Davood Babazadeh, Merkebu Z. Degefa, Henning Taxt, Julia. Merino, Van Hoa Nguyen, Pajam Teimourzadeh Baboli, Ata Moghim Khavari, Evangelos. Rikos, Luigi Pellegrino, Quoc Tuan Tran, Tue Vissing Jensen, Panos Kotsampopoulos, Thomas I. Strasser, "Test Procedure and Description for System Testing", European Guide to Power System Testing, Springer, Cham, 2020. (https://doi.org/10.1007/978-3-030-42274-5_2)

[3] ERIGrid Consortium, "ERIGrid/Holistic-Test-Description: v0.5", Zenodo, 25-Jun-2019. (https://doi.org/10.5281/zenodo.3256157)

*Documents for further reading:*

[4] Antonello Monti, Ferdinanda Ponci, Marco Cupelli, and Thomas Strasser, "Tutorial "Methods and Tools for Validating Cyber-Physical Energy Systems", 21-Oct-2018. (https://doi.org/10.5281/zenodo.1467916)

[5] Thomas I. Strasser, Davood Babazadeh, Kai Heussen, et al. "Virtual ERIGrid Final Conference", ERIGrid Consortium, 1-Apr-2020. (https://doi.org/10.5281/zenodo.3769631)

[6] "D-NA5.1 Smart Grid configuration validation scenario description method", Deliverable, ERIGrid Consortium, 2017. (https://erigrid.eu/wp-content/uploads/2017/07/DL_D-NA5.1_ERIGrid_Smart_Grid_configuration_validation_description_method_2017-05-01.pdf)

[7] "D-NA5.2 Partner profiles", Deliverable, ERIGrid Consoritum, 2018. (https://erigrid.eu/wp-content/uploads/2018/05/DL_D-NA5.2_Partner_profiles_2018-05-04.pdf)

[8] "D-JRA2.2 Smart Grid ICT assessment method", Deliverable, ERIGrid Consoritum, 2018. (https://erigrid.eu/wp-content/uploads/2019/01/DL_D-JRA2.2_Smart_Grid_ICT_assessment_method_2018-12-23.pdf)

[9] "D-JRA2.3 Smart Grid simulation environment", Deliverable, ERIGrid Consoritum, 2018. (https://erigrid.eu/wp-content/uploads/2019/01/DL_D-JRA2.3_Smart_Grid_simulation_environment_2018-12-23.pdf)

[10] "Description of optimization strategies - An overview of the PreCISE approach used for the definition of simulation and optimization workflows", Deliverable D4.3, SmiLES Consortium, 2019. (https://ec.europa.eu/research/participants/documents/downloadPublic?documentIds=080166e5cd070ea9&appId=PPGMS)

[11] Kai Heussen, Jan Sören Schwarz, Eike Schulte, Zhiwang Feng, Leonard Enrique Ramos Perez, John Nikoletatos, Filip Pröstl Andrén, "Uncertainty Annotations for Holistic Test Description of Cyber-physical Energy Systems", PowerTech 2025

[12] P. Raussi, F. Pröstl Andrén, K. Heussen, E. Widl, "D-N4.3 Extended Test Description Method", Deliverable, ERIGrid 2.0 Consortium, 2024. (https://doi.org/10.5281/zenodo.14234745)

[13] Kai Heussen, Jawad Kazmi, Narges Mehran, Artjoms Obushevs, Terence O'Donnell, Thomas I. Strasser, "Towards Reproducible Test Annotation for Cyber-Physical Energy Systems using Ontology-driven Dataspaces", 2026 Open Source Modelling and Simulation of Energy Systems (OSMSES), IEEE, 2026, pp. 1-7. (https://doi.org/10.1109/OSMSES69376.2026.11457211)

[14] Kai Heussen, Jawad Kazmi, Narges Mehran, Artjoms Obushevs, Terence O'Donnell, Thomas Strasser, "Accompanying Dataset for paper 'Towards Reproducible Test Annotation for Cyber-Physical Energy Systems using Ontology-driven Dataspaces' (OSMSES 2026)", Zenodo, 24-Mar-2026. (https://doi.org/10.5281/zenodo.18868542)

### Funding acknowledment

<img alt="European Flag" src="https://erigrid2.eu/wp-content/uploads/2020/03/europa_flag_low.jpg" align="left" style="margin-right: 10px"/> The development of [Holistic Test Description](https://github.com/ERIGrid2/holistic-test-description) has been supported by the [ERIGrid](https://erigrid.eu) project of the H2020 Programme under [Grant Agreement No. 654113](https://cordis.europa.eu/project/id/654113)
