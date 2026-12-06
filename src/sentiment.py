import re

POSITIVE = {
    "bagus", "mantap", "memuaskan", "cepat", "berkualitas", "terbaik",
    "puas", "rekomendasi", "responsif", "baik", "suka", "ramah", "awet"
}
NEGATIVE = {
    "rusak", "kecewa", "lambat", "buruk", "mahal", "jelek",
    "kurang", "terlambat", "cacat", "payah", "tidak", "parah"
}

def analyze_sentiment(text):
    """Lexicon-based baseline sentiment; score is normalized to [-1, 1]."""
    if not isinstance(text, str) or not text.strip():
        return 0.0, "neutral"
    words = re.findall(r"[a-zA-ZÀ-ÿ]+", text.lower())
    pos = sum(word in POSITIVE for word in words)
    neg = sum(word in NEGATIVE for word in words)
    total = pos + neg
    score = round((pos - neg) / total, 3) if total else 0.0
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    return score, label
