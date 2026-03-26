"""
Borderless Desk — The Operating System for International Students
A digital product that turns WhatsApp chaos into structured workflows.
"""

import json
import os
from flask import Flask, render_template_string, jsonify, request

app = Flask(__name__)

# Load proprietary dataset
BASE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE, 'proprietary_dataset.json')) as f:
    DATASET = json.load(f)
with open(os.path.join(BASE, 'parsed_messages.json')) as f:
    MESSAGES = json.load(f)

# ── Workflow Engine ─────────────────────────────────────────────────
# Built from actual chat patterns — not generic content

WORKFLOWS = {
    "pre_departure": {
        "title": "Pre-Departure Checklist",
        "icon": "✈️",
        "description": "Everything before you board your flight",
        "steps": [
            {
                "id": "visa_prep",
                "title": "Visa Application & Interview",
                "urgency": "critical",
                "deadline_offset": "-90 days",
                "tasks": [
                    {"text": "Complete DS-160 form online", "tip": "Location on DS-160 does NOT need to match your consulate city — this confuses many applicants", "source": "chat_pattern"},
                    {"text": "Book visa interview or Dropbox appointment", "tip": "Dropbox slots open in waves — join the Telegram group t.me/f1_visa_slots_only for real-time alerts", "source": "chat_pattern"},
                    {"text": "Pay SEVIS fee (I-901) and keep receipt", "tip": "You need the printed receipt at your interview", "source": "chat_pattern"},
                    {"text": "Prepare interview documents: I-20, passport, SEVIS receipt, financial docs", "tip": "Carry originals + photocopies of everything", "source": "chat_pattern"},
                    {"text": "Check admin processing timeline for your profile", "tip": "Use visagrader.com to track Dropbox turnaround times by consulate", "source": "chat_pattern"},
                    {"text": "Collect stamped passport from VAC", "tip": "You can submit docs at any VAC but processing happens at your selected consulate — affects turnaround time", "source": "chat_pattern"},
                ]
            },
            {
                "id": "transit_visa",
                "title": "Transit Visa Research",
                "urgency": "high",
                "deadline_offset": "-30 days",
                "tasks": [
                    {"text": "Check transit visa requirements for ALL layover countries", "tip": "Indian passport holders: Canada requires transit visa even with same PNR — multiple students denied boarding", "source": "chat_pattern"},
                    {"text": "UK transit: verify if you need Airside Transit Visa", "tip": "Conflicting info online. If connecting through Heathrow T5→T3, connector bus exists but check TIMATIC for your nationality", "source": "chat_pattern"},
                    {"text": "Abu Dhabi: no transit visa needed if same PNR and <8hr layover", "tip": "Transportation arranged within airport between terminals", "source": "chat_pattern"},
                    {"text": "Confirm baggage will be checked through to final destination", "tip": "With same PNR, baggage goes to destination. You collect at US port of entry for customs", "source": "chat_pattern"},
                ]
            },
            {
                "id": "finances_predeparture",
                "title": "Pre-Departure Financial Setup",
                "urgency": "medium",
                "deadline_offset": "-21 days",
                "tasks": [
                    {"text": "Apply for Zolve or Niyo Global card for forex", "tip": "Zolve gives US credit card + bank account from India. Niyo is good for forex debit card", "source": "chat_pattern"},
                    {"text": "Research student loan options: Juno, Earnest, Discover, Prodigy", "tip": "Compare interest rates carefully. Indian banks (HDFC, SBI) also have education loans", "source": "chat_pattern"},
                    {"text": "Understand cash carrying limits", "tip": "You must declare if carrying >$10,000 in cash or equivalent", "source": "chat_pattern"},
                    {"text": "Set up wire transfer from Indian bank", "tip": "Flywire works well for tuition. For regular transfers, Wise gives better rates than bank wire", "source": "chat_pattern"},
                ]
            },
            {
                "id": "packing",
                "title": "Packing & Travel Prep",
                "urgency": "medium",
                "deadline_offset": "-14 days",
                "tasks": [
                    {"text": "Get prescriptions for medicines you'll carry", "tip": "Carry prescription copies for ALL medicines. OTC medicines like Crocin, Dolo are fine without prescription", "source": "chat_pattern"},
                    {"text": "Complete vaccination requirements: MMR, Varicella, etc.", "tip": "Get vaccines in India — much cheaper. Check your school's specific requirements", "source": "chat_pattern"},
                    {"text": "Check airline baggage allowance", "tip": "Most airlines allow 2x23kg checked bags for F1 students. Confirm with your airline", "source": "chat_pattern"},
                    {"text": "Pressure cooker: allowed in checked baggage, not carry-on", "tip": "Remove rubber gasket and pack separately. Many students bring one", "source": "chat_pattern"},
                    {"text": "Download offline maps and essential apps before departure", "tip": "Switch to US App Store only AFTER landing — switching back can affect Indian banking apps", "source": "chat_pattern"},
                ]
            },
        ]
    },
    "first_week": {
        "title": "First Week in the US",
        "icon": "🏠",
        "description": "Critical setup steps for your first 7 days",
        "steps": [
            {
                "id": "bank_setup",
                "title": "Open Bank Account (Day 1-3)",
                "urgency": "critical",
                "tasks": [
                    {"text": "Open checking account at Bank of America or Chase", "tip": "BoFA is most recommended. No SSN required for basic account. Ask for student checking with no monthly fee", "source": "chat_pattern"},
                    {"text": "Bring: passport, I-20, I-94 printout, proof of address", "tip": "I-94 is NOT the passport stamp — print from i94.cbp.dhs.gov. Many students turned away for not having this", "source": "chat_pattern"},
                    {"text": "Set up online banking and Zelle", "tip": "Zelle works better than Venmo for internationals. Venmo has $300/week limit without SSN", "source": "chat_pattern"},
                    {"text": "Consider Amex through Nova Credit if you have credit history from India, Brazil, Canada, UK, Nigeria, S.Korea, Mexico, or Australia", "tip": "Nova Credit bridges your international credit history. Higher credit limits from day 1", "source": "chat_pattern"},
                ]
            },
            {
                "id": "phone_setup",
                "title": "Phone & SIM (Day 1-2)",
                "urgency": "critical",
                "tasks": [
                    {"text": "Get US SIM card: T-Mobile, Verizon, or AT&T", "tip": "T-Mobile often recommended for coverage. Check student plans", "source": "chat_pattern"},
                    {"text": "Port your number or get new one", "tip": "US number needed for bank account, Venmo, and most services", "source": "chat_pattern"},
                ]
            },
            {
                "id": "campus_checkin",
                "title": "Campus & Immigration Check-in",
                "urgency": "critical",
                "tasks": [
                    {"text": "Complete ISSS mandatory arrival reporting", "tip": "This is required within first few days. Check your school's specific deadline", "source": "chat_pattern"},
                    {"text": "Print I-94 from i94.cbp.dhs.gov", "tip": "You'll need this for DMV, bank, and SSN office. Print multiple copies", "source": "chat_pattern"},
                    {"text": "Enroll in health insurance", "tip": "Compare plans carefully. Most schools have a default plan you're auto-enrolled in", "source": "chat_pattern"},
                ]
            },
            {
                "id": "ssn_process",
                "title": "SSN / Letter of Ineligibility",
                "urgency": "high",
                "tasks": [
                    {"text": "Determine SSN eligibility: need on-campus employment, CPT, or OPT", "tip": "F1 students without employment authorization are NOT eligible for SSN", "source": "chat_pattern"},
                    {"text": "If ineligible: get Letter of Denial from Social Security office", "tip": "You need this letter for DMV/state ID. Bring ALL immigration documents to the SS office", "source": "chat_pattern"},
                    {"text": "If eligible: apply 30 days before employment start date", "tip": "SSN office will reject you if you come too early. Timing matters", "source": "chat_pattern"},
                ]
            },
        ]
    },
    "first_month": {
        "title": "First Month Setup",
        "icon": "📋",
        "description": "Building your US foundation",
        "steps": [
            {
                "id": "state_id",
                "title": "State ID / Driver's License",
                "urgency": "high",
                "tasks": [
                    {"text": "Gather DMV documents: passport, I-20, I-94 printout, 2 proofs of address, SSN or denial letter", "tip": "The DMV will send you back if ANY document is missing. Bring everything. Expect 1-3 hour wait", "source": "chat_pattern"},
                    {"text": "Knowledge test → learner's permit → driving test → license", "tip": "Multi-step process. Study the state driver's manual. Some DMVs are faster than others", "source": "chat_pattern"},
                    {"text": "Your ID expiry will be based on I-94 or I-20 end date, not birthday", "tip": "This is different from domestic IDs. Don't be surprised", "source": "chat_pattern"},
                ]
            },
            {
                "id": "credit_building",
                "title": "Start Building Credit",
                "urgency": "medium",
                "tasks": [
                    {"text": "Apply for secured credit card if no credit history", "tip": "BoFA secured card is common first card. Requires deposit equal to credit limit", "source": "chat_pattern"},
                    {"text": "Use credit card for small purchases, pay in full monthly", "tip": "No credit history = 'bad' credit score. This surprises many internationals", "source": "chat_pattern"},
                    {"text": "Check credit score after 3-6 months", "tip": "Credit Karma is free. A score of 700+ opens up better cards and apartment options", "source": "chat_pattern"},
                ]
            },
            {
                "id": "housing_insurance",
                "title": "Housing & Insurance",
                "urgency": "medium",
                "tasks": [
                    {"text": "Get renters insurance", "tip": "Lemonade starts at ~$7/month. Many landlords require this. AAA is another option", "source": "chat_pattern"},
                    {"text": "Document your move-in apartment condition", "tip": "Take photos/video of everything. Protects your security deposit", "source": "chat_pattern"},
                ]
            },
        ]
    },
    "internship_prep": {
        "title": "Internship & CPT",
        "icon": "💼",
        "description": "Work authorization for your internship",
        "steps": [
            {
                "id": "cpt_process",
                "title": "CPT Application",
                "urgency": "critical",
                "tasks": [
                    {"text": "Confirm your internship qualifies for CPT", "tip": "Must be related to your field of study. Part-time vs full-time CPT has different rules", "source": "chat_pattern"},
                    {"text": "Get employer offer letter with specific details", "tip": "Letter wording matters. ISSS may reject if it doesn't match their requirements exactly", "source": "chat_pattern"},
                    {"text": "Apply through ISSS 5-7 business days before start date", "tip": "Don't cut it too close. Processing time varies. ISSS will update your I-20", "source": "chat_pattern"},
                    {"text": "Apply for SSN once CPT is approved", "tip": "Can apply 30 days before CPT start date. You'll need the updated I-20 and employer letter", "source": "chat_pattern"},
                ]
            },
            {
                "id": "summer_housing",
                "title": "Summer Housing",
                "urgency": "high",
                "tasks": [
                    {"text": "Start looking for sublets 2-3 months before internship", "tip": "Summer sublets in major cities go fast. Price range typically $800-$1600/month in 2022-2023", "source": "chat_pattern"},
                    {"text": "Check school networks and alumni groups for verified sublets", "tip": "Trust is key. Scams exist. Prefer sublets from known community members", "source": "chat_pattern"},
                    {"text": "Understand lease terms: furnished vs unfurnished, utilities included?", "tip": "Ask about WiFi, laundry, proximity to public transit, and AC", "source": "chat_pattern"},
                ]
            },
        ]
    },
    "tax_season": {
        "title": "Tax Filing",
        "icon": "📊",
        "description": "Annual tax obligations for international students",
        "steps": [
            {
                "id": "tax_filing",
                "title": "File Your Taxes",
                "urgency": "critical",
                "tasks": [
                    {"text": "Determine your filing requirement: employed vs not employed", "tip": "Even if you had NO income, you likely need to file Form 8843. This is just an information return, not a tax return", "source": "chat_pattern"},
                    {"text": "Use Sprintax — NOT TurboTax", "tip": "TurboTax is for residents. Non-resident aliens MUST use Sprintax or similar NR-specific tool. Your school may provide free access", "source": "chat_pattern"},
                    {"text": "Gather: W-2 (if employed), 1098-T (tuition), 1042-S (scholarships)", "tip": "1098-T emails from your school may look suspicious but are legitimate", "source": "chat_pattern"},
                    {"text": "File 1040-NR if you had US income, or 8843 if no income", "tip": "Scholarships may count as income depending on how they're structured", "source": "chat_pattern"},
                    {"text": "Mail Form 8843 to the IRS if required", "tip": "Check the current IRS mailing address — it changes. Send certified mail for proof of delivery", "source": "chat_pattern"},
                    {"text": "Check state tax obligations too", "tip": "Tax obligations vary by state. Some states have no income tax. Check your specific state", "source": "chat_pattern"},
                ]
            },
        ]
    },
    "post_graduation": {
        "title": "Post-Graduation & OPT",
        "icon": "🎓",
        "description": "Transitioning from student to worker",
        "steps": [
            {
                "id": "opt_filing",
                "title": "OPT Application",
                "urgency": "critical",
                "tasks": [
                    {"text": "Apply for OPT through ISSS before graduation", "tip": "Strict filing windows. Check deadlines with ISSS — missing them means losing eligibility", "source": "chat_pattern"},
                    {"text": "Consider STEM extension eligibility", "tip": "Taking extra STEM-designated courses can qualify you for 24-month STEM OPT extension on top of 12-month OPT", "source": "chat_pattern"},
                    {"text": "Understand the sponsorship question on job applications", "tip": "'Will you require sponsorship?' — answer Yes honestly. Many international-friendly employers exist but not all", "source": "chat_pattern"},
                    {"text": "Get travel endorsement on I-20 before any international travel", "tip": "Request from ISSS before leaving. Without it, re-entry to US can be complicated", "source": "chat_pattern"},
                ]
            },
        ]
    },
}

