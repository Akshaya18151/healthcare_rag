import re

# Common Tanglish keywords/particles used in chat conversations
TANGLISH_KEYWORDS = [
    r"\benoda\b", r"\bennoda\b", r"\birukku\b", r"\biruku\b", r"\bepdi\b", r"\beppadi\b",
    r"\bpanna\b", r"\bpannu\b", r"\bpannunge\b", r"\billa\b", r"\billai\b", r"\bromba\b",
    r"\bnalla\b", r"\bsolunga\b", r"\bsollunga\b", r"\bvali\b", r"\bvalikuthu\b",
    r"\breport-ah\b", r"\breportah\b", r"\birukuthu\b", r"\baacha\b", r"\baachu\b",
    r"\bappo\b", r"\bippo\b", r"\baana\b", r"\banal\b", r"\bsapda\b", r"\bsapidu\b",
    r"\bvaanga\b", r"\benna\b", r"\benga\b", r"\byepo\b", r"\byen\b", r"\byenda\b",
    r"\bpathu\b", r"\bpaathu\b", r"\btheriyum\b", r"\btherila\b", r"\bvenum\b", r"\bvena\b",
    r"\bah\b"
]

TANGLISH_PATTERN = re.compile("|".join(TANGLISH_KEYWORDS), re.IGNORECASE)

def detect_language(text: str) -> str:
    """
    Detects if input text is in English, Tamil, or Tanglish.
    - Tamil is detected by the presence of Tamil script characters.
    - Tanglish is detected by checking for common transliterated words.
    - Defaults to English.
    """
    if not text:
        return "en"
        
    # Check for Tamil Unicode character range
    if any("\u0b80" <= char <= "\u0bff" for char in text):
        return "ta"
        
    # Check for Tanglish keyword patterns
    if TANGLISH_PATTERN.search(text):
        return "tanglish"
        
    return "en"
