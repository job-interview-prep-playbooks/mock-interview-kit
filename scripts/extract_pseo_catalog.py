#!/usr/bin/env python3
"""Extract clean PSEO page catalog, active Wave batch, and drip queue from Repo 2 CSVs.

Reads:
  - data/articles_plan.csv (45 priority Wave 1-3 playbooks)
  - data/keywords_subset.csv (19,386 non-IT interview search queries)

Writes:
  - data/pseo_catalog.json (all ~210 qualifying clusters with clean keywords & metadata)
  - data/pages_active.json (initial 35 live PSEO playbook pages: all 15 Wave 1 + top 20 Wave 2/3)
  - data/pages_queue.json (remaining ~175 PSEO pages for scheduled daily drip)
"""

from __future__ import annotations

import csv
import json
import pathlib
import re
from collections import defaultdict
from typing import Any, Dict, List
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAN_CSV = ROOT / "data" / "articles_plan.csv"
KW_CSV = ROOT / "data" / "keywords_subset.csv"

CATALOG_OUT = ROOT / "data" / "pseo_catalog.json"
ACTIVE_OUT = ROOT / "data" / "pages_active.json"
QUEUE_OUT = ROOT / "data" / "pages_queue.json"

SITE_ORIGIN = "https://interviewquestioncoach.com"

# Zero-cannibalization & quality filter for displayed raw keywords
RAW_KW_SKIP = re.compile(
    r"\b(java|javascript|typescript|react|angular|dotnet|kubernetes|docker|leetcode|sql|"
    r"data[- ]engineer|software[- ]engineer|quant|python|seiconductor|dureng|quetions|"
    r"qns|waystasr|ocde|michelin|walden|allstate|psbd|philippines|"
    r"delve|tapestry|pivotal|crucial|valuable|vibrant|additionally|actually|quietly|"
    r"highlight|showcase|underscore|enhance|robust|boasts)\b|[+]",
    re.IGNORECASE,
)

TITLE_OVERRIDES: Dict[str, str] = {
    "how-to-prepare": "How to Prepare for a Job Interview",
    "questions-to-ask-the-interviewer": "Questions to Ask the Interviewer",
    "weaknesses": "Greatest Weakness Interview Answers",
    "what-to-wear": "What to Wear to a Job Interview",
    "behavioral": "Behavioral Interview Questions",
    "star-method": "STAR Method Interview Questions",
    "tell-me-about-yourself": "How to Answer Tell Me About Yourself",
    "mock-interview": "Mock Interview Questions & Practice",
    "leadership": "Leadership Interview Questions",
    "phone-interview": "Phone Screen & Phone Interview Questions",
    "follow-up-email": "Job Interview Follow-Up Email Templates",
    "strengths": "Greatest Strength Interview Answers",
    "video-interview": "One-Way & Live Video Interview Questions",
    "thank-you-email": "Thank-You Email After an Interview",
    "signs-an-interview-went-well": "Signs a Job Interview Went Well",
    "second-interview": "Second-Round Interview Questions",
    "conflict-resolution": "Conflict Resolution Interview Answers",
    "exit-interview": "Exit & Stay Interview Questions",
    "internship-interview": "Internship Interview Questions",
    "situational": "Situational & Scenario Interview Questions",
    "first-job-interview": "First Job & Teen Interview Questions",
    "working-under-pressure": "Handling Stress & Pressure Interview Answers",
    "decline-an-interview": "How to Politely Decline a Job Interview",
    "why-should-we-hire-you": "Why Should We Hire You Interview Answers",
    "why-do-you-want-to-work-here": "Why Do You Want to Work Here Answers",
    "where-do-you-see-yourself-in-5-years": "Where Do You See Yourself in 5 Years Answers",
    "salary-expectations": "Salary Expectations Interview Answers",
    "why-are-you-leaving-your-current-job": "Reason for Leaving Your Job Answers",
    "panel-interview": "Panel Interview Preparation & Questions",
    "interview-anxiety": "Calming Job Interview Nerves & Anxiety",
    "case-interview": "Business Case Interview Preparation",
    "group-interview": "Group Interview Strategy & Prompts",
    "final-interview": "Final-Round Executive & Hiring Manager Prompts",
    "cna": "CNA (Certified Nursing Assistant) Interview Questions",
    "hvac": "HVAC Technician Interview Questions",
    "mba": "MBA Admissions Interview Questions",
    "phd": "PhD Admissions Interview Questions",
    "mcdonalds": "McDonald's Job Interview Questions",
    "chick-fil-a": "Chick-fil-A Job Interview Questions",
    "lowes": "Lowe's Job Interview Questions",
    "kohls": "Kohl's Job Interview Questions",
    "jpmorgan": "JPMorgan Chase Interview Questions",
    "cvs": "CVS Pharmacy & Retail Interview Questions",
    "ups": "UPS Driver & Package Handler Interview Questions",
    "usps": "USPS Postal Interview Questions",
    "kpmg": "KPMG Advisory & Audit Interview Questions",
    "pwc": "PwC Audit & Consulting Interview Questions",
    "ey": "EY Assurance & Advisory Interview Questions",
    "aldi": "ALDI Store Associate & Manager Interview Questions",
}


def humanize_slug(slug: str, section: str, entity_label: str) -> str:
    if slug in TITLE_OVERRIDES:
        return TITLE_OVERRIDES[slug]
    base = entity_label.strip() if entity_label.strip() else slug.replace("-", " ").title()
    if section == "companies":
        return f"{base} Job Interview Questions"
    if section == "admissions":
        if "admission" in base.lower():
            return f"{base} Interview Questions"
        return f"{base} Admissions Interview Questions"
    if section == "roles":
        return f"{base} Interview Questions"
    if section == "answers":
        return f"{base} Interview Answer Guide"
    return f"{base} Interview Playbook"


