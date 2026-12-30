"""Run with Python 3. Change the cutoff or the examples to challenge the decision."""
from decimal import Decimal

# id, spoken, draft, typical cartons, rupees per carton, illustrative score
orders = [
    ("A", 15, 50, 15, 480, "0.96"),
    ("B", 12, 12, 12, 300, "0.71"),
    ("C", 4, 4, 3, 240, "0.95"),
    ("D", 8, 18, 8, 140, "0.68"),
    ("E", 30, 30, 10, 380, "0.97"),
    ("F", 6, 6, 6, 125, "0.89"),
    ("G", 20, 12, 20, 400, "0.94"),
    ("H", 5, 5, 4, 200, "0.75"),
    ("I", 3, 3, 3, 150, "0.98"),
    ("J", 10, 10, 10, 390, "0.81"),
    ("K", 40, 14, 40, 350, "0.92"),
    ("L", 7, 7, 5, 120, "0.99"),
]


def replay(policy, cutoff=5000, rows=orders):
    asked, flagged, missed = [], [], []
    gap = 0
    for key, spoken, draft, usual, price, score in rows:
        # Only fields available before the shopper reviews the cart.
        uncertain = Decimal(score) < Decimal("0.80")
        unusual = abs(draft - usual) * price >= cutoff
        prompt = {"none": False, "score": uncertain,
                  "combined": uncertain or unusual, "all": True}[policy]
        if prompt:
            asked.append(key)
        # Spoken quantity is a label used only for evaluation.
        if spoken != draft:
            if prompt:
                flagged.append(key)
            else:
                missed.append(key)
                gap += abs(draft - spoken) * price
    return "".join(asked), "".join(flagged), "".join(missed), gap


if __name__ == "__main__":
    for name in ("none", "score", "combined", "all"):
        print(name, "prompted / errors flagged / errors missed / unflagged gap (INR)",
              replay(name))
    for threshold in (3000, 5000, 10000):
        print(threshold, replay("combined", threshold))
    assert replay("score") == ("BDH", "D", "AGK", 29100)
    assert replay("combined") == ("ABDEHK", "ADK", "G", 3200)
    assert replay("combined", 3000) == ("ABDEGHK", "ADGK", "", 0)
