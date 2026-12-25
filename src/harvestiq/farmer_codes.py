def make_farmer_codes(source_codes):
    """Map source farmer codes to F001-style IDs without using personal details.

    Identical non-empty source codes map consistently. Missing source codes
    receive a unique code per input position, so callers should flag them for
    review rather than treating them as a verified identity match.
    """
    result = []
    mapping = {}
    next_number = 1
    for position, raw_code in enumerate(source_codes, start=1):
        key = str(raw_code or "").strip()
        if not key:
            key = f"__missing_source_code_{position}"
        if key not in mapping:
            mapping[key] = f"F{next_number:03d}"
            next_number += 1
        result.append(mapping[key])
    return result