# ── Decision Trees (from repeated chat confusions) ──────────────────
DECISION_TREES = {
    "ssn_eligibility": {
        "title": "Do I need / can I get an SSN?",
        "question": "Do you have employment authorization (on-campus job, CPT, or OPT)?",
        "yes": {
            "answer": "Yes, apply for SSN at the Social Security office. You can apply up to 30 days before your employment start date.",
            "next_steps": ["Bring I-20, passport, I-94, employment authorization letter", "Visit SSA office (check hours — many close at 3:30pm)"],
            "warning": "Don't go too early — they'll reject you if your start date is >30 days away."
        },
        "no": {
            "answer": "You are NOT eligible for an SSN. Instead, get a Letter of Denial/Ineligibility.",
            "next_steps": ["Visit Social Security office with all immigration documents", "They will give you a denial letter", "Use this letter for DMV/state ID applications"],
            "warning": "You'll need this letter for your state ID. Don't skip this step."
        }
    },
    "tax_filing": {
        "title": "What tax forms do I file?",
        "question": "Did you earn any US income this year (employment, stipend, scholarship)?",
        "yes": {
            "answer": "File Form 1040-NR (Non-Resident tax return) using Sprintax.",
            "next_steps": ["Gather W-2, 1042-S, 1098-T forms", "Use Sprintax (NOT TurboTax)", "Check state filing requirements too"],
            "warning": "Do NOT use TurboTax — it's for residents only and will file incorrectly."
        },
        "no": {
            "answer": "File Form 8843 (information return). This is required even with zero income.",
            "next_steps": ["Complete Form 8843", "Mail to IRS (check current address)", "Keep a copy and mailing receipt"],
            "warning": "Many students skip this. Don't — it's required for all F/J visa holders."
        }
    },
    "transit_visa": {
        "title": "Do I need a transit visa for my layover?",
        "question": "What country is your layover in?",
        "options": {
            "Canada": "YES — Indian passport holders need a transit visa for Canada, even with same PNR. Multiple students have been denied boarding without one.",
            "UK": "MAYBE — Check TIMATIC for your nationality. F1 visa holders from some countries can transit airside without visa. If changing terminals at Heathrow (T5→T3), a connector bus exists.",
            "UAE (Abu Dhabi/Dubai)": "NO — No transit visa needed if layover <8 hours and same PNR. Transportation arranged within airport.",
            "Other": "Check TIMATIC database (used by airlines) for your specific nationality + transit country combination. Don't rely on generic Google results."
        }
    },
    "venmo_vs_zelle": {
        "title": "Venmo or Zelle for payments?",
        "question": "Do you have an SSN?",
        "yes": {
            "answer": "Both work. Venmo has broader adoption, Zelle integrates with your bank.",
            "next_steps": ["Set up both for flexibility"],
            "warning": None
        },
        "no": {
            "answer": "Use Zelle. Venmo has a $300/week limit without SSN and often freezes international accounts.",
            "next_steps": ["Set up Zelle through your bank app", "Avoid Venmo until you have SSN"],
            "warning": "Multiple students hit Venmo's $300/week wall. Zelle has no such limit through most banks."
        }
    }
}


