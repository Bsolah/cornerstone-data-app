import re

# --- Parsing helpers ---

def parse_storage_to_gb(s: str) -> tuple[int, str]:
    s = s.replace("SDD", "SSD")  # fix common typo
    stype = "SSD" if "SSD" in s.upper() else "HDD"

    m_tb = re.search(r"(?i)(\d+(?:\.\d+)?)\s*TB", s)
    m_gb = re.search(r"(?i)(\d+(?:\.\d+)?)\s*GB", s)
    if m_tb:
        size_gb = int(float(m_tb.group(1)) * 1024)
    elif m_gb:
        size_gb = int(float(m_gb.group(1)))
    else:
        raise ValueError(f"Cannot parse storage from: {s}")
    return size_gb, stype


def parse_ports(s: str) -> tuple[int, int, int]:
    u3 = sum(int(x) for x in re.findall(r"(\d+)\s*x\s*USB\s*3\.0", s, flags=re.I))
    u2 = sum(int(x) for x in re.findall(r"(\d+)\s*x\s*USB\s*2\.0", s, flags=re.I))
    uc = sum(int(x) for x in re.findall(r"(\d+)\s*x\s*USB\s*C", s, flags=re.I))
    uc += sum(int(x) for x in re.findall(r"(\d+)\s*x\s*USB\s*C(?!\.)", s, flags=re.I))
    return u2, u3, uc


def parse_weight_to_kg(s: str) -> float:
    s = s.strip()
    if s.lower().endswith("kg"):
        from re import findall
        val = float(findall(r"[\d.]+", s)[0])
        return round(val, 3)
    if s.lower().endswith(("lb", "lbs")):
        from re import findall
        val = float(findall(r"[\d.]+", s)[0])
        return round(val * 0.45359237, 3)
    # fallback assume kg
    import re as _re
    nums = _re.findall(r"[\d.]+", s)
    if nums:
        return round(float(nums[0]), 3)
    raise ValueError(f"Cannot parse weight from: {s}")


def parse_psu_watts(s: str) -> int:
    import re as _re
    m = _re.search(r"(\d+)\s*W", s, flags=_re.I)
    if not m:
        raise ValueError(f"Cannot parse PSU watts from: {s}")
    return int(m.group(1))


# --- Simple scoring heuristic for ranking ---

def compute_spec_score(
    ram_gb: int,
    storage_gb: int,
    storage_type: str,
    usb_total: int,
    psu_w: int,
    gpu: str,
    cpu: str,
) -> float:
    score = 0.0
    score += ram_gb * 1.0
    score += (storage_gb / 256.0) * (1.2 if storage_type == "SSD" else 0.8)
    score += min(usb_total, 12) * 0.5
    score += (psu_w / 250.0)

    import re as _re
    gpu_tiers = [
        ("1080", 8.0), ("RX 480", 6.5), ("R9 380", 5.5), ("R7 360", 4.0), ("W4100", 3.0), ("GTX 960", 6.0), ("GTX 770", 5.0)
    ]
    for key, val in gpu_tiers:
        if key.lower() in gpu.lower():
            score += val
            break
    if _re.search(r"i7|Extreme|FX-8", cpu, flags=_re.I):
        score += 5.0
    elif _re.search(r"i5|FX 43|Athlon", cpu, flags=_re.I):
        score += 3.0
    else:
        score += 1.0
    return round(score, 2)
