"""Validation of the lead name saved by the CRM tool."""

import pytest

from backend.agents_sdk.tools.crm_pipeline_tools import _clean_lead_name


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Sabrina", "Sabrina"),
        ("  maria   da  silva. ", "maria da silva"),
        ("João Pedro!", "João Pedro"),
        ("", ""),
        ("   ", ""),
        ("553193347183", ""),
        ("+55 (31) 9334-7183", ""),
        ("x" * 121, ""),
        (None, ""),
    ],
)
def test_clean_lead_name(raw, expected):
    assert _clean_lead_name(raw) == expected