# ── HTML Template ───────────────────────────────────────────────────
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Borderless Desk — Your US Move Operating System</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

  * { margin: 0; padding: 0; box-sizing: border-box; }

  :root {
    --bg: #0a0a0f;
    --surface: #12121a;
    --surface-2: #1a1a28;
    --surface-3: #222236;
    --border: #2a2a40;
    --text: #e8e8f0;
    --text-dim: #8888a0;
    --text-muted: #55556a;
    --accent: #6366f1;
    --accent-glow: rgba(99, 102, 241, 0.15);
    --accent-hover: #818cf8;
    --critical: #ef4444;
    --critical-bg: rgba(239, 68, 68, 0.1);
    --high: #f59e0b;
    --high-bg: rgba(245, 158, 11, 0.1);
    --medium: #22c55e;
    --medium-bg: rgba(34, 197, 94, 0.1);
    --gold: #fbbf24;
    --radius: 12px;
    --radius-lg: 20px;
  }

  body {
    font-family: 'Inter', -apple-system, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
    min-height: 100vh;
  }

  /* ── Hero ── */
  .hero {
    position: relative;
    padding: 80px 24px 60px;
    text-align: center;
    overflow: hidden;
  }
  .hero::before {
    content: '';
    position: absolute;
    top: -200px;
    left: 50%;
    transform: translateX(-50%);
    width: 800px;
    height: 800px;
    background: radial-gradient(ellipse, var(--accent-glow) 0%, transparent 70%);
    pointer-events: none;
  }
  .hero-badge {
    display: inline-block;
    padding: 6px 16px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 100px;
    font-size: 13px;
    color: var(--accent-hover);
    font-weight: 500;
    margin-bottom: 24px;
    letter-spacing: 0.5px;
  }
  .hero h1 {
    font-size: clamp(36px, 6vw, 64px);
    font-weight: 900;
    line-height: 1.1;
    letter-spacing: -0.03em;
    margin-bottom: 16px;
    background: linear-gradient(135deg, #fff 0%, #a5b4fc 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .hero p {
    font-size: 18px;
    color: var(--text-dim);
    max-width: 640px;
    margin: 0 auto 32px;
    line-height: 1.7;
  }

  /* ── Stats bar ── */
  .stats-bar {
    display: flex;
    justify-content: center;
    gap: 32px;
    padding: 24px;
    flex-wrap: wrap;
    margin-bottom: 40px;
  }
  .stat {
    text-align: center;
  }
  .stat-num {
    font-size: 32px;
    font-weight: 800;
    color: var(--accent-hover);
    letter-spacing: -0.02em;
  }
  .stat-label {
    font-size: 12px;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 4px;
  }

  /* ── Navigation ── */
  .nav-tabs {
    display: flex;
    gap: 8px;
    padding: 0 24px;
    max-width: 1200px;
    margin: 0 auto 40px;
    overflow-x: auto;
    scrollbar-width: none;
  }
  .nav-tabs::-webkit-scrollbar { display: none; }
  .nav-tab {
    padding: 10px 20px;
    border-radius: 100px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-dim);
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.2s;
  }
  .nav-tab:hover { border-color: var(--accent); color: var(--text); }
  .nav-tab.active {
    background: var(--accent);
    border-color: var(--accent);
    color: white;
  }

  /* ── Main layout ── */
  .container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 24px;
  }

  /* ── Sections ── */
  .section { display: none; }
  .section.active { display: block; }

  /* ── Onboarding ── */
  .onboarding {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 40px;
    margin-bottom: 40px;
  }
  .onboarding h2 {
    font-size: 24px;
    font-weight: 700;
    margin-bottom: 8px;
  }
  .onboarding p {
    color: var(--text-dim);
    margin-bottom: 24px;
  }
  .form-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
  }
  .form-group label {
    display: block;
    font-size: 12px;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 6px;
  }
  .form-group select, .form-group input {
    width: 100%;
    padding: 12px 16px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 10px;
    color: var(--text);
    font-size: 14px;
    font-family: inherit;
    outline: none;
    transition: border 0.2s;
  }
  .form-group select:focus, .form-group input:focus {
    border-color: var(--accent);
  }
  .btn-primary {
    padding: 14px 32px;
    background: var(--accent);
    color: white;
    border: none;
    border-radius: 10px;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.2s;
    font-family: inherit;
  }
  .btn-primary:hover { background: var(--accent-hover); }

  /* ── Workflow cards ── */
  .workflow-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 20px;
    margin-bottom: 40px;
  }
  .workflow-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 28px;
    cursor: pointer;
    transition: all 0.2s;
    position: relative;
    overflow: hidden;
  }
  .workflow-card:hover {
    border-color: var(--accent);
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(99, 102, 241, 0.1);
  }
  .workflow-card .icon {
    font-size: 32px;
    margin-bottom: 16px;
  }
  .workflow-card h3 {
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 8px;
  }
  .workflow-card p {
    color: var(--text-dim);
    font-size: 14px;
  }
  .workflow-card .task-count {
    position: absolute;
    top: 20px;
    right: 20px;
    background: var(--surface-3);
    padding: 4px 12px;
    border-radius: 100px;
    font-size: 12px;
    color: var(--text-muted);
  }

  /* ── Workflow detail ── */
  .workflow-detail {
    display: none;
  }
  .workflow-detail.active {
    display: block;
  }
  .back-btn {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-dim);
    font-size: 14px;
    cursor: pointer;
    margin-bottom: 24px;
    font-family: inherit;
    transition: border 0.2s;
  }
  .back-btn:hover { border-color: var(--accent); color: var(--text); }
  .workflow-header {
    margin-bottom: 32px;
  }
  .workflow-header h2 {
    font-size: 28px;
    font-weight: 800;
  }
  .step-group {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    margin-bottom: 20px;
    overflow: hidden;
  }
  .step-group-header {
    padding: 20px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    cursor: pointer;
    transition: background 0.2s;
  }
  .step-group-header:hover { background: var(--surface-2); }
  .step-group-header h3 {
    font-size: 16px;
    font-weight: 600;
  }
  .urgency-badge {
    padding: 4px 10px;
    border-radius: 100px;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .urgency-critical { background: var(--critical-bg); color: var(--critical); }
  .urgency-high { background: var(--high-bg); color: var(--high); }
  .urgency-medium { background: var(--medium-bg); color: var(--medium); }

  .step-tasks {
    padding: 0 24px 20px;
    display: none;
  }
  .step-tasks.open { display: block; }

  .task-item {
    display: flex;
    gap: 12px;
    padding: 14px 0;
    border-top: 1px solid var(--border);
  }
  .task-check {
    width: 22px;
    height: 22px;
    border-radius: 6px;
    border: 2px solid var(--border);
    flex-shrink: 0;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s;
    margin-top: 2px;
  }
  .task-check:hover { border-color: var(--accent); }
  .task-check.checked {
    background: var(--accent);
    border-color: var(--accent);
  }
  .task-check.checked::after {
    content: '✓';
    color: white;
    font-size: 13px;
    font-weight: 700;
  }
  .task-text {
    flex: 1;
  }
  .task-text strong {
    display: block;
    font-size: 14px;
    font-weight: 500;
    margin-bottom: 4px;
  }
  .task-text .checked-text { text-decoration: line-through; color: var(--text-muted); }
  .task-tip {
    font-size: 13px;
    color: var(--gold);
    background: rgba(251, 191, 36, 0.08);
    padding: 8px 12px;
    border-radius: 8px;
    margin-top: 6px;
    line-height: 1.5;
  }
  .task-tip::before { content: '💡 '; }
  .chat-source {
    font-size: 11px;
    color: var(--text-muted);
    margin-top: 4px;
  }

  /* ── Decision trees ── */
  .decision-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 28px;
    margin-bottom: 20px;
  }
  .decision-card h3 {
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 12px;
  }
  .decision-question {
    font-size: 15px;
    color: var(--text-dim);
    margin-bottom: 16px;
    font-style: italic;
  }
  .decision-options {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
  }
  .decision-btn {
    padding: 10px 20px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text);
    font-size: 14px;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.2s;
  }
  .decision-btn:hover { border-color: var(--accent); background: var(--accent-glow); }
  .decision-btn.active { border-color: var(--accent); background: var(--accent); color: white; }
  .decision-answer {
    display: none;
    margin-top: 16px;
    padding: 16px;
    background: var(--surface-2);
    border-radius: 10px;
  }
  .decision-answer.show { display: block; }
  .decision-answer p { margin-bottom: 8px; }
  .decision-answer .warning {
    color: var(--critical);
    font-size: 13px;
    padding: 8px 12px;
    background: var(--critical-bg);
    border-radius: 8px;
    margin-top: 8px;
  }
  .decision-answer ul {
    list-style: none;
    padding: 0;
  }
  .decision-answer li {
    padding: 4px 0;
    font-size: 14px;
    color: var(--text-dim);
  }
  .decision-answer li::before { content: '→ '; color: var(--accent); }

  /* ── Analytics ── */
  .analytics-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
    margin-bottom: 40px;
  }
  .analytics-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 24px;
  }
  .analytics-card h3 {
    font-size: 14px;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 16px;
  }
  .bar-chart-item {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
  }
  .bar-label {
    font-size: 13px;
    width: 140px;
    flex-shrink: 0;
    color: var(--text-dim);
    text-overflow: ellipsis;
    overflow: hidden;
    white-space: nowrap;
  }
  .bar-track {
    flex: 1;
    height: 8px;
    background: var(--surface-3);
    border-radius: 4px;
    overflow: hidden;
  }
  .bar-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 4px;
    transition: width 0.6s ease;
  }
  .bar-value {
    font-size: 12px;
    color: var(--text-muted);
    width: 40px;
    text-align: right;
    flex-shrink: 0;
  }

  /* ── Expert cards ── */
  .expert-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .expert-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px;
    background: var(--surface-2);
    border-radius: 8px;
  }
  .expert-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: var(--accent-glow);
    border: 2px solid var(--accent);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    font-weight: 700;
    color: var(--accent-hover);
    flex-shrink: 0;
  }
  .expert-name {
    font-size: 14px;
    font-weight: 500;
  }
  .expert-count {
    font-size: 12px;
    color: var(--text-muted);
    margin-left: auto;
  }

  /* ── Community insights ── */
  .insight-card {
    background: var(--surface-2);
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 12px;
    font-size: 14px;
    color: var(--text-dim);
    line-height: 1.6;
    border-left: 3px solid var(--accent);
  }
  .insight-card .category {
    font-size: 11px;
    color: var(--accent-hover);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 6px;
  }

  /* ── Footer ── */
  .footer {
    text-align: center;
    padding: 60px 24px;
    color: var(--text-muted);
    font-size: 13px;
    border-top: 1px solid var(--border);
    margin-top: 60px;
  }

  /* ── Responsive ── */
  @media (max-width: 640px) {
    .form-grid { grid-template-columns: 1fr; }
    .workflow-grid { grid-template-columns: 1fr; }
    .analytics-grid { grid-template-columns: 1fr; }
    .stats-bar { gap: 16px; }
    .onboarding { padding: 24px; }
  }
