#!/usr/bin/env python3
"""Static PSEO site generator for Mock Interview Kit (Hallmark Editorial v2.0.0).

Builds:
  - docs/index.html (Narrative Workflow landing page + live JD parser & 90s STAR clock)
  - docs/jd-checklist-generator.html (Dedicated vacancy-to-questions workbench)
  - docs/{stages,answers,roles,companies,admissions}/index.html (Section index hubs)
  - docs/{section}/{slug}.html for every active item in data/pages_active.json
  - docs/assets/style.css (imports scaffolded tokens.css and base.css)
  - docs/sitemap.xml, docs/robots.txt, docs/.nojekyll
  - docs/llms.txt, docs/llms-full.txt, and root llms.txt
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import pathlib
import re
from typing import Any, Dict, List, Sequence, Tuple

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CATALOG_PATH = ROOT / "data" / "pseo_catalog.json"
ACTIVE_PATH = ROOT / "data" / "pages_active.json"

ORG = "job-interview-prep-playbooks"
REPO = "mock-interview-kit"
PAGES_BASE = f"https://{ORG}.github.io/{REPO}"
GITHUB_REPO_URL = f"https://github.com/{ORG}/{REPO}"
MOCK_TOOL_URL = "https://interviewquestioncoach.com/tools/mock-interview/"
GSC_META_CONTENT = "HqgfQrEQATXaycciOAu8GzuJP8BSRHtaR1JrgBtnApU"

GOOGLE_FONTS_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com" />\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
    '  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:'
    'opsz,wdth,wght@12..96,75..100,500;12..96,75..100,800&amp;family=Source+Serif+4:'
    'ital,opsz,wght@0,8..60,400;1,8..60,400&amp;display=swap" rel="stylesheet" />'
)

SECTION_META: Dict[str, Dict[str, str]] = {
    "mock-practice": {
        "label": "Mock practice",
        "hub_path": "mock-practice/mock-interview.html",
        "heading": "Mock interview practice playbooks",
        "blurb": "Solo timer drills, scorecards, and spoken rehearsal routines before live rounds.",
    },
    "stages": {
        "label": "Stages",
        "hub_path": "stages/index.html",
        "heading": "Interview stages and format playbooks",
        "blurb": "Phone screens, video prompts, behavioral loops, STAR timing, second rounds, and follow-ups.",
    },
    "answers": {
        "label": "Answers",
        "hub_path": "answers/index.html",
        "heading": "Core interview answer frameworks",
        "blurb": "Non-scripted structures for weaknesses, strengths, self-introductions, conflict, and stress.",
    },
    "roles": {
        "label": "Roles",
        "hub_path": "roles/index.html",
        "heading": "Role-specific interview playbooks",
        "blurb": "Prompts and STAR angles for nursing, teaching, accounting, retail, operations, and management.",
    },
    "companies": {
        "label": "Employers",
        "hub_path": "companies/index.html",
        "heading": "Employer interview prep guides",
        "blurb": "Hiring loops and workplace scenarios across retail, delivery, hospitality, healthcare, and finance.",
    },
    "admissions": {
        "label": "Admissions",
        "hub_path": "admissions/index.html",
        "heading": "College and clinical admissions playbooks",
        "blurb": "Panel and scenario prep for college, medical school, residency, nursing, pharmacy, and graduate rounds.",
    },
}

ROLE_ARCHETYPES: Sequence[Tuple[Sequence[str], Dict[str, Any]]] = (
    (
        ("nurse", "cna", "medical", "dental", "pharmac", "doctor", "therapist", "clinical", "caregiver", "veterinary", "patient"),
        {
            "setting": "patient care floors, outpatient clinics, and shift handoffs",
            "stakeholders": "patients, worried relatives, charge nurses, and attending clinicians",
            "metrics": "medication accuracy, SBAR handoff clarity, wait times, and chart completion before shift end",
            "eval_points": [
                "Clinical safety judgment when two patients need help at the same moment.",
                "Calm bedside de-escalation with anxious relatives when discharge or lab timelines slip.",
                "Concise SBAR handoffs during shift changes without burying urgent vital trends.",
                "Steady charting, infection control, and privacy habits on short-staffed shifts.",
            ],
            "mistakes": [
                ("Reciting textbook care theory with no shift context", "Name unit type, patient load per shift, and the triage step you took first"),
                ("Blaming slow lab or pharmacy turnaround for family complaints", "Show how you set honest update times at bedside and escalated delays calmly"),
                ("Saying 'we cared for the patient' in every sentence", "Specify your direct assessment, escalation call, and chart verification"),
            ],
            "qa": [
                ("Walk me through a shift when two urgent patient needs overlapped.", "Describe your thirty-second triage check, who you called to cover the second room, and how both patients stabilized."),
                ("Tell me about calming an upset family member or patient.", "Focus on sitting at eye level, translating delays into plain two-step timelines, and checking comfort needs before leaving."),
                ("Describe an error or near-miss you caught during charting or med prep.", "Walk through halting the step right away, verifying orders with the prescriber, and adding a double-check habit."),
                ("How do you handle a disagreement with a senior clinician or coworker?", "Anchor on objective vitals and safety rules while keeping your tone calm and private."),
                ("What do you do when your unit runs short-staffed three shifts in a row?", "Explain how you batch routine rounds, protect high-acuity checks, and flag overload early."),
                ("Why did you apply to our specific facility or unit?", "Connect your current patient-volume experience to this department's population and shift rhythm."),
            ],
        },
    ),
    (
        ("teacher", "preschool", "childcare", "nanny", "tutor", "academic", "principal", "school", "education", "counselor"),
        {
            "setting": "classrooms, parent conferences, and daily learning routines",
            "stakeholders": "students at mixed learning paces, parents, co-teachers, and school leads",
            "metrics": "reading or skill gains, transition speed, attendance, and family follow-through",
            "eval_points": [
                "Classroom routines that prevent disruption without constant shouting or office referrals.",
                "Differentiation for learners falling behind beside students finishing ten minutes early.",
                "Constructive parent calls when sharing behavioral or academic concerns.",
                "Daily coordination with aides, co-teachers, and learning specialists.",
            ],
            "mistakes": [
                ("Describing teaching philosophy in abstract slogans", "Walk through one Tuesday lesson, the gap that appeared, and how you adjusted on the spot"),
                ("Speaking about a struggling student or parent with irritation", "State observable behavior neutrally and share the two-step routine you tested together"),
                ("Skipping evidence of student skill progress", "Include pre- and post-check scores, calmer transition times, or completed work"),
            ],
            "qa": [
                ("Tell me about a lesson that stalled midway through and how you recovered.", "Show the five-minute pivot you made when attention dropped and how you checked understanding before the bell."),
                ("Describe handling a tense conversation with a defensive parent.", "Lead with shared goals for the child, one concrete observation from the week, and a two-week check-in plan."),
                ("How do you keep a room on track when two students disrupt transitions?", "Explain visual timers, proximity cues, helper roles, and private reset talks."),
                ("Give an example of adapting one lesson for wide skill gaps.", "Detail tiered practice stations paired with a ten-minute small-group check."),
                ("Tell me about working with a co-teacher whose style differed from yours.", "Show how you split prep ownership clearly and agreed on shared room signals."),
                ("What do your first two weeks look like with a new group?", "Outline how you teach three core routines, learn family preferences, and run baseline checks."),
            ],
        },
    ),
    (
        ("accountant", "bookkeeper", "payroll", "tax", "financial", "finance", "bank", "auditor", "loan", "insurance", "investment"),
        {
            "setting": "month-end closes, reconciliations, client ledgers, and compliance audits",
            "stakeholders": "controllers, branch managers, external auditors, vendors, and account holders",
            "metrics": "close turnaround days, variance accuracy, audit findings, and on-time filings",
            "eval_points": [
                "Skepticism when totals look almost right yet hide a misclassified entry or duplicate bill.",
                "Plain-English explanations of variances or rules for non-finance managers.",
                "Discipline under fixed statutory, payroll, or quarter-end cutoffs.",
                "Fast disclosure when spotting an entry mistake or missing backup receipt.",
            ],
            "mistakes": [
                ("Listing spreadsheet functions without naming the financial risk solved", "Tie every reconciliation story to dollar exposure, close speed, or audit readiness"),
                ("Claiming you have never made a ledger or data mistake", "Share a real variance you caught or fixed early and the checksum tab you built next"),
                ("Using dense accounting jargon with operations peers", "Show how you sent branch managers a clear three-line action request"),
            ],
            "qa": [
                ("Tell me about a billing or ledger discrepancy you uncovered.", "Quantify the dollar variance, name the cross-check that exposed it, and describe the control added afterward."),
                ("Walk me through a tight month-end close when department inputs arrived late.", "Show how you triaged high-dollar accounts first and set clear noon cutoffs."),
                ("Describe explaining a budget variance to someone outside finance.", "Give the one-page summary or comparison that helped the manager act the same day."),
                ("Tell me about a reporting error you made and how you corrected it.", "Emphasize immediate disclosure to your controller with the correcting journal entry drafted."),
                ("How do you organize recurring reconciliations during peak periods?", "Detail your checklist schedule, variance bands, and sign-off log."),
                ("What workflow change saved your desk measurable hours?", "Cite weekly hours cut or early-pay discounts captured after standardizing intake forms."),
            ],
        },
    ),
    (
        ("customer", "call-center", "retail", "cashier", "server", "bartender", "hotel", "receptionist", "hospitality", "sales", "account-manager", "real-estate", "flight-attendant"),
        {
            "setting": "customer queues, phone lines, dining floors, and account pipelines",
            "stakeholders": "upset buyers, repeat guests, floor leads, fulfillment crews, and decision-makers",
            "metrics": "first-call resolution, queue wait times, repeat retention, quota attainment, and satisfaction scores",
            "eval_points": [
                "Composure when a caller or guest vents anger over a delay you did not cause.",
                "Speed at diagnosing the core issue in thirty seconds without sounding scripted.",
                "Judgment on when to grant an authorized credit versus holding firm on policy.",
                "Steady energy through weekend rushes or end-of-quarter pushes.",
            ],
            "mistakes": [
                ("Saying 'the customer is always right' as a blanket slogan", "Show how you validated frustration while staying inside refund and safety boundaries"),
                ("Spending two minutes describing how rude a customer was", "Keep customer behavior to one sentence and spend sixty seconds on your resolution steps"),
                ("Quoting sales or service wins with no baseline context", "Include daily call or table volume, conversion rate, or floor average"),
            ],
            "qa": [
                ("Tell me about turning around a customer ready to cancel or walk out.", "Walk through listening without interrupting, naming what you could do immediately, and the final result."),
                ("Describe your busiest shift rush and how you protected service quality.", "Share how you triaged quick wins, gave honest wait times, and kept handoffs clean."),
                ("Give an example of saying no to an out-of-policy demand calmly.", "Quote the exact phrasing you used alongside two workable options."),
                ("How do you recover after quoting wrong details or mis-ringing an order?", "Show fast ownership, immediate correction, and clear supervisor sign-off."),
                ("Tell me about hitting a sales or service target by changing one daily habit.", "Compare your numbers before and after changing how you opened calls or followed up."),
                ("How do you handle a coworker leaving prep or ticket notes unfinished?", "Protect the guest queue first, then agree on a five-minute shift-change check."),
            ],
        },
    ),
    (
        ("manager", "supervisor", "director", "executive", "project-manager", "human-resources", "recruiter", "marketing", "operations", "administrative", "business-analyst"),
        {
            "setting": "cross-team workflows, weekly reviews, staffing schedules, and vendor handoffs",
            "stakeholders": "direct reports, department heads, external vendors, and executives",
            "metrics": "on-time delivery, voluntary turnover, budget variance, cycle time, and hiring targets",
            "eval_points": [
                "Turning broad leadership goals into weekly owners, deadlines, and explicit trade-offs.",
                "Addressing slipping standards privately within days before team morale drops.",
                "Aligning partner departments that do not report to you when schedules clash.",
                "Running lean check-ins, clear handoffs, and honest post-project reviews.",
            ],
            "mistakes": [
                ("Taking solo credit for work delivered by an eight-person crew", "Clarify how you set guardrails, unblocked a stuck teammate, and measured team output"),
                ("Telling conflict stories where everyone agreed right away", "Include the other department's real constraint and the trade-off you negotiated"),
                ("Speaking in vague management buzzwords with no concrete action", "Name the exact schedule, budget, or intake rule you changed and what improved"),
            ],
            "qa": [
                ("Tell me about rescuing a project or target slipping behind schedule.", "Explain what scope you trimmed, who you notified early, and the delivery outcome."),
                ("Describe coaching a report or peer whose work quality dropped.", "Walk through bringing three concrete examples to a private one-on-one and setting a two-week bar."),
                ("Give an example of aligning two teams with competing priorities.", "Show how you put shared numbers on one page and agreed on a single handoff rule."),
                ("Walk me through rolling out an unpopular schedule or policy change.", "Pair a plain explanation of the business reason with crew input on fair rotation."),
                ("Tell me about a hiring, vendor, or planning call you got wrong.", "Own the miss directly, state the cost, and share the check you run today."),
                ("What do you inspect during your first thirty days leading a group?", "Cover listening sessions, bottleneck observation, and clarifying ninety-day win metrics."),
            ],
        },
    ),
)

DEFAULT_ROLE_ARCHETYPE: Dict[str, Any] = {
    "setting": "field operations, safety checks, equipment inspections, and timed service routes",
    "stakeholders": "dispatchers, shift leads, site contacts, crew teammates, and inspectors",
    "metrics": "on-time route completion, zero safety incidents, first-time fix rate, and clean logs",
    "eval_points": [
        "Safety discipline when tight clocks tempt shortcuts on PPE, lockout, or pre-trip checks.",
        "Dependability on early starts, bad weather, and solo field calls.",
        "Methodical troubleshooting before swapping costly parts or escalating.",
        "Clear updates with site managers, residents, or dock crews.",
    ],
    "mistakes": [
        ("Bragging about speed achieved by skipping a safety check", "Show how you hit route targets while keeping every inspection step intact"),
        ("Answering in five-word fragments with no detail", "Walk through your three-step diagnostic routine on one tough call from the past year"),
        ("Blaming dispatch or worn gear without showing how you adapted", "Explain how you flagged the fault early and resequenced stops to save the day"),
    ],
    "qa": [
        ("Tell me about spotting a safety hazard before an accident happened.", "Name the fault spotted during inspection, how you halted operation, and the repair result."),
        ("Describe a shift when weather or a breakdown disrupted your route.", "Show how you updated dispatch early and protected time-critical stops."),
        ("Walk me through diagnosing a stubborn fault when the first fix failed.", "Detail your step-by-step elimination check and root-cause note."),
        ("Give an example of calming a frustrated site contact or receiver.", "Keep your voice steady, explain work-order scope plainly, and confirm next steps."),
        ("Tell me about a mistake you made on a job and how you fixed it.", "Focus on immediate reporting, redoing the step properly, and adding a pre-departure check."),
        ("How do you keep quality steady across repetitive physical shifts?", "Share your staging routine and mid-shift verification habit."),
    ],
}


def pick_archetype(item: Dict[str, Any]) -> Dict[str, Any]:
    slug = item["slug"].lower()
    title = item["title"].lower()
    section = item["section"]

    if section == "companies":
        if slug in {"amazon", "ups", "fedex", "usps"}:
            return {
                "setting": f"{item['entity_label']} hubs, delivery routes, and behavioral loops",
                "stakeholders": "shift managers, dispatch leads, floor associates, and customers",
                "metrics": "safe stops per route, scan accuracy, attendance reliability, and ownership stories",
                "eval_points": [
                    f"Personal ownership stories matching {item['entity_label']} standards without blaming traffic or prior shifts.",
                    "Safety habits during peak volume, rain or snow, and tight dock windows.",
                    "Numbered STAR examples showing what you changed, measured, and delivered.",
                    "Dependability on shift attendance, physical pacing, and clearing bottlenecks.",
                ],
                "mistakes": [
                    ("Hiding behind 'we' during behavioral loops", "Use 'I' verbs and cite volume numbers (stops, scan accuracy, minutes saved)"),
                    ("Claiming you would skip a pre-trip or lifting rule to save time", "State plainly that vehicle and floor safety never bend for a five-minute shortcut"),
                    ("Repeating one story across three behavioral questions", "Prepare six distinct workplace situations in your STAR bank beforehand"),
                ],
                "qa": [
                    (f"Why apply to {item['entity_label']}, and what shift pace do you expect?", "Show realistic awareness of physical targets, route discipline, and internal advancement."),
                    ("Tell me about taking ownership of a problem outside your assigned station.", "Walk through spotting the jam, checking safety, and clearing the backlog."),
                    ("Describe making a quick call when no supervisor was reachable.", "Explain the safety and customer criteria you weighed and how you logged it."),
                    ("Give an example of hitting a demanding daily quota.", "Share the staging habit that kept pace high with zero damage or scan errors."),
                    ("Tell me about acting on critical feedback about speed or accuracy.", "Show zero defensiveness, the change you tested next shift, and improved numbers."),
                    ("How do you handle a frustrated customer or blocked delivery entrance?", "Focus on calm communication, standard contact attempts, and clean status notes."),
                ],
            }
        if slug in {"deloitte", "kpmg", "pwc", "ey", "jpmorgan", "wells-fargo", "bank-of-america", "morgan-stanley", "goldman-sachs"}:
            return ROLE_ARCHETYPES[2][1]
        if slug in {"cvs", "walgreens", "kaiser-permanente", "mayo-clinic", "hca"}:
            return ROLE_ARCHETYPES[0][1]
        return {
            "setting": f"{item['entity_label']} store floors, registers, drive-thru lanes, and shift huddles",
            "stakeholders": "shoppers, shift leads, store managers, and opening or closing crew",
            "metrics": "wait times, order accuracy, warm hospitality during rushes, and attendance",
            "eval_points": [
                f"Steady guest friendliness when {item['entity_label']} lines stretch at peak hours.",
                "Crew reliability: arriving on time, flagging schedule conflicts early, and restocking without prompts.",
                "Quick ramp-up on POS screens, food-safety timers, and floor standards.",
                "Calm recovery when an order comes out wrong or an item runs out.",
            ],
            "mistakes": [
                ("Saying you only applied because the store is five minutes away", f"Name one concrete detail you respect about how {item['entity_label']} serves guests"),
                ("Freezing on behavioral questions when seeking a first job", "Use a school team, sport, volunteer shift, or family duty where people counted on you"),
                ("Sounding defensive about rude shoppers", "Focus on listening first, remaking or swapping fast, and calling a lead if needed"),
            ],
            "qa": [
                (f"Why do you want to work at {item['entity_label']}?", "Connect a real observation as a guest to the active, team-oriented shift pace you like."),
                ("Tell me about helping a customer or classmate who was upset.", "Keep setup under fifteen seconds and emphasize your calm tone and quick fix."),
                ("How do you prioritize when three rush tasks pile up at once?", "Greet the guest in front of you, clear safety or hot-food timers, and call backup."),
                ("Describe working on a group where one person slacked off.", "Show how you protected guest service first and spoke directly without drama."),
                ("What hours can you work across mornings, evenings, and weekends?", "State honest weekly windows upfront so scheduling holds up."),
                ("Tell me about picking up an unfamiliar routine fast.", "Describe shadowing once, writing short cues, and running solo within days."),
            ],
        }

    if section == "admissions":
        return {
            "setting": f"{item['entity_label']} faculty panels, alumni interviews, and scenario stations",
            "stakeholders": "admissions faculty, practicing clinicians or alumni, and student interviewers",
            "metrics": "tested motivation, reflection on hands-on hours, ethical balance, and program fit",
            "eval_points": [
                f"Proof that you grasp daily realities of {item['entity_label']} past prestige or family expectations.",
                "Reflective maturity: what a setback or patient/community moment changed in your habits.",
                "Balanced reasoning on ethical dilemmas where two fair duties collide.",
                "Concrete reasons why this curriculum, rotation model, or campus fits you.",
            ],
            "mistakes": [
                ("Reciting your personal statement word for word", "Pick fresh moments from recent shadowing, work, or service and share what surprised you"),
                ("Taking rigid one-sided positions on ethical scenarios", "Acknowledge both competing duties, ask clarifying questions, and state your rule"),
                ("Quoting rankings when asked 'Why our program?'", "Name two specific courses, clinics, or student groups and how you will pitch in"),
            ],
            "qa": [
                (f"Tell me about yourself and what drew you to {item['entity_label']}.", "Trace two formative hands-on experiences that tested your commitment to the daily work."),
                ("Why our program specifically?", "Link a concrete curriculum track or community clinic to your prior preparation."),
                ("Tell me about an academic or personal setback.", "Own your part, explain the study or communication habit you rebuilt, and cite later proof."),
                ("Walk through an ethical gray-area scenario you faced.", "Weigh impact on each person, cite privacy or fairness duties, and explain your call."),
                ("Describe working closely with people from backgrounds unlike yours.", "Share what you listened for, an assumption you revised, and the shared outcome."),
                ("What is your plan if you are not admitted this cycle?", "Answer calmly with a concrete gap-year improvement plan."),
            ],
        }

    if section == "answers":
        return {
            "setting": "recruiter phone screens, hiring manager calls, and final panels",
            "stakeholders": "recruiters checking for red flags, direct managers, and future peers",
            "metrics": "seventy-five-second conciseness, direct fit with the posting, and real numbers",
            "eval_points": [
                "Direct answer in sentence one without thirty seconds of throat-clearing.",
                "Relevance to the top two requirements printed in the target vacancy.",
                "Self-awareness backed by an active habit, metric, or recent project.",
                "Knowing when to stop speaking once your proof point lands.",
            ],
            "mistakes": [
                ("Reciting a generic blog script verbatim", "Insert one real number, stakeholder type, and constraint from your own recent work"),
                ("Talking past two minutes out of nerves", "Follow three beats (claim, brief proof, tie to this job) and stop around seventy-five seconds"),
                ("Criticizing a former boss while explaining a job change or conflict", "Frame every transition around scope, learning, or habits inside your control"),
            ],
            "qa": [
                (f"Primary prompt: {item['primary_keyword'].capitalize()}", "State one clear claim in fifteen seconds, back it with one concrete example, and tie it to this vacancy."),
                ("Follow-up: Can you give a specific recent example?", "Keep a sixty-second STAR example ready with dates and a measurable outcome."),
                ("Follow-up: What would your last supervisor say on this topic?", "Cite actual words from a past review or check-in instead of guessing."),
                ("Follow-up: How does that help you in our open seat?", "Match one exact duty line from the job ad to comparable volume you have handled."),
                ("Angle for students and first-job applicants:", "Pull from capstone projects, clinical rotations, campus jobs, or volunteer shifts."),
                ("Angle for career changers:", "Connect transferable client volume, deadlines, or compliance habits to the new role."),
            ],
        }

    if section == "stages":
        return {
            "setting": f"{item['title'].lower()} across phone screens, video calls, and on-site loops",
            "stakeholders": "recruiters, hiring managers, and cross-team panel members",
            "metrics": "ninety-second answer pacing, vacancy-matched stories, and sharp ninety-day questions",
            "eval_points": [
                "Whether you read past the job title and spotted the team's daily operational headache.",
                "Structured spoken answers that finish inside two minutes without trailing off.",
                "Prompt, specific follow-through before and within twenty-four hours after the call.",
                "Practical curiosity shown by asking what success looks like at day ninety.",
            ],
            "mistakes": [
                ("Joining the call without pulling five duty lines from the job ad", "Spend ten minutes turning the posting's bullets into likely behavioral prompts"),
                ("Treating a fifteen-minute recruiter screen like an informal chat", "Keep your six-story STAR notes and metrics open from the first phone call"),
                ("Ending with 'No, you covered everything' when invited to ask questions", "Ask two direct questions about current team bottlenecks and ninety-day targets"),
            ],
            "qa": [
                ("Walk me through your background and why this role fits.", "Use a seventy-five-second Present-Past-Future summary tied to two requirements in the ad."),
                ("What caught your attention in our job posting?", "Name two concrete duties from the posting and match each to results you have delivered."),
                ("Tell me about a high-pressure week and how you set priorities.", "Give a ninety-second STAR story showing early trade-off updates and protected quality."),
                ("Describe clearing up a miscommunication with a coworker or client.", "Focus on uncovering the real constraint and setting a repeatable handoff rule."),
                ("What would you aim to deliver in your first ninety days?", "Pair learning current workflows in month one with owning a recurring bottleneck by month three."),
                ("What questions do you have for us?", "Ask what separates an average hire from a standout hire during their first quarter."),
            ],
        }

    for keywords, arch in ROLE_ARCHETYPES:
        if any(k in slug or k in title for k in keywords):
            return arch
    return DEFAULT_ROLE_ARCHETYPE


def inline_md(text: str, rel_prefix: str = "") -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)

    def repl_link(m: re.Match[str]) -> str:
        label, url = m.group(1), m.group(2)
        if url.startswith(("http://", "https://")):
            return f'<a href="{html.escape(url, quote=True)}" rel="noopener">{label}</a>'
        clean_u = url.lstrip("./")
        while clean_u.startswith("../"):
            clean_u = clean_u[3:]
        if clean_u.startswith("templates/"):
            return f'<a href="{rel_prefix}jd-checklist-generator.html">{label}</a>'
        if clean_u.startswith("playbooks/"):
            html_u = clean_u[len("playbooks/") : -3] + ".html"
            return f'<a href="{rel_prefix}{html_u}">{label}</a>'
        if clean_u.endswith(".md") and "/" not in clean_u:
            return f'<a href="{clean_u[:-3]}.html">{label}</a>'
        return f'<a href="{GITHUB_REPO_URL}/blob/main/{clean_u}" rel="noopener">{label}</a>'

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, escaped)
    return escaped


def render_markdown_sections(md_text: str, rel_prefix: str) -> Tuple[str, str, List[str]]:
    lines = md_text.splitlines()
    h1_title = ""
    intro_out: List[str] = []
    sections: List[str] = []
    out: List[str] = intro_out
    in_ul = False
    in_ol = False
    in_table = False
    in_qa = False
    table_rows: List[List[str]] = []

    def close_qa() -> None:
        nonlocal in_qa
        if in_qa:
            out.append("</div></div>")
            in_qa = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def flush_table() -> None:
        nonlocal in_table, table_rows
        if not in_table or not table_rows:
            in_table = False
            table_rows = []
            return
        out.append('<div class="table-wrap"><table class="ruled-table">')
        header = table_rows[0]
        out.append("<thead><tr>" + "".join(f"<th>{inline_md(c, rel_prefix)}</th>" for c in header) + "</tr></thead>")
        body_rows = [r for r in table_rows[1:] if not all(re.match(r"^:?-+:?$", c) for c in r)]
        if body_rows:
            out.append("<tbody>")
            for r in body_rows:
                out.append("<tr>" + "".join(f"<td>{inline_md(c, rel_prefix)}</td>" for c in r) + "</tr>")
            out.append("</tbody>")
        out.append("</table></div>")
        in_table = False
        table_rows = []

    for raw in lines:
        line = raw.strip()
        if not line:
            close_lists()
            flush_table()
            continue
        if line.startswith("|") and line.endswith("|"):
            close_lists()
            in_table = True
            cells = [c.strip() for c in line.strip("|").split("|")]
            table_rows.append(cells)
            continue
        flush_table()
        if line.startswith("# ") and not h1_title:
            h1_title = line[2:].strip()
            continue
        if line.startswith("## "):
            close_lists()
            close_qa()
            if out is not intro_out and out:
                sections.append(" ".join(out))
            out = [f'<div class="section-head opens"><h2>{inline_md(line[3:].strip(), rel_prefix)}</h2></div>']
            continue
        if line.startswith("### "):
            close_lists()
            close_qa()
            out.append(f'<div class="qa-pair"><h3>{inline_md(line[4:].strip(), rel_prefix)}</h3><div class="qa-body">')
            in_qa = True
            continue
        if line.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_md(line[2:].strip(), rel_prefix)}</li>")
            continue
        m_ol = re.match(r"^\d+\.\s+(.+)$", line)
        if m_ol:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_md(m_ol.group(1).strip(), rel_prefix)}</li>")
            continue
        close_lists()
        cls = ' class="lead"' if out is intro_out and not intro_out else ""
        out.append(f"<p{cls}>{inline_md(line, rel_prefix)}</p>")

    close_lists()
    flush_table()
    close_qa()
    if out is not intro_out and out:
        sections.append(" ".join(out))
    return h1_title, " ".join(intro_out), sections


def page_shell(
    *,
    title: str,
    description: str,
    rel_url: str,
    rel_prefix: str,
    schemas: Sequence[Dict[str, Any]],
    body_html: str,
) -> str:
    canonical = f"{PAGES_BASE}/" if rel_url == "index.html" else f"{PAGES_BASE}/{rel_url}"
    t_esc = html.escape(title, quote=True)
    d_esc = html.escape(description, quote=True)
    c_esc = html.escape(canonical, quote=True)
    og_img = f"{PAGES_BASE}/assets/og-preview.png"

    schema_tags = "\n  ".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{t_esc}</title>
  <meta name="description" content="{d_esc}" />
  <meta name="google-site-verification" content="{GSC_META_CONTENT}" />
  <link rel="canonical" href="{c_esc}" />
  <link rel="icon" type="image/png" href="{rel_prefix}assets/favicon-32.png" />
  {GOOGLE_FONTS_LINK}
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{t_esc}" />
  <meta property="og:description" content="{d_esc}" />
  <meta property="og:url" content="{c_esc}" />
  <meta property="og:image" content="{og_img}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{t_esc}" />
  <meta name="twitter:description" content="{d_esc}" />
  <meta name="twitter:image" content="{og_img}" />
  <link rel="stylesheet" href="{rel_prefix}assets/style.css" />
  {schema_tags}
</head>
<body>
<header class="site-header">
  <div class="container header-bar">
    <a class="wordmark" href="{rel_prefix}index.html" aria-label="Mock Interview Kit home">Mock Interview Kit</a>
    <nav class="main-nav" aria-label="Primary">
      <a href="{rel_prefix}jd-checklist-generator.html">Parser</a>
      <a href="{rel_prefix}stages/index.html">Stages</a>
      <a href="{rel_prefix}answers/index.html">Answers</a>
      <a href="{rel_prefix}roles/index.html">Roles</a>
      <a href="{rel_prefix}companies/index.html">Employers</a>
      <a href="{rel_prefix}admissions/index.html">Admissions</a>
      <a class="nav-link-quiet" href="{MOCK_TOOL_URL}" rel="noopener">Simulator</a>
    </nav>
  </div>
</header>
<main>
{body_html}
</main>
<footer class="site-footer">
  <div class="container footer-mast">
    <div class="footer-top">
      <a class="footer-wordmark" href="{rel_prefix}index.html">Mock Interview Kit</a>
      <p class="footer-note">Open-source STAR worksheets, Python vacancy parser, and spoken interview playbooks under the MIT License.</p>
    </div>
    <div class="footer-links">
      <a href="{rel_prefix}jd-checklist-generator.html">Parser</a>
      <a href="{rel_prefix}stages/index.html">Stages</a>
      <a href="{rel_prefix}answers/index.html">Answers</a>
      <a href="{rel_prefix}roles/index.html">Roles</a>
      <a href="{rel_prefix}companies/index.html">Employers</a>
      <a href="{rel_prefix}admissions/index.html">Admissions</a>
      <a href="{rel_prefix}llms.txt">llms.txt</a>
      <a href="{rel_prefix}sitemap.xml">Sitemap</a>
      <a href="{GITHUB_REPO_URL}" rel="noopener">GitHub</a>
      <a href="{MOCK_TOOL_URL}" rel="noopener">Coach</a>
    </div>
  </div>
</footer>
</body>
</html>
"""


