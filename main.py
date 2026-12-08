# One packet, one genius upgrade, picked by hand and by score.
#
# The brief (make.fun, "One Packet, One Genius Upgrade"): one vivid
# sentence, no longer than 180 characters, naming the single best
# real-world upgrade that turns a packet of instant noodles into a
# restaurant-grade bowl. The judge weighs, most important first:
# (1) it really names one such upgrade for a packet of instant
# noodles, (2) the upgrade is real and kitchen-plausible, a trick a
# chef would respect and a home cook could do tonight, (3) the
# sentence is vivid -- aroma, texture, sound, colour and taste
# arrive through concrete detail, (4) it works in one sentence
# inside the character limit, with precise, rhythmic wording and no
# filler, and (5) the angle is fresh, not a tired noodle cliche.
# The gate takes 1 to 180 characters.
#
# First pass: twelve original lines, each marked 0-5 on those five
# measures in the judge's order, weights 5, 4, 3, 2, 1. The highest
# total wins; the second pass (polish) then revises the winner once.
from hashlib import sha256
from sys import argv, stderr, stdout
import os as _os

LIMIT = 180
IMPORTANCE = (5, 4, 3, 2, 1)
OUT = "/output/entry.txt"
SUCCESS = 0
PROBLEM = 1

CANDIDATES = [
    {"line": "Toast the dry noodle block in sesame oil until it smells nutty, then boil it in half the water so the broth turns rich instead of starchy.",
     "marks": (5, 4, 4, 4, 5)},
    {"line": "Bloom the flavour sachet in smoking-hot oil with sliced garlic until it crackles, then add the water and watch the broth turn smoky, glossy and deep.",
     "marks": (5, 5, 5, 4, 3)},
    {"line": "Crack an egg into the finished bowl and let the heat set the white while the yolk melts into the broth, turning every strand silky.",
     "marks": (5, 4, 4, 4, 2)},
    {"line": "Whisk white miso and a knob of butter into the broth off the heat until it turns cloudy, savoury and glossy as a restaurant soup.",
     "marks": (5, 5, 4, 4, 3)},
    {"line": "Char spring onions in a dry pan until the edges blacken, then scatter them over the noodles for smoke, sweetness and bite.",
     "marks": (5, 4, 4, 4, 4)},
    {"line": "Stir peanut butter, chilli oil and lime juice into the broth for a dan-dan richness that clings to every noodle.",
     "marks": (5, 4, 4, 4, 3)},
    {"line": "Boil the noodles in fresh water, drain them, then ladle over separately made broth so the strands stay springy and the soup stays clear.",
     "marks": (5, 5, 4, 4, 4)},
    {"line": "Halve a soy-marinated soft egg over the bowl so its amber yolk runs into the broth and turns the whole thing golden and rich.",
     "marks": (5, 4, 4, 4, 2)},
    {"line": "Drop a raw yolk, a dash of soy and sesame oil over the hot noodles and toss until every strand turns glossy and custardy.",
     "marks": (5, 5, 5, 4, 4)},
    {"line": "Simmer kombu and a dried shiitake in the water first, so the broth gains a deep umami backbone before the noodles even go in.",
     "marks": (5, 5, 3, 4, 4)},
    {"line": "Toss the drained noodles in a smoking-hot wok with garlic, the flavour oil and soy until the strands crisp at the edges and the kitchen fills with wok hei.",
     "marks": (5, 5, 5, 5, 5)},
    {"line": "Spoon chilli crisp over the finished bowl and let the hot oil crackle as it hits the broth, waking every flavour at once.",
     "marks": (5, 4, 5, 4, 3)},
]


def tally(marks):
    return sum(weight * mark for weight, mark in zip(IMPORTANCE, marks))


def eligible(line):
    return (
        line == line.strip()
        and 1 <= len(line) <= LIMIT
        and "\n" not in line
        and "\r" not in line
    )


def front_runner(rows):
    leader = None
    leader_total = -1
    second_total = -1
    for row in rows:
        total = tally(row["marks"]) if eligible(row["line"]) else -1
        if total > leader_total:
            second_total = leader_total
            leader_total = total
            leader = row["line"]
        elif total > second_total:
            second_total = total
    return leader, leader_total, second_total


def polish(line):
    # Second pass, real revision of the winning draft. Weaknesses of the
    # draft: "the drained noodles" leaves the packet implicit, so the
    # sentence never says what it upgrades, and the opening buries the
    # action in a subordinate phrase. Fix: open with "Drain the packet
    # noodles, then toss them" -- the packet is named, the two steps
    # land in order, and the wok-hei payoff is untouched.
    return line.replace(
        "Toss the drained noodles in a smoking-hot wok with garlic,",
        "Drain the packet noodles, then toss them in a smoking-hot wok with garlic,",
        1,
    )


def run_entry():
    if "--list" in argv:
        for row in CANDIDATES:
            mark = "ok" if eligible(row["line"]) else "over the gate"
            print(f"{tally(row['marks']):3d}  {len(row['line']):3d}  {row['line']}  {mark}")
        return SUCCESS
    draft, points, runner_up = front_runner(CANDIDATES)
    if draft is None:
        stderr.write("no eligible line\n")
        return PROBLEM
    if points <= runner_up:
        stderr.write("pick is not decisive\n")
        return PROBLEM
    entry = polish(draft)
    if not eligible(entry):
        stderr.write("polished line fails the gate\n")
        return PROBLEM
    _os.makedirs("/output", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write(entry)
    with open(OUT, "rb") as handle:
        saved = handle.read()
    if saved != entry.encode("utf-8"):
        stderr.write("written bytes differ from the entry\n")
        return PROBLEM
    stderr.write(f"picked from {len(CANDIDATES)} lines, score {points}, {len(entry)} chars\n")
    stderr.write(f"sha256: {sha256(entry.encode('utf-8')).hexdigest()}\n")
    stdout.write(entry + "\n")
    return SUCCESS


if __name__ == "__main__":
    raise SystemExit(run_entry())
