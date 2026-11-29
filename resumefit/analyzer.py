"""Explainable resume-to-job-description matching."""

import re
from dataclasses import dataclass
from typing import Dict, List, Set, Tuple

from .parser import likely_resume_bullets
from .skills import SKILL_ALIASES


PREFERRED_MARKERS = (
    "preferred",
    "nice to have",
    "nice-to-have",
    "asset",
    "bonus",
    "ideally",
)


@dataclass(frozen=True)
class AnalysisResult:
    score: int
    required_units_matched: int
    required_units_total: int
    required_skills: List[str]
    preferred_skills: List[str]
    matched_required: List[str]
    matched_preferred: List[str]
    missing_required: List[str]
    missing_preferred: List[str]
    relevant_bullets: List[Tuple[str, List[str]]]
    suggestions: List[str]


def _normalized(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _contains_alias(text: str, alias: str) -> bool:
    escaped = re.escape(alias.lower())
    return re.search(r"(?<![a-z0-9])" + escaped + r"(?![a-z0-9])", text) is not None


def extract_skills(text: str) -> Set[str]:
    """Find canonical skills mentioned in text."""
    normalized = _normalized(text)
    found = set()
    for canonical, aliases in SKILL_ALIASES.items():
        if any(_contains_alias(normalized, alias) for alias in aliases):
            found.add(canonical)
    return found


def classify_jd_skills(job_description: str) -> Tuple[Set[str], Set[str]]:
    """Split JD skills into required and preferred using nearby wording."""
    required = set()
    preferred = set()
    section = "required"

    chunks = [chunk.strip() for chunk in re.split(r"[\n•]+", job_description) if chunk.strip()]
    for chunk in chunks:
        lowered = chunk.lower().strip(" :-")
        if lowered in {"preferred", "preferred qualifications", "nice to have", "nice-to-have"}:
            section = "preferred"
            continue
        if lowered in {
            "requirements",
            "required qualifications",
            "qualifications",
            "minimum qualifications",
            "what you need",
        }:
            section = "required"
            continue

        skills = extract_skills(chunk)
        if section == "preferred" or any(marker in chunk.lower() for marker in PREFERRED_MARKERS):
            preferred.update(skills)
        else:
            required.update(skills)

    preferred -= required
    return required, preferred


def _required_skill_groups(job_description: str, required: Set[str]) -> List[Set[str]]:
    """Group simple alternatives such as 'Power BI or Tableau' as one requirement."""
    alternative_groups = []
    chunks = [chunk.strip() for chunk in re.split(r"[\n•]+", job_description) if chunk.strip()]
    section = "required"

    for chunk in chunks:
        lowered = chunk.lower().strip(" :-")
        if lowered in {"preferred", "preferred qualifications", "nice to have", "nice-to-have"}:
            section = "preferred"
            continue
        if lowered in {
            "requirements",
            "required qualifications",
            "qualifications",
            "minimum qualifications",
            "what you need",
        }:
            section = "required"
            continue
        if section != "required" or " or " not in chunk.lower():
            continue

        normalized_chunk = _normalized(chunk)
        or_index = normalized_chunk.find(" or ")
        mentions = []
        for canonical, aliases in SKILL_ALIASES.items():
            if canonical not in required:
                continue
            for alias in aliases:
                match = re.search(
                    r"(?<![a-z0-9])" + re.escape(alias.lower()) + r"(?![a-z0-9])",
                    normalized_chunk,
                )
                if match:
                    mentions.append((match.start(), canonical))

        before = [mention for mention in mentions if mention[0] < or_index]
        after = [mention for mention in mentions if mention[0] > or_index]
        if before and after:
            left_skill = max(before, key=lambda mention: mention[0])[1]
            right_skill = min(after, key=lambda mention: mention[0])[1]
            if left_skill != right_skill:
                alternative_groups.append({left_skill, right_skill})

    grouped_skills = set().union(*alternative_groups) if alternative_groups else set()
    singleton_groups = [{skill} for skill in sorted(required - grouped_skills)]
    return singleton_groups + alternative_groups


def _rank_bullets(resume_text: str, jd_skills: Set[str]) -> List[Tuple[str, List[str]]]:
    ranked = []
    for bullet in likely_resume_bullets(resume_text):
        overlap = sorted(extract_skills(bullet) & jd_skills)
        if overlap:
            ranked.append((bullet, overlap))
    ranked.sort(key=lambda item: (-len(item[1]), -len(item[0])))
    return ranked[:6]


def _build_suggestions(
    matched_required: Set[str],
    missing_required: Set[str],
    matched_preferred: Set[str],
) -> List[str]:
    suggestions = []
    if matched_required:
        suggestions.append(
            "Move evidence for these core skills near the top: "
            + ", ".join(sorted(matched_required))
            + "."
        )
    if missing_required:
        suggestions.append(
            "Do not add unsupported skills. If you genuinely have experience with any of these, make that evidence explicit: "
            + ", ".join(sorted(missing_required))
            + "."
        )
    if matched_preferred:
        suggestions.append(
            "Use preferred skills as supporting evidence after the core requirements: "
            + ", ".join(sorted(matched_preferred))
            + "."
        )
    suggestions.append(
        "Prioritize bullets with a clear action, method or tool, and measurable outcome; remove unrelated detail before shrinking the font."
    )
    return suggestions


def analyze_match(resume_text: str, job_description: str) -> AnalysisResult:
    """Compare a resume with a JD and return an explainable result.

    Required skills receive 80% of the score and preferred skills 20%.
    When a JD has only one category, it receives the full weight.
    """
    if not resume_text.strip():
        raise ValueError("Resume text is empty.")
    if not job_description.strip():
        raise ValueError("Job description is empty.")

    resume_skills = extract_skills(resume_text)
    required, preferred = classify_jd_skills(job_description)
    required_groups = _required_skill_groups(job_description, required)

    matched_required = required & resume_skills
    matched_preferred = preferred & resume_skills
    matched_required_groups = [group for group in required_groups if group & resume_skills]
    missing_required_groups = [group for group in required_groups if not group & resume_skills]
    missing_required = set().union(*missing_required_groups) if missing_required_groups else set()
    missing_preferred = preferred - resume_skills

    if required and preferred:
        raw_score = 80 * len(matched_required_groups) / len(required_groups)
        raw_score += 20 * len(matched_preferred) / len(preferred)
    elif required:
        raw_score = 100 * len(matched_required_groups) / len(required_groups)
    elif preferred:
        raw_score = 100 * len(matched_preferred) / len(preferred)
    else:
        raw_score = 0

    all_jd_skills = required | preferred
    return AnalysisResult(
        score=round(raw_score),
        required_units_matched=len(matched_required_groups),
        required_units_total=len(required_groups),
        required_skills=sorted(required),
        preferred_skills=sorted(preferred),
        matched_required=sorted(matched_required),
        matched_preferred=sorted(matched_preferred),
        missing_required=sorted(missing_required),
        missing_preferred=sorted(missing_preferred),
        relevant_bullets=_rank_bullets(resume_text, all_jd_skills),
        suggestions=_build_suggestions(matched_required, missing_required, matched_preferred),
    )

