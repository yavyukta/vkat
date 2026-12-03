"""Element fingerprinting for stable element identification across page reloads and retests."""

import hashlib
import re
from typing import Any, Dict, Optional


def normalize_string(val: Optional[str]) -> str:
    if not val:
        return ""
    # Collapse whitespace and lowercase
    return re.sub(r"\s+", " ", val.strip()).lower()


def compute_element_fingerprint(
    tag_name: str,
    role: Optional[str] = None,
    accessible_name: Optional[str] = None,
    element_id: Optional[str] = None,
    dom_path: Optional[str] = None,
    name: Optional[str] = None,
    href: Optional[str] = None,
    text_content: Optional[str] = None,
) -> str:
    """Computes a stable element fingerprint.
    
    Ties accessibility attributes, identifiers, and structural hierarchy
    to allow tracking across retests even if styling or classnames change.
    """
    clean_tag = normalize_string(tag_name)
    clean_role = normalize_string(role)
    clean_acc_name = normalize_string(accessible_name)
    clean_id = normalize_string(element_id)
    clean_name = normalize_string(name)
    clean_href = normalize_string(href)
    clean_text = normalize_string(text_content)[:50] if text_content else ""

    # Primary semantic key
    components = [
        f"tag:{clean_tag}",
        f"role:{clean_role}",
        f"name:{clean_acc_name or clean_text}",
    ]
    if clean_id:
        components.append(f"id:{clean_id}")
    if clean_name:
        components.append(f"attr_name:{clean_name}")
    if clean_href:
        # Strip query parameters or hashes for stability
        base_href = clean_href.split("?")[0].split("#")[-1]
        components.append(f"href:{base_href}")

    raw_signature = "|".join(components)
    hash_digest = hashlib.sha256(raw_signature.encode("utf-8")).hexdigest()[:12]
    
    # Return human-readable prefix + hash for easy debugging in reports
    prefix = f"{clean_tag}"
    if clean_role:
        prefix += f"[{clean_role}]"
    elif clean_acc_name:
        prefix += f"[{clean_acc_name[:15]}]"
    elif clean_id:
        prefix += f"#{clean_id}"

    return f"{prefix}::{hash_digest}"


def similarity_score(fp1: str, fp2: str) -> float:
    """Calculates similarity between two fingerprints for fuzzy retest matching."""
    if fp1 == fp2:
        return 1.0
    prefix1 = fp1.split("::")[0] if "::" in fp1 else fp1
    prefix2 = fp2.split("::")[0] if "::" in fp2 else fp2
    if prefix1 == prefix2 and prefix1 != "":
        return 0.8
    return 0.0