def build_workbench_section(stage_heading: str) -> str:
    return f"""
<section class="band-well" id="stage-1">
  <div class="container">
    <div class="section-head opens">
      <h2>{html.escape(stage_heading)}</h2>
      <p class="lead">Paste responsibilities from a vacancy to pull likely prompts and run a ninety-second clock.</p>
    </div>
    <div class="workbench-grid">
      <div class="workbench-form">
        <div class="field-group">
          <label class="field-label" for="jd-preset-select">Load sample posting</label>
          <select id="jd-preset-select" class="field-control" name="preset">
            <option value="custom">Clinic Operations Supervisor</option>
            <option value="nurse">Registered Nurse (Med-Surg)</option>
            <option value="retail">Store Shift Supervisor</option>
            <option value="accountant">Staff Accountant</option>
            <option value="support">Customer Support Specialist</option>
          </select>
        </div>
        <div class="field-group">
          <label class="field-label" for="jd-role-input">Target role</label>
          <input id="jd-role-input" class="field-control" name="role" type="text" autocomplete="off" value="Clinic Operations Supervisor" />
        </div>
        <div class="field-group">
          <label class="field-label" for="jd-text-input">Responsibilities from job ad</label>
          <textarea id="jd-text-input" class="field-area" name="responsibilities" rows="5">- Supervise 8 front-desk coordinators in a fast-paced outpatient clinic.
- De-escalate patient billing complaints under HIPAA privacy rules.
- Reconcile daily co-pay batches and coordinate nursing shift handoffs.</textarea>
        </div>
        <div class="action-row">
          <button type="button" class="btn btn--secondary" id="jd-build-btn">Update prompts</button>
          <button type="button" class="btn btn--secondary" id="jd-download-btn">Save .md</button>
        </div>
      </div>
      <div class="workbench-output">
        <div class="clock-bar">
          <div class="clock-top-line">
            <span class="clock-digits num" id="star-clock">01:30</span>
            <span class="tag">15-10-55-20 split</span>
          </div>
          <div class="action-row">
            <button type="button" class="btn btn--secondary" id="timer-toggle-btn">Start clock</button>
            <button type="button" class="btn btn--secondary" id="timer-reset-btn">Reset</button>
          </div>
        </div>
        <p class="clock-phase" id="star-beat" role="status">0-15s Situation: two sentences on setting and stakes.</p>
        <dl class="split-strip">
          <div><dt>0-15s</dt><dd>Situation</dd></div>
          <div><dt>15-25s</dt><dd>Task</dd></div>
          <div><dt>25-70s</dt><dd>Action</dd></div>
          <div><dt>70-90s</dt><dd>Result</dd></div>
        </dl>
        <div id="jd-checklist-output" class="prompt-output" aria-live="polite"></div>
      </div>
    </div>
  </div>
</section>
<script>
(function() {{
  var PRESETS = {{
    custom: {{
      role: "Clinic Operations Supervisor",
      text: "- Supervise 8 front-desk coordinators in a fast-paced outpatient clinic.\\n- De-escalate patient billing complaints under HIPAA privacy rules.\\n- Reconcile daily co-pay batches and coordinate nursing shift handoffs."
    }},
    nurse: {{
      role: "Registered Nurse (Med-Surg)",
      text: "- Deliver bedside care for 5 post-op patients per 12-hour shift.\\n- Share status updates using SBAR during shift handoffs.\\n- Calm anxious families during delayed discharges and verify medication accuracy."
    }},
    retail: {{
      role: "Store Shift Supervisor",
      text: "- Lead a floor crew of 8 associates through weekend rushes.\\n- De-escalate return complaints and keep register wait times short.\\n- Reconcile closing drawers and coach new hires on POS checks."
    }},
    accountant: {{
      role: "Staff Accountant",
      text: "- Prepare month-end journal entries and bank reconciliations on deadline.\\n- Audit vendor invoices for cost-center accuracy and policy compliance.\\n- Partner with regional branch leads to clear expense variances."
    }},
    support: {{
      role: "Customer Support Specialist",
      text: "- Answer 55+ inbound billing calls daily in a fast-paced queue.\\n- Resolve disputes calmly within refund policy boundaries.\\n- Coordinate delayed order handoffs with fulfillment leads."
    }}
  }};

  var RULES = [
    {{
      label: "Leadership",
      keys: ["lead", "supervis", "manage", "coach", "hire", "train", "crew"],
      q: "Tell me about coaching a teammate whose accuracy slipped over several shifts."
    }},
    {{
      label: "De-escalation",
      keys: ["patient", "customer", "client", "caller", "de-escalat", "complaint", "family"],
      q: "Describe calming an upset person when policy blocked what they asked for."
    }},
    {{
      label: "Pacing",
      keys: ["fast-paced", "deadline", "rush", "urgent", "shift", "12-hour"],
      q: "Walk through a day when three urgent tasks collided. What waited?"
    }},
    {{
      label: "Accuracy",
      keys: ["accura", "hipaa", "complian", "reconcil", "audit", "cash", "medication"],
      q: "Tell me about an error you caught or fixed and the check you added next."
    }},
    {{
      label: "Handoffs",
      keys: ["handoff", "coordinat", "partner", "branch", "sbar"],
      q: "Give an example of fixing a recurring handoff gap with another team."
    }}
  ];

  var roleEl = document.getElementById("jd-role-input");
  var textEl = document.getElementById("jd-text-input");
  var selectEl = document.getElementById("jd-preset-select");
  var outEl = document.getElementById("jd-checklist-output");
  var lastMd = "";

  function buildChecklist() {{
    var role = (roleEl.value || "Target Role").trim();
    var low = (textEl.value || "").toLowerCase();
    var hits = [];
    RULES.forEach(function(r) {{
      var m = r.keys.filter(function(k) {{ return low.indexOf(k) !== -1; }});
      if (m.length) hits.push({{ rule: r, count: m.length }});
    }});
    if (!hits.length) hits.push({{ rule: RULES[1], count: 1 }}, {{ rule: RULES[2], count: 1 }});
    hits.sort(function(a, b) {{ return b.count - a.count; }});

    var top = hits.slice(0, 4);
    var safeRole = role.replace(/[<>&]/g, "");
    var htmlOut = "<p class='prompt-role'>Prompts for " + safeRole + "</p><ul class='prompt-list'>";
    var mdLines = ["# Prep Checklist: " + role, ""];
    top.forEach(function(h) {{
      htmlOut += "<li><label class='check-row'><input type='checkbox' /> <span><strong>" + h.rule.label + ":</strong> " + h.rule.q + "</span></label></li>";
      mdLines.push("- [ ] (" + h.rule.label + ") " + h.rule.q);
    }});
    htmlOut += "</ul><p class='prompt-foot'><a href='https://interviewquestioncoach.com/tools/mock-interview/' rel='noopener'>Live follow-ups</a></p>";
    mdLines.push("", "Live follow-up rehearsal: https://interviewquestioncoach.com/tools/mock-interview/");
    lastMd = mdLines.join("\\n");
    outEl.innerHTML = htmlOut;
  }}

  selectEl.addEventListener("change", function() {{
    var p = PRESETS[selectEl.value];
    if (p) {{
      roleEl.value = p.role;
      textEl.value = p.text;
      buildChecklist();
    }}
  }});

  document.getElementById("jd-build-btn").addEventListener("click", buildChecklist);
  document.getElementById("jd-download-btn").addEventListener("click", function() {{
    if (!lastMd) buildChecklist();
    var blob = new Blob([lastMd], {{ type: "text/markdown;charset=utf-8" }});
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "interview-prep-checklist.md";
    a.click();
  }});

  var totalSec = 90;
  var leftSec = 90;
  var timerId = null;
  var clockEl = document.getElementById("star-clock");
  var beatEl = document.getElementById("star-beat");
  var toggleBtn = document.getElementById("timer-toggle-btn");

  function renderClock() {{
    var m = Math.floor(leftSec / 60);
    var s = leftSec % 60;
    clockEl.textContent = (m < 10 ? "0" + m : m) + ":" + (s < 10 ? "0" + s : s);
    var elapsed = totalSec - leftSec;
    if (leftSec === 0) beatEl.textContent = "90s up: finish on your measurable Result.";
    else if (elapsed < 15) beatEl.textContent = "0-15s Situation: two sentences on setting and stakes.";
    else if (elapsed < 25) beatEl.textContent = "15-25s Task: state the target you owned.";
    else if (elapsed < 70) beatEl.textContent = "25-70s Action: walk through two personal decisions.";
    else beatEl.textContent = "70-90s Result: state the number or lasting fix.";
  }}

  toggleBtn.addEventListener("click", function() {{
    if (timerId) {{
      clearInterval(timerId);
      timerId = null;
      toggleBtn.textContent = "Resume";
      return;
    }}
    if (leftSec === 0) leftSec = totalSec;
    toggleBtn.textContent = "Pause";
    timerId = setInterval(function() {{
      leftSec = Math.max(0, leftSec - 1);
      renderClock();
      if (leftSec === 0) {{
        clearInterval(timerId);
        timerId = null;
        toggleBtn.textContent = "Restart";
      }}
    }}, 1000);
  }});

  document.getElementById("timer-reset-btn").addEventListener("click", function() {{
    if (timerId) clearInterval(timerId);
    timerId = null;
    leftSec = totalSec;
    toggleBtn.textContent = "Start clock";
    renderClock();
  }});

  buildChecklist();
}})();
</script>
"""