</style>
</head>
<body>

<div class="hero">
  <div class="hero-badge">Built from 12,091 real community messages</div>
  <h1>Borderless Desk</h1>
  <p>The operating system for international students moving to the US. Not another chatbot — a structured workflow engine built from real pain points.</p>
</div>

<div class="stats-bar">
  <div class="stat">
    <div class="stat-num">{{ stats.total_messages | commafy }}</div>
    <div class="stat-label">Messages Analyzed</div>
  </div>
  <div class="stat">
    <div class="stat-num">{{ stats.total_questions | commafy }}</div>
    <div class="stat-label">Questions Detected</div>
  </div>
  <div class="stat">
    <div class="stat-num">{{ stats.total_stressed }}</div>
    <div class="stat-label">Stress Signals</div>
  </div>
  <div class="stat">
    <div class="stat-num">{{ stats.total_commercial }}</div>
    <div class="stat-label">Commercial Moments</div>
  </div>
</div>

<div class="nav-tabs" id="navTabs">
  <button class="nav-tab active" data-section="workflows">Workflows</button>
  <button class="nav-tab" data-section="decisions">Decision Trees</button>
  <button class="nav-tab" data-section="analytics">Pain Point Analytics</button>
  <button class="nav-tab" data-section="experts">Trust Experts</button>
  <button class="nav-tab" data-section="insights">Community Insights</button>
  <button class="nav-tab" data-section="onboarding">Profile Setup</button>
