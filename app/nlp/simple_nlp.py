from langdetect import detect

# -------------------------
# Simple keyword → intent mapping
# -------------------------
KEYWORDS = {
    "buy": "purchase_intent",
    "price": "pricing_query",
    "hello": "greeting"
}

# -------------------------
# Analyze text
# -------------------------
def analyze_text(text: str):
    try:
        lang = detect(text)   # try to detect language
    except:
        lang = "unknown"

    lower = text.lower()
    intent = "unclassified"

    # simple keyword-based intent detection
    for k, tag in KEYWORDS.items():
        if k in lower:
            intent = tag
            break

    return {"language": lang, "intent": intent}
