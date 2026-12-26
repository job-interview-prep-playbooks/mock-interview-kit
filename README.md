# Mock Interview Kit: Job Interview Playbooks, STAR Templates & Vacancy Prep

[![Live Web Tool](https://img.shields.io/badge/Web_Tool-JD_Parser_%26_90s_STAR_Timer-1e3a8a?style=flat-square)](https://job-interview-prep-playbooks.github.io/mock-interview-kit/)
[![License: MIT](https://img.shields.io/badge/License-MIT-15803d?style=flat-square)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B_Zero_Deps-b45309?style=flat-square)](templates/jd_prep_checklist.py)

Practical **mock interview practice playbooks**, **STAR behavioral answer templates**, and **job-description worksheets** for candidates preparing for upcoming hiring rounds. Turn any job posting into a shortlist of probable questions, map six reusable STAR stories, and rehearse spoken answers under a 90-second split timer.

**Live Interactive Kit & Playbook Directory:** [https://job-interview-prep-playbooks.github.io/mock-interview-kit/](https://job-interview-prep-playbooks.github.io/mock-interview-kit/)

![Vacancy-to-Questions Parser and 90-Second STAR Split Timer](docs/assets/mock-kit-preview.png)

## Compare ways to practice for a specific job opening

Reading sample answers in silence feels productive, yet most candidates freeze when asked a follow-up question out loud. Pick a rehearsal format based on how much time you have before the interview:

| Practice format | Setup time | Best for | Feedback on rambling or vague answers | Where to start |
| --- | --- | --- | --- | --- |
| Browser JD parser + 90s STAR timer | 2 min | Turning a job ad into 6-8 probable behavioral prompts right before a screen | Visual 15-10-55-20 split clock flags setups passing 25 seconds | [Browser JD Checklist Tool](https://job-interview-prep-playbooks.github.io/mock-interview-kit/jd-checklist-generator.html) |
| Web mock interview simulator | 2 min | Spoken or typed rehearsal tailored to your exact job description, with realistic follow-up prompts | Instant scoring on structure, missing metrics, and answer length | [Interview Question Coach Mock Interview](https://interviewquestioncoach.com/tools/mock-interview/) |
| Local CLI checklist + voice recorder | 5 min | Offline prep: generate a custom Markdown checklist from a saved `.txt` job ad and record audio locally | Playback review using your phone or desktop voice memo app | [templates/jd_prep_checklist.py](templates/jd_prep_checklist.py) |
| Self-guided worksheets + partner | 20-30 min | Outlining six adaptable stories on paper and having a friend challenge vague "we" phrasing | Partner interrupts whenever you skip personal actions or metrics | [templates/jd-to-questions-worksheet.md](templates/jd-to-questions-worksheet.md) and [templates/star-story-bank.md](templates/star-story-bank.md) |

## Published playbooks and prep templates

### Templates, web tools, and local CLI

- [Interactive JD-to-Questions Generator & 90s Timer](https://job-interview-prep-playbooks.github.io/mock-interview-kit/jd-checklist-generator.html): Paste a job posting in your browser, check off probable behavioral prompts, and download a `.md` prep plan.
- [Job description to questions worksheet](templates/jd-to-questions-worksheet.md): Pull five to seven core requirements from a vacancy and translate each line into behavioral and situational prompts.
- [Six-story STAR bank template](templates/star-story-bank.md): Build six adaptable workplace or academic stories that cover roughly 80% of behavioral questions.
- [Vacancy prep checklist generator (`jd_prep_checklist.py`)](templates/jd_prep_checklist.py): Zero-dependency Python 3 script that reads a plain-text job posting and writes a tailored 24-hour prep checklist in Markdown.

### Deep-dive Markdown playbooks (Wave 1 core)

| Playbook | Primary focus | Repo Markdown | Web playbook | Companion practice hub |
| --- | --- | --- | --- | --- |
| Mock interview questions and practice | Running realistic solo or partner practice rounds, 12-point scorecard, and warm-up prompts | [playbooks/mock-practice/mock-interview.md](playbooks/mock-practice/mock-interview.md) | [Web guide](https://job-interview-prep-playbooks.github.io/mock-interview-kit/mock-practice/mock-interview.html) | [Mock interview tool](https://interviewquestioncoach.com/tools/mock-interview/) |
| Behavioral interview questions | How hiring teams score past-behavior examples across healthcare, retail, operations, education, and corporate roles | [playbooks/stages/behavioral.md](playbooks/stages/behavioral.md) | [Web guide](https://job-interview-prep-playbooks.github.io/mock-interview-kit/stages/behavioral.html) | [Behavioral questions bank](https://interviewquestioncoach.com/interview-questions/behavioral/) |
| STAR method interview questions | Structuring Situation, Task, Action, and Result answers in under two minutes without sounding scripted | [playbooks/stages/star-method.md](playbooks/stages/star-method.md) | [Web guide](https://job-interview-prep-playbooks.github.io/mock-interview-kit/stages/star-method.html) | [STAR method guide](https://interviewquestioncoach.com/interview-guides/star-method/) |
| Greatest weakness interview answers | Selecting honest, non-disqualifying flaws for students, career changers, and experienced hires | [playbooks/answers/weaknesses.md](playbooks/answers/weaknesses.md) | [Web guide](https://job-interview-prep-playbooks.github.io/mock-interview-kit/answers/weaknesses.html) | [Weaknesses answer examples](https://interviewquestioncoach.com/interview-answers/weaknesses/) |
| Leadership interview questions | Demonstrating ownership, delegation, coaching, and conflict handling with or without a manager title | [playbooks/stages/leadership.md](playbooks/stages/leadership.md) | [Web guide](https://job-interview-prep-playbooks.github.io/mock-interview-kit/stages/leadership.html) | [Leadership questions bank](https://interviewquestioncoach.com/interview-questions/leadership/) |

### Browse Web Playbook Hubs (210+ non-tech clusters)

- [Interview Stages & Formats Hub](https://job-interview-prep-playbooks.github.io/mock-interview-kit/stages/index.html): How to prepare, questions to ask the interviewer, what to wear, phone screens, video interviews, second rounds, and follow-up emails.
- [Core Answer Guides Hub](https://job-interview-prep-playbooks.github.io/mock-interview-kit/answers/index.html): Tell me about yourself, greatest strengths, weaknesses, conflict resolution, and handling stress under pressure.
- [Role Playbooks Hub](https://job-interview-prep-playbooks.github.io/mock-interview-kit/roles/index.html): Nurse, manager, teacher, accountant, supervisor, customer service, sales, project manager, marketing, HR, CNA, bookkeeper, childcare, and administrative roles.
- [Employer Interview Guides Hub](https://job-interview-prep-playbooks.github.io/mock-interview-kit/companies/index.html): Amazon (Leadership Principles & delivery/operations), McDonald's, Starbucks, Walmart, Chick-fil-A, Target, Costco, and regional employers.
- [Admissions & Clinical Programs Hub](https://job-interview-prep-playbooks.github.io/mock-interview-kit/admissions/index.html): College admissions, medical school, residency programs, MBA, pharmacy, and dental interviews.

The complete release roadmap lives in [data/articles_plan.csv](data/articles_plan.csv), and scheduled batches publish automatically via [.github/workflows/daily-playbooks.yml](.github/workflows/daily-playbooks.yml).

## Quick workflow: prepare for an interview in 45 minutes

1. Save the job posting as a plain text file (for example, `vacancy.txt`) and run the local checklist script:

```bash
python3 templates/jd_prep_checklist.py vacancy.txt -o my-prep-plan.md
```

2. Open [templates/star-story-bank.md](templates/star-story-bank.md) and draft short bullet notes for six real situations from your past jobs, clinical rotations, volunteer shifts, or school projects. Do not write word-for-word scripts; memorized paragraphs fall apart as soon as an interviewer interrupts.
3. Read the playbook matching your upcoming round (for example, [behavioral](playbooks/stages/behavioral.md) or [leadership](playbooks/stages/leadership.md)) and check your stories against the mistake-to-rewrite table.
4. Say every answer out loud with a 90-second timer, or paste your job posting into [Interview Question Coach](https://interviewquestioncoach.com/tools/mock-interview/) to practice answering follow-up questions under realistic pressure.

## Frequently asked questions

### What are two reliable ways to practice for a job interview?
Start with a 20-minute recorded solo drill: pick five prompts mapped to your target job description and record spoken answers under a 90-second timer without restarting when you stumble. Follow that with an unscripted round where a friend challenges vague "we" answers, or run a vacancy-matched session in an interactive mock interview simulator.

### How many STAR stories should I prepare before a behavioral round?
Six versatile stories cover roughly 80% of behavioral prompts: one on ownership under tight deadlines, one on interpersonal friction or de-escalation, one on a mistake and the safeguard you built afterward, one on simplifying a broken workflow, one on coaching or leading others, and one signature win matching the top requirement in the job ad.

### How long should a spoken interview answer be?
Keep most behavioral and situational answers between 60 and 120 seconds. Spend about 15 seconds setting the Situation, 10 seconds naming your Task, 55 seconds walking through two or three personal "I" Actions, and 20 seconds stating the measurable Result.

## Folder structure

```text
mock-interview-kit/
├── README.md
├── llms.txt
├── LICENSE
├── .github/workflows/
│   └── daily-playbooks.yml
├── data/
│   ├── articles_plan.csv
│   ├── keywords_subset.csv
│   ├── pseo_catalog.json
│   ├── pages_active.json
│   └── pages_queue.json
├── docs/                            # GitHub Pages site + interactive JD parser + sitemap.xml
├── playbooks/
│   ├── mock-practice/
│   ├── answers/
│   ├── stages/
│   ├── roles/
│   └── companies/
├── scripts/
│   ├── extract_pseo_catalog.py
│   ├── build_site.py
│   ├── drip_playbooks.py
│   └── generate_assets.py
├── templates/
│   ├── jd-to-questions-worksheet.md
│   ├── star-story-bank.md
│   └── jd_prep_checklist.py
└── tests/
    └── test_pseo_and_cli.py
```

## License

Released under the [MIT License](LICENSE).