</div>

<div class="container">

  <!-- ─── WORKFLOWS ─── -->
  <div class="section active" id="sec-workflows">
    <div id="workflowGrid" class="workflow-grid">
      {% for key, wf in workflows.items() %}
      <div class="workflow-card" onclick="openWorkflow('{{ key }}')">
        <div class="icon">{{ wf.icon }}</div>
        <div class="task-count">{{ wf.total_tasks }} tasks</div>
        <h3>{{ wf.title }}</h3>
        <p>{{ wf.description }}</p>
      </div>
      {% endfor %}
    </div>

    {% for key, wf in workflows.items() %}
    <div class="workflow-detail" id="wf-{{ key }}">
      <button class="back-btn" onclick="closeWorkflow()">← Back to workflows</button>
      <div class="workflow-header">
        <h2>{{ wf.icon }} {{ wf.title }}</h2>
      </div>
      {% for step in wf.steps %}
      <div class="step-group">
        <div class="step-group-header" onclick="toggleStep(this)">
          <h3>{{ step.title }}</h3>
          <span class="urgency-badge urgency-{{ step.urgency }}">{{ step.urgency }}</span>
        </div>
        <div class="step-tasks">
          {% for task in step.tasks %}
          <div class="task-item">
            <div class="task-check" onclick="event.stopPropagation(); toggleCheck(this)"></div>
            <div class="task-text">
              <strong>{{ task.text }}</strong>
              {% if task.tip %}
              <div class="task-tip">{{ task.tip }}</div>
              {% endif %}
              {% if task.source == 'chat_pattern' %}
              <div class="chat-source">Source: Community chat pattern</div>
              {% endif %}
            </div>
          </div>
          {% endfor %}
        </div>
      </div>
      {% endfor %}
    </div>
    {% endfor %}
  </div>

  <!-- ─── DECISION TREES ─── -->
  <div class="section" id="sec-decisions">
    {% for key, dt in decision_trees.items() %}
    <div class="decision-card" id="dt-{{ key }}">
      <h3>{{ dt.title }}</h3>
      <div class="decision-question">{{ dt.question }}</div>
      {% if dt.get('options') %}
      <div class="decision-options">
        {% for opt, answer in dt.options.items() %}
        <button class="decision-btn" onclick="showDecisionOption(this, '{{ key }}', '{{ opt }}')">{{ opt }}</button>
        {% endfor %}
      </div>
      {% for opt, answer in dt.options.items() %}
      <div class="decision-answer" id="da-{{ key }}-{{ opt | replace(' ', '_') | replace('(', '') | replace(')', '') | replace('/', '_') }}">
        <p>{{ answer }}</p>
      </div>
      {% endfor %}
      {% else %}
      <div class="decision-options">
        <button class="decision-btn" onclick="showDecisionYesNo(this, '{{ key }}', 'yes')">Yes</button>
        <button class="decision-btn" onclick="showDecisionYesNo(this, '{{ key }}', 'no')">No</button>
      </div>
      <div class="decision-answer" id="da-{{ key }}-yes">
        <p><strong>{{ dt.yes.answer }}</strong></p>
        <ul>{% for s in dt.yes.next_steps %}<li>{{ s }}</li>{% endfor %}</ul>
        {% if dt.yes.warning %}<div class="warning">⚠️ {{ dt.yes.warning }}</div>{% endif %}
      </div>
      <div class="decision-answer" id="da-{{ key }}-no">
        <p><strong>{{ dt.no.answer }}</strong></p>
        <ul>{% for s in dt.no.next_steps %}<li>{{ s }}</li>{% endfor %}</ul>
        {% if dt.no.warning %}<div class="warning">⚠️ {{ dt.no.warning }}</div>{% endif %}
      </div>
      {% endif %}
    </div>
    {% endfor %}
  </div>

  <!-- ─── ANALYTICS ─── -->
  <div class="section" id="sec-analytics">
    <div class="analytics-grid">
      <div class="analytics-card">
        <h3>Questions by Category</h3>
        {% for cat, count in question_counts %}
        <div class="bar-chart-item">
          <span class="bar-label">{{ cat | replace('_', ' ') | title }}</span>
          <div class="bar-track">
            <div class="bar-fill" style="width: {{ (count / max_q * 100) | int }}%"></div>
          </div>
          <span class="bar-value">{{ count }}</span>
        </div>
        {% endfor %}
      </div>
      <div class="analytics-card">
        <h3>All Messages by Category</h3>
        {% for cat, count in category_counts %}
        <div class="bar-chart-item">
          <span class="bar-label">{{ cat | replace('_', ' ') | title }}</span>
          <div class="bar-track">
            <div class="bar-fill" style="width: {{ (count / max_c * 100) | int }}%"></div>
          </div>
          <span class="bar-value">{{ count }}</span>
        </div>
        {% endfor %}
      </div>
      <div class="analytics-card">
        <h3>Journey Stage Distribution</h3>
        {% for stage, count in stage_counts %}
        <div class="bar-chart-item">
          <span class="bar-label">{{ stage | replace('_', ' ') | title }}</span>
          <div class="bar-track">
            <div class="bar-fill" style="width: {{ (count / max_s * 100) | int }}%"></div>
          </div>
          <span class="bar-value">{{ count }}</span>
        </div>
        {% endfor %}
      </div>
      <div class="analytics-card">
        <h3>Monthly Message Volume</h3>
        {% for month, count in monthly_volume %}
        <div class="bar-chart-item">
          <span class="bar-label">{{ month }}</span>
          <div class="bar-track">
            <div class="bar-fill" style="width: {{ (count / max_m * 100) | int }}%"></div>
          </div>
          <span class="bar-value">{{ count }}</span>
        </div>
        {% endfor %}
      </div>
    </div>
  </div>

  <!-- ─── TRUST EXPERTS ─── -->
  <div class="section" id="sec-experts">
    <div class="analytics-grid">
      <div class="analytics-card">
        <h3>Top Contributors (All Categories)</h3>
        <div class="expert-list">
          {% for exp in top_contributors[:12] %}
          <div class="expert-item">
            <div class="expert-avatar">{{ exp.name[0:2] | upper }}</div>
            <span class="expert-name">{{ exp.name }}</span>
            <span class="expert-count">{{ exp.total_answers }} answers</span>
          </div>
          {% endfor %}
        </div>
      </div>
      {% for cat in ['visa_immigration', 'banking_credit', 'tax_compliance', 'ssn_id', 'work_authorization', 'housing_sublet'] %}
      {% if trust_experts.get(cat) %}
      <div class="analytics-card">
        <h3>{{ cat | replace('_', ' ') | title }} Experts</h3>
        <div class="expert-list">
          {% for exp in trust_experts[cat] %}
          <div class="expert-item">
            <div class="expert-avatar">{{ exp.name[0:2] | upper }}</div>
            <span class="expert-name">{{ exp.name }}</span>
            <span class="expert-count">{{ exp.answers }} answers</span>
          </div>
          {% endfor %}
        </div>
      </div>
      {% endif %}
      {% endfor %}
    </div>
  </div>

  <!-- ─── COMMUNITY INSIGHTS ─── -->
  <div class="section" id="sec-insights">
    <h2 style="font-size: 24px; font-weight: 700; margin-bottom: 8px;">Stress Signals from the Community</h2>
    <p style="color: var(--text-dim); margin-bottom: 24px;">Real moments of confusion and urgency detected from chat patterns</p>
    {% for s in stress_signals[:20] %}
    <div class="insight-card">
      <div class="category">{{ s.stage | replace('_', ' ') | title }}</div>
      {{ s.text }}
    </div>
    {% endfor %}

    <h2 style="font-size: 24px; font-weight: 700; margin: 40px 0 8px;">Commercial Moments</h2>
    <p style="color: var(--text-dim); margin-bottom: 24px;">High-intent moments where users are ready to act or spend</p>
    {% for c in commercial_moments[:20] %}
    <div class="insight-card" style="border-left-color: var(--gold);">
      <div class="category" style="color: var(--gold);">{{ c.cats | join(', ') | replace('_', ' ') }}</div>
      {{ c.text }}
    </div>
    {% endfor %}
  </div>

  <!-- ─── ONBOARDING ─── -->
  <div class="section" id="sec-onboarding">
    <div class="onboarding">
      <h2>Set Up Your Profile</h2>
      <p>Tell us about your situation so we can personalize your workflow timeline</p>
      <div class="form-grid">
        <div class="form-group">
          <label>Nationality</label>
          <select id="nationality">
            <option value="">Select...</option>
            <option value="india">India</option>
            <option value="china">China</option>
            <option value="brazil">Brazil</option>
            <option value="nigeria">Nigeria</option>
            <option value="canada">Canada</option>
            <option value="uk">United Kingdom</option>
            <option value="other">Other</option>
          </select>
        </div>
        <div class="form-group">
          <label>School</label>
          <select id="school">
            <option value="">Select...</option>
            <option value="wharton">Wharton (UPenn)</option>
            <option value="hbs">Harvard Business School</option>
            <option value="gsb">Stanford GSB</option>
            <option value="booth">Chicago Booth</option>
            <option value="sloan">MIT Sloan</option>
            <option value="kellogg">Kellogg</option>
            <option value="columbia">Columbia</option>
            <option value="other">Other</option>
          </select>
        </div>
        <div class="form-group">
          <label>Program</label>
          <select id="program">
            <option value="">Select...</option>
            <option value="mba">MBA</option>
            <option value="ms">MS / Masters</option>
            <option value="phd">PhD</option>
            <option value="undergrad">Undergraduate</option>
          </select>
        </div>
        <div class="form-group">
          <label>Visa Type</label>
          <select id="visa">
            <option value="">Select...</option>
            <option value="f1">F-1</option>
            <option value="j1">J-1</option>
            <option value="h1b">H-1B</option>
            <option value="pending">Not yet applied</option>
          </select>
        </div>
        <div class="form-group">
          <label>Current Stage</label>
          <select id="stage">
            <option value="">Select...</option>
            <option value="admitted">Just admitted</option>
            <option value="visa_prep">Visa preparation</option>
            <option value="pre_departure">Pre-departure</option>
            <option value="just_arrived">Just arrived</option>
            <option value="first_semester">First semester</option>
            <option value="internship">Internship prep</option>
            <option value="graduating">Graduating</option>
          </select>
        </div>
        <div class="form-group">
          <label>Arrival Date</label>
          <input type="date" id="arrivalDate">
        </div>
      </div>
      <button class="btn-primary" onclick="generateTimeline()">Generate My Timeline</button>
      <div id="timelineResult" style="margin-top: 24px; display: none;">
        <h3 style="margin-bottom: 12px;">Your Personalized Timeline</h3>
        <div id="timelineContent"></div>
      </div>
    </div>
  </div>

