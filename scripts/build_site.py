#!/usr/bin/env python3
"""Static PSEO site generator for Mock Interview Kit (job-interview-prep-playbooks/mock-interview-kit).

Builds:
  - docs/index.html (Main landing hub + interactive JD-to-Checklist & 90s split STAR timer)
  - docs/jd-checklist-generator.html (Standalone interactive vacancy-to-questions generator)
  - docs/{stages,answers,roles,companies,admissions}/index.html (Category hubs)
  - docs/{section}/{slug}.html for every active item in data/pages_active.json
  - docs/assets/style.css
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
QUEUE_PATH = ROOT / "data" / "pages_queue.json"

ORG = "job-interview-prep-playbooks"
REPO = "mock-interview-kit"
PAGES_BASE = f"https://{ORG}.github.io/{REPO}"
GITHUB_REPO_URL = f"https://github.com/{ORG}/{REPO}"
MOCK_TOOL_URL = "https://interviewquestioncoach.com/tools/mock-interview/"
GSC_META_CONTENT = "HqgfQrEQATXaycciOAu8GzuJP8BSRHtaR1JrgBtnApU"

SECTION_META: Dict[str, Dict[str, str]] = {
    "mock-practice": {
        "label": "Mock Practice",
        "hub_path": "index.html#playbooks",
        "heading": "Mock Interview Practice & Rehearsal Frameworks",
        "blurb": "Structured solo drills, scorecards, and spoken practice routines before live hiring rounds.",
    },
    "stages": {
        "label": "Interview Stages & Formats",
        "hub_path": "stages/index.html",
        "heading": "Interview Stages, Formats & Follow-Up Playbooks",
        "blurb": "Preparation plans for phone screens, one-way video prompts, behavioral loops, STAR timing, second rounds, and follow-up notes.",
    },
    "answers": {
        "label": "Core Answer Guides",
        "hub_path": "answers/index.html",
        "heading": "High-Stakes Interview Question Answer Frameworks",
        "blurb": "Clear, non-scripted structures for weaknesses, strengths, self-introductions, conflict stories, salary expectations, and job transitions.",
    },
    "roles": {
        "label": "Role Playbooks",
        "hub_path": "roles/index.html",
        "heading": "Role-Specific Job Interview Playbooks",
        "blurb": "Tailored prompts, mistake-to-rewrite rubrics, and sample STAR angles across healthcare, education, accounting, retail, operations, and management.",
    },
    "companies": {
        "label": "Employer Guides",
        "hub_path": "companies/index.html",
        "heading": "Company & Employer Interview Prep Guides",
        "blurb": "Hiring screen formats, workplace scenarios, and behavioral expectations at high-volume retail, logistics, hospitality, healthcare, and finance employers.",
    },
    "admissions": {
        "label": "Admissions & Programs",
        "hub_path": "admissions/index.html",
        "heading": "College, Graduate & Clinical Admissions Playbooks",
        "blurb": "Panel and MMI preparation for college, medical school, residency, nursing, pharmacy, dental, and graduate admissions interviews.",
    },
}

ROLE_ARCHETYPES: Sequence[Tuple[Sequence[str], Dict[str, Any]]] = (
    (
        ("nurse", "cna", "medical", "dental", "pharmac", "doctor", "therapist", "clinical", "caregiver", "veterinary", "patient"),
        {
            "setting": "patient care floors, outpatient clinics, and shift handoffs",
            "stakeholders": "patients, worried family members, charge nurses, and attending clinicians",
            "metrics": "medication accuracy, SBAR handoff clarity, patient wait times, and chart completion before shift end",
            "eval_points": [
                "Clinical safety judgment when two patients need attention at the exact same moment.",
                "Calm bedside de-escalation with anxious relatives when discharge or lab timelines slip.",
                "Concise SBAR communication during shift changes without burying urgent vital changes.",
                "Strict adherence to charting, infection control, and privacy rules during short-staffed shifts.",
            ],
            "mistakes": [
                ("Reciting textbook care theory with no real shift context", "Name unit type, patient load per shift, and the exact triage step you took first"),
                ("Blaming slow lab or pharmacy turnaround for family complaints", "Show how you set clear update windows at bedside and escalated delays constructively"),
                ("Saying 'we cared for the patient' across every sentence", "Specify your direct assessment, escalation call, and documentation check"),
            ],
            "qa": [
                ("Walk me through a shift when two urgent patient needs overlapped.", "Describe your 30-second clinical triage check, who you called for backup on the second room, and how both patients stabilized safely."),
                ("Tell me about calming an upset family member or patient.", "Focus on sitting at eye level, translating clinical delays into plain two-step timelines, and confirming comfort needs before leaving the room."),
                ("Describe an error or near-miss you caught during charting or med prep.", "Walk through halting the step immediately, verifying orders with the prescriber or pharmacist, and adding a double-check habit."),
                ("How do you handle a disagreement with a senior clinician or coworker?", "Anchor on patient safety data and objective vitals or protocol lines, keeping tone calm and private."),
                ("What do you do when your unit is short-staffed three shifts in a row?", "Explain how you batch routine rounds, protect high-acuity checks, and communicate early before tasks fall behind."),
                ("Why did you apply to our specific facility or department?", "Connect your current patient-volume experience to this unit's specialty population and shift rhythm."),
            ],
        },
    ),
    (
        ("teacher", "preschool", "childcare", "nanny", "tutor", "academic", "principal", "school", "education", "counselor"),
        {
            "setting": "classrooms, parent conferences, and daily learning routines",
            "stakeholders": "students with mixed learning paces, parents, co-teachers, and school administrators",
            "metrics": "reading or skill growth, classroom transition time, attendance engagement, and parent follow-through",
            "eval_points": [
                "Classroom or group management routines that prevent disruption without constant shouting or office referrals.",
                "Differentiation for learners who fall behind alongside students who finish ten minutes early.",
                "Constructive parent communication when sharing behavioral or academic concerns.",
                "Steady collaboration with aides, co-teachers, and support specialists.",
            ],
            "mistakes": [
                ("Describing teaching philosophy in abstract slogans", "Walk through one real Tuesday lesson, the disruption or gap that appeared, and how you adjusted on the spot"),
                ("Talking about a struggling student or parent with frustration", "State the observable behavior neutrally and share the two-step routine you tested with the family"),
                ("Skipping evidence of student skill progress", "Include pre- and post-check scores, calmer transition times, or completed assignments"),
            ],
            "qa": [
                ("Tell me about a lesson or activity that fell flat midway through and how you recovered.", "Show the exact five-minute pivot you made when attention dropped and how you checked comprehension before the bell."),
                ("Describe how you handled a tense conversation with a defensive parent or guardian.", "Lead with shared goals for the child, one concrete observation from the week, and a simple two-week check-in agreement."),
                ("How do you keep a group on track when two children repeatedly disrupt transitions?", "Explain visual timers, proximity cues, assigned helper roles, and private reset conversations."),
                ("Give an example of adapting plans for very different skill levels in the same room.", "Detail tiered practice stations or scaffolded prompts paired with a ten-minute small-group check."),
                ("Tell me about collaborating with a co-teacher or specialist who had a different style.", "Show how you divided prep ownership clearly and agreed on shared classroom signals."),
                ("What does your first two weeks look like when taking over a new group?", "Outline how you teach three non-negotiable routines, learn family communication preferences, and run baseline checks."),
            ],
        },
    ),
    (
        ("accountant", "bookkeeper", "payroll", "tax", "financial", "finance", "bank", "auditor", "loan", "insurance", "investment"),
        {
            "setting": "month-end closes, reconciliations, client ledgers, and compliance reviews",
            "stakeholders": "controllers, branch managers, external auditors, vendors, and account holders",
            "metrics": "close turnaround days, reconciliation variance accuracy, audit findings, and on-time filing rates",
            "eval_points": [
                "Skepticism when totals look nearly right yet hide a misclassified entry or duplicate invoice.",
                "Ability to explain financial rules or variances in plain English to non-finance managers.",
                "Discipline under fixed statutory, payroll, or quarter-end cutoffs.",
                "Integrity and fast escalation when spotting a mistake or missing documentation.",
            ],
            "mistakes": [
                ("Listing spreadsheet formulas without naming the business risk solved", "Tie every reconciliation example to dollar exposure, close speed, or audit readiness"),
                ("Claiming you have never made a data or ledger mistake", "Share a real variance you caught or corrected early and the control tab you built afterward"),
                ("Using dense accounting jargon when answering cross-team questions", "Demonstrate how you gave operations managers a simple three-line action request"),
            ],
            "qa": [
                ("Tell me about a discrepancy or billing error you uncovered that others missed.", "Quantify the dollar variance, explain the ledger cross-check that exposed it, and state the control added to prevent repeats."),
                ("Walk me through handling a tight month-end or filing deadline when inputs arrived late.", "Show how you triaged high-materiality accounts first and set clear noon cutoffs with late departments."),
                ("Describe explaining a budget variance or policy rule to someone outside finance.", "Give the plain-language analogy or one-page summary table that helped the manager act quickly."),
                ("Tell me about an accounting or reporting error you made and how you resolved it.", "Emphasize immediate disclosure to your supervisor with the correcting entry already drafted."),
                ("How do you organize recurring reconciliations so nothing slips during peak periods?", "Detail your checklist cadence, exception thresholds, and version-controlled sign-off log."),
                ("What process improvement saved your desk measurable hours?", "Cite weekly hours trimmed or early-pay discounts captured after standardizing intake templates."),
            ],
        },
    ),
    (
        ("customer", "call-center", "retail", "cashier", "server", "bartender", "hotel", "receptionist", "hospitality", "sales", "account-manager", "real-estate", "flight-attendant"),
        {
            "setting": "high-volume customer queues, phone lines, dining floors, and client pipelines",
            "stakeholders": "frustrated buyers, repeat guests, floor leads, kitchen or fulfillment crews, and account decision-makers",
            "metrics": "first-call resolution, queue wait times, repeat retention, upsell or quota attainment, and CSAT scores",
            "eval_points": [
                "Composure when a customer vents frustration over a policy or delay you did not personally cause.",
                "Speed at diagnosing the real problem in the first 30 seconds without sounding robotic.",
                "Judgment on when to offer an authorized make-good versus when to hold firm on safety or billing rules.",
                "Consistency during rush hours, holiday weekends, or end-of-quarter quota pushes.",
            ],
            "mistakes": [
                ("Saying 'the customer is always right' as a blanket rule", "Show how you validated frustration while staying inside company policy and refund limits"),
                ("Telling a three-minute story about how rude the customer was", "Keep customer behavior to one sentence and spend 60 seconds on how you guided the resolution"),
                ("Quoting sales or service wins without baseline volume", "Include daily call/table count, conversion rate, or average floor benchmark"),
            ],
            "qa": [
                ("Tell me about turning around a customer who wanted to cancel or walk out angry.", "Walk through active listening, naming what you *could* do right away, and the concrete outcome."),
                ("Describe your busiest shift or call queue rush and how you kept service standards up.", "Share how you triaged quick fixes, set honest wait expectations, and kept handoffs clean."),
                ("Give an example of saying no to an unreasonable request without escalating tension.", "Quote the calm phrasing you used to explain the boundary alongside two workable alternatives."),
                ("How do you recover when you quote wrong information or ring up an order incorrectly?", "Show fast ownership, immediate correction, and keeping the supervisor informed if credit was required."),
                ("Tell me about hitting a sales, retention, or service metric that required changing your habit.", "Compare your numbers before and after changing how you opened calls or followed up."),
                ("How do you handle a teammate who leaves restocking or ticket notes unfinished before your shift?", "Focus on protecting guest experience first, then agreeing on a five-minute shift-change check."),
            ],
        },
    ),
    (
        ("manager", "supervisor", "director", "executive", "project-manager", "human-resources", "recruiter", "marketing", "operations", "administrative", "business-analyst"),
        {
            "setting": "cross-department workflows, weekly operating reviews, staffing schedules, and stakeholder handoffs",
            "stakeholders": "direct reports, department heads, external vendors, and senior leadership",
            "metrics": "on-time delivery, team turnover, budget adherence, cycle-time reduction, and hiring or campaign targets",
            "eval_points": [
                "How clearly you translate vague leadership requests into weekly owners, deadlines, and trade-offs.",
                "Whether you address missed standards directly within days before team morale erodes.",
                "How you align partner departments that do not report to you when priorities collide.",
                "Operational discipline: running lean meetings, clean handoffs, and measurable post-mortems.",
            ],
            "mistakes": [
                ("Taking solo credit for outcomes delivered by an eight-person team", "Clarify how you set guardrails, unblocked a stuck teammate, and measured group output"),
                ("Describing conflict resolution where everyone immediately agreed with you", "Include the other team's real constraint and the practical compromise you negotiated"),
                ("Using buzzwords like 'synergy' or 'strategic alignment' instead of actions", "Name the exact schedule, budget, or process change you executed and what improved"),
            ],
            "qa": [
                ("Tell me about rescuing a project or operational target that was slipping behind schedule.", "Explain what scope you cut or resequenced, who you notified early, and the final delivery result."),
                ("Describe coaching an employee or peer whose work quality dropped.", "Walk through bringing concrete examples into a private check-in, uncovering the blocker, and setting a two-week bar."),
                ("Give an example of aligning two departments with competing priorities.", "Show how you surfaced shared numbers and agreed on a single intake or handoff rule."),
                ("Walk me through an unpopular schedule, budget, or policy rollout you led.", "Demonstrate honest explanation of the business driver plus giving the team input on execution details."),
                ("Tell me about a hiring, vendor, or planning call you got wrong.", "Own the misjudgment plainly, quantify the cost, and share the safeguard you use today."),
                ("What do you check during your first 30 days managing a new function or team?", "Cover listening sessions, bottleneck observation, quick friction fixes, and clarifying 90-day win metrics."),
            ],
        },
    ),
)

DEFAULT_ROLE_ARCHETYPE: Dict[str, Any] = {
    "setting": "daily field operations, safety routines, equipment checks, and timed service routes",
    "stakeholders": "dispatchers, shift supervisors, site clients, crew members, and safety inspectors",
    "metrics": "on-time route or job completion, zero safety incidents, first-time fix rate, and clean inspection logs",
    "eval_points": [
        "Safety compliance when a tight schedule tempts shortcuts on PPE, lockout, or pre-trip checks.",
        "Dependability on early shifts, weather disruptions, and unaccompanied field calls.",
        "Clear troubleshooting sequence before replacing expensive parts or escalating to a lead.",
        "Respectful communication with site contacts, residents, or warehouse crews.",
    ],
    "mistakes": [
        ("Bragging about finishing fast by bending a standard procedure", "Show how you hit productivity targets while keeping every safety and inspection step intact"),
        ("Giving one-word answers ('I just fix it and move on')", "Walk through your three-step diagnostic routine and one concrete tough job from the past year"),
        ("Blaming dispatch or broken gear without showing how you adapted", "Explain how you flagged the equipment fault early and resequenced stops to save the shift"),
    ],
    "qa": [
        ("Tell me about a time you spotted a safety hazard or equipment issue before an accident happened.", "Name the exact fault spotted during inspection, how you tagged or halted operation, and the repair outcome."),
        ("Describe a shift where weather, traffic, or a breakdown threw off your schedule.", "Show how you updated dispatch/clients early and prioritized time-critical stops."),
        ("Walk me through diagnosing a stubborn problem when the first fix did not work.", "Detail your systematic elimination steps and how you documented the root cause."),
        ("Give an example of dealing with a frustrated property owner, receiver, or coworker on site.", "Keep tone steady, explain safety or work-order scope plainly, and confirm next steps."),
        ("Tell me about a mistake you made on a job and how you handled it.", "Focus on immediate reporting, fixing the work properly, and adding a pre-departure check."),
        ("How do you keep quality steady during repetitive or physically demanding shifts?", "Share your pacing routine, staging checklist, and mid-shift verification habit."),
    ],
}


def pick_archetype(item: Dict[str, Any]) -> Dict[str, Any]:
    slug = item["slug"].lower()
    title = item["title"].lower()
    section = item["section"]

    if section == "companies":
        if slug in {"amazon", "ups", "fedex", "usps"}:
            return {
                "setting": f"{item['entity_label']} fulfillment centers, delivery routes, and leadership behavioral loops",
                "stakeholders": "shift managers, dispatch leads, warehouse associates, and doorstep customers",
                "metrics": "packages delivered safely per route, scan accuracy, attendance reliability, and ownership examples",
                "eval_points": [
                    f"Concrete ownership stories matching {item['entity_label']} operational standards without blaming traffic or prior shifts.",
                    "Safety-first habits during peak parcel volume, bad weather, or tight dock windows.",
                    "Data-backed STAR examples showing what *you* changed, measured, and delivered.",
                    "Dependability on attendance, physical pacing, and helping teammates clear bottlenecks.",
                ],
                "mistakes": [
                    ("Speaking in 'we' abstractions during behavioral loops", "Use 'I' verbs and include volume numbers (stops per day, error rate, minutes saved)"),
                    ("Saying you would rush through a safety check to beat a delivery clock", "State clearly that vehicle, lifting, and site safety never get traded for a five-minute shortcut"),
                    ("Reusing the exact same workplace anecdote for three prompts", "Prepare six distinct stories in your STAR bank before interview day"),
                ],
                "qa": [
                    (f"Why do you want to work at {item['entity_label']}, and what do you expect day-to-day?", "Show realistic awareness of shift pace, physical or operational targets, and steady growth opportunities."),
                    ("Tell me about a time you took ownership of a problem outside your normal station or route.", "Walk through spotting the bottleneck, confirming safety, and clearing the backlog."),
                    ("Describe a time you had to make a quick decision without a supervisor nearby.", "Explain the safety and customer rules you weighed and how you logged the call afterward."),
                    ("Give an example of meeting a demanding daily quota or deadline.", "Share your staging or organization habit that kept speed high without scan or damage errors."),
                    ("Tell me about a time you received critical feedback on your speed or accuracy.", "Show zero defensiveness, the habit change you tested the very next shift, and improved metrics."),
                    ("How would you handle a frustrated customer or blocked delivery access?", "Focus on calm de-escalation, following standard contact attempts, and accurate status logging."),
                ],
            }
        if slug in {"deloitte", "kpmg", "pwc", "ey", "jpmorgan", "wells-fargo", "bank-of-america", "morgan-stanley", "goldman-sachs"}:
            return ROLE_ARCHETYPES[2][1]
        if slug in {"cvs", "walgreens", "kaiser-permanente", "mayo-clinic", "hca"}:
            return ROLE_ARCHETYPES[0][1]
        return {
            "setting": f"{item['entity_label']} store floors, drive-thru or register lanes, and shift huddles",
            "stakeholders": "guests, shift supervisors, store managers, and opening or closing crew members",
            "metrics": "guest wait times, order or register accuracy, friendliness during peak rushes, and schedule reliability",
            "eval_points": [
                f"Warm, unhurried guest hospitality even when {item['entity_label']} lines stretch during peak hours.",
                "Team reliability: showing up on time, communicating schedule conflicts early, and pitching in on prep or restocking.",
                "Coachability when learning POS terminals, food-safety timers, or merchandising standards.",
                "Calm recovery when an order comes out wrong or an item is out of stock.",
            ],
            "mistakes": [
                ("Saying you only want the job because it is close to your house", f"Mention one specific thing you respect about how {item['entity_label']} runs its stores or treats guests"),
                ("Freezing when asked for an example if this is your first job", "Pull a real story from school projects, sports, volunteering, or babysitting where people counted on you"),
                ("Getting defensive when asked how you handle a rude shopper", "Focus on listening first, replacing or fixing the item fast, and looping in a shift lead when needed"),
            ],
            "qa": [
                (f"Why did you apply to {item['entity_label']}?", "Connect a genuine observation as a customer to the fast, team-oriented shift rhythm you enjoy."),
                ("Tell me about a time you helped a customer or classmate who was frustrated.", "Keep setup under 15 seconds and focus on your calm tone and immediate fix."),
                ("How do you stay organized during a rush when three things need attention at once?", "Explain how you greet the person in front of you, clear safety/perishable tasks, and ask a teammate for backup."),
                ("Describe a time you worked on a team where someone was not pulling their weight.", "Show how you kept customer service moving first and communicated directly without drama."),
                ("What availability do you have for early mornings, evenings, or weekends?", "State your real weekly windows honestly so scheduling starts without surprises."),
                ("Tell me about learning a new skill or routine quickly.", "Give a concrete example of shadowing once, writing quick reminders, and working solo within days."),
            ],
        }

    if section == "admissions":
        return {
            "setting": f"{item['entity_label']} faculty panels, alumni conversations, and ethical scenario stations",
            "stakeholders": "admissions committee faculty, practicing clinicians or alumni interviewers, and student ambassadors",
            "metrics": "authentic motivation, reflection on hands-on experience, ethical reasoning, and program fit",
            "eval_points": [
                f"Evidence that you understand daily realities of {item['entity_label']} beyond prestige or family pressure.",
                "Reflective maturity: what a setback, research dead-end, or patient/community interaction changed in your thinking.",
                "Balanced reasoning on ethical dilemmas where two legitimate priorities conflict.",
                "Specific reasons why this curriculum, clinical rotation model, or campus community fits your goals.",
            ],
            "mistakes": [
                ("Repeating your personal statement essay word for word", "Pick fresh moments from recent shadowing, service, or work and discuss what surprised you"),
                ("Giving one-sided absolutist answers on ethical scenario prompts", "Acknowledge both competing duties first, ask clarifying questions, and explain your decision criteria"),
                ("Naming generic rankings when asked 'Why our program?'", "Reference two concrete curriculum structures, clinics, or student initiatives and how you will contribute"),
            ],
            "qa": [
                (f"Tell me about yourself and what drew you toward {item['entity_label']}.", "Trace two formative hands-on experiences that tested your interest in the real day-to-day work."),
                ("Why our institution specifically?", "Connect a concrete curriculum structure, community population, or lab track to your past preparation."),
                ("Tell me about a meaningful failure or academic/personal setback.", "Own what was inside your control, explain the study or communication habit you changed, and show later results."),
                ("Walk me through an ethical dilemma or gray-area decision you faced.", "Weigh impact on each person involved, cite confidentiality or fairness principles, and explain your choice."),
                ("Describe an experience working with people from backgrounds very different from yours.", "Focus on what you listened for, an assumption you had to adjust, and the shared outcome."),
                ("What will you do if you are not admitted this cycle?", "Answer calmly with a concrete growth plan that reinforces commitment without sounding defeated."),
            ],
        }

    if section == "answers":
        return {
            "setting": "recruiter phone screens, hiring manager rounds, and final behavioral panels",
            "stakeholders": "recruiters screening for red flags, direct hiring managers, and cross-team peers",
            "metrics": "60-to-90-second conciseness, direct relevance to the job ad, and verifiable proof points",
            "eval_points": [
                "Directness in the first sentence without thirty seconds of nervous disclaimers.",
                "Relevance: tying your answer directly to the top two requirements in the target job posting.",
                "Self-awareness backed by an actual workplace habit, number, or recent project.",
                "Clean landing: knowing when to stop talking once your proof point is on the table.",
            ],
            "mistakes": [
                ("Memorizing a generic internet template word for word", "Swap in one real metric, stakeholder type, and constraint from your own recent work or school term"),
                ("Rambling past two minutes because you aren't sure the answer landed", "Use a three-beat structure (claim, brief proof, tie to this vacancy) and stop at 75 seconds"),
                ("Badmouthing a former boss or employer while explaining your answer", "Frame transitions and friction around scope, growth, or process habits you control"),
            ],
            "qa": [
                (f"Core prompt: {item['primary_keyword'].capitalize()}", "Lead with one clear claim in 15 seconds, back it with one concrete recent example, and connect it to this role's top priority."),
                ("Follow-up probe: Can you give me a specific recent example of that?", "Keep a 60-second mini-STAR example ready with an actual timeline and measurable result."),
                ("Follow-up probe: How would your last supervisor describe you on this front?", "Cite real feedback from a performance check-in or thank-you note instead of guessing."),
                ("Follow-up probe: How does that apply to our open position?", "Reference one exact duty line from the job description and how you handled comparable volume."),
                ("Variant for students or first-time applicants:", "Use capstone teams, clinical rotations, campus jobs, or volunteer leadership with clear personal ownership."),
                ("Variant for career changers:", "Bridge transferable volume, client handling, or compliance discipline directly to the new environment."),
            ],
        }

    if section == "stages":
        return {
            "setting": f"{item['title'].lower()} across phone screens, video calls, and on-site loops",
            "stakeholders": "talent acquisition recruiters, hiring managers, and panel interviewers",
            "metrics": "clear 90-second pacing, tailored vacancy examples, and sharp first-90-day questions",
            "eval_points": [
                "Preparation depth: whether you read beyond the job title and understood the team's daily bottleneck.",
                "Structured delivery under time limits without rambling or giving one-sentence dead ends.",
                "Professional follow-through before, during, and within 24 hours after the conversation.",
                "Two-way curiosity shown through specific questions about success in the first 90 days.",
            ],
            "mistakes": [
                ("Showing up without extracting the five core requirements from the job ad", "Spend ten minutes turning the posting's duty bullets into likely prompts before the call"),
                ("Treating early phone or video screens as casual chats", "Keep your six-story STAR bank and role metrics in front of you from the very first 15-minute call"),
                ("Leaving the call without confirming timeline or asking thoughtful questions", "Prepare two role-specific questions tied to current team bottlenecks"),
            ],
            "qa": [
                ("Walk me through your background and why this opening makes sense right now.", "Use a 75-second Present-Past-Future arc tied directly to the top two requirements in the posting."),
                ("What stood out to you in our job description?", "Name two concrete responsibilities from the ad and briefly match each to work you have already delivered."),
                ("Tell me about a recent high-pressure week and how you kept priorities straight.", "Deliver a 90-second STAR story emphasizing trade-offs communicated early and quality protected."),
                ("Describe a disagreement or miscommunication at work and how you cleared it up.", "Focus on listening for the real constraint and agreeing on a repeatable handoff step."),
                ("What do you hope to accomplish in your first 90 days if hired?", "Pair fast learning of existing workflows in month one with owning a recurring team headache by month three."),
                ("What questions do you have for me before we wrap up?", "Ask what separates good hires from standout hires during their first quarter on this team."),
            ],
        }

    for keywords, arch in ROLE_ARCHETYPES:
        if any(k in slug or k in title for k in keywords):
            return arch
    return DEFAULT_ROLE_ARCHETYPE


def inline_md(text: str, rel_prefix: str = "") -> str:
    """Convert simple inline Markdown (code, bold, italic, links) safely to HTML."""
    escaped = html.escape(text, quote=False)

    def repl_code(m: re.Match[str]) -> str:
        return f"<code>{m.group(1)}</code>"

    escaped = re.sub(r"`([^`]+)`", repl_code, escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)

    def repl_link(m: re.Match[str]) -> str:
        label, url = m.group(1), m.group(2)
        if url.startswith(("http://", "https://")):
            return f'<a href="{html.escape(url, quote=True)}" rel="noopener">{label}</a>'
        # Map relative repo markdown links to GitHub or sibling HTML pages
        clean_u = url.lstrip("./")
        while clean_u.startswith("../"):
            clean_u = clean_u[3:]
        if clean_u.startswith("templates/"):
            return f'<a href="{rel_prefix}jd-checklist-generator.html">{label}</a>'
        if clean_u.startswith("playbooks/"):
            html_u = clean_u[len("playbooks/") : -3] + ".html"
            return f'<a href="{rel_prefix}{html_u}">{label}</a>'
        if clean_u.endswith(".md") and "/" not in clean_u:
            return f'<a href="{ clean_u[:-3] }.html">{label}</a>'
        return f'<a href="{GITHUB_REPO_URL}/blob/main/{clean_u}" rel="noopener">{label}</a>'

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, escaped)
    return escaped


def render_markdown_body(md_text: str, rel_prefix: str) -> Tuple[str, str]:
    """Convert our structured Markdown playbook into semantic HTML, returning (h1, body_html)."""
    lines = md_text.splitlines()
    h1_title = ""
    out: List[str] = []
    in_ul = False
    in_ol = False
    in_table = False
    table_rows: List[List[str]] = []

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
        out.append('<div class="table-wrap"><table>')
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
            out.append(f"<h2>{inline_md(line[3:].strip(), rel_prefix)}</h2>")
            continue
        if line.startswith("### "):
            close_lists()
            out.append(f"<h3>{inline_md(line[4:].strip(), rel_prefix)}</h3>")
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
        out.append(f"<p>{inline_md(line, rel_prefix)}</p>")

    close_lists()
    flush_table()
    return h1_title, "\n".join(out)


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
  <meta name="theme-color" content="#1e3a8a" />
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
<header class="topbar">
  <div class="wrap topbar-inner">
    <a class="site-brand" href="{rel_prefix}index.html">
      <span class="brand-mark">MIK</span>
      <span>Mock Interview Kit</span>
    </a>
    <nav class="topnav" aria-label="Primary navigation">
      <a href="{rel_prefix}jd-checklist-generator.html">JD Checklist Tool</a>
      <a href="{rel_prefix}stages/index.html">Stages</a>
      <a href="{rel_prefix}answers/index.html">Answers</a>
      <a href="{rel_prefix}roles/index.html">Roles</a>
      <a href="{rel_prefix}companies/index.html">Employers</a>
      <a href="{rel_prefix}admissions/index.html">Admissions</a>
      <a class="nav-cta" href="{MOCK_TOOL_URL}" rel="noopener">Live Mock Simulator</a>
    </nav>
  </div>
</header>
<main class="wrap">
{body_html}
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <div>
      <strong>Mock Interview Kit</strong> by <a href="{GITHUB_REPO_URL}" rel="noopener">{ORG}/{REPO}</a>.
      Open-source STAR worksheets, Python JD parser, and job interview playbooks (MIT License).
    </div>
    <div class="footer-links">
      <a href="{rel_prefix}jd-checklist-generator.html">Vacancy Worksheet</a>
      <a href="{rel_prefix}llms.txt">llms.txt</a>
      <a href="{rel_prefix}sitemap.xml">Sitemap</a>
      <a href="{MOCK_TOOL_URL}" rel="noopener">Interview Question Coach</a>
    </div>
  </div>
</footer>
</body>
</html>
"""


