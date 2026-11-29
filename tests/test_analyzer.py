from resumefit.ai import validate_rewrite
from resumefit.analyzer import analyze_match, classify_jd_skills, extract_skills


def test_extract_skills_uses_aliases_and_boundaries():
    skills = extract_skills("Built dashboards with PowerBI and queried PostgreSQL using SQL.")
    assert {"Power BI", "SQL", "Data Visualization"} <= skills
    assert "R" not in extract_skills("Responsible for reporting")


def test_preferred_skills_are_classified_separately():
    required, preferred = classify_jd_skills(
        "Requirements:\n- Strong Python and SQL\n- Tableau is a nice to have"
    )
    assert {"Python", "SQL"} <= required
    assert "Tableau" in preferred
    assert "Tableau" not in required


def test_required_skills_have_more_weight():
    result = analyze_match(
        "Used Python for statistical modeling and built Tableau dashboards.",
        "Requirements:\n- Python and SQL\nPreferred:\n- Tableau",
    )
    assert result.score == 60
    assert result.matched_required == ["Python"]
    assert result.missing_required == ["SQL"]
    assert result.matched_preferred == ["Tableau"]


def test_simple_or_alternatives_count_as_one_requirement():
    result = analyze_match(
        "Built Power BI dashboards for monthly reporting.",
        "Requirements:\n- Power BI or Tableau",
    )
    assert result.score == 100
    assert result.required_units_matched == 1
    assert result.required_units_total == 1
    assert result.missing_required == []


def test_ai_rewrite_validator_flags_new_claims():
    warnings = validate_rewrite(
        source="Analyzed survey responses using R.",
        rewrite="Analyzed 10,000 survey responses using Python and R.",
        full_resume="Analyzed survey responses using R.",
    )
    assert any("10,000" in warning for warning in warnings)
    assert any("Python" in warning for warning in warnings)