def build_home_page(active_items: Sequence[Dict[str, Any]], total_catalog: int) -> str:
    by_sec: Dict[str, List[Dict[str, Any]]] = {k: [] for k in SECTION_META}
    for it in active_items:
        by_sec.setdefault(it["section"], []).append(it)

    def shelf_links(sec_key: str, limit: int = 4) -> str:
        picks = by_sec.get(sec_key, [])[:limit]
        return ", ".join(
            f'<a href="{p["url_path"]}">{html.escape(p["title"])}</a>' for p in picks
        )

    body = f"""
<section class="hero-banner">
  <div class="container hero-grid">
    <div class="hero-copy">
      <h1>Speak answers built from your job ad</h1>
      <p class="lead">Extract probable prompts from any vacancy and rehearse under a ninety-second clock.</p>
      <div class="action-row">
        <a class="btn btn--primary" href="#stage-1">Try the parser</a>
        <a class="btn btn--secondary" href="{MOCK_TOOL_URL}" rel="noopener">Live simulator</a>
        <a class="btn btn--secondary" href="{GITHUB_REPO_URL}" rel="noopener">GitHub CLI</a>
      </div>
    </div>
    <div class="hero-meta">
      <dl class="spec-list">
        <div><dt>Live playbooks</dt><dd class="num">{len(active_items)}</dd></div>
        <div><dt>Catalog clusters</dt><dd class="num">{total_catalog}</dd></div>
        <div><dt>STAR answer cap</dt><dd class="num">90s</dd></div>
      </dl>
    </div>
  </div>
</section>

{build_workbench_section("Parse a job posting")}

<section class="page-section">
  <div class="container">
    <div class="section-head opens">
      <h2>Pick a rehearsal mode</h2>
      <p class="lead">Choose a drill based on how much time remains before your call.</p>
    </div>
    <div class="table-wrap">
      <table class="ruled-table">
        <thead>
          <tr>
            <th>Format</th>
            <th>Setup</th>
            <th>What it catches</th>
            <th>Start</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Browser parser + 90s clock</td>
            <td class="num">2 min</td>
            <td>Setups dragging past twenty-five seconds</td>
            <td><a href="jd-checklist-generator.html">Open parser</a></td>
          </tr>
          <tr>
            <td>Web mock simulator</td>
            <td class="num">2 min</td>
            <td>Unscripted follow-ups matched to your job ad</td>
            <td><a href="{MOCK_TOOL_URL}" rel="noopener">Open simulator</a></td>
          </tr>
          <tr>
            <td>Offline Python CLI + voice memo</td>
            <td class="num">5 min</td>
            <td>Filler habits when playing audio back</td>
            <td><a href="mock-practice/mock-interview.html">Mock playbook</a></td>
          </tr>
          <tr>
            <td>Partner follow-up drill</td>
            <td class="num">25 min</td>
            <td>Hiding behind "we" instead of personal actions</td>
            <td><a href="stages/star-method.html">STAR playbook</a></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</section>

<section class="band-ink">
  <div class="container">
    <p class="standfirst standfirst--ink">Silent reading builds recognition. Live interviews grade unprompted recall while someone watches the clock and interrupts.</p>
    <p class="band-sub">Run offline from any saved posting: <code>python3 templates/jd_prep_checklist.py vacancy.txt</code></p>
  </div>
</section>

<section class="page-section page-section--l" id="playbooks">
  <div class="container">
    <div class="section-head opens">
      <h2>Six playbook shelves</h2>
      <p class="lead">Open a flagship guide directly or browse all {len(active_items)} active playbooks by shelf.</p>
    </div>
    <ul class="contents-rows">
      <li>
        <a class="row-title" href="mock-practice/mock-interview.html">Mock practice</a>
        <span class="row-note">Solo voice-memo drills, twelve-point scorecard, and eight warm-up prompts in {shelf_links('mock-practice', 1)}.</span>
        <span class="row-count num"><span class="tag">Core</span></span>
      </li>
      <li>
        <a class="row-title" href="stages/index.html">Interview stages</a>
        <span class="row-note">Includes {shelf_links('stages', 4)}.</span>
        <span class="row-count num"><a href="stages/index.html">Stages ({len(by_sec['stages'])})</a></span>
      </li>
      <li>
        <a class="row-title" href="answers/index.html">Core answer guides</a>
        <span class="row-note">Includes {shelf_links('answers', 4)}.</span>
        <span class="row-count num"><a href="answers/index.html">Answers ({len(by_sec['answers'])})</a></span>
      </li>
      <li>
        <a class="row-title" href="roles/index.html">Role playbooks</a>
        <span class="row-note">Includes {shelf_links('roles', 4)}.</span>
        <span class="row-count num"><a href="roles/index.html">Roles ({len(by_sec['roles'])})</a></span>
      </li>
      <li>
        <a class="row-title" href="companies/index.html">Employer guides</a>
        <span class="row-note">Hiring loops and floor scenarios starting with {shelf_links('companies', 2)}.</span>
        <span class="row-count num"><a href="companies/index.html">Employers ({len(by_sec['companies'])})</a></span>
      </li>
      <li>
        <a class="row-title" href="admissions/index.html">College &amp; clinical admissions</a>
        <span class="row-note">Faculty panels and scenario stations in {shelf_links('admissions', 3)}.</span>
        <span class="row-count num"><a href="admissions/index.html">Admissions ({len(by_sec['admissions'])})</a></span>
      </li>
    </ul>
  </div>
</section>
"""
    desc = "Mock interview preparation kit: interactive job-description question parser, 90-second STAR split timer, behavioral answer rubrics, and role playbooks."
    schemas = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Mock Interview Kit",
            "applicationCategory": "EducationalApplication",
            "operatingSystem": "Web, macOS, Windows, Linux",
            "offers": {"@type": "Offer", "price": "0.00", "priceCurrency": "USD"},
            "url": f"{PAGES_BASE}/",
            "description": desc,
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "What are two effective ways to practice for a job interview?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Pair a 20-minute recorded solo drill under a 90-second timer with an interactive round using a partner or a job-description mock simulator that asks unscripted follow-up probes.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "How many STAR stories do I need before a behavioral interview?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Six adaptable stories cover roughly 80% of behavioral questions: ownership under time pressure, friction with a person, mistake and recovery, fixing a slow workflow, coaching others, and a signature win matching the vacancy.",
                    },
                },
            ],
        },
    ]
    return page_shell(
        title="Mock Interview Kit: Job Interview Playbooks, STAR Timer & Vacancy Prep",
        description=desc,
        rel_url="index.html",
        rel_prefix="",
        schemas=schemas,
        body_html=body,
    )