INTERACTIVE_WIDGET_HTML = """
<section class="tool-card" id="jd-tool">
  <div class="tool-header">
    <div>
      <span class="eyebrow">Interactive Vacancy Parser &amp; 90s Split Timer</span>
      <h2>Turn Any Job Description into a Spoken Rehearsal Checklist</h2>
      <p class="muted">Paste the responsibilities from a job posting (or load a sample vacancy) to extract probable behavioral questions, map six STAR stories, and practice under a 90-second split clock.</p>
    </div>
  </div>
  <div class="preset-bar">
    <span>Load sample posting:</span>
    <button type="button" class="chip-btn" data-preset="nurse">Registered Nurse (Med-Surg)</button>
    <button type="button" class="chip-btn" data-preset="retail">Store Shift Supervisor</button>
    <button type="button" class="chip-btn" data-preset="accountant">Staff Accountant</button>
    <button type="button" class="chip-btn" data-preset="support">Customer Support Specialist</button>
  </div>
  <div class="tool-grid">
    <div class="tool-input-col">
      <label class="field-label" for="jd-role-input">Target job title</label>
      <input id="jd-role-input" class="text-input" type="text" value="Clinic Operations Supervisor" />
      <label class="field-label" for="jd-text-input">Paste job description responsibilities &amp; qualifications</label>
      <textarea id="jd-text-input" class="area-input" rows="8">- Supervise 8 front-desk coordinators in a fast-paced outpatient clinic.
- De-escalate patient scheduling and billing complaints while following HIPAA privacy rules.
- Reconcile daily co-pay batches with strict attention to detail and accuracy.
- Coordinate shift handoffs with nursing leads and onboard new hires.</textarea>
      <div class="btn-row">
        <button type="button" class="btn-primary" id="jd-build-btn">Build My Prep Checklist</button>
        <button type="button" class="btn-secondary" id="jd-download-btn">Download .md Plan</button>
      </div>
    </div>
    <div class="tool-output-col">
      <div class="timer-box">
        <div class="timer-top">
          <div>
            <div class="timer-readout" id="star-clock">01:30</div>
            <div class="timer-beat" id="star-beat">Ready: Situation (first 15s)</div>
          </div>
          <div class="btn-row">
            <button type="button" class="btn-primary" id="timer-toggle-btn">Start 90s Drill</button>
            <button type="button" class="btn-secondary" id="timer-reset-btn">Reset</button>
          </div>
        </div>
        <div class="beat-bar">
          <span>0-15s Situation</span>
          <span>15-25s Task</span>
          <span>25-70s Action ("I")</span>
          <span>70-90s Result (#)</span>
        </div>
      </div>
      <div id="jd-checklist-output" class="checklist-panel" aria-live="polite"></div>
    </div>
  </div>
</section>
<script>
(function() {
  var PRESETS = {
    nurse: {
      role: "Registered Nurse - Acute Med-Surg Unit",
      text: "- Deliver bedside care for 4 to 5 acute post-op patients per 12-hour shift.\\n- Communicate patient status changes clearly using SBAR during shift handoffs.\\n- Calm anxious patients and family members during delayed discharges.\\n- Maintain strict medication administration accuracy and HIPAA compliance."
    },
    retail: {
      role: "Retail Store Shift Supervisor",
      text: "- Lead a floor crew of 6 to 10 associates during fast-paced weekend rushes.\\n- De-escalate customer return complaints and keep checkout wait times low.\\n- Reconcile closing cash drawers and inventory cycle counts accurately.\\n- Coach new hires on POS procedures and coordinate freight unloading."
    },
    accountant: {
      role: "Staff Accountant - Multi-Location Operations",
      text: "- Prepare month-end journal entries and bank reconciliations under tight deadlines.\\n- Audit vendor invoices for accuracy, policy compliance, and cost-center coding.\\n- Collaborate across regional branch managers to resolve expense variances.\\n- Support external audit requests and improve recurring close checklists."
    },
    support: {
      role: "Customer Service & Billing Specialist",
      text: "- Handle 55+ inbound customer calls daily in a high-volume service queue.\\n- Resolve billing disputes and explain policy boundaries calmly to upset callers.\\n- Document account updates accurately and escalate recurring product bugs.\\n- Partner with fulfillment teams on delayed shipment handoffs."
    }
  };

  var RULES = [
    {
      label: "Leadership, coaching & supervision",
      keys: ["lead", "supervis", "manage", "coach", "mentor", "onboard", "hire", "train", "crew"],
      q: "Tell me about coaching a teammate whose quality slipped, or guiding a group through an unpopular schedule change."
    },
    {
      label: "Customer, patient, or client de-escalation",
      keys: ["patient", "customer", "client", "guest", "caller", "de-escalat", "complaint", "service", "family"],
      q: "Describe calming an upset customer, patient, or caller when policy prevented giving them what they demanded."
    },
    {
      label: "Prioritization in fast-paced peaks",
      keys: ["fast-paced", "deadline", "rush", "high-volume", "urgent", "competing", "shift", "12-hour"],
      q: "Walk me through a day when three urgent priorities collided. What did you delay and who did you notify?"
    },
    {
      label: "Accuracy, safety & compliance",
      keys: ["accura", "detail", "hipaa", "complian", "reconcil", "audit", "cash", "medication", "policy"],
      q: "Tell me about an error you caught or made in records, billing, or operations, and the safeguard you added afterward."
    },
    {
      label: "Cross-team handoffs & collaboration",
      keys: ["handoff", "collaborat", "coordinat", "partner", "branch", "sbar", "escalat"],
      q: "Give an example of fixing a recurring handoff breakdown with another shift or department."
    }
  ];

  var roleEl = document.getElementById("jd-role-input");
  var textEl = document.getElementById("jd-text-input");
  var outEl = document.getElementById("jd-checklist-output");
  var lastMd = "";

  function buildChecklist() {
    var role = (roleEl.value || "Target Role").trim();
    var raw = textEl.value || "";
    var low = raw.toLowerCase();
    var hits = [];
    RULES.forEach(function(r) {
      var m = r.keys.filter(function(k) { return low.indexOf(k) !== -1; });
      if (m.length) hits.push({ rule: r, count: m.length });
    });
    if (!hits.length) hits.push({ rule: RULES[1], count: 1 }, { rule: RULES[2], count: 1 });
    hits.sort(function(a, b) { return b.count - a.count; });

    var htmlOut = "<h3>Tailored prompts for " + role.replace(/[<>&]/g, "") + "</h3><ul class='check-list'>";
    var mdLines = ["# Prep Checklist: " + role, "", "## High-Probability Prompts"];
    hits.forEach(function(h) {
      htmlOut += "<li><label><input type='checkbox' /> <span><strong>" + h.rule.label + ":</strong> " + h.rule.q + "</span></label></li>";
      mdLines.push("- [ ] (" + h.rule.label + ") " + h.rule.q);
    });
    htmlOut += "<li><label><input type='checkbox' /> <span><strong>Role fit:</strong> Walk me through your background and why this specific opening caught your eye.</span></label></li>";
    htmlOut += "<li><label><input type='checkbox' /> <span><strong>Self-management:</strong> What workflow habit have you worked to improve, and what safeguard keeps it on track?</span></label></li>";
    htmlOut += "</ul><p class='tool-foot'>Ready to test your answers out loud? <a href='https://interviewquestioncoach.com/tools/mock-interview/' rel='noopener'>Run a live follow-up session on Interview Question Coach</a>.</p>";
    mdLines.push("- [ ] Walk me through your background and why this opening caught your eye.");
    mdLines.push("- [ ] What workflow habit have you worked to improve, and what safeguard keeps it on track?");
    mdLines.push("", "Practice with follow-up probes: https://interviewquestioncoach.com/tools/mock-interview/");
    lastMd = mdLines.join("\\n");
    outEl.innerHTML = htmlOut;
  }

  document.querySelectorAll("[data-preset]").forEach(function(btn) {
    btn.addEventListener("click", function() {
      var p = PRESETS[btn.getAttribute("data-preset")];
      if (p) {
        roleEl.value = p.role;
        textEl.value = p.text;
        buildChecklist();
      }
    });
  });

  document.getElementById("jd-build-btn").addEventListener("click", buildChecklist);
  document.getElementById("jd-download-btn").addEventListener("click", function() {
    if (!lastMd) buildChecklist();
    var blob = new Blob([lastMd], { type: "text/markdown;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "interview-prep-checklist.md";
    a.click();
  });

  var totalSec = 90;
  var leftSec = 90;
  var timerId = null;
  var clockEl = document.getElementById("star-clock");
  var beatEl = document.getElementById("star-beat");
  var toggleBtn = document.getElementById("timer-toggle-btn");

  function renderClock() {
    var m = Math.floor(leftSec / 60);
    var s = leftSec % 60;
    clockEl.textContent = (m < 10 ? "0" + m : m) + ":" + (s < 10 ? "0" + s : s);
    var elapsed = totalSec - leftSec;
    if (leftSec === 0) beatEl.textContent = "Time up (90s): land your Result sentence cleanly.";
    else if (elapsed < 15) beatEl.textContent = "0-15s Situation: name setting + stakes in 2 sentences.";
    else if (elapsed < 25) beatEl.textContent = "15-25s Task: state your exact target or responsibility.";
    else if (elapsed < 70) beatEl.textContent = "25-70s Action: walk through 2-3 'I' decisions.";
    else beatEl.textContent = "70-90s Result: cite the metric, outcome, or lasting fix.";
  }

  toggleBtn.addEventListener("click", function() {
    if (timerId) {
      clearInterval(timerId);
      timerId = null;
      toggleBtn.textContent = "Resume Drill";
      return;
    }
    if (leftSec === 0) leftSec = totalSec;
    toggleBtn.textContent = "Pause";
    timerId = setInterval(function() {
      leftSec = Math.max(0, leftSec - 1);
      renderClock();
      if (leftSec === 0) {
        clearInterval(timerId);
        timerId = null;
        toggleBtn.textContent = "Restart 90s";
      }
    }, 1000);
  });

  document.getElementById("timer-reset-btn").addEventListener("click", function() {
    if (timerId) clearInterval(timerId);
    timerId = null;
    leftSec = totalSec;
    toggleBtn.textContent = "Start 90s Drill";
    renderClock();
  });

  buildChecklist();
})();
</script>
"""


