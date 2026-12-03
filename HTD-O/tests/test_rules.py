"""HTD-O v0.2 rules H01-H19 (plan task 4): each rule fires on a broken copy of the valid base fixture.
H10 needs the system configuration: tests/scmo/test_htd_alignment.py."""
import pytest

from .conftest import BASE, check, fires

# (rule, change applied to BASE, expected severity)
CASES = [
    ("H01", lambda t: t.replace("ex:poi2 a htd:PurposeOfInvestigation ; htd:poiKind htd:Characterization ;", "ex:poi2 a htd:PurposeOfInvestigation ;"), "Violation"),
    ("H02", lambda t: t.replace("ex:tcr1 a htd:TestCriterion ; htd:forPoI ex:poi1 .", "ex:tcr1 a htd:TestCriterion ."), "Violation"),
    ("H03", lambda t: t.replace("ex:tm2 a htd:TargetMetric ; htd:forCriterion ex:tcr2 .", "ex:tm2 a htd:TargetMetric ."), "Violation"),
    ("H03", lambda t: t.replace("htd:forMetric ex:tm2 ;", ""), "Violation"),
    ("H04", lambda t: t + "\nex:tc htd:hasPurposeOfInvestigation ex:poi3 . ex:poi3 a htd:PurposeOfInvestigation ; htd:poiKind htd:Validation .", "Warning"),
    ("H05", lambda t: t + "\nex:tm3 a htd:TargetMetric ; htd:forCriterion ex:tcr1 .", "Warning"),
    ("H05", lambda t: t.replace("ex:va1 a htd:VariabilityAttribute ; htd:forPoI ex:poi2 ;", "ex:va1 a htd:VariabilityAttribute ;"), "Warning"),
    ("H06", lambda t: t.replace('htd:functionSpecification "datasheet D-1" ;', ""), "Warning"),
    ("H07", lambda t: t.replace("htd:hasObjectUnderInvestigation ex:dimmer ;", "htd:hasObjectUnderInvestigation ex:fDim ;"), "Violation"),
    ("H08", lambda t: t.replace('htd:threshold "error < 2 %"', 'htd:resultQuality "3 runs"'), "Warning"),
    ("H11", lambda t: t.replace("htd:qualifiesCriteria ex:tcr1 ;", ""), "Warning"),
    ("H12", lambda t: t.replace("htd:testingApproach \"simulation\" ; htd:contributesToCriteria ex:tcr2 .", "htd:testingApproach \"simulation\" ."), "Warning"),
    ("H13", lambda t: t.replace("htd:precedes ex:ts2 ;", ""), "Warning"),
    ("H14", lambda t: t.replace('htd:testingApproach "simulation"', 'htd:testingApproach "hardware lab test"'), "Warning"),
    ("H15", lambda t: t.replace("ex:tcr1 a htd:TestCriterion ;", "ex:tcr1 a htd:TestCriterion ; htd:descriptionStatus htd:Seed ;"), "Warning"),
    ("H16", lambda t: t.replace('ex:ts2 a htd:TestSpecification ; dcterms:isPartOf ex:tc ;', 'ex:ts2 a htd:TestSpecification ;'), "Violation"),
    ("H17", lambda t: t.replace("htd:realizesTestSpecification ex:ts1 ;", ""), "Violation"),
    ("H18", lambda t: t + "\nex:tc htd:testObjectives [ a htd:FieldValue ] .", "Violation"),
    ("H19", lambda t: t.replace('htd:version "1.0"', 'htd:version "v1"'), "Warning"),
    ("H19", lambda t: t.replace('htd:version "1.0"', 'htd:version "1.2.3"'), "Warning"),
    ("H19", lambda t: t.replace('htd:version "1.0"', 'htd:version "02"'), "Warning"),
    # H15 covers the Qualification Strategy, functions under investigation and the PoIs' variability attributes
    ("H15", lambda t: t.replace("ex:fDim a htd:Function ;", "ex:fDim a htd:Function ; htd:descriptionStatus htd:Seed ;"), "Warning"),
    ("H15", lambda t: t.replace("ex:va1 a htd:VariabilityAttribute ;", "ex:va1 a htd:VariabilityAttribute ; htd:descriptionStatus htd:Seed ;"), "Warning"),
    ("H15", lambda t: t.replace("htd:hasPurposeOfInvestigation ex:poi1, ex:poi2 .", "htd:hasPurposeOfInvestigation ex:poi1, ex:poi2 ; htd:hasQualificationStrategy ex:qs .\nex:qs a htd:QualificationStrategy ; htd:descriptionStatus htd:Seed .") , "Warning"),
]


def test_h08_needs_no_threshold_for_validation():
    """A validation result is interpreted by the user or engineer: its quality attribute may give an end criterion
    as result quality, without a pass/fail threshold."""
    validation = BASE.replace("htd:poiKind htd:Verification ;", "htd:poiKind htd:Validation ;").replace(
        'htd:threshold "error < 2 %"', 'htd:resultQuality "until the operators have rated 20 dimming sequences"')
    assert not fires(check(validation), "H08")


def test_negative_or_malformed_versions_do_not_crash_validation():
    rep = check(BASE.replace('htd:version "1.0"', 'htd:version "-1.0"'))
    assert fires(rep, "H19")


def test_malformed_versions_derive_no_maturity():
    from htdo.rules import major
    assert major("1.2") == 1 and major("02") is None and major("1.2.3") is None and major("-1.0") is None


@pytest.mark.parametrize("rule,change,severity", CASES, ids=[f"{c[0]}-{i}" for i, c in enumerate(CASES)])
def test_rule_fires_on_broken_fixture(rule, change, severity):
    rep = check(change(BASE))
    hits = [r for r in rep.results if r.rule == rule]
    assert hits, f"{rule} did not fire:\n{rep.text()}"
    assert {r.severity for r in hits} == {severity}, rep.text()


def test_h11_is_silent_before_any_test_specification_exists():
    early = BASE.split("ex:ts1 a htd:TestSpecification")[0]
    rep = check(early)
    assert not fires(rep, "H11") and rep.conforms


def test_h15_is_silent_for_a_concept_stage_test_case():
    seeded = BASE.replace('htd:version "1.0"', 'htd:version "0.3"').replace(
        "ex:tcr1 a htd:TestCriterion ;", "ex:tcr1 a htd:TestCriterion ; htd:descriptionStatus htd:Seed ;")
    assert not fires(check(seeded), "H15")