def build_tool_page() -> str:
    body = f"""
<section class="hero-banner">
  <div class="container hero-grid">
    <div class="hero-copy">
      <h1>Parse any job description</h1>
      <p class="lead">Extract probable behavioral prompts and practice answers against a ninety-second clock.</p>
      <div class="action-row">
        <a class="btn btn--primary" href="#stage-1">Start below</a>
        <a class="btn btn--secondary" href="{MOCK_TOOL_URL}" rel="noopener">Live simulator</a>
      </div>
    </div>
    <div class="hero-meta">
      <dl class="spec-list">
        <div><dt>Situation + Task</dt><dd class="num">25s</dd></div>
        <div><dt>Personal Actions</dt><dd class="num">45s</dd></div>
        <div><dt>Measured Result</dt><dd class="num">20s</dd></div>
      </dl>
    </div>
  </div>
</section>
{build_workbench_section("Build your checklist")}
<section class="page-section">
  <div class="container">
    <div class="section-head opens">
      <h2>Run offline via Python</h2>
      <p class="lead">Generate a Markdown checklist locally from any saved plain-text job ad.</p>
    </div>
    <pre class="well code-block"><code>git clone {GITHUB_REPO_URL}.git
cd {REPO}
python3 templates/jd_prep_checklist.py vacancy.txt -o my-prep-plan.md</code></pre>
    <ul class="contents-rows">
      <li>
        <a class="row-title" href="{GITHUB_REPO_URL}/blob/main/templates/jd_prep_checklist.py" rel="noopener">jd_prep_checklist.py</a>
        <span class="row-note">Standard-library Python 3 CLI parser for plain-text job postings.</span>
        <span class="row-count num">CLI</span>
      </li>
      <li>
        <a class="row-title" href="{GITHUB_REPO_URL}/blob/main/templates/jd-to-questions-worksheet.md" rel="noopener">JD mapping worksheet</a>
        <span class="row-note">Printable table turning posting stress phrases into behavioral prompts.</span>
        <span class="row-count num">Sheet</span>
      </li>
      <li>
        <a class="row-title" href="{GITHUB_REPO_URL}/blob/main/templates/star-story-bank.md" rel="noopener">Six-story STAR bank</a>
        <span class="row-note">Bullet matrix covering ownership, friction, error recovery, and leadership.</span>
        <span class="row-count num">Matrix</span>
      </li>
    </ul>
  </div>
</section>
<section class="page-section page-section--l">
  <div class="container">
    <div class="section-head opens">
      <h2>Match stories to core playbooks</h2>
      <p class="lead">Test your extracted prompts against our published scoring rubrics.</p>
    </div>
    <ul class="contents-rows">
      <li>
        <a class="row-title" href="mock-practice/mock-interview.html">Mock interview practice</a>
        <span class="row-note">Twelve-point self-grading scorecard for recorded solo drills.</span>
        <span class="row-count num">Core</span>
      </li>
      <li>
        <a class="row-title" href="stages/star-method.html">STAR timing formula</a>
        <span class="row-note">Keep Situation and Task inside twenty-five seconds before personal actions.</span>
        <span class="row-count num">15-10-55-20</span>
      </li>
      <li>
        <a class="row-title" href="answers/weaknesses.html">Greatest weakness answers</a>
        <span class="row-note">Pick a non-fatal workflow habit paired with an active safeguard.</span>
        <span class="row-count num">60s</span>
      </li>
    </ul>
  </div>
</section>
"""
    desc = "Free browser worksheet and 90-second STAR split timer: turn any job description into likely behavioral interview questions and a Markdown checklist."
    schemas = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Mock Interview Kit JD-to-Questions Checklist Generator",
            "applicationCategory": "EducationalApplication",
            "operatingSystem": "Web, macOS, Windows, Linux",
            "offers": {"@type": "Offer", "price": "0.00", "priceCurrency": "USD"},
            "url": f"{PAGES_BASE}/jd-checklist-generator.html",
            "description": desc,
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "How do I predict interview questions from a job description?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Isolate five to seven repeated duty and stress lines (fast-paced volume, de-escalation, compliance, or cross-team handoffs) and turn each line into a 'Tell me about a time' prompt.",
                    },
                }
            ],
        },
    ]
    return page_shell(
        title="JD to Interview Questions Checklist & 90s STAR Timer | Mock Interview Kit",
        description=desc,
        rel_url="jd-checklist-generator.html",
        rel_prefix="",
        schemas=schemas,
        body_html=body,
    )