def build_detail_page(
    item: Dict[str, Any],
    active_items: Sequence[Dict[str, Any]],
) -> str:
    rel_prefix = "../"
    sec_info = SECTION_META[item["section"]]
    md_rel = item.get("markdown_playbook")

    siblings = [
        x
        for x in active_items
        if x["url_path"] != item["url_path"] and (x["section"] == item["section"] or x["wave"] == 1)
    ][:6]

    sibling_links = "".join(
        f'<li><a href="{rel_prefix}{s["url_path"]}">{html.escape(s["title"])}</a> '
        f'<span class="pill">{html.escape(SECTION_META[s["section"]]["label"])}</span></li>'
        for s in siblings
    )

    top_kws = item.get("top_keywords", [])[:6]
    kw_chips = "".join(
        f'<span class="kw-chip">{html.escape(k["keyword"])}</span>' for k in top_kws
    )

    if md_rel and (ROOT / md_rel).is_file():
        raw_md = (ROOT / md_rel).read_text(encoding="utf-8")
        h1_title, content_html = render_markdown_body(raw_md, rel_prefix)
        faq_entities = [
            {
                "@type": "Question",
                "name": f"How long should my spoken answers be for {item['primary_keyword']}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "Aim for 60 to 120 seconds per story: 15 seconds on Situation, 10 seconds on Task, 55 seconds on personal Actions using 'I', and 20 seconds on measurable Results.",
                },
            },
            {
                "@type": "Question",
                "name": f"How do I tailor {item['title'].lower()} to a specific job description?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "Extract five to seven duty lines from the job posting, translate each requirement into a behavioral or situational prompt, and rehearse out loud with a timer or an interactive mock simulator.",
                },
            },
        ]
    else:
        arch = pick_archetype(item)
        h1_title = f"{item['title']}: Practical Playbook, Answer Frameworks & Prep Checklist"

        eval_lis = "".join(f"<li>{html.escape(pt)}</li>" for pt in arch["eval_points"])
        mistake_rows = "".join(
            f"<tr><td>{html.escape(m)}</td><td>{html.escape(fix)}</td></tr>"
            for m, fix in arch["mistakes"]
        )
        qa_blocks = []
        faq_entities = []
        for idx, (q_text, angle) in enumerate(arch["qa"], start=1):
            qa_blocks.append(
                f"<h3>{idx}. {html.escape(q_text)}</h3>\n"
                f"<p><strong>How to angle your answer:</strong> {html.escape(angle)}</p>"
            )
            if idx <= 4:
                faq_entities.append(
                    {
                        "@type": "Question",
                        "name": q_text,
                        "acceptedAnswer": {"@type": "Answer", "text": angle},
                    }
                )

        content_html = f"""
<p class="lead">Preparing for <strong>{html.escape(item['primary_keyword'])}</strong> takes concrete proof from {html.escape(arch['setting'])}. Hiring teams listen for how you work with {html.escape(arch['stakeholders'])} and protect {html.escape(arch['metrics'])} when schedules tighten.</p>

<h2>What interviewers score in {html.escape(item['entity_label'].lower())} rounds</h2>
<ul>
  {eval_lis}
</ul>

<h2>STAR timing &amp; mistake-to-rewrite rubric</h2>
<p>Keep spoken stories inside 90 to 120 seconds: two sentences of context (Situation + Task), two or three personal decisions ("I" Actions), and one verifiable outcome (Result).</p>
<div class="table-wrap">
  <table>
    <thead><tr><th>Common interview mistake</th><th>Stronger reframed angle</th></tr></thead>
    <tbody>{mistake_rows}</tbody>
  </table>
</div>

<h2>High-probability questions and answer angles</h2>
{"".join(qa_blocks)}

<h2>24-hour prep plan for your specific job posting</h2>
<ol>
  <li>Paste your target vacancy into the <a href="{rel_prefix}jd-checklist-generator.html">JD-to-Questions Checklist Generator</a> (or run <code>python3 templates/jd_prep_checklist.py vacancy.txt</code> locally) to isolate the top five pressures of the role.</li>
  <li>Map six real examples from your work, clinical rotations, school projects, or volunteer shifts so you cover ownership, conflict, error recovery, and peak volume without repeating one anecdote.</li>
  <li>Record one spoken pass on your phone with a 90-second timer; trim any setup that passes 25 seconds before your first personal action.</li>
  <li>Prepare two direct questions asking the interviewer what a strong hire will have solved in the first 90 days.</li>
</ol>

<h2>Ways to rehearse before the call</h2>
<div class="table-wrap">
  <table>
    <thead><tr><th>Option</th><th>Setup time</th><th>Best for</th></tr></thead>
    <tbody>
      <tr>
        <td>Solo 90-second split timer</td>
        <td>10 min</td>
        <td>Trimming long backstories with the <a href="{rel_prefix}jd-checklist-generator.html">browser split clock</a></td>
      </tr>
      <tr>
        <td>Partner follow-up drill</td>
        <td>25 min</td>
        <td>Having a friend interrupt whenever you say "we" instead of naming your exact task</td>
      </tr>
      <tr>
        <td>Vacancy-tailored simulator on Interview Question Coach</td>
        <td>2 min</td>
        <td>Practicing full question sets in the <a href="{html.escape(item['target_site_url'], quote=True)}" rel="noopener">{html.escape(item['title'])} library</a> and answering live follow-ups in the <a href="{MOCK_TOOL_URL}" rel="noopener">mock interview tool</a></td>
      </tr>
    </tbody>
  </table>
</div>
"""

    kw_panel = (
        f'<div class="kw-panel"><strong>Common candidate search topics covered:</strong> '
        f'<div class="kw-list">{kw_chips}</div></div>'
        if kw_chips
        else ""
    )

    body = f"""
<nav class="breadcrumbs" aria-label="Breadcrumb">
  <a href="{rel_prefix}index.html">Mock Interview Kit</a> &rsaquo;
  <a href="{rel_prefix}{sec_info['hub_path']}">{html.escape(sec_info['label'])}</a> &rsaquo;
  <span>{html.escape(item['title'])}</span>
</nav>
<article class="playbook-article">
  <header class="article-head">
    <span class="eyebrow">{html.escape(sec_info['label'])} Playbook</span>
    <h1>{html.escape(h1_title)}</h1>
    {kw_panel}
  </header>
  {content_html}
  <section class="cta-panel">
    <h2>Rehearse these prompts against your exact job description</h2>
    <p>Reading sample angles builds familiarity; speaking under follow-up probes builds composure. Compare more examples on <a href="{html.escape(item['target_site_url'], quote=True)}" rel="noopener">{html.escape(item['title'])} at Interview Question Coach</a> or paste your vacancy into the <a href="{MOCK_TOOL_URL}" rel="noopener">interactive mock interview simulator</a>.</p>
  </section>
  <section class="related-panel">
    <h2>Related playbooks in this kit</h2>
    <ul class="related-list">{sibling_links}</ul>
  </section>
</article>
"""

    desc = (
        f"Practical playbook for {item['primary_keyword']}: what hiring teams score, "
        f"STAR mistake-to-rewrite rubric, sample answer angles, and a 24-hour vacancy prep checklist."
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
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": sec_info["label"],
                    "item": f"{PAGES_BASE}/{sec_info['hub_path']}",
                },
                {
                    "@type": "ListItem",
                    "position": 3,
                    "name": item["title"],
                    "item": f"{PAGES_BASE}/{item['url_path']}",
                },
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


