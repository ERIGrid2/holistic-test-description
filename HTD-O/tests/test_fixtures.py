"""HTD-O v0.2 examples: LightDimmer, GDRTS and MENB conform; their known gaps are reported (GAPS.md)."""
from pathlib import Path

import pytest

from htdo.validate import parse, validate

EX = Path(__file__).resolve().parents[1] / "examples"


def rules(rep):
    return {(r.rule, r.focus.rsplit("/", 1)[-1].rsplit(":", 1)[-1]) for r in rep.results}


def test_lightdimmer_v02_conforms_with_known_gaps():
    rep = validate(parse([EX / "lightdimmer/lightdimmer-v0.2.ttl"]))
    assert rep.conforms, rep.text()
    assert {("H05", "TM3"), ("H05", "VA2")} <= rules(rep)


def test_gdrts_text_first_conforms_without_warnings():
    rep = validate(parse([EX / "gdrts/gdrts-v0.2.ttl"]))
    assert rep.conforms and not rep.results, rep.text()


def test_skill_v02_export_conforms_only_photometric_warnings():
    rep = validate(parse([EX / "lightdimmer/skill-export-v0.2.jsonld"]))
    assert rep.conforms, rep.text
    assert {r.rule for r in rep.results} <= {"D05"}


def test_menb_test_case_conforms():
    rep = validate(parse([EX / "menb/menb-tc01-v0.2.ttl", EX / "menb/menb-tc01-vas.ttl"]))
    assert rep.conforms, rep.text()
