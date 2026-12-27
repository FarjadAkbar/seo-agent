from diagnostics import link_state

cases = [
    ([], "unknown"), ([200], "direct"), ([301, 200], "redirect"),
    ([404], "broken"), ([410], "broken"), ([302, 404], "broken"),
    ([403], "review"), ([503], "review"), ([301], "review"),
]


def baseline(chain):
    if chain and chain[-1] == 404:
        return "broken"
    return "direct" if chain == [200] else "review"


if __name__ == "__main__":
    for rule in (baseline, link_state):
        misses = [chain for chain, expected in cases if rule(chain) != expected]
        print(rule.__name__, len(cases) - len(misses), "/", len(cases), misses)
    if misses:
        raise SystemExit(1)