def build_category_hub(section: str, items: Sequence[Dict[str, Any]]) -> str:
    info = SECTION_META[section]
    rel_prefix = "../"
    cards = "".join(
        f'<li class="hub-card">'
        f'<a class="hub-card-title" href="{rel_prefix}{it["url_path"]}">{html.escape(it["title"])}</a>'
        f'<p class="muted">Focus: {html.escape(it["primary_keyword"])} &middot; '
        f'<a href="{html.escape(it["target_site_url"], quote=True)}" rel="noopener">Companion answers</a></p>'
        f"</li>"
        for it in items
    )

    body = f"""
<nav class="breadcrumbs" aria-label="Breadcrumb">
  <a href="{rel_prefix}index.html">Mock Interview Kit</a> &rsaquo;
  <span>{html.escape(info['label'])}</span>
</nav>
<section class="hero-compact">
  <span class="eyebrow">{html.escape(info['label'])} Directory</span>
  <h1>{html.escape(info['heading'])}</h1>
  <p class="lead">{html.escape(info['blurb'])}</p>
</section>
<section class="section-block">
  <h2>Published {html.escape(info['label'].lower())} playbooks ({len(items)})</h2>
  <ul class="hub-grid">{cards}</ul>
</section>
<section class="cta-panel">
  <h2>Have a real job description in front of you?</h2>
  <p>Extract custom prompts with the <a href="{rel_prefix}jd-checklist-generator.html">JD Checklist Generator</a> or jump into a voice/text session tailored to your posting at <a href="{MOCK_TOOL_URL}" rel="noopener">Interview Question Coach</a>.</p>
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
                        "text": "Pick the playbook matching your upcoming round, map six adaptable STAR stories from your own work or school history, and practice answering out loud inside 90 to 120 seconds.",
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


def build_tool_page() -> str:
    body = f"""
