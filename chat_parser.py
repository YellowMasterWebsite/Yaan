"""
Borderless Desk — Chat Parser & Proprietary Dataset Extractor
Parses WhatsApp exports and extracts structured gold-mine data:
  - Questions by category
  - Journey stage mapping
  - Trust experts
  - Commercial moments
  - Edge cases
  - Emotional signals
"""

import re
import json
from collections import Counter, defaultdict
from datetime import datetime

# ── WhatsApp message regex ──────────────────────────────────────────
MSG_RE = re.compile(
    r'^\[(\d{1,2}/\d{1,2}/\d{2,4},\s*\d{1,2}:\d{2}:\d{2}[\s\u202f]*[AP]M)\]\s*([^:]+?):\s*(.*)',
    re.MULTILINE
)

SYSTEM_MARKERS = [
    'joined using', 'left', 'created this group', 'changed their phone',
    'added', 'Messages and calls are end-to-end', 'This business uses',
    'This message was deleted', 'image omitted', 'video omitted',
    'audio omitted', 'sticker omitted', 'document omitted', 'GIF omitted',
    'Contact card omitted', 'You joined', '<attached:'
]

# ── Category keyword maps ───────────────────────────────────────────
CATEGORIES = {
    'visa_immigration': [
        r'\bvisa\b', r'\bf-?1\b', r'\bi-?20\b', r'\bds-?160\b', r'\bdropbox\b',
        r'\bconsulate\b', r'\bembassy\b', r'\bstamp', r'\bsevis\b', r'\bvac\b',
        r'\binterview\b.*visa', r'\bvisa.*interview', r'\badmin.*process',
        r'\b221g\b', r'\bceac\b', r'\bvisa.*slot'
    ],
    'transit_visa': [
        r'\btransit.*visa', r'\blayover', r'\bterminal.*change',
        r'\btransit.*required', r'\bdenied.*boarding'
    ],
    'banking_credit': [
        r'\bbank\s*account', r'\bchase\b', r'\bbofa\b', r'\bbank\s*of\s*america',
        r'\bcredit\s*card', r'\bcredit\s*score', r'\bcredit\s*limit',
        r'\bcredit\s*history', r'\bnova\s*credit', r'\bamex\b', r'\bsecured\s*card',
        r'\bzolve\b', r'\bniyo\b', r'\bvenmo\b', r'\bzelle\b', r'\bwise\b',
        r'\bflywire\b'
    ],
    'tax_compliance': [
        r'\btax\b', r'\bsprintax\b', r'\b1040', r'\b8843\b', r'\bw-?4\b',
        r'\bw-?2\b', r'\b1098', r'\bnon-?resident', r'\birs\b', r'\bfiling\b',
        r'\bturbotax\b', r'\btax.*return', r'\btax.*form'
    ],
    'ssn_id': [
        r'\bssn\b', r'\bsocial\s*security', r'\bdmv\b', r'\bdriver.*license',
        r'\bstate\s*id', r'\bi-?94\b', r'\bpenndot\b', r'\bletter.*ineligib',
        r'\bletter.*denial'
    ],
    'housing_sublet': [
        r'\bsublet', r'\bapartment', r'\blease\b', r'\brent\b', r'\broommate',
        r'\bhousing\b', r'\bmove-?in', r'\bfurnish', r'\blemonade\b.*insur',
        r'\brenter.*insur'
    ],
    'work_authorization': [
        r'\bopt\b', r'\bcpt\b', r'\bh-?1b\b', r'\bsponsor', r'\bwork\s*auth',
        r'\bstem\s*opt', r'\bisss\b', r'\bead\b', r'\bemployment\s*auth'
    ],
    'travel_logistics': [
        r'\bflight\b', r'\bbaggage\b', r'\bluggage\b', r'\bairport\b',
        r'\bcustoms\b', r'\bcash.*carry', r'\bcooker\b', r'\bmedicine.*carry',
        r'\bpacking\b'
    ],
    'financial_setup': [
        r'\bforex\b', r'\bstudent\s*loan', r'\bjuno\b', r'\bearnest\b',
        r'\bdiscover.*loan', r'\bhdfc\b', r'\bsbi\b', r'\bremittance',
        r'\bwire\s*transfer', r'\bphone\s*plan', r'\bsim\s*card', r'\bt-?mobile',
        r'\bverizon\b', r'\bat&t\b'
    ],
    'health_medical': [
        r'\bvaccin', r'\bmmr\b', r'\baetna\b', r'\bguardian\b.*insur',
        r'\bhealth\s*insur', r'\bmedicin', r'\bprescription\b'
    ],
    'recruiting_career': [
        r'\brecruit', r'\binterview\b.*job', r'\bjob.*interview',
        r'\bnetworking\b', r'\bcover\s*letter', r'\bresume\b',
        r'\binternship\b', r'\bfull-?time\b.*offer', r'\boffer\b.*accept'
    ]
}