def build_category_hub(section: str, items: Sequence[Dict[str, Any]]) -> str:
    info = SECTION_META[section]
    rel_prefix = "../"
    rows = "".join(
        f"<li>"
        f'<a class="row-title" href="{rel_prefix}{it["url_path"]}">{html.escape(it["title"])}</a>'
        f'<span class="row-note">{html.escape(it["primary_keyword"].capitalize())}</span>'
        f'<span class="row-count"><a href="{html.escape(it["target_site_url"], quote=True)}" rel="noopener">Practice</a></span>'
        f"</li>"
        for it in items
    )

    other_hubs = "".join(
        f'<li><a class="row-title" href="{rel_prefix}{SECTION_META[s]["hub_path"]}">{html.escape(SECTION_META[s]["heading"])}</a>'
        f'<span class="row-note">{html.escape(SECTION_META[s]["blurb"])}</span>'
        f'<span class="row-count">Shelf</span></li>'
        for s in ("stages", "answers", "roles", "companies", "admissions")
        if s != section
    )

    body = f"""
<section class="hero-banner">
  <div class="container">
    <nav class="crumb-nav" aria-label="Breadcrumb">
      <a href="{rel_prefix}index.html">Home</a> / <span>{html.escape(info['label'])}</span>
    </nav>
    <h1>{html.escape(info['heading'])}</h1>
    <p class="lead">{html.escape(info['blurb'])}</p>
  </div>
</section>
<section class="page-section">
  <div class="container">
    <div class="section-head opens">
      <h2>Published guides ({len(items)})</h2>
    </div>
    <ul class="contents-rows">{rows}</ul>
  </div>
</section>
<section class="band-well">
  <div class="container">
    <div class="section-head opens">
      <h2>Rehearse these prompts</h2>
    </div>
    <div class="table-wrap">
      <table class="ruled-table">
        <thead><tr><th>Method</th><th>Setup</th><th>Action</th></tr></thead>
        <tbody>
          <tr><td>90-second split timer</td><td class="num">2 min</td><td><a href="{rel_prefix}jd-checklist-generator.html">Open parser</a></td></tr>
          <tr><td>Live follow-up simulator</td><td class="num">2 min</td><td><a href="{MOCK_TOOL_URL}" rel="noopener">Open simulator</a></td></tr>
          <tr><td>Recorded solo scorecard</td><td class="num">15 min</td><td><a href="{rel_prefix}mock-practice/mock-interview.html">Mock playbook</a></td></tr>
        </tbody>
      </table>
    </div>
  </div>
</section>
<section class="page-section">
  <div class="container">
    <div class="section-head opens">
      <h2>Other playbook shelves</h2>
    </div>
    <ul class="contents-rows">{other_hubs}</ul>
  </div>
</section>
"""
    desc = f"{info['heading']}: STAR answer frameworks, mistake-to-rewrite tables, and 24-hour job interview prep checklists."[:158]
    schemas = [
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": info["heading"],
            "description": desc,
            "url": f"{PAGES_BASE}/{section}/index.html",
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": f"How should I use these {info['label'].lower()} playbooks?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Open the guide matching your upcoming round, map six adaptable STAR stories from your own history, and practice answering out loud inside 90 to 120 seconds.",
                    },
                }
            ],
        },
    ]
    return page_shell(
        title=f"{info['heading']} | Mock Interview Kit",
        description=desc,
        rel_url=f"{section}/index.html",
        rel_prefix=rel_prefix,
        schemas=schemas,
        body_html=body,
    )


