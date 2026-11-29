"""Optional Claude-assisted bullet rewriting with basic truthfulness checks."""

import json
import re
from typing import Dict, List

from .analyzer import extract_skills


SYSTEM_PROMPT = """You are a careful resume editor. Rewrite existing resume bullets for relevance and clarity.

Rules:
1. Never invent an employer, project, responsibility, tool, skill, result, number, or metric.
2. Treat the job description only as a prioritization guide, never as evidence about the candidate.
3. Preserve the meaning and factual scope of every source bullet.
4. Use concise action-oriented language.
5. Return valid JSON only, with this shape:
{"rewrites": [{"source": "original bullet", "rewrite": "revised bullet", "reason": "short explanation"}]}
"""


def _numbers(text: str) -> set:
    return set(re.findall(r"(?<!\w)\$?\d+(?:[.,]\d+)*(?:%|x)?", text.lower()))


def validate_rewrite(source: str, rewrite: str, full_resume: str) -> List[str]:
    """Flag obvious unsupported numbers or known skills in an AI rewrite."""
    warnings = []
    new_numbers = _numbers(rewrite) - _numbers(source)
    if new_numbers:
        warnings.append("Introduces new number(s): " + ", ".join(sorted(new_numbers)))

    resume_skills = extract_skills(full_resume)
    rewrite_skills = extract_skills(rewrite)
    unsupported_skills = rewrite_skills - resume_skills
    if unsupported_skills:
        warnings.append("May introduce unsupported skill(s): " + ", ".join(sorted(unsupported_skills)))
    return warnings


def rewrite_bullets(
    api_key: str,
    resume_text: str,
    job_description: str,
    bullets: List[str],
    model: str = "claude-sonnet-5",
) -> List[Dict[str, object]]:
    """Ask Claude to rewrite selected bullets and attach validation warnings."""
    if not api_key.strip():
        raise ValueError("An Anthropic API key is required for AI rewriting.")
    if not bullets:
        raise ValueError("Select at least one bullet to rewrite.")

    from anthropic import Anthropic

    client = Anthropic(api_key=api_key.strip())
    payload = {
        "job_description": job_description,
        "candidate_resume_for_fact_checking": resume_text,
        "bullets_to_rewrite": bullets,
    }
    message = client.messages.create(
        model=model,
        max_tokens=1800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": json.dumps(payload)}],
    )
    response_text = "".join(
        block.text for block in message.content if getattr(block, "type", "") == "text"
    )
    data = json.loads(response_text)
    rewrites = data.get("rewrites", [])
    source_set = set(bullets)

    results = []
    for item in rewrites:
        source = str(item.get("source", ""))
        rewrite = str(item.get("rewrite", ""))
        if source not in source_set or not rewrite:
            continue
        results.append(
            {
                "source": source,
                "rewrite": rewrite,
                "reason": str(item.get("reason", "")),
                "warnings": validate_rewrite(source, rewrite, resume_text),
            }
        )
    return results

