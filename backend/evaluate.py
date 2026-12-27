"""Run from backend/:  python evaluate.py  (retrieval)  |  python evaluate.py --answers  (uses LLM)"""
import sys, time
from app.retriever import Retriever

# (question, expected PDF number or None if unanswerable, text the answer must contain)
CASES = [
 ("What is the minimum fixed deposit amount?", 1, "1000"),
 ("What is the senior citizen FD rate for 1 year?", 1, "8.00"),
 ("How much extra interest do senior citizens get on FD?", 1, ""),
 ("What is the UPI limit after resetting my PIN?", 2, "5000"),
 ("When will a failed UPI payment be reversed?", 2, "T+2"),
 ("How long before a failed UPI payment is returned?", 2, "T+2"),
 ("What is the annual fee of the Luxe card?", 3, "999"),
 ("Is there an annual fee waiver on credit cards?", 3, ""),
 ("What is the savings account interest rate?", 4, "3.50"),
 ("Is there a minimum balance in the savings account?", 4, ""),
 ("How many free ATM withdrawals do I get?", 4, ""),
 ("What are the personal loan foreclosure charges?", 5, "3%"),
 ("What if I close my loan early?", 5, "3%"),
 ("What is the personal loan processing fee?", 5, "1.5%"),
 ("Which documents are accepted for KYC?", 6, "Aadhaar"),
 ("What are the Video KYC timings?", 6, "9"),
 ("How long is small account KYC valid?", 6, ""),
 ("Does FinBase offer a 30-year home loan?", None, ""),
 ("What is the weather in Delhi today?", None, ""),
 ("Does FinBase sell car insurance?", None, ""),
]

r, K = Retriever(), 5
rows = [c for c in CASES if c[1]]
hit = mrr = prec = 0
for q, n, _ in rows:
    found = [h["meta"]["source"] == f"sample_{n}.pdf" for h in r.search(q, K)]
    hit += any(found); mrr += 1 / (found.index(True) + 1) if any(found) else 0
    prec += sum(found) / max(len(found), 1)
    print("PASS" if any(found) else "FAIL", q)
t = len(rows)
print(f"\nRetrieval ({t} questions): Hit rate={hit/t:.2f}  MRR={mrr/t:.2f}  Precision={prec/t:.2f} (document level)")

if "--answers" in sys.argv:
    from app.main import chat, Ask, NOT_FOUND
    correct = cited = checked = refused = 0
    for q, n, must in CASES:
        res = chat(Ask(question=q))
        ans = res["answer"].replace(",", "")
        if n is None:
            ok = NOT_FOUND.replace(",", "") in ans
            refused += ok
        else:
            ok = must in ans and NOT_FOUND.replace(",", "") not in ans
            cited += any(s["source"] == f"sample_{n}.pdf" for s in res["sources"])
            if must:
                checked += 1; correct += ok
        print("PASS" if ok else "FAIL", q, "->", res["answer"][:150])
        time.sleep(10)  # stay within free-tier rate limits
    print(f"\nAnswer keyword match={correct}/{checked}  Correct PDF cited={cited}/{t}  Unanswerable refused={refused}/{len(CASES)-t}")