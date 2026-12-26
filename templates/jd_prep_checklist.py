#!/usr/bin/env python3
"""Generate a personalized Markdown interview prep checklist from a job description file.

Standard-library only (Python 3.8+). Reads a plain-text job posting, extracts
requirement lines, detects competency themes, links matching playbooks, and outputs
a structured 24-hour rehearsal checklist.

Usage:
    python3 templates/jd_prep_checklist.py vacancy.txt
    python3 templates/jd_prep_checklist.py vacancy.txt -o my-prep-plan.md --role "Clinic Operations Manager"
"""

from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import re
import sys
from typing import Dict, List, Sequence, Tuple


COMPETENCY_RULES: Sequence[Dict[str, object]] = (
    {
        "id": "leadership",
        "label": "Leadership, coaching & ownership",
        "triggers": (
            "lead",
            "manage",
            "supervis",
            "mentor",
            "coach",
            "delegate",
            "motivat",
            "hire",
            "train",
            "accountab",
            "shift lead",
            "team lead",
            "direct report",
        ),
        "playbook": "playbooks/stages/leadership.md",
        "questions": (
            "Tell me about a time you had to guide a team through an unpopular schedule or policy change.",
            "Describe how you handled a team member whose work quality slipped over several weeks.",
        ),
    },
    {
        "id": "customer_stakeholder",
        "label": "Client, patient, or customer communication",
        "triggers": (
            "customer",
            "client",
            "patient",
            "guest",
            "parent",
            "student",
            "stakeholder",
            "de-escalat",
            "service",
            "hospitality",
            "front desk",
            "retention",
            "complaint",
        ),
        "playbook": "playbooks/stages/behavioral.md",
        "questions": (
            "Tell me about an upset client, patient, or customer you calmed down when you could not give them what they asked for.",
            "Describe a situation where you had to explain a complicated rule or delay in plain language.",
        ),
    },
    {
        "id": "pacing_deadlines",
        "label": "Prioritization under time pressure",
        "triggers": (
            "fast-paced",
            "fast paced",
            "deadline",
            "priorit",
            "multitask",
            "high-volume",
            "high volume",
            "urgent",
            "time management",
            "competing",
            "peak",
            "turnaround",
        ),
        "playbook": "playbooks/stages/star-method.md",
        "questions": (
            "Walk me through a day when three urgent tasks landed at once. What did you delay, and who did you notify?",
            "Tell me about a deadline you almost missed and the trade-off you made to deliver on time.",
        ),
    },
    {
        "id": "quality_compliance",
        "label": "Accuracy, safety, and error recovery",
        "triggers": (
            "detail",
            "accura",
            "complian",
            "audit",
            "safety",
            "hipaa",
            "osha",
            "budget",
            "reconcil",
            "record",
            "documentation",
            "policy",
            "regulation",
            "quality",
        ),
        "playbook": "playbooks/answers/weaknesses.md",
        "questions": (
            "Tell me about an error you caught or made in documentation, billing, or operations, and how you prevented a repeat.",
            "What is an area of your daily workflow where you used to struggle, and what system do you use to stay accurate now?",
        ),
    },
    {
        "id": "collaboration_conflict",
        "label": "Cross-team handoffs & conflict resolution",
        "triggers": (
            "collaborat",
            "cross-functional",
            "partner",
            "department",
            "conflict",
            "handoff",
            "teamwork",
            "interpersonal",
            "relationship",
            "vendor",
            "coordinat",
        ),
        "playbook": "playbooks/stages/behavioral.md",
        "questions": (
            "Describe a disagreement with a coworker or partner department where neither of you had authority over the other.",
            "Give an example of fixing a recurring handoff problem between shifts or teams.",
        ),
    },
)

BOILERPLATE_PATTERNS: Sequence[re.Pattern[str]] = tuple(
    re.compile(p, re.IGNORECASE)
    for p in (
        r"equal opportunity employer",
        r"all qualified applicants",
        r"without regard to race",
        r"401\(k\)",
        r"dental and vision",
        r"paid time off",
        r"privacy policy",
        r"reasonable accommodation",
    )
)

ACTION_LINE_HINT = re.compile(
    r"\b(must|required|experience|ability|manage|coordinate|support|prepare|handle|"
    r"deliver|maintain|lead|communicate|resolve|ensure|assist|schedule|monitor|train)\b",
    re.IGNORECASE,
)


def extract_requirement_lines(raw_text: str, limit: int = 8) -> List[str]:
    """Pull clean requirement or duty lines from a plain-text job description."""
    candidates: List[str] = []
    seen = set()

    for raw_line in raw_text.splitlines():
        cleaned = re.sub(r"^[\s\-\*\u2022\d\.\)\]]+", "", raw_line).strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        if len(cleaned) < 25 or len(cleaned) > 220:
            continue
        if any(pat.search(cleaned) for pat in BOILERPLATE_PATTERNS):
            continue
        is_bullet = bool(re.match(r"^\s*[\-\*\u2022\d]+[\.\)]?\s+", raw_line))
        if not (is_bullet or ACTION_LINE_HINT.search(cleaned)):
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            candidates.append(cleaned)
        if len(candidates) >= limit:
            break

    if not candidates:
        for chunk in re.split(r"(?<=[.!?])\s+", raw_text.strip()):
            cleaned = re.sub(r"\s+", " ", chunk).strip()
            if 25 <= len(cleaned) <= 220 and not any(p.search(cleaned) for p in BOILERPLATE_PATTERNS):
                candidates.append(cleaned)
            if len(candidates) >= min(limit, 5):
                break

    return candidates