<nav class="breadcrumbs" aria-label="Breadcrumb">
  <a href="index.html">Mock Interview Kit</a> &rsaquo;
  <span>JD-to-Questions Checklist Tool</span>
</nav>
<section class="hero-compact">
  <span class="eyebrow">Browser Worksheet + CLI Companion</span>
  <h1>Job Description to Mock Interview Questions Generator</h1>
  <p class="lead">Most interview prompts come straight from friction points named in the job posting. Paste any job ad below to build a custom behavioral checklist and practice answers against a 90-second STAR split timer.</p>
</section>
{INTERACTIVE_WIDGET_HTML}
<section class="section-block">
  <h2>Prefer running offline from your terminal?</h2>
  <p>The repository ships a zero-dependency Python 3 script that reads a plain-text job ad and writes a Markdown prep checklist:</p>
  <pre><code>git clone {GITHUB_REPO_URL}.git
cd {REPO}
python3 templates/jd_prep_checklist.py my-vacancy.txt -o my-prep-plan.md</code></pre>
</section>
"""
    desc = "Free browser worksheet and 90-second STAR split timer: turn any job description into likely behavioral interview questions and a printable Markdown checklist."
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
                        "text": "Strip away generic company boilerplate, isolate five to seven repeated duty and stress lines (such as fast-paced volume, de-escalation, compliance, or cross-team handoffs), and turn each line into a 'Tell me about a time...' prompt.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "How should I split a 90-second STAR answer?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Spend roughly 15 seconds on Situation, 10 seconds on Task, 45 to 55 seconds on your personal 'I' Actions, and 20 seconds on measurable Results.",
                    },
                },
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


def build_home_page(active_items: Sequence[Dict[str, Any]], total_catalog: int) -> str:
    by_sec: Dict[str, List[Dict[str, Any]]] = {k: [] for k in SECTION_META}
    for it in active_items:
        by_sec[it["section"]].append(it)

    sec_blocks = []
    for sec_key, info in SECTION_META.items():
        items = by_sec.get(sec_key, [])
        if not items:
            continue
        links = "".join(
            f'<li><a href="{it["url_path"]}">{html.escape(it["title"])}</a></li>'
            for it in items
        )
        hub_link = (
            f'<a class="sec-more" href="{info["hub_path"]}">Browse section</a>'
            if sec_key != "mock-practice"
            else ""
        )
        sec_blocks.append(
            f'<div class="dir-box">'
            f'<div class="dir-box-head"><h3>{html.escape(info["label"])} ({len(items)})</h3>{hub_link}</div>'
            f'<p class="muted">{html.escape(info["blurb"])}</p>'
            f'<ul class="dir-links">{links}</ul>'
            f"</div>"
        )

    body = f"""