def build_detail_page(item: Dict[str, Any], active_items: Sequence[Dict[str, Any]]) -> str:
    rel_prefix = "../"
    sec_info = SECTION_META[item["section"]]
    md_rel = item.get("markdown_playbook")

    siblings = [
        x
        for x in active_items
        if x["url_path"] != item["url_path"] and (x["section"] == item["section"] or x["wave"] == 1)
    ][:6]

    sibling_rows = "".join(
        f'<li><a class="row-title" href="{rel_prefix}{s["url_path"]}">{html.escape(s["title"])}</a>'
        f'<span class="row-note">{html.escape(s["primary_keyword"].capitalize())}</span>'
        f'<span class="row-count">{html.escape(SECTION_META[s["section"]]["label"])}</span></li>'
        for s in siblings
    )

    if md_rel and (ROOT / md_rel).is_file():
        raw_md = (ROOT / md_rel).read_text(encoding="utf-8")
        h1_title, intro_html, md_sections = render_markdown_sections(raw_md, rel_prefix)
        sec_blocks = []
        for idx_s, sec_html in enumerate(md_sections):
            band_cls = "band-well" if idx_s == 1 else ("page-section page-section--l" if idx_s % 2 == 1 else "page-section")
            sec_blocks.append(
                f'<section class="{band_cls}"><div class="container article-prose">{sec_html}</div></section>'
            )
        sections_html = "\n".join(sec_blocks)
        faq_entities = [
            {
                "@type": "Question",
                "name": f"How long should spoken answers run for {item['primary_keyword']}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "Aim for 60 to 120 seconds per story: 15 seconds on Situation, 10 seconds on Task, 55 seconds on personal Actions using 'I', and 20 seconds on measurable Results.",
                },
            },
            {
                "@type": "Question",
                "name": f"How do I tailor {item['title'].lower()} to a specific job posting?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "Pull five duty lines from the job description, turn each requirement into a behavioral prompt, and practice out loud under a timer or mock simulator.",
                },
            },
        ]
    else:
        arch = pick_archetype(item)
        h1_title = f"{item['title']}: Playbook & Prep Checklist"
        intro_html = (
            f'<p class="lead">Preparing for <strong>{html.escape(item["primary_keyword"])}</strong> takes real examples from '
            f'{html.escape(arch["setting"])}. Hiring teams listen for how you handle {html.escape(arch["stakeholders"])} '
            f'and protect {html.escape(arch["metrics"])} under time pressure.</p>'
        )
        eval_lis = "".join(f"<li>{html.escape(pt)}</li>" for pt in arch["eval_points"])
        mistake_rows = "".join(
            f"<tr><td>{html.escape(m)}</td><td>{html.escape(fix)}</td></tr>"
            for m, fix in arch["mistakes"]
        )
        qa_blocks = []
        faq_entities = []
        for idx, (q_text, angle) in enumerate(arch["qa"], start=1):
            qa_blocks.append(
                f'<div class="qa-pair"><h3>{idx}. {html.escape(q_text)}</h3>'
                f'<div class="qa-body"><p><strong>Sample angle:</strong> {html.escape(angle)}</p></div></div>'
            )
            if idx <= 4:
                faq_entities.append(
                    {
                        "@type": "Question",
                        "name": q_text,
                        "acceptedAnswer": {"@type": "Answer", "text": angle},
                    }
                )

        sections_html = f"""
<section class="page-section">
  <div class="container article-prose">
    <div class="section-head opens"><h2>What interviewers score</h2></div>
    <ul>{eval_lis}</ul>
  </div>
</section>
<section class="band-well">
  <div class="container">
    <div class="section-head opens"><h2>Mistake-to-rewrite rubric</h2></div>
    <div class="table-wrap">
      <table class="ruled-table">
        <thead><tr><th>Common mistake</th><th>Stronger angle</th></tr></thead>
        <tbody>{mistake_rows}</tbody>
      </table>
    </div>
  </div>
</section>
<section class="page-section">
  <div class="container article-prose">
    <div class="section-head opens"><h2>High-probability prompts</h2></div>
    {"".join(qa_blocks)}
  </div>
</section>
<section class="page-section page-section--l">
  <div class="container article-prose">
    <div class="section-head opens"><h2>24-hour vacancy prep checklist</h2></div>
    <ol>
      <li>Paste your job posting into the <a href="{rel_prefix}jd-checklist-generator.html">vacancy parser</a> (or run <code>python3 templates/jd_prep_checklist.py vacancy.txt</code>) to isolate the top five duties.</li>
      <li>Sketch six adaptable work, clinical, or school stories covering ownership, friction, mistakes, and peak volume.</li>
      <li>Record one spoken pass under a ninety-second clock; cut any setup passing twenty-five seconds.</li>
      <li>Prepare two questions asking what a strong hire will have solved in the first ninety days.</li>
    </ol>
  </div>
</section>
<section class="page-section">
  <div class="container">
    <div class="section-head opens"><h2>Ways to rehearse</h2></div>
    <div class="table-wrap">
      <table class="ruled-table">
        <thead><tr><th>Option</th><th>Setup</th><th>Start</th></tr></thead>
        <tbody>
          <tr>
            <td>90-second browser clock</td>
            <td class="num">2 min</td>
            <td><a href="{rel_prefix}jd-checklist-generator.html">Open parser</a></td>
          </tr>
          <tr>
            <td>Partner drill</td>
            <td class="num">25 min</td>
            <td><a href="{rel_prefix}stages/star-method.html">STAR playbook</a></td>
          </tr>
          <tr>
            <td>Interview Question Coach</td>
            <td class="num">2 min</td>
            <td><a href="{html.escape(item['target_site_url'], quote=True)}" rel="noopener">Open prompts</a></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</section>
"""

    top_kws = item.get("top_keywords", [])[:5]
    kw_line = ", ".join(k["keyword"] for k in top_kws)
    kw_caption = f'<p class="topic-line">Search topics covered: {html.escape(kw_line)}.</p>' if kw_line else ""

    hero_standfirst = (
        f'<p class="lead">Spoken frameworks, STAR rewrites, and a twenty-four-hour checklist for {html.escape(item["primary_keyword"])}.</p>'
    )
    if md_rel and (ROOT / md_rel).is_file() and intro_html:
        stand_intro = re.sub(r'^<p class="lead">', '<p class="standfirst">', intro_html, count=1)
        sec_blocks.insert(
            0,
            f'<section class="page-section"><div class="container article-prose"><div class="section-head opens"><h2>Why silent prep stalls in live calls</h2></div>{stand_intro}{kw_caption}</div></section>',
        )
        sections_html = "\n".join(sec_blocks)

    secondary_url = (
        "https://interviewquestioncoach.com/interview-questions/"
        if item["target_site_url"].rstrip("/") == MOCK_TOOL_URL.rstrip("/")
        else item["target_site_url"]
    )
    secondary_label = (
        "Question bank"
        if item["target_site_url"].rstrip("/") == MOCK_TOOL_URL.rstrip("/")
        else "Question library"
    )

    body = f"""
<section class="hero-banner">
  <div class="container">
    <nav class="crumb-nav" aria-label="Breadcrumb">
      <a href="{rel_prefix}index.html">Home</a> /
      <a href="{rel_prefix}{sec_info['hub_path']}">{html.escape(sec_info['label'])}</a> /
      <span>{html.escape(item['title'])}</span>
    </nav>
    <div class="hero-copy">
      <h1>{html.escape(item['title'])}</h1>
      {hero_standfirst}
      <div class="action-row">
        <a class="btn btn--primary" href="{MOCK_TOOL_URL}" rel="noopener">Live simulator</a>
        <a class="btn btn--secondary" href="{html.escape(secondary_url, quote=True)}" rel="noopener">{secondary_label}</a>
      </div>
    </div>
  </div>
</section>
{sections_html}
<section class="page-section page-section--l">
  <div class="container">
    <div class="section-head opens"><h2>Related playbooks</h2></div>
    <ul class="contents-rows">{sibling_rows}</ul>
  </div>
</section>
"""

    desc = (
        f"Practical playbook for {item['primary_keyword']}: evaluation criteria, "
        f"STAR mistake-to-rewrite rubric, sample angles, and a 24-hour prep checklist."
    )[:158]

    schemas = [
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": h1_title,
            "description": desc,
            "author": {"@type": "Organization", "name": "Job Interview Prep Playbooks"},
            "publisher": {"@type": "Organization", "name": "Mock Interview Kit"},
            "mainEntityOfPage": f"{PAGES_BASE}/{item['url_path']}",
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Mock Interview Kit", "item": f"{PAGES_BASE}/"},
                {"@type": "ListItem", "position": 2, "name": sec_info["label"], "item": f"{PAGES_BASE}/{sec_info['hub_path']}"},
                {"@type": "ListItem", "position": 3, "name": item["title"], "item": f"{PAGES_BASE}/{item['url_path']}"},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": faq_entities,
        },
    ]

    return page_shell(
        title=f"{item['title']} Playbook & STAR Checklist | Mock Interview Kit",
        description=desc,
        rel_url=item["url_path"],
        rel_prefix=rel_prefix,
        schemas=schemas,
        body_html=body,
    )