def detect_competencies(raw_text: str) -> List[Tuple[Dict[str, object], List[str]]]:
    """Match job description text against competency clusters and rank by hit count."""
    lowered = raw_text.lower()
    matched: List[Tuple[Dict[str, object], List[str]]] = []

    for rule in COMPETENCY_RULES:
        triggers = rule["triggers"]  # type: ignore[assignment]
        hits = [t for t in triggers if t in lowered]
        if hits:
            matched.append((rule, hits))

    matched.sort(key=lambda item: len(item[1]), reverse=True)
    if not matched:
        matched = [(COMPETENCY_RULES[1], ["general role fit"]), (COMPETENCY_RULES[2], ["prioritization"])]
    return matched


def guess_role_title(raw_text: str, explicit_role: str | None) -> str:
    """Use --role if supplied, otherwise inspect the first non-empty line of the JD."""
    if explicit_role and explicit_role.strip():
        return explicit_role.strip()
    for line in raw_text.splitlines():
        stripped = line.strip(" #-*:\t")
        if 3 <= len(stripped) <= 80:
            return stripped
    return "Target Role"


def build_markdown(role_title: str, source_name: str, raw_text: str) -> str:
    """Assemble the complete Markdown prep checklist."""
    today = dt.date.today().isoformat()
    reqs = extract_requirement_lines(raw_text)
    competencies = detect_competencies(raw_text)

    lines: List[str] = [
        f"# Interview Prep Checklist: {role_title}",
        "",
        f"Generated on {today} from `{source_name}`.",
        "",
        "## 1. Core requirements spotted in this job posting",
        "",
    ]

    if reqs:
        for idx, req in enumerate(reqs, start=1):
            lines.append(f"{idx}. {req}")
    else:
        lines.append("1. (No structured bullets detected; paste the Responsibilities section into `templates/jd-to-questions-worksheet.md`.)")

    lines.extend(
        [
            "",
            "## 2. Detected evaluation themes and matching playbooks",
            "",
            "| Theme | Signals in job ad | Recommended playbook |",
            "| --- | --- | --- |",
        ]
    )

    seen_playbooks: List[str] = ["playbooks/mock-practice/mock-interview.md"]
    for rule, hits in competencies:
        label = str(rule["label"])
        pb = str(rule["playbook"])
        hit_preview = ", ".join(hits[:4])
        lines.append(f"| {label} | `{hit_preview}` | `{pb}` |")
        if pb not in seen_playbooks:
            seen_playbooks.append(pb)

    lines.extend(
        [
            "",
            "## 3. High-probability questions to rehearse out loud",
            "",
            "Time each spoken answer to 90-120 seconds using Situation, Task, Action, and Result:",
            "",
        ]
    )

    for rule, _ in competencies:
        for q in rule["questions"]:  # type: ignore[union-attr]
            lines.append(f"- [ ] {q}")

    lines.extend(
        [
            "- [ ] Walk me through your background and why this specific opening caught your attention.",
            "- [ ] What is a real skill gap or habit you have had to manage in past roles, and how do you keep it in check?",
            "",
            "## 4. Six-story STAR coverage check",
            "",
            "Fill in brief bullet notes (not full scripts) before your mock session. Reference `templates/star-story-bank.md`:",
            "",
            "- [ ] Story 1 (Ownership under a tight clock):",
            "- [ ] Story 2 (Calming friction with a coworker, customer, or patient):",
            "- [ ] Story 3 (Mistake or tough feedback and the fix that followed):",
            "- [ ] Story 4 (Process bottleneck you simplified):",
            "- [ ] Story 5 (Coaching, onboarding, or leading a group):",
            "- [ ] Story 6 (Win that mirrors the top requirement in Section 1):",
            "",
            "## 5. Final 24-hour rehearsal sequence",
            "",
            f"1. Read `{seen_playbooks[0]}` and one theme playbook listed in Section 2.",
            "2. Record yourself answering three checked prompts above on your phone; cut any setup that passes the 25-second mark.",
            "3. Prepare two direct questions for the interviewer about the first 90 days in this role.",
            "4. Run a realistic follow-up session with your job description at https://interviewquestioncoach.com/tools/mock-interview/.",
            "",
        ]
    )

    return "\n".join(lines)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a tailored Markdown interview prep checklist from a plain-text job description."
    )
    parser.add_argument(
        "jd_file",
        type=pathlib.Path,
        help="Path to a plain-text (.txt or .md) file containing the job description.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=pathlib.Path,
        default=None,
        help="Output Markdown file path. Prints to stdout when omitted.",
    )
    parser.add_argument(
        "--role",
        type=str,
        default=None,
        help="Optional role title override for the checklist header.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.jd_file.is_file():
        print(f"Error: file not found: {args.jd_file}", file=sys.stderr)
        return 1

    raw_text = args.jd_file.read_text(encoding="utf-8", errors="replace")
    if not raw_text.strip():
        print(f"Error: job description file is empty: {args.jd_file}", file=sys.stderr)
        return 1

    role_title = guess_role_title(raw_text, args.role)
    checklist_md = build_markdown(role_title, args.jd_file.name, raw_text)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(checklist_md, encoding="utf-8")
        print(f"Wrote prep checklist to {args.output}")
    else:
        sys.stdout.write(checklist_md)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