</div>

<div class="footer">
  <p>Borderless Desk — Built from real community data, not generic content</p>
  <p style="margin-top: 8px;">12,091 messages · 3,486 questions · 11 pain categories · 6 workflow stages</p>
</div>

<script>
  // ── Tab navigation ──
  document.querySelectorAll('.nav-tab').forEach(tab => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      tab.classList.add('active');
      document.getElementById('sec-' + tab.dataset.section).classList.add('active');
    });
  });

  // ── Workflow open/close ──
  function openWorkflow(key) {
    document.getElementById('workflowGrid').style.display = 'none';
    document.getElementById('wf-' + key).classList.add('active');
    // Auto-open first step group
    const first = document.querySelector('#wf-' + key + ' .step-tasks');
    if (first) first.classList.add('open');
  }
  function closeWorkflow() {
    document.querySelectorAll('.workflow-detail').forEach(d => d.classList.remove('active'));
    document.getElementById('workflowGrid').style.display = 'grid';
  }

  // ── Step toggle ──
  function toggleStep(header) {
    header.nextElementSibling.classList.toggle('open');
  }

  // ── Task check ──
  function toggleCheck(el) {
    el.classList.toggle('checked');
    const textEl = el.nextElementSibling.querySelector('strong');
    if (el.classList.contains('checked')) {
      textEl.classList.add('checked-text');
    } else {
      textEl.classList.remove('checked-text');
    }
    // Save state
    updateProgress();
  }
  function updateProgress() {
    const total = document.querySelectorAll('.task-check').length;
    const done = document.querySelectorAll('.task-check.checked').length;
    // Could persist to localStorage
  }

  // ── Decision trees ──
  function showDecisionYesNo(btn, key, choice) {
    const card = document.getElementById('dt-' + key);
    card.querySelectorAll('.decision-btn').forEach(b => b.classList.remove('active'));
    card.querySelectorAll('.decision-answer').forEach(a => a.classList.remove('show'));
    btn.classList.add('active');
    document.getElementById('da-' + key + '-' + choice).classList.add('show');
  }
  function showDecisionOption(btn, key, opt) {
    const card = document.getElementById('dt-' + key);
    card.querySelectorAll('.decision-btn').forEach(b => b.classList.remove('active'));
    card.querySelectorAll('.decision-answer').forEach(a => a.classList.remove('show'));
    btn.classList.add('active');
    const safeOpt = opt.replace(/ /g, '_').replace(/[()]/g, '').replace(/\\//g, '_');
    document.getElementById('da-' + key + '-' + safeOpt).classList.add('show');
  }

  // ── Timeline generator ──
  function generateTimeline() {
    const nationality = document.getElementById('nationality').value;
    const school = document.getElementById('school').value;
    const stage = document.getElementById('stage').value;
    const visa = document.getElementById('visa').value;
    const arrival = document.getElementById('arrivalDate').value;

    let html = '';
    const items = [];

    if (stage === 'admitted' || stage === 'visa_prep') {
      items.push({period: 'Now', tasks: ['Complete DS-160 form', 'Book visa interview/Dropbox appointment', 'Pay SEVIS fee']});
      items.push({period: 'After Visa', tasks: ['Research transit visa requirements', 'Book flights', 'Apply for Zolve/Niyo forex card']});
      items.push({period: '2 Weeks Before', tasks: ['Pack medicines with prescriptions', 'Complete vaccinations', 'Get travel insurance']});
    }
    if (stage === 'pre_departure') {
      items.push({period: 'Now', tasks: ['Check transit visa for ALL layover countries', 'Print document copies', 'Download offline maps']});
      if (nationality === 'india') {
        items.push({period: 'Important', tasks: ['Canada transit: You NEED a transit visa', 'Carry pressure cooker in checked bag only', 'Cash limit: declare if >$10K']});
      }
    }
    if (stage === 'just_arrived') {
      items.push({period: 'Day 1-3', tasks: ['Print I-94 from i94.cbp.dhs.gov', 'Open bank account (BoFA/Chase)', 'Get US SIM card', 'Complete ISSS arrival check-in']});
      items.push({period: 'Week 1-2', tasks: ['Get SSN denial letter (if no employment)', 'Apply for state ID at DMV', 'Set up Zelle (not Venmo)']});
      items.push({period: 'Month 1', tasks: ['Apply for credit card', 'Get renters insurance', 'Start building credit history']});
    }
    if (stage === 'first_semester' || stage === 'internship') {
      items.push({period: 'Now', tasks: ['Understand CPT requirements', 'Start sublet search early', 'Check STEM major eligibility for OPT extension']});
      items.push({period: 'Tax Season', tasks: ['File Form 8843 or 1040-NR', 'Use Sprintax (NOT TurboTax)', 'Check state tax obligations']});
    }
    if (stage === 'graduating') {
      items.push({period: 'Before Graduation', tasks: ['Apply for OPT through ISSS', 'Get travel endorsement on I-20', 'Understand H-1B timeline']});
    }

    if (items.length === 0) {
      items.push({period: 'Start Here', tasks: ['Fill in your profile above for personalized guidance', 'Check the Workflows tab for step-by-step checklists']});
    }

    html = items.map(item =>
      '<div style="background: var(--surface-2); border-radius: 10px; padding: 16px; margin-bottom: 12px;">' +
      '<strong style="color: var(--accent-hover);">' + item.period + '</strong>' +
      '<ul style="margin-top: 8px; padding-left: 16px;">' +
      item.tasks.map(t => '<li style="padding: 4px 0; color: var(--text-dim); font-size: 14px;">' + t + '</li>').join('') +
      '</ul></div>'
    ).join('');

    const result = document.getElementById('timelineResult');
    result.style.display = 'block';
    document.getElementById('timelineContent').innerHTML = html;
  }
</script>

</body>
</html>
"""


# ── Jinja custom filter ─────────────────────────────────────────────
@app.template_filter('commafy')
def commafy(value):
    return f"{value:,}"


@app.route('/')
def index():
    ds = DATASET
    cat_counts = list(ds['category_counts'].items())
    q_counts = list(ds['question_counts_by_category'].items())
    stage_counts = list(ds['journey_stage_distribution'].items())
    monthly = list(ds['monthly_volume'].items())

    max_c = max((v for _, v in cat_counts), default=1)
    max_q = max((v for _, v in q_counts), default=1)
    max_s = max((v for _, v in stage_counts), default=1)
    max_m = max((v for _, v in monthly), default=1)

    # Count tasks per workflow
    for wf in WORKFLOWS.values():
        wf['total_tasks'] = sum(len(step['tasks']) for step in wf['steps'])

    return render_template_string(
        HTML,
        stats=ds['summary'],
        workflows=WORKFLOWS,
        decision_trees=DECISION_TREES,
        category_counts=cat_counts,
        question_counts=q_counts,
        stage_counts=stage_counts,
        monthly_volume=monthly,
        max_c=max_c,
        max_q=max_q,
        max_s=max_s,
        max_m=max_m,
        trust_experts=ds.get('trust_experts', {}),
        top_contributors=ds.get('top_contributors', []),
        stress_signals=ds.get('stress_signals', []),
        commercial_moments=ds.get('commercial_moments', []),
    )


@app.route('/api/dataset')
def api_dataset():
    return jsonify(DATASET)


@app.route('/api/messages')
def api_messages():
    cat = request.args.get('category')
    stage = request.args.get('stage')
    q_only = request.args.get('questions_only') == 'true'
    limit = int(request.args.get('limit', 50))

    filtered = MESSAGES
    if cat:
        filtered = [m for m in filtered if cat in m.get('categories', [])]
    if stage:
        filtered = [m for m in filtered if m.get('journey_stage') == stage]
    if q_only:
        filtered = [m for m in filtered if m.get('is_question')]
    return jsonify(filtered[:limit])


if __name__ == '__main__':
    print("\n═══ Borderless Desk — Starting Server ═══")
    print("Open http://localhost:5001 in your browser\n")
    app.run(debug=True, port=5001)
