import re
import html

RULES = {

    "Compatibility": (
        r"\b(?:compatible|compatibility|work(?:s)? with|"
        r"windows|macos|macbook|linux|android|ios|"
        r"operating system|playstation|xbox)\b"
    ),

    "Connectivity": (
        r"\b(?:bluetooth|wireless|wi[\s-]?fi|usb|"
        r"hdmi|displayport|ethernet|connection|"
        r"connectivity|aux|pairing|wired)\b"
    ),

    "Dimensions & Fit": (
        r"\b(?:dimensions?|measurements?|size|"
        r"width|height|depth|length|weight|"
        r"inches|centimeters|millimeters|fit|fits)\b"
    ),

    "Setup & Installation": (
        r"\b(?:install(?:ation|ing)?|setup|set up|"
        r"configure|configuration|instructions?|"
        r"manual|drivers?|firmware)\b"
    ),

    "Power & Battery": (
        r"\b(?:battery|batteries|charging|charger|"
        r"rechargeable|power supply|power adapter|"
        r"voltage|watts?|battery life|mah)\b"
    ),

    "Performance & Specifications": (
        r"\b(?:performance|specifications?|resolution|"
        r"refresh rate|latency|speed|processor|"
        r"ram|memory|storage|frequency|"
        r"noise cancellation|bandwidth|fps|hz)\b"
    ),

    "Warranty & Support": (
        r"\b(?:warranty|guarantee|refund|replacement|"
        r"return policy|customer service|"
        r"technical support|repair)\b"
    )
}

COMPILED = {
    topic: re.compile(pattern, re.IGNORECASE)
    for topic, pattern in RULES.items()
}


def normalize_text(value):

    if not value:
        return ""

    value = html.unescape(str(value))

    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value.strip().lower()


def classify_question(text):

    normalized = normalize_text(text)

    return [
        topic
        for topic, pattern in COMPILED.items()
        if pattern.search(normalized)
    ]


def metadata_status(topic, metadata):

    normalized = normalize_text(metadata)

    if not normalized:
        return "No metadata"

    if COMPILED[topic].search(normalized):
        return "Topic keyword present"

    return "No topic keyword match"
