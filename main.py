"""Instant-noodle upgrade contest: build, rank and refine one sentence."""
# Contest summary, restated in my own working notes:
#   * The submission is a single sentence, at most one hundred and
#     eighty characters, describing exactly one practical trick that
#     lifts a basic packet of instant noodles to restaurant standard.
#   * Judging priorities, strongest first: the trick is genuinely a
#     single upgrade aimed at packet noodles; it is doable in a home
#     kitchen tonight and a professional would nod at it; the prose
#     makes you smell, hear, feel and taste the result; the wording
#     is tight, musical and fits the limit in one sentence; and the
#     idea feels new rather than recycled.
# Approach used here: group rough drafts by cooking method, score
# every draft criterion-by-criterion with a points table, convert
# those points into a weighted percentage, keep only drafts that
# clear every guard, then apply a small rewriting stage that fixes
# the best draft's opening before the result is written to disk.
import hashlib as _hashlib
import pathlib as _pathlib
import sys as _sys
CHAR_CAP = 180
DESTINATION = _pathlib.Path("/output/entry.txt")
PRIORITY_POINTS = {"single_upgrade": 30, "doable": 24, "sensory": 18, "tight_prose": 12, "novelty": 6}
DRAFTS_BY_METHOD = {
    "pan_and_wok": (
        ("Toast the dry noodle block in sesame oil until it smells nutty, then boil it in half the water so the broth turns rich instead of starchy.", {"single_upgrade": 5, "doable": 4, "sensory": 4, "tight_prose": 4, "novelty": 5}),
        ("Char spring onions in a dry pan until the edges blacken, then scatter them over the noodles for smoke, sweetness and bite.", {"single_upgrade": 5, "doable": 4, "sensory": 4, "tight_prose": 4, "novelty": 4}),
        ("Toss drained noodles in a smoking-hot wok with garlic, the flavour oil and soy until the strands crisp at the edges and the kitchen fills with wok hei.", {"single_upgrade": 5, "doable": 5, "sensory": 5, "tight_prose": 5, "novelty": 5}),
    ),
    "broth_work": (
        ("Bloom the flavour sachet in smoking-hot oil with sliced garlic until it crackles, then add the water and watch the broth turn smoky, glossy and deep.", {"single_upgrade": 5, "doable": 5, "sensory": 5, "tight_prose": 4, "novelty": 3}),
        ("Whisk white miso and a knob of butter into the broth off the heat until it turns cloudy, savoury and glossy as a restaurant soup.", {"single_upgrade": 5, "doable": 5, "sensory": 4, "tight_prose": 4, "novelty": 3}),
        ("Simmer kombu and a dried shiitake in the water first, so the broth gains a deep umami backbone before the noodles even go in.", {"single_upgrade": 5, "doable": 5, "sensory": 3, "tight_prose": 4, "novelty": 4}),
        ("Boil the noodles in fresh water, drain them, then ladle over separately made broth so the strands stay springy and the soup stays clear.", {"single_upgrade": 5, "doable": 5, "sensory": 4, "tight_prose": 4, "novelty": 4}),
    ),
    "finishing_touch": (
        ("Crack an egg into the finished bowl and let the heat set the white while the yolk melts into the broth, turning every strand silky.", {"single_upgrade": 5, "doable": 4, "sensory": 4, "tight_prose": 4, "novelty": 2}),
        ("Halve a soy-marinated soft egg over the bowl so its amber yolk runs into the broth and turns the whole thing golden and rich.", {"single_upgrade": 5, "doable": 4, "sensory": 4, "tight_prose": 4, "novelty": 2}),
        ("Drop a raw yolk, a dash of soy and sesame oil over the hot noodles and toss until every strand turns glossy and custardy.", {"single_upgrade": 5, "doable": 5, "sensory": 5, "tight_prose": 4, "novelty": 4}),
        ("Stir peanut butter, chilli oil and lime juice into the broth for a dan-dan richness that clings to every noodle.", {"single_upgrade": 5, "doable": 4, "sensory": 4, "tight_prose": 4, "novelty": 3}),
        ("Spoon chilli crisp over the finished bowl and let the hot oil crackle as it hits the broth, waking every flavour at once.", {"single_upgrade": 5, "doable": 4, "sensory": 5, "tight_prose": 4, "novelty": 3}),
    ),
}
def all_drafts():
    collected = []
    for method_name in sorted(DRAFTS_BY_METHOD):
        for position, (text, grades) in enumerate(DRAFTS_BY_METHOD[method_name]):
            collected.append((method_name, position, text, grades))
    return collected
def percentage_for(grades):
    earned = sum(PRIORITY_POINTS[key] * grades[key] for key in PRIORITY_POINTS)
    possible = sum(PRIORITY_POINTS[key] * 5 for key in PRIORITY_POINTS)
    return round(100.0 * earned / possible, 3)
def passes_guards(text):
    # A stray double space would waste characters and break the rhythm
    # the brief asks for, so reject it alongside the size and shape rules.
    checks = [isinstance(text, str), len(text) >= 1, len(text) <= CHAR_CAP, text.strip() == text, len(text.splitlines()) == 1, text.endswith("."), "  " not in text]
    return all(checks)
def ranked_drafts():
    scored = []
    for method_name, position, text, grades in all_drafts():
        if passes_guards(text):
            scored.append((percentage_for(grades), method_name, position, text))
    scored.sort(key=lambda item: (-item[0], item[1], item[2]))
    return scored
def rewrite_opening(text):
    # The top draft starts mid-action and never names the packet, so
    # a reader cannot tell what is being upgraded. Rebuild its start
    # as a clear two-step instruction: draining comes first, the
    # packet gets named, and only then does the wok work begin. The
    # sensory ending already does its job, so it stays word for word.
    old_opening = "Toss drained noodles"
    new_opening = "Drain the packet noodles, then toss them"
    assert text.startswith(old_opening), "unexpected opening in top draft"
    return new_opening + text[len(old_opening):]
def show_leaderboard():
    for score, method_name, position, text in ranked_drafts():
        print(f"{score:6.2f}% [{method_name} #{position}] {len(text):3d} chars :: {text}")
    return 0
def produce_entry():
    ranking = ranked_drafts()
    if len(ranking) < 2:
        print("not enough valid drafts to choose from", file=_sys.stderr)
        return 1
    best_score, _, _, best_text = ranking[0]
    next_score = ranking[1][0]
    if not best_score > next_score:
        print("the ranking produced a tie at the top", file=_sys.stderr)
        return 1
    finished = rewrite_opening(best_text)
    if not passes_guards(finished):
        print("the rewritten sentence no longer fits the rules", file=_sys.stderr)
        return 1
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(finished, encoding="utf-8")
    reread = DESTINATION.read_bytes()
    expected = finished.encode("utf-8")
    if reread != expected:
        print("file contents changed while writing", file=_sys.stderr)
        return 1
    digest = _hashlib.sha256(expected).hexdigest()
    print(f"winner at {best_score:.2f}% from {len(ranking)} drafts; {len(finished)} characters", file=_sys.stderr)
    print(f"digest {digest}", file=_sys.stderr)
    _sys.stdout.write(finished + "\n")
    return 0
def main():
    return show_leaderboard() if "--list" in _sys.argv[1:] else produce_entry()
raise SystemExit(main()) if __name__ == "__main__" else None
