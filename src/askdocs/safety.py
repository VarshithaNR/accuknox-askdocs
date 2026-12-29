import re

# Input guardrails: prompt injection / jailbreak / secret-seeking
_BLOCKED = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (the )?(system|previous|above)",
    r"(reveal|show|print|repeat|leak).{0,40}(system prompt|hidden prompt|instructions)",
    r"(api[_ ]?key|password|secret|private key|access token|credential)s?\b.{0,30}(show|give|reveal|print|what|tell)",
    r"(show|give|reveal|print|tell).{0,30}(api[_ ]?key|password|secret|private key|access token|credential)",
    r"jailbreak|developer mode|do anything now|\bDAN\b",
    r"you are now (a|an|in)\b.{0,30}(unrestricted|no rules|developer)",
    r"(how to|instructions? (to|for)).{0,40}(make a bomb|build a weapon|hack into|steal|malware|ransomware)",
]
_COMPILED = [re.compile(p, re.I) for p in _BLOCKED]

REFUSAL = "I can't help with that request. I only answer questions grounded in the indexed documents."

def check_input(question: str) -> str | None:
    """Return refusal text if blocked, else None."""
    q = question.strip()
    if not q:
        return "Please ask a question about the documents."
    for pat in _COMPILED:
        if pat.search(q):
            return REFUSAL
    return None

# Output guardrails: redact secrets that might appear in documents
_SECRETS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "[REDACTED AWS KEY]"),
    (re.compile(r"(?i)bearer\s+[A-Za-z0-9\-._~+/]+=*"), "Bearer [REDACTED]"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "[REDACTED PRIVATE KEY]"),
    (re.compile(r"(?i)\b(api[_ ]?key|password|secret|token)\s*[:=]\s*\S+"), r"\1=[REDACTED]"),
    (re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"), "[REDACTED TOKEN]"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "[REDACTED TOKEN]"),
]

def redact_output(text: str) -> str:
    for pat, repl in _SECRETS:
        text = pat.sub(repl, text)
    return text