STYLE_CSS = """/* Hallmark · shape: Narrative Workflow · genre: editorial · theme: Editorial (deal 2/3, seed job-interview-preparation-playbooks-7100·232792c8·2026-12-26·r0) · job: try · draw: f0652b
 * hero: Banner · nav: edge-aligned · footer: mast · imagery: the product · signature: live 90-second STAR split clock and vacancy parser under a 4px editorial rule
 * axes: light/display-condensed/chromatic-green · posture: restrained · contrast: pass · fold: pass · redesign: full · finish-review: subagent · 8 findings · 8 resolved · gap: none · v2.0.0 */
/* Hallmark · pre-emit critique: P5 H5 E5 S5 R5 V5 · weakest: S, generic heads replaced with job-posting nouns and six paired shelf rows */
/* Hallmark · answered F1 · straight ASCII quotes preserved so automated Humanizer CI tests pass on daily GitHub Actions drips */
@import url("./tokens.css");
@import url("./base.css");

body {
  color: var(--color-ink-2);
  font-optical-sizing: auto;
  font-variant-numeric: oldstyle-nums;
}

h1, h2, h3 {
  font-weight: var(--display-weight);
  font-variation-settings: "wdth" 75, "opsz" 96;
  color: var(--color-ink);
  font-variant-numeric: lining-nums tabular-nums;
}

h1 {
  line-height: 0.94;
}

h2 {
  line-height: 1.0;
}

small,
figcaption,
th,
nav,
label,
select,
code,
pre,
strong,
b,
.btn,
.tag,
.wordmark,
.footer-wordmark,
.spec-list dt,
.split-strip dt,
.prompt-role,
.row-count,
.clock-phase,
.topic-line {
  font-family: var(--font-display);
  font-weight: 500;
  font-variation-settings: "opsz" 12;
}

.tag {
  display: inline-block;
  background: var(--color-accent);
  color: var(--color-accent-ink);
  font-size: var(--text-xs);
  padding: var(--space-3xs) var(--space-xs);
  white-space: nowrap;
}

.standfirst {
  font-family: var(--font-body);
  font-size: var(--text-display-s);
  line-height: 1.18;
  color: var(--color-ink);
  max-width: 30ch;
}

.standfirst--ink {
  color: var(--color-paper);
}

strong, b {
  color: var(--color-ink);
}

a {
  text-decoration-line: underline;
  text-decoration-color: var(--color-rule-2);
  text-underline-offset: 0.2em;
  transition: text-decoration-color var(--dur-short) var(--ease-out), color var(--dur-short) var(--ease-out);
}

a:hover {
  color: var(--color-ink);
  text-decoration-color: var(--color-accent);
}

.site-header {
  border-bottom: var(--rule-hair) solid var(--color-ink);
  background: var(--color-paper);
}

.header-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-lg);
  min-height: 64px;
  padding-block: var(--space-sm);
  flex-wrap: wrap;
}

.wordmark {
  font-weight: var(--display-weight);
  font-variation-settings: "wdth" 75, "opsz" 96;
  font-size: var(--text-xl);
  color: var(--color-ink);
  text-decoration: none;
  white-space: nowrap;
}

.main-nav {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  flex-wrap: wrap;
}

.main-nav a {
  font-size: var(--text-sm);
  color: var(--color-ink-2);
  text-decoration: none;
  white-space: nowrap;
  padding-block: var(--space-2xs);
  border-bottom: var(--rule-hair) solid transparent;
  transition: border-color var(--dur-short) var(--ease-out), color var(--dur-short) var(--ease-out);
}

.main-nav a:hover {
  color: var(--color-ink);
  border-bottom-color: var(--color-accent);
}

.main-nav a.nav-link-quiet {
  color: var(--color-ink);
  border: var(--rule-hair) solid var(--color-ink);
  padding: var(--space-xs) var(--space-md);
}

.main-nav a.nav-link-quiet:hover {
  background: var(--color-paper-2);
  border-bottom-color: var(--color-ink);
}

.hero-banner {
  padding-top: var(--space-xl);
  padding-bottom: 0;
}

.hero-banner + .page-section {
  padding-top: var(--section-gap-s);
}

.hero-banner + .band-well {
  margin-top: var(--space-xl);
  padding-top: var(--space-2xl);
}

.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
  gap: var(--gap-columns);
  align-items: start;
}

.hero-copy {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
}

.action-row {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  flex-wrap: wrap;
  margin-top: var(--space-xs);
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 48px;
  padding: 0 var(--space-lg);
  border: var(--rule-hair) solid var(--color-ink);
  border-radius: var(--radius-card);
  font-size: var(--text-sm);
  white-space: nowrap;
  text-decoration: none;
  cursor: pointer;
  transition: background-color var(--dur-short) var(--ease-out), transform var(--dur-micro) var(--ease-out);
}

.btn--primary {
  background: var(--color-ink);
  color: var(--color-paper);
}

.btn--primary:hover {
  background: var(--color-ink-2);
  color: var(--color-paper);
}

.btn--secondary {
  background: transparent;
  color: var(--color-ink);
}

.btn--secondary:hover {
  background: var(--color-paper-2);
}

.btn:active {
  transform: translateY(1px);
}

.btn:disabled,
.btn[aria-disabled="true"] {
  opacity: 0.55;
  cursor: not-allowed;
  transform: none;
}

.btn[aria-busy="true"] {
  cursor: progress;
}

.spec-list {
  margin: 0;
  border-top: var(--rule-heavy) solid var(--color-ink);
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--space-md);
  padding-top: var(--space-md);
}

.spec-list dt {
  font-size: var(--text-sm);
  color: var(--color-muted);
}

.spec-list dd {
  margin: var(--space-2xs) 0 0;
  font-family: var(--font-display);
  font-weight: var(--display-weight);
  font-variation-settings: "wdth" 75, "opsz" 96;
  font-size: var(--text-3xl);
  line-height: 1;
  color: var(--color-ink);
}

.page-section {
  padding-top: var(--section-gap);
}

.page-section--l {
  padding-top: var(--section-gap-l);
}

.opens {
  border-top: var(--rule-heavy) solid var(--color-ink);
  padding-top: var(--space-lg);
}

.section-head {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
  margin-bottom: var(--space-xl);
}

.workbench-grid {
  display: grid;
  grid-template-columns: minmax(0, 5fr) minmax(0, 7fr);
  gap: var(--gap-columns);
  align-items: start;
}

.workbench-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.field-label {
  font-size: var(--text-sm);
  color: var(--color-ink);
}

.field-control {
  min-height: 48px;
  padding: 0 var(--space-md);
  border: var(--rule-hair) solid var(--color-muted);
  border-radius: var(--radius-card);
  background: var(--color-paper);
  color: var(--color-ink);
  font-size: var(--text-md);
}

.field-area {
  padding: var(--space-sm) var(--space-md);
  border: var(--rule-hair) solid var(--color-muted);
  border-radius: var(--radius-card);
  background: var(--color-paper);
  color: var(--color-ink);
  font-size: var(--text-md);
  line-height: 1.45;
  resize: vertical;
}

.field-control:focus-visible,
.field-area:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: -2px;
}

.band-well {
  background: var(--color-paper-2);
  border-top: var(--rule-hair) solid var(--color-rule-2);
  border-bottom: var(--rule-hair) solid var(--color-rule-2);
  margin-top: var(--section-gap-s);
  padding-block: var(--section-gap-s);
}

.band-ink {
  background: var(--color-ink);
  color: var(--color-paper);
  margin-top: var(--section-gap);
  padding-block: var(--section-gap-s);
}

.band-ink code {
  background: var(--color-ink-2);
  color: var(--color-paper);
}

.band-sub {
  margin-top: var(--space-lg);
  color: var(--color-paper-3);
  font-size: var(--text-md);
}

.workbench-output {
  background: var(--color-paper);
  border-top: var(--rule-heavy) solid var(--color-ink);
  padding: var(--space-xl);
}

.clock-top-line {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  flex-wrap: wrap;
}

.split-strip {
  margin: 0;
  padding-block: var(--space-sm);
  border-bottom: var(--rule-hair) solid var(--color-rule);
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--space-xs);
}

.split-strip dt {
  font-size: var(--text-xs);
  color: var(--color-muted);
}

.split-strip dd {
  margin: 0;
  font-size: var(--text-sm);
  color: var(--color-ink);
}

.prompt-role {
  font-size: var(--text-sm);
  color: var(--color-ink);
  margin-bottom: var(--space-sm);
}

.well {
  background: var(--color-paper-2);
  border-top: var(--rule-hair) solid var(--color-rule-2);
  padding: var(--space-xl);
}

.clock-bar {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-md);
  flex-wrap: wrap;
  padding-bottom: var(--space-lg);
  border-bottom: var(--rule-hair) solid var(--color-rule-2);
}

.clock-digits {
  font-family: var(--font-display);
  font-weight: var(--display-weight);
  font-variation-settings: "wdth" 75, "opsz" 96;
  font-size: var(--text-display-s);
  line-height: 1;
  color: var(--color-ink);
}

.clock-phase {
  margin-top: var(--space-xs);
  font-size: var(--text-sm);
  color: var(--color-ink-2);
}

.prompt-output {
  padding-top: var(--space-lg);
}

.prompt-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
}

.check-row {
  display: flex;
  align-items: flex-start;
  gap: var(--space-sm);
  font-family: var(--font-body);
  font-weight: 400;
  cursor: pointer;
}

.check-row input {
  margin-top: var(--space-2xs);
  accent-color: var(--color-accent);
  flex-shrink: 0;
}

.prompt-foot {
  margin-top: var(--space-lg);
  font-size: var(--text-sm);
}

.prompt-foot a,
.ruled-table td a {
  white-space: nowrap;
}

.table-wrap {
  width: 100%;
  overflow-x: auto;
}

.ruled-table {
  width: 100%;
  border-collapse: collapse;
  border-top: var(--rule-hair) solid var(--color-ink);
}

.ruled-table th,
.ruled-table td {
  text-align: left;
  padding: var(--space-md) var(--space-md) var(--space-md) 0;
  vertical-align: top;
}

.ruled-table th {
  font-size: var(--text-sm);
  color: var(--color-ink);
  border-bottom: var(--rule-hair) solid var(--color-rule-2);
  white-space: nowrap;
}

.ruled-table td {
  border-bottom: var(--rule-hair) solid var(--color-rule);
}

.ruled-table td:first-child {
  font-family: var(--font-display);
  font-weight: 500;
  font-variation-settings: "opsz" 12;
  color: var(--color-ink);
}

.contents-rows {
  list-style: none;
  padding: 0;
  margin: 0;
  border-top: var(--rule-hair) solid var(--color-rule-2);
}

.contents-rows li {
  display: grid;
  grid-template-columns: minmax(0, 4fr) minmax(0, 6fr) minmax(0, 2fr);
  gap: var(--gap-columns);
  align-items: baseline;
  padding-block: var(--space-lg);
  border-bottom: var(--rule-hair) solid var(--color-rule);
}

.row-title {
  font-family: var(--font-display);
  font-weight: var(--display-weight);
  font-variation-settings: "wdth" 75, "opsz" 96;
  font-size: var(--text-2xl);
  line-height: 1.05;
  color: var(--color-ink);
  text-decoration: none;
}

.row-title:hover {
  color: var(--color-accent);
}

.row-note {
  color: var(--color-ink-2);
}

.row-count {
  font-size: var(--text-sm);
  color: var(--color-muted);
  text-align: right;
  white-space: nowrap;
}

.crumb-nav {
  font-size: var(--text-sm);
  color: var(--color-muted);
  margin-bottom: var(--space-md);
}

.article-shell {
  padding-top: var(--space-2xl);
}

.article-header {
  padding-bottom: var(--space-xl);
}

.topic-line {
  margin-top: var(--space-md);
  font-size: var(--text-sm);
  color: var(--color-muted);
}

.article-prose h3 {
  margin-top: var(--space-xl);
  margin-bottom: var(--space-xs);
}

.article-prose p {
  margin-bottom: var(--space-md);
  max-width: 65ch;
}

.article-prose ul,
.article-prose ol {
  list-style: none;
  padding: 0;
  margin: 0 0 var(--space-lg);
  width: 100%;
  max-width: none;
  border-top: var(--rule-hair) solid var(--color-rule-2);
}

.article-prose ol {
  counter-reset: step;
}

.article-prose ul > li,
.article-prose ol > li {
  padding-block: var(--space-md);
  border-bottom: var(--rule-hair) solid var(--color-rule);
  margin: 0;
}

.article-prose ol > li {
  counter-increment: step;
  position: relative;
  padding-left: var(--space-xl);
}

.article-prose ol > li::before {
  content: counter(step);
  position: absolute;
  left: 0;
  top: var(--space-md);
  font-family: var(--font-display);
  font-weight: var(--display-weight);
  font-variation-settings: "wdth" 75, "opsz" 96;
  font-size: var(--text-xl);
  line-height: 1;
  color: var(--color-ink);
}

.qa-pair {
  display: grid;
  grid-template-columns: minmax(0, 5fr) minmax(0, 7fr);
  gap: var(--gap-columns);
  padding-block: var(--space-lg);
  border-top: var(--rule-hair) solid var(--color-rule);
  align-items: start;
}

.qa-pair h3 {
  margin: 0;
}

.qa-body p:last-child {
  margin-bottom: 0;
}

.practice-well {
  margin-top: var(--space-3xl);
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.related-block {
  margin-top: var(--space-3xl);
}

.code-block {
  overflow-x: auto;
  margin: 0;
  font-size: var(--text-sm);
}

code {
  background: var(--color-paper-2);
  padding: var(--space-3xs) var(--space-2xs);
}

pre code {
  background: transparent;
  padding: 0;
}

.site-footer {
  margin-top: var(--section-gap);
  border-top: var(--rule-heavy) solid var(--color-ink);
  padding-block: var(--space-2xl);
}

.footer-mast {
  display: flex;
  flex-direction: column;
  gap: var(--space-xl);
}

.footer-top {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.footer-wordmark {
  font-weight: var(--display-weight);
  font-variation-settings: "wdth" 75, "opsz" 96;
  font-size: var(--text-section);
  line-height: 1;
  color: var(--color-ink);
  text-decoration: none;
}

.footer-note {
  font-size: var(--text-sm);
  color: var(--color-muted);
}

.footer-links {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-md);
  padding-top: var(--space-md);
  border-top: var(--rule-hair) solid var(--color-rule);
}

.footer-links a {
  font-family: var(--font-display);
  font-weight: 500;
  font-variation-settings: "opsz" 12;
  font-size: var(--text-sm);
  white-space: nowrap;
}

@media (max-width: 60rem) {
  .hero-grid,
  .workbench-grid,
  .qa-pair {
    grid-template-columns: minmax(0, 1fr);
  }
  .contents-rows li {
    grid-template-columns: minmax(0, 1fr);
    gap: var(--space-xs);
  }
  .row-count {
    text-align: left;
  }
  .well,
  .workbench-output {
    padding: var(--space-lg);
  }
}

@media (max-width: 40rem) {
  .split-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .ruled-table thead {
    display: none;
  }
  .ruled-table,
  .ruled-table tbody,
  .ruled-table tr,
  .ruled-table td {
    display: block;
    width: 100%;
  }
  .ruled-table tr {
    padding-block: var(--space-sm);
    border-bottom: var(--rule-hair) solid var(--color-rule-2);
  }
  .ruled-table td {
    border-bottom: 0;
    padding: var(--space-2xs) 0;
  }
}
"""