<section class="hero">
  <span class="eyebrow">Open-Source Job Interview Playbooks &amp; STAR Prep Kit</span>
  <h1>Rehearse Spoken Answers for the Exact Job You Applied For</h1>
  <p class="lead">Reading sample answers in silence builds recognition, yet live interviews test recall under follow-up questions. Use our interactive vacancy parser, six-story STAR worksheets, and {len(active_items)} published playbooks (expanding across {total_catalog} non-tech role, stage, admissions, and employer clusters) to practice out loud.</p>
  <div class="btn-row">
    <a class="btn-primary" href="#jd-tool">Parse Your Job Description</a>
    <a class="btn-secondary" href="{MOCK_TOOL_URL}" rel="noopener">Run Live Mock Interview</a>
    <a class="btn-secondary" href="{GITHUB_REPO_URL}" rel="noopener">GitHub Repository &amp; Python CLI</a>
  </div>
</section>

{INTERACTIVE_WIDGET_HTML}

<section class="section-block">
  <h2>Compare four ways to rehearse before interview day</h2>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Practice format</th>
          <th>Setup time</th>
          <th>Best use case</th>
          <th>Feedback on rambling</th>
          <th>Where to start</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Browser JD worksheet + 90s split timer</td>
          <td>2 min</td>
          <td>Turning a job ad into 6-8 probable behavioral prompts right before a screen</td>
          <td>Visual split clock flags setups passing 25 seconds</td>
          <td><a href="jd-checklist-generator.html">JD Checklist Tool</a></td>
        </tr>
        <tr>
          <td>Interactive web mock interview simulator</td>
          <td>2 min</td>
          <td>Spoken or typed rehearsal tailored to your job description with unscripted follow-ups</td>
          <td>Immediate scoring on structure, metrics, and length</td>
          <td><a href="{MOCK_TOOL_URL}" rel="noopener">Interview Question Coach</a></td>
        </tr>
        <tr>
          <td>Offline Python CLI + phone voice memo</td>
          <td>5 min</td>
          <td>Saving a Markdown prep checklist from a local <code>.txt</code> posting and recording audio</td>
          <td>Self-grading with our 12-point scorecard</td>
          <td><a href="mock-practice/mock-interview.html">Mock Practice Playbook</a></td>
        </tr>
        <tr>
          <td>Live drill with a friend or mentor</td>
          <td>30 min</td>
          <td>Practicing eye contact, pacing, and two-layer "why did you choose that?" probes</td>
          <td>Partner interrupts whenever you hide behind "we"</td>
          <td><a href="stages/star-method.html">STAR Method Playbook</a></td>
        </tr>
      </tbody>
    </table>
  </div>