def infer_section_and_slug(url_path: str) -> tuple[str, str] | None:
    parts = [p for p in url_path.strip("/").split("/") if p]
    if not parts:
        return None
    if parts == ["interview-questions"]:
        return None
    if parts[0] == "tools" and len(parts) >= 2 and parts[1] == "mock-interview":
        return ("mock-practice", "mock-interview")
    if parts[0] == "interview-guides" and len(parts) >= 2:
        return ("stages", parts[1])
    if parts[0] == "interview-answers" and len(parts) >= 2:
        return ("answers", parts[1])
    if parts[0] == "companies" and len(parts) >= 2:
        return ("companies", parts[1])
    if parts[0] == "admissions" and len(parts) >= 2:
        return ("admissions", parts[1])
    if parts[0] == "interview-questions" and len(parts) >= 2:
        slug = parts[1]
        if slug in {"behavioral", "leadership", "situational"}:
            return ("stages", slug)
        return ("roles", slug)
    return None


def main() -> int:
    plan_by_key: Dict[tuple[str, str], Dict[str, str]] = {}
    with PLAN_CSV.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["section"].strip(), row["slug"].strip())
            plan_by_key[key] = row

    grouped_kws: Dict[tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    entity_labels: Dict[tuple[str, str], str] = {}
    proposed_paths: Dict[tuple[str, str], str] = {}

    with KW_CSV.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pu = row["proposed_url"].strip()
            cat = row["category"].strip()
            parsed = infer_section_and_slug(pu) if pu else None
            if parsed is None and cat == "hr_exit_stay":
                parsed = ("stages", "exit-interview")
                pu = "/interview-guides/exit-interview/"
            if parsed is None:
                continue
            if RAW_KW_SKIP.search(parsed[1]):
                continue

            vol = int(float(row["volume"] or 0))
            kd_raw = row["kd"].strip()
            kd = float(kd_raw) if kd_raw else 28.0
            kw = row["keyword"].strip()
            grouped_kws[parsed].append({"keyword": kw, "volume": vol, "kd": kd})
            if row["entity_label"].strip() and parsed not in entity_labels:
                entity_labels[parsed] = row["entity_label"].strip()
            if pu and parsed not in proposed_paths:
                proposed_paths[parsed] = pu

    all_keys = set(plan_by_key.keys()) | set(grouped_kws.keys())
    catalog: List[Dict[str, Any]] = []

    for key in all_keys:
        section, slug = key
        plan_row = plan_by_key.get(key)
        raw_list = sorted(grouped_kws.get(key, []), key=lambda x: (-x["volume"], x["kd"], x["keyword"]))

        total_vol = sum(x["volume"] for x in raw_list)
        if plan_row:
            total_vol = max(total_vol, int(float(plan_row["total_cluster_volume"] or 0)))

        if not plan_row and total_vol < 300:
            continue

        clean_kws: List[Dict[str, Any]] = []
        seen_kw = set()
        for item in raw_list:
            kw_low = item["keyword"].lower()
            if kw_low in seen_kw or RAW_KW_SKIP.search(kw_low):
                continue
            if len(kw_low) < 6 or len(kw_low) > 78:
                continue
            seen_kw.add(kw_low)
            clean_kws.append(item)

        ent_label = entity_labels.get(key, "")
        title = humanize_slug(slug, section, ent_label)

        if plan_row:
            target_site_url = plan_row["target_site_url"].strip()
            wave = int(plan_row["wave"])
            priority_rank = int(plan_row["priority_rank"])
        else:
            rel_path = proposed_paths.get(key, "/interview-questions/")
            target_site_url = f"{SITE_ORIGIN}{rel_path}"
            wave = 4
            priority_rank = 1000

        md_rel = f"playbooks/{section}/{slug}.md"
        has_md = (ROOT / md_rel).is_file()

        primary_kw = clean_kws[0]["keyword"] if clean_kws else f"{slug.replace('-', ' ')} interview questions"
        lowest_kd = min((x["kd"] for x in clean_kws[:10]), default=25.0)

        catalog.append(
            {
                "section": section,
                "slug": slug,
                "url_path": f"{section}/{slug}.html",
                "title": title,
                "entity_label": ent_label or slug.replace("-", " ").title(),
                "wave": wave,
                "priority_rank": priority_rank,
                "primary_keyword": primary_kw,
                "total_volume": total_vol,
                "keyword_count": max(len(raw_list), int(plan_row["keyword_count"]) if plan_row else 0),
                "lowest_top_kd": round(lowest_kd, 1),
                "top_keywords": clean_kws[:8],
                "target_site_url": target_site_url,
                "markdown_playbook": md_rel if has_md else None,
            }
        )

    # Sort: published Markdown playbooks first, then Wave 1..3 by priority_rank, then Wave 4 by volume desc
    catalog.sort(
        key=lambda item: (
            0 if item["markdown_playbook"] else 1,
            item["wave"],
            item["priority_rank"],
            -item["total_volume"],
            item["slug"],
        )
    )

    active = catalog[:35]
    queue = catalog[35:]

    CATALOG_OUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ACTIVE_OUT.write_text(json.dumps(active, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    QUEUE_OUT.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Catalog built: {len(catalog)} total PSEO pages ({len(active)} active on Day 1, {len(queue)} queued for drip).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