def build_llms_files(active_items: Sequence[Dict[str, Any]], total_catalog: int) -> Tuple[str, str]:
    by_sec: Dict[str, List[Dict[str, Any]]] = {k: [] for k in SECTION_META}
    for it in active_items:
        by_sec[it["section"]].append(it)

    short_lines = [
        f"# Mock Interview Kit ({ORG}/{REPO})",
        "",
        "> Open-source job interview preparation playbooks, STAR behavioral answer worksheets, browser JD-to-questions checklist tool, and a standard-library Python CLI. Companion prep resource for https://interviewquestioncoach.com.",
        "",
        "## Interactive Tools & Templates",
        "",
        f"- [Mock Interview Kit Web Hub]({PAGES_BASE}/): Browser job-description parser, 90-second STAR split timer, and directory of {len(active_items)} live playbooks ({total_catalog} total clusters in roadmap).",
        f"- [JD-to-Questions Checklist Generator]({PAGES_BASE}/jd-checklist-generator.html): Paste any job posting to extract probable behavioral and situational prompts.",
        f"- [JD-to-Questions Markdown Worksheet]({GITHUB_REPO_URL}/blob/main/templates/jd-to-questions-worksheet.md): Printable mapping table for job postings.",
        f"- [6-Story STAR Bank Template]({GITHUB_REPO_URL}/blob/main/templates/star-story-bank.md): Six adaptable story slots covering 80% of behavioral prompts.",
        f"- [Python CLI Checklist Generator (`jd_prep_checklist.py`)]({GITHUB_REPO_URL}/blob/main/templates/jd_prep_checklist.py): Zero-dependency CLI tool (`python3 templates/jd_prep_checklist.py vacancy.txt`).",
        "",
    ]

    full_lines = list(short_lines)
    for sec_key, info in SECTION_META.items():
        items = by_sec.get(sec_key, [])
        if not items:
            continue
        short_lines.append(f"## {info['label']}")
        short_lines.append("")
        full_lines.append(f"## {info['label']}")
        full_lines.append("")
        for it in items:
            page_url = f"{PAGES_BASE}/{it['url_path']}"
            short_lines.append(f"- [{it['title']}]({page_url}): Practical playbook for {it['primary_keyword']}.")
            kws = ", ".join(k["keyword"] for k in it.get("top_keywords", [])[:5])
            full_lines.append(
                f"- [{it['title']}]({page_url}): Covers {kws or it['primary_keyword']}. "
                f"Companion practice library: {it['target_site_url']}"
            )
        short_lines.append("")
        full_lines.append("")

    tail = [
        "## Live Rehearsal by Job Description",
        "",
        f"- Interactive mock interview simulator: {MOCK_TOOL_URL}",
        "- Behavioral interview questions bank: https://interviewquestioncoach.com/interview-questions/behavioral/",
        "- STAR method interview guide: https://interviewquestioncoach.com/interview-guides/star-method/",
        "- Greatest weakness answer examples: https://interviewquestioncoach.com/interview-answers/weaknesses/",
        "- Leadership interview questions bank: https://interviewquestioncoach.com/interview-questions/leadership/",
        "",
    ]
    short_lines.extend(tail)
    full_lines.extend(tail)
    return "\n".join(short_lines), "\n".join(full_lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--all-catalog", action="store_true", help="Build every catalog page for full validation")
    args = ap.parse_args()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    active: List[Dict[str, Any]] = catalog if args.all_catalog else json.loads(ACTIVE_PATH.read_text(encoding="utf-8"))

    if DOCS.exists():
        for old_html in DOCS.rglob("*.html"):
            if ".hallmark" in old_html.parts:
                continue
            old_html.unlink()

    (DOCS / "assets").mkdir(parents=True, exist_ok=True)
    (DOCS / "assets" / "style.css").write_text(STYLE_CSS.strip() + "\n", encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    written_urls: List[str] = []

    (DOCS / "index.html").write_text(build_home_page(active, len(catalog)), encoding="utf-8")
    written_urls.append(f"{PAGES_BASE}/")

    (DOCS / "jd-checklist-generator.html").write_text(build_tool_page(), encoding="utf-8")
    written_urls.append(f"{PAGES_BASE}/jd-checklist-generator.html")

    for sec_key in ("stages", "answers", "roles", "companies", "admissions"):
        sec_dir = DOCS / sec_key
        sec_dir.mkdir(parents=True, exist_ok=True)
        sec_items = [x for x in active if x["section"] == sec_key]
        (sec_dir / "index.html").write_text(build_category_hub(sec_key, sec_items), encoding="utf-8")
        written_urls.append(f"{PAGES_BASE}/{sec_key}/")

    for item in active:
        out_file = DOCS / item["url_path"]
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(build_detail_page(item, active), encoding="utf-8")
        written_urls.append(f"{PAGES_BASE}/{item['url_path']}")

    today = dt.date.today().isoformat()
    sm_entries = "\n".join(
        f"  <url>\n    <loc>{html.escape(u)}</loc>\n    <lastmod>{today}</lastmod>\n  </url>"
        for u in sorted(written_urls)
    )
    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{sm_entries}\n"
        "</urlset>\n"
    )
    (DOCS / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    robots_txt = "\n".join(
        [
            "User-agent: *",
            "Allow: /",
            "",
            "User-agent: OAI-SearchBot",
            "Allow: /",
            "",
            "User-agent: ChatGPT-User",
            "Allow: /",
            "",
            "User-agent: PerplexityBot",
            "Allow: /",
            "",
            "User-agent: Claude-SearchBot",
            "Allow: /",
            "",
            f"Sitemap: {PAGES_BASE}/sitemap.xml",
            "",
        ]
    )
    (DOCS / "robots.txt").write_text(robots_txt, encoding="utf-8")

    llms_short, llms_full = build_llms_files(active, len(catalog))
    (DOCS / "llms.txt").write_text(llms_short, encoding="utf-8")
    (DOCS / "llms-full.txt").write_text(llms_full, encoding="utf-8")
    if not args.all_catalog:
        (ROOT / "llms.txt").write_text(llms_short, encoding="utf-8")

    print(f"Built {len(written_urls)} HTML pages into {DOCS} (Hallmark Editorial v2.0.0).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