# Compile patterns
COMPILED_CATS = {}
for cat, patterns in CATEGORIES.items():
    COMPILED_CATS[cat] = [re.compile(p, re.IGNORECASE) for p in patterns]

# ── Question detection ──────────────────────────────────────────────
QUESTION_SIGNALS = re.compile(
    r'\?|anyone.*know|has anyone|does anyone|can someone|how do|where do|'
    r'what is the|is there|do we need|should I|do I need|is it|'
    r'has somebody|please help|need help|confused about|pls dm',
    re.IGNORECASE
)

# ── Stress / emotional signals ──────────────────────────────────────
STRESS_RE = re.compile(
    r'\bstruggling\b|\banxious\b|\bstress\b|\bpanic\b|\boverwhelm|\bconfus|'
    r'\bworried\b|\bfrustrat|\bsent.*back\b|\bturned.*away\b|\burgent\b|'
    r'\basap\b|\bscared\b|\bnerv|\blast.*minute|\bfell.*through|'
    r'\brejected\b|\bdenied\b',
    re.IGNORECASE
)

# ── Commercial intent signals ───────────────────────────────────────
COMMERCIAL_RE = re.compile(
    r'\bapplied for\b|\bopened.*account|\bsigned up|\bbought\b|\bpurchased|'
    r'\bordered\b|\bbooked\b|\bpaid\b|\bsubscri|\bstarted.*plan|'
    r'\bgot.*approved|\bcredit.*limit|\bdelivered\b|\bshipping\b',
    re.IGNORECASE
)

# ── Journey stage by date heuristic ─────────────────────────────────
def classify_stage(text_lower, month):
    """Classify message into journey stage based on content + timing."""
    if any(w in text_lower for w in ['ds-160', 'visa interview', 'dropbox', 'consulate', 'embassy', 'packing', 'flight book']):
        return 'pre_departure'
    if any(w in text_lower for w in ['landed', 'arrived', 'airport', 'customs', 'uber from', 'first day']):
        return 'arrival'
    if any(w in text_lower for w in ['bank account', 'sim card', 'phone plan', 'i-94', 'ssn office']):
        return 'first_week'
    if any(w in text_lower for w in ['dmv', 'driver', 'credit card', 'credit score', 'renters insur']):
        return 'first_month'
    if any(w in text_lower for w in ['cpt', 'internship', 'sublet', 'summer']):
        return 'internship_prep'
    if any(w in text_lower for w in ['tax', 'sprintax', '8843', '1040', 'filing']):
        return 'tax_season'
    if any(w in text_lower for w in ['opt', 'h-1b', 'full-time', 'graduation', 'stem ext']):
        return 'post_graduation'
    return 'general'


def parse_chat(filepath):
    """Parse a WhatsApp export into structured messages."""
    messages = []
    with open(filepath, 'r', encoding='utf-8') as f:
        raw = f.read()

    for match in MSG_RE.finditer(raw):
        ts_str, sender, text = match.group(1), match.group(2).strip(), match.group(3).strip()

        # Strip unicode markers
        text = text.replace('\u200e', '').replace('\u202f', ' ').strip()
        sender = sender.replace('\u202f', ' ').replace('\u200e', '').strip()

        # Skip system messages
        if any(marker in text for marker in SYSTEM_MARKERS):
            continue
        if not text or len(text) < 3:
            continue

        # Parse timestamp - normalize unicode spaces
        ts_clean = ts_str.replace('\u202f', ' ').strip()
        try:
            ts = datetime.strptime(ts_clean, '%m/%d/%y, %I:%M:%S %p')
        except ValueError:
            try:
                ts = datetime.strptime(ts_clean, '%m/%d/%Y, %I:%M:%S %p')
            except ValueError:
                continue

        text_lower = text.lower()

        # Categorize
        cats = []
        for cat, patterns in COMPILED_CATS.items():
            if any(p.search(text) for p in patterns):
                cats.append(cat)

        is_question = bool(QUESTION_SIGNALS.search(text))
        is_stressed = bool(STRESS_RE.search(text))
        is_commercial = bool(COMMERCIAL_RE.search(text))
        stage = classify_stage(text_lower, ts.month)

        messages.append({
            'timestamp': ts.isoformat(),
            'month': ts.strftime('%Y-%m'),
            'sender': sender,
            'text': text[:500],
            'categories': cats,
            'is_question': is_question,
            'is_stressed': is_stressed,
            'is_commercial': is_commercial,
            'journey_stage': stage,
            'word_count': len(text.split())
        })

    return messages


