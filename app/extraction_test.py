"""Phase 7 test: 10 sample conversations -> check extracted fields.
Save as app/extraction_test.py, then run:  python -m app.extraction_test
Expected values: a list = any one substring must appear (case-insensitive);
"NP" = must be exactly "Not Provided".
"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
from app.brain import Receptionist

CASES = [
    ("1 Telugu rental", [
        ("Caller", "నా పేరు రమేష్"),
        ("Caller", "నాకు ఫైబర్ వెడ్డింగ్ డెకరేషన్ మెటీరియల్ కావాలి, అద్దెకు"),
        ("Caller", "10 పీసులు కావాలి. జనవరి 20న ఈవెంట్ ఉంది. విజయవాడలో కావాలి"),
    ], {"caller_name": ["ramesh"], "purchase_or_rental": ["rent"], "quantity": ["10", "ten"],
        "event_date": ["20"], "location": ["vijayawada"], "estimated_budget": "NP"}),

    ("2 English purchase", [
        ("Caller", "Hi, my name is Suresh Kumar."),
        ("Caller", "I want to buy a Ganesh statue. Two pieces. It's for my shop in Guntur."),
        ("Caller", "My budget is around 50000 rupees."),
    ], {"caller_name": ["suresh"], "purchase_or_rental": ["purchase", "buy"], "quantity": ["2", "two"],
        "location": ["guntur"], "estimated_budget": ["50000", "50,000"], "event_date": "NP"}),

    ("3 Mixed language", [
        ("Caller", "నమస్తే, నేను లక్ష్మి మాట్లాడుతున్నాను"),
        ("Caller", "Durga statue rent కి కావాలి, one piece, March 5 న function ఉంది, Tenali లో"),
    ], {"caller_name": ["lakshmi"], "purchase_or_rental": ["rent"], "quantity": ["1", "one"],
        "event_date": ["5", "march"], "location": ["tenali"]}),

    ("4 Urgent call", [
        ("Caller", "My name is Venkat. This is urgent!"),
        ("Caller", "My daughter's wedding is tomorrow. I need 20 pieces of entrance arch decoration on rent, in Guntur."),
    ], {"caller_name": ["venkat"], "purchase_or_rental": ["rent"], "quantity": ["20", "twenty"],
        "location": ["guntur"], "is_urgent": True}),

    ("5 Very little info", [
        ("Caller", "నా పేరు సత్యం"),
        ("Caller", "ధరల గురించి తెలుసుకోవాలి, తర్వాత చెబుతాను"),
    ], {"caller_name": ["satyam", "satyam"], "quantity": "NP", "event_date": "NP",
        "location": "NP", "estimated_budget": "NP"}),

    ("6 Wrong number", [
        ("Caller", "Is this the electricity office?"),
        ("Caller", "Oh sorry, wrong number."),
    ], {"caller_name": "NP", "quantity": "NP", "location": "NP", "purchase_or_rental": "NP"}),

    ("7 With budget", [
        ("Caller", "I'm Anitha."),
        ("Caller", "Stage backdrop decoration for 5 stages, rental, on February 14 in Hyderabad."),
        ("Caller", "Budget about 30000."),
    ], {"caller_name": ["anitha"], "purchase_or_rental": ["rent"], "quantity": ["5", "five"],
        "event_date": ["14", "feb"], "location": ["hyderabad"], "estimated_budget": ["30000", "30,000"]}),

    ("8 Refuses name", [
        ("Caller", "నా పేరు చెప్పను. నాకు దేవుడి విగ్రహం కొనాలి"),
        ("Caller", "ఒక్కటి చాలు. ఒంగోలు"),
    ], {"caller_name": "NP", "purchase_or_rental": ["purchase", "buy"], "quantity": ["1", "one"],
        "location": ["ongole"]}),

    ("9 Telugu number words", [
        ("Caller", "నేను రాజేష్"),
        ("Caller", "ఇరవై పీసులు కొనాలి, ఫిబ్రవరి మూడున కావాలి, నెల్లూరు"),
    ], {"caller_name": ["rajesh"], "purchase_or_rental": ["purchase", "buy"], "quantity": ["20", "twenty"],
        "event_date": ["3", "feb"], "location": ["nellore"]}),

    ("10 Extra requirements", [
        ("Caller", "Name is Kiran."),
        ("Caller", "Need 8 decoration items on rent for April 2 in Nellore."),
        ("Caller", "They should be white colour and delivered before 8 AM."),
    ], {"caller_name": ["kiran"], "purchase_or_rental": ["rent"], "quantity": ["8", "eight"],
        "event_date": ["2", "april"], "location": ["nellore"],
        "additional_requirements": ["white", "8 am", "8:00"]}),
]


def check(value, expected):
    if expected == "NP":
        return str(value).strip().lower() == "not provided"
    if isinstance(expected, bool):
        return bool(value) == expected
    v = str(value).lower()
    return any(e.lower() in v for e in expected)


def main():
    os.makedirs("logs", exist_ok=True)
    total = passed = 0
    full = []
    for name, turns, expected in CASES:
        bot = Receptionist()
        bot.transcript += turns
        try:
            rec = bot.extract()
        except Exception as exc:
            print(f"\n{name}: ERROR {exc}")
            continue
        print(f"\n=== {name} ===")
        case_ok = True
        for field, exp in expected.items():
            ok = check(rec.get(field, ""), exp)
            total += 1
            passed += ok
            case_ok &= ok
            print(f"  {'PASS' if ok else 'FAIL'}  {field:24} -> {rec.get(field)!r}")
        full.append({"case": name, "ok": case_ok, "record": rec})
        time.sleep(1)  # be gentle with the free API rate limit
    print(f"\nFIELD SCORE: {passed}/{total} ({100*passed/max(total,1):.0f}%)")
    print(f"CASES FULLY CORRECT: {sum(c['ok'] for c in full)}/{len(CASES)}")
    with open("logs/extraction_results.json", "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
