"""Shared helpers for the HTD-O v0.2 tests."""
from __future__ import annotations

from rdflib import Graph

from htdo.validate import validate

PREFIXES = """
@prefix htd:  <https://w3id.org/erigrid/htd-o#> .
@prefix scm:  <https://w3id.org/erigrid/scm-o#> .
@prefix scmd: <https://w3id.org/erigrid/scm-o/domains#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex:   <http://example.org/> .
"""

# A small, valid test case: one PoI of each kind, criteria, metrics, QAs, one VA, a SuT sketch with region,
# two Test Specifications with Q/C/P and sequencing, one Experiment Specification.
BASE = """
ex:tc a htd:TestCase ; rdfs:label "Dimmer" ; htd:version "1.0" ;
  htd:narrative "A user dims a lamp." ;
  htd:hasObjectUnderInvestigation ex:dimmer ;
  htd:hasDomainUnderInvestigation scmd:ElectricPower, scmd:Control ;
  htd:hasSystemUnderTest ex:sut ;
  htd:hasFunctionUnderInvestigation ex:fDim ; htd:hasFunctionUnderTest ex:fSupply ;
  htd:hasPurposeOfInvestigation ex:poi1, ex:poi2 .
ex:fDim a htd:Function ; rdfs:label "dimming" ; htd:functionSpecification "datasheet D-1" ; htd:realisedBy ex:dimmer .
ex:fSupply a htd:Function ; rdfs:label "supply" ; htd:realisedBy ex:grid .
ex:poi1 a htd:PurposeOfInvestigation ; htd:poiKind htd:Verification ; htd:concernsFunction ex:fDim .
ex:poi2 a htd:PurposeOfInvestigation ; htd:poiKind htd:Characterization ; htd:dependsOnPoI ex:poi1 .
ex:tcr1 a htd:TestCriterion ; htd:forPoI ex:poi1 .
ex:tcr2 a htd:TestCriterion ; htd:forPoI ex:poi2 ; htd:combinationRule "average of TS1 and TS2" .
ex:tm1 a htd:TargetMetric ; htd:forCriterion ex:tcr1 ; htd:unit "%" ; htd:measurementType "quantitative" .
ex:tm2 a htd:TargetMetric ; htd:forCriterion ex:tcr2 .
ex:qa1 a htd:QualityAttribute ; htd:forMetric ex:tm1 ; htd:threshold "error < 2 %" .
ex:qa2 a htd:QualityAttribute ; htd:forMetric ex:tm2 ; htd:resultQuality "10 repetitions" .
ex:va1 a htd:VariabilityAttribute ; htd:forPoI ex:poi2 ; htd:controllability htd:Uncontrollable ; htd:variabilityRange "220-240 V" ; htd:actsOn ex:grid .

ex:sketch a scm:SystemConfigurationContainer ; scm:hasSCType htd:TC-GSC ;
  scm:contains ex:root, ex:dimmer, ex:grid, ex:dT, ex:gT, ex:cp, ex:sut .
ex:root a scm:System ; scm:hasComponent ex:dimmer, ex:grid .
ex:dimmer a scm:Component ; scm:identifier "ss2" ; scm:hasTerminal ex:dT .
ex:grid a scm:Component ; scm:identifier "ss1" ; scm:hasTerminal ex:gT .
ex:dT a scm:Terminal ; scm:hasDomain scmd:LV .
ex:gT a scm:Terminal ; scm:hasDomain scmd:LV .
ex:cp a scm:ConnectionPoint ; scm:joins ex:dT, ex:gT .
ex:sut a scm:Region ; scm:member ex:dimmer, ex:grid .

ex:ts1 a htd:TestSpecification ; dcterms:isPartOf ex:tc ; rdfs:label "switching" ; htd:hasTestObject ex:dimmer ;
  htd:testingApproach "hardware lab test" ; htd:qualifiesCriteria ex:tcr1 ; htd:contributesToCriteria ex:tcr2 ;
  htd:prerequisiteFor ex:ts2 ; htd:precedes ex:ts2 ; htd:targetMeasures ex:tm1 .
ex:ts2 a htd:TestSpecification ; dcterms:isPartOf ex:tc ; rdfs:label "dimming curve" ; htd:hasTestObject ex:dimmer ;
  htd:testingApproach "simulation" ; htd:contributesToCriteria ex:tcr2 .
ex:es1 a htd:ExperimentSpecification ; htd:realizesTestSpecification ex:ts1 ; htd:realisation htd:Hardware ;
  htd:measurementUncertainty "0.5 % class meter" .
"""


def graph(ttl: str) -> Graph:
    return Graph().parse(data=PREFIXES + ttl, format="turtle")


def check(ttl: str):
    return validate(graph(ttl))


def rules_fired(report) -> set[str]:
    return {r.rule for r in report.results if r.rule}


def fires(report, rule: str) -> bool:
    return rule in rules_fired(report)