</section>

<section class="section-block" id="playbooks">
  <h2>Published interview playbooks ({len(active_items)} live guides)</h2>
  <div class="dir-grid">
    {"".join(sec_blocks)}
  </div>
</section>
"""
    desc = "Mock interview preparation kit: interactive job-description question generator, 90-second STAR split timer, behavioral answer rubrics, and role/employer playbooks."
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
                        "text": "Pair a 20-minute recorded solo drill (answering five prompts pulled from your job description under a 90-second timer without restarting) with an interactive round using a partner or a job-description mock simulator that asks unscripted follow-up probes.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "How many STAR stories do I need before a behavioral interview?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Six adaptable stories cover roughly 80% of behavioral questions: ownership under time pressure, friction with a person, mistake and recovery, fixing a slow workflow, coaching or leading others, and a signature win matching the target vacancy.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Can I generate a custom checklist offline from a saved job description?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Yes. Run python3 templates/jd_prep_checklist.py vacancy.txt -o my-prep-plan.md from the open-source GitHub repository with zero external dependencies.",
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


STYLE_CSS = """
:root {
  --bg: #fafaf9;
  --surface: #ffffff;
  --surface-alt: #f5f5f4;
  --border: #e7e5e4;
  --ink: #1c1917;
  --muted: #57534e;
  --navy: #1e3a8a;
  --navy-dark: #172554;
  --amber-bg: #fef3c7;
  --amber-ink: #92400e;
  --radius: 10px;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.62;
  font-size: 16px;
}
a { color: var(--navy); text-decoration: none; }
a:hover { text-decoration: underline; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 0 20px; }
.topbar {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 20;
}
.topbar-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 20px;
  flex-wrap: wrap;
}
.site-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  color: var(--ink);
  font-size: 1.05rem;
}
.brand-mark {
  background: var(--navy);
  color: #fff;
  font-size: 0.78rem;
  letter-spacing: 0.05em;
  padding: 4px 8px;
  border-radius: 6px;
}
.topnav { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; font-size: 0.92rem; }
.topnav a { color: var(--muted); font-weight: 500; }
.topnav a:hover { color: var(--navy); text-decoration: none; }
.topnav a.nav-cta {
  background: var(--navy);
  color: #fff;
  padding: 6px 13px;
  border-radius: 7px;
  font-weight: 600;
}
.topnav a.nav-cta:hover { background: var(--navy-dark); color: #fff; }
.hero { padding: 44px 0 24px; }
.hero-compact { padding: 26px 0 14px; }
.eyebrow {
  display: inline-block;
  background: var(--amber-bg);
  color: var(--amber-ink);
  font-weight: 700;
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 4px 10px;
  border-radius: 999px;
  margin-bottom: 10px;
}
h1 { font-size: clamp(1.75rem, 3.2vw, 2.45rem); line-height: 1.2; margin: 6px 0 14px; color: #0f172a; }
h2 { font-size: 1.38rem; line-height: 1.3; margin: 32px 0 12px; color: #0f172a; }
h3 { font-size: 1.08rem; line-height: 1.38; margin: 22px 0 8px; color: #1e293b; }
.lead { font-size: 1.08rem; color: #334155; max-width: 820px; margin: 0 0 18px; }
.muted { color: var(--muted); margin: 4px 0 12px; font-size: 0.95rem; }
.btn-row { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
.btn-primary, .btn-secondary {
  display: inline-block;
  padding: 9px 16px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.94rem;
  cursor: pointer;
  border: 1px solid transparent;
  font-family: inherit;
}
.btn-primary { background: var(--navy); color: #fff; }
.btn-primary:hover { background: var(--navy-dark); text-decoration: none; }
.btn-secondary { background: var(--surface); color: var(--ink); border-color: #d6d3d1; }
.btn-secondary:hover { background: var(--surface-alt); text-decoration: none; }
.tool-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 24px;
  margin: 18px 0 32px;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}
.tool-card h2 { margin-top: 4px; }
.preset-bar {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
  font-size: 0.88rem;
  color: var(--muted);
  margin: 12px 0 16px;
}
.chip-btn {
  background: var(--surface-alt);
  border: 1px solid #d6d3d1;
  border-radius: 999px;
  padding: 5px 12px;
  font-size: 0.84rem;
  cursor: pointer;
  color: var(--ink);
}
.chip-btn:hover { border-color: var(--navy); color: var(--navy); }
.tool-grid {
  display: grid;
  grid-template-columns: 1fr 1.1fr;
  gap: 20px;
}
@media (max-width: 820px) { .tool-grid { grid-template-columns: 1fr; } }
.field-label { display: block; font-weight: 600; font-size: 0.88rem; margin: 0 0 6px; }
.text-input, .area-input {
  width: 100%;
  padding: 9px 11px;
  border: 1px solid #d6d3d1;
  border-radius: 8px;
  font-family: inherit;
  font-size: 0.92rem;
  margin-bottom: 12px;
  background: #fff;
}
.timer-box {
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: 10px;
  padding: 14px 16px;
  margin-bottom: 14px;
}
.timer-top { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.timer-readout { font-size: 1.65rem; font-weight: 800; color: var(--navy); font-variant-numeric: tabular-nums; line-height: 1.1; }
.timer-beat { font-size: 0.86rem; color: #1e40af; font-weight: 600; margin-top: 3px; }
.beat-bar {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
  margin-top: 10px;
  font-size: 0.76rem;
  color: #1e3a8a;
}
.beat-bar span { background: #dbeafe; padding: 4px 6px; border-radius: 5px; text-align: center; font-weight: 600; }
.checklist-panel {
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px 16px;
}
.checklist-panel h3 { margin-top: 0; font-size: 1rem; }
.check-list { list-style: none; padding: 0; margin: 10px 0; }
.check-list li { padding: 7px 0; border-bottom: 1px solid var(--border); font-size: 0.92rem; }
.check-list li:last-child { border-bottom: none; }
.check-list label { display: flex; gap: 9px; align-items: flex-start; cursor: pointer; }
.tool-foot { font-size: 0.88rem; margin: 10px 0 0; }
.table-wrap { overflow-x: auto; margin: 14px 0 22px; }
table { width: 100%; border-collapse: collapse; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; font-size: 0.93rem; }
th, td { text-align: left; padding: 11px 13px; border-bottom: 1px solid var(--border); vertical-align: top; }
th { background: var(--surface-alt); font-weight: 700; color: #1e293b; }
.dir-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 18px; margin-top: 14px; }
.dir-box { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 18px; }
.dir-box-head { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
.dir-box h3 { margin: 0 0 4px; }
.sec-more { font-size: 0.85rem; font-weight: 600; }
.dir-links { padding-left: 18px; margin: 8px 0 0; font-size: 0.93rem; }
.dir-links li { margin-bottom: 5px; }
.breadcrumbs { font-size: 0.88rem; color: var(--muted); padding: 18px 0 4px; }
.playbook-article {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 28px;
  margin: 12px 0 36px;
}
@media (max-width: 640px) { .playbook-article { padding: 18px; } }
.kw-panel {
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 11px 14px;
  margin-top: 12px;
  font-size: 0.86rem;
}
.kw-list { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 7px; }
.kw-chip { background: #fff; border: 1px solid #d6d3d1; border-radius: 999px; padding: 2px 10px; font-size: 0.82rem; color: #334155; }
.cta-panel {
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: 10px;
  padding: 18px 20px;
  margin: 28px 0 18px;
}
.cta-panel h2 { margin-top: 0; font-size: 1.2rem; }
.cta-panel p { margin-bottom: 0; }
.related-panel { border-top: 1px solid var(--border); padding-top: 16px; margin-top: 22px; }
.related-list { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 8px 16px; }
.pill { background: var(--surface-alt); border: 1px solid var(--border); font-size: 0.76rem; padding: 1px 8px; border-radius: 999px; color: var(--muted); margin-left: 4px; }
.hub-grid { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 14px; }
.hub-card { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 15px 17px; }
.hub-card-title { font-weight: 700; font-size: 1.02rem; }
pre { background: #1e293b; color: #f8fafc; padding: 14px 16px; border-radius: 8px; overflow-x: auto; font-size: 0.88rem; }
code { background: var(--surface-alt); padding: 2px 5px; border-radius: 4px; font-size: 0.9em; }
pre code { background: transparent; padding: 0; color: inherit; }
.site-footer { border-top: 1px solid var(--border); background: var(--surface); margin-top: 44px; padding: 22px 0; font-size: 0.88rem; color: var(--muted); }
.footer-inner { display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.footer-links { display: flex; gap: 14px; flex-wrap: wrap; }
"""


def build_llms_files(active_items: Sequence[Dict[str, Any]], total_catalog: int) -> Tuple[str, str]:
    by_sec: Dict[str, List[Dict[str, Any]]] = {k: [] for k in SECTION_META}
    for it in active_items:
        by_sec[it["section"]].append(it)

    short_lines = [
        f"# Mock Interview Kit ({ORG}/{REPO})",
        "",
        f"> Open-source job interview preparation playbooks, STAR behavioral answer worksheets, browser JD-to-questions checklist tool, and a standard-library Python CLI. Companion prep resource for https://interviewquestioncoach.com.",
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
    ap.add_argument("--all-catalog", action="store_true", help="Build every catalog page (useful for full validation)")
    args = ap.parse_args()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    active: List[Dict[str, Any]] = catalog if args.all_catalog else json.loads(ACTIVE_PATH.read_text(encoding="utf-8"))

    # Clean old generated HTML files so removed/unqueued test builds never linger
    if DOCS.exists():
        for old_html in DOCS.rglob("*.html"):
            old_html.unlink()

    (DOCS / "assets").mkdir(parents=True, exist_ok=True)
    (DOCS / "assets" / "style.css").write_text(STYLE_CSS.strip() + "\n", encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    written_urls: List[str] = []

    # 1. Home page & standalone tool
    (DOCS / "index.html").write_text(build_home_page(active, len(catalog)), encoding="utf-8")
    written_urls.append(f"{PAGES_BASE}/")

    (DOCS / "jd-checklist-generator.html").write_text(build_tool_page(), encoding="utf-8")
    written_urls.append(f"{PAGES_BASE}/jd-checklist-generator.html")

    # 2. Category hubs
    for sec_key in ("stages", "answers", "roles", "companies", "admissions"):
        sec_dir = DOCS / sec_key
        sec_dir.mkdir(parents=True, exist_ok=True)
        sec_items = [x for x in active if x["section"] == sec_key]
        (sec_dir / "index.html").write_text(build_category_hub(sec_key, sec_items), encoding="utf-8")
        written_urls.append(f"{PAGES_BASE}/{sec_key}/")

    # 3. Active PSEO detail pages
    for item in active:
        out_file = DOCS / item["url_path"]
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(build_detail_page(item, active), encoding="utf-8")
        written_urls.append(f"{PAGES_BASE}/{item['url_path']}")

    # 4. Sitemap & robots.txt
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

    # 5. llms.txt & llms-full.txt
    llms_short, llms_full = build_llms_files(active, len(catalog))
    (DOCS / "llms.txt").write_text(llms_short, encoding="utf-8")
    (DOCS / "llms-full.txt").write_text(llms_full, encoding="utf-8")
    if not args.all_catalog:
        (ROOT / "llms.txt").write_text(llms_short, encoding="utf-8")

    print(f"Built {len(written_urls)} HTML pages into {DOCS} (sitemap.xml + llms.txt updated).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
