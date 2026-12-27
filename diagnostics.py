def link_state(chain):
    """Classify an ordered sequence of observed HTTP statuses."""
    if not chain:
        return "unknown"
    if chain[-1] in (404, 410):
        return "broken"
    if chain[-1] != 200:
        return "review"
    return "redirect" if len(chain) > 1 else "direct"