def build_dataset(chat_files):
    """Build the full proprietary dataset from multiple chat files."""
    all_messages = []
    for f in chat_files:
        msgs = parse_chat(f)
        all_messages.extend(msgs)
        print(f"  Parsed {f}: {len(msgs)} meaningful messages")

    print(f"\nTotal meaningful messages: {len(all_messages)}")

    # ── Aggregate analytics ─────────────────────────────────────────
    cat_counts = Counter()
    question_cats = Counter()
    stage_counts = Counter()
    sender_cats = defaultdict(lambda: Counter())
    sender_answers = Counter()
    stress_msgs = []
    commercial_msgs = []
    questions_by_cat = defaultdict(list)
    monthly_volume = Counter()

    for m in all_messages:
        for c in m['categories']:
            cat_counts[c] += 1
            if m['is_question']:
                question_cats[c] += 1
                if len(questions_by_cat[c]) < 10:
                    questions_by_cat[c].append(m['text'][:200])
            if not m['is_question'] and m['word_count'] > 15:
                sender_cats[m['sender']][c] += 1
                sender_answers[m['sender']] += 1

        stage_counts[m['journey_stage']] += 1
        monthly_volume[m['month']] += 1

        if m['is_stressed']:
            stress_msgs.append({'sender': m['sender'], 'text': m['text'][:200], 'stage': m['journey_stage']})
        if m['is_commercial']:
            commercial_msgs.append({'sender': m['sender'], 'text': m['text'][:200], 'cats': m['categories']})

    # ── Trust experts: top answerers per category ───────────────────
    trust_experts = {}
    for cat in CATEGORIES:
        experts = []
        for sender, cats in sender_cats.items():
            if cats[cat] >= 3:
                experts.append({'name': sender, 'answers': cats[cat]})
        experts.sort(key=lambda x: x['answers'], reverse=True)
        trust_experts[cat] = experts[:5]

    # ── Build output ────────────────────────────────────────────────
    dataset = {
        'summary': {
            'total_messages': len(all_messages),
            'total_questions': sum(1 for m in all_messages if m['is_question']),
            'total_stressed': len(stress_msgs),
            'total_commercial': len(commercial_msgs),
        },
        'category_counts': dict(cat_counts.most_common()),
        'question_counts_by_category': dict(question_cats.most_common()),
        'journey_stage_distribution': dict(stage_counts.most_common()),
        'monthly_volume': dict(sorted(monthly_volume.items())),
        'trust_experts': trust_experts,
        'sample_questions': {k: v for k, v in questions_by_cat.items()},
        'stress_signals': stress_msgs[:30],
        'commercial_moments': commercial_msgs[:30],
        'top_contributors': [
            {'name': s, 'total_answers': c}
            for s, c in sender_answers.most_common(20)
        ]
    }

    return dataset, all_messages


if __name__ == '__main__':
    import os
    base = os.path.dirname(os.path.abspath(__file__))
    chats = [
        os.path.join(base, 'chat1', '_chat.txt'),
        os.path.join(base, 'chat2', '_chat.txt'),
        os.path.join(base, 'chat3', '_chat.txt'),
    ]

    print("═══ Borderless Desk — Proprietary Dataset Extraction ═══\n")
    dataset, messages = build_dataset(chats)

    # Save dataset
    out_path = os.path.join(base, 'proprietary_dataset.json')
    with open(out_path, 'w') as f:
        json.dump(dataset, f, indent=2, default=str)
    print(f"\nDataset saved to {out_path}")

    # Save raw parsed messages
    msgs_path = os.path.join(base, 'parsed_messages.json')
    with open(msgs_path, 'w') as f:
        json.dump(messages, f, indent=2, default=str)
    print(f"Parsed messages saved to {msgs_path}")

    # Print summary
    print(f"\n{'─'*60}")
    print(f"Summary:")
    print(f"  Messages: {dataset['summary']['total_messages']}")
    print(f"  Questions: {dataset['summary']['total_questions']}")
    print(f"  Stressed: {dataset['summary']['total_stressed']}")
    print(f"  Commercial intent: {dataset['summary']['total_commercial']}")
    print(f"\nCategory distribution:")
    for cat, count in dataset['category_counts'].items():
        q = dataset['question_counts_by_category'].get(cat, 0)
        print(f"  {cat}: {count} messages ({q} questions)")
    print(f"\nJourney stages:")
    for stage, count in dataset['journey_stage_distribution'].items():
        print(f"  {stage}: {count}")
