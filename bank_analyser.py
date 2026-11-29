import pandas as pd
import re

KNOWN_MERCHANTS = {
    "netflix": "Netflix",
    "spotify": "Spotify",
    "youtube": "YouTube Premium",
    "openai": "ChatGPT",
    "chatgpt": "ChatGPT",
    "amazon prime": "Amazon Prime",
    "hotstar": "JioHotstar",
    "adobe": "Adobe",
    "canva": "Canva",
    "icloud": "iCloud",
    "google one": "Google One",
}


def normalize_merchant(description):
    text = str(description).lower().strip()

    for keyword, merchant in KNOWN_MERCHANTS.items():
        if keyword in text:
            return merchant

    # Remove transaction reference numbers
    text = re.sub(r"\b\d{6,}\b", "", text)

    # Remove common payment terms
    text = re.sub(
        r"\b(upi|autopay|payment|mandate|nach)\b",
        "",
        text
    )

    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text.title() if text else "Unknown"


def detect_subscriptions(transactions):

    df = transactions.copy()

    # Normalize column names
    df.columns = df.columns.str.strip().str.lower()

    column_mapping = {
        "transaction date": "date",
        "txn date": "date",
        "narration": "description",
        "particulars": "description",
        "transaction details": "description",
        "withdrawal": "debit",
        "debit amount": "debit",
        "withdrawal amt.": "debit"
    }

    df = df.rename(columns=column_mapping)

    if "date" not in df.columns:
        raise ValueError("Date column not found.")

    if "description" not in df.columns:
        raise ValueError("Description column not found.")

    # Support separate debit columns or positive expense amounts
    if "debit" in df.columns:
        amount_column = "debit"
    elif "amount" in df.columns:
        amount_column = "amount"
    else:
        raise ValueError(
            "Amount or Debit column not found."
        )

    df["amount"] = pd.to_numeric(
        df[amount_column]
        .astype(str)
        .str.replace(",", "", regex=False),
        errors="coerce"
    )

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce",
        dayfirst=True
    )

    df = df.dropna(
        subset=["date", "description", "amount"]
    )

    # Positive values represent outgoing payments
    df = df[df["amount"] > 0].copy()

    df["merchant"] = df["description"].apply(
        normalize_merchant
    )

    detected = []

    for merchant, group in df.groupby("merchant"):

        group = group.sort_values("date")

        if len(group) < 2:
            continue

        amounts = group["amount"].tolist()
        dates = group["date"].tolist()

        average_amount = sum(amounts) / len(amounts)

        if average_amount <= 0:
            continue

        # Allow up to 20% variation in payment amounts
        variation = (
            max(amounts) - min(amounts)
        ) / average_amount

        if variation > 0.20:
            continue

        intervals = [
            (dates[i] - dates[i - 1]).days
            for i in range(1, len(dates))
        ]

        monthly_pattern = all(
            25 <= interval <= 35
            for interval in intervals
        )

        if monthly_pattern:

            confidence = (
                "High" if len(group) >= 3
                else "Medium"
            )

            detected.append({
                "Merchant": merchant,
                "Estimated Monthly Cost": round(
                    average_amount, 2
                ),
                "Transactions Found": len(group),
                "Last Payment": dates[-1].date(),
                "Confidence": confidence
            })

    return pd.DataFrame(
        detected,
        columns=[
            "Merchant",
            "Estimated Monthly Cost",
            "Transactions Found",
            "Last Payment",
            "Confidence"
        ]
    )