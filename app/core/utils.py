import hashlib
import json
import re

DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.[A-Za-z0-9-]{1,63})+$")

def normalize_domain(host: str) -> str:
    domain = host.split(":")[0].strip().lower()
    return domain

def validate_domain(domain: str) -> bool:
    return bool(DOMAIN_RE.match(domain))

def compute_etag(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
