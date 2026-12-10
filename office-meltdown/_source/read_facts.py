#!/usr/bin/env python3
"""Reads the game's facts out of its code and writes facts.json. It only reads the game, it never writes to it.

    python3 read_facts.py <path to the game's godot folder>

The tables (SHOP, UPS, EVOS, BOSSES, WEAPONS, TYPES, SPAWN, HERO_TRAITS, HERO_JOBS, the missions LIST, the areas) are
GDScript literals, which are close enough to JSON to convert. The single numbers in NUM are each matched by one
pattern on the line of code that sets them. If the game changes so that a pattern no longer matches, this script
stops with the name of the fact, so a number can never silently go stale. After running it, run build.py and read
the pages, as sentences are written around these numbers.
"""
import json, pathlib, re, sys

GAME = pathlib.Path(sys.argv[1]) / "scripts"
HERE = pathlib.Path(__file__).parent
SRC = {n: (GAME / f"{n}.gd").read_text() for n in ("game", "hud", "missions", "world")}


def literal(src, name):
    """The value of `const NAME := <literal>`, as Python data."""
    m = re.search(rf"^const {name}\b[^=\n]*=\s*", SRC[src], re.M)
    if not m:
        sys.exit(f"cannot find const {name} in {src}.gd")
    text, i, depth, out, quote = SRC[src], m.end(), 0, [], False
    while True:
        c = text[i]
        if quote:
            out.append(c)
            if c == "\\":
                i += 1
                out.append(text[i])
            elif c == '"':
                quote = False
        elif c == '"':
            quote = True
            out.append(c)
        elif c == "#":
            while text[i] != "\n":
                i += 1
            continue
        else:
            out.append(c)
            if c in "[{":
                depth += 1
            elif c in "]}":
                depth -= 1
                if depth == 0:
                    break
        i += 1
    body = "".join(out)
    # .5 becomes 0.5 and trailing commas go, outside strings only
    parts = re.split(r'("(?:[^"\\]|\\.)*")', body)
    for j in range(0, len(parts), 2):
        parts[j] = re.sub(r"(?<![\d.])\.(\d)", r"0.\1", parts[j])
        parts[j] = re.sub(r",(\s*[\]}])", r"\1", parts[j])
    joined = "".join(parts)
    joined = re.sub(r",(\s*[\]}])", r"\1", joined)
    return json.loads(joined)


def num(src, name, pattern, cast=float):
    m = re.search(pattern, SRC[src])
    if not m:
        sys.exit(f"cannot find {name} in {src}.gd, the game has changed. Pattern: {pattern}")
    v = cast(m.group(1))
    return int(v) if float(v) == int(v) else v


F = {k: literal("game", k) for k in ("SHOP", "UPS", "EVOS", "BOSSES", "WEAPONS", "TYPES", "SPAWN")}
F["HERO_TRAITS"] = literal("hud", "HERO_TRAITS")
F["HERO_JOBS"] = literal("hud", "HERO_JOBS")
F["MISSIONS"] = literal("missions", "LIST")
F["ZONE_NAMES"] = literal("world", "ZONE_NAMES")
F["ZONE_RULES"] = literal("world", "ZONE_RULES")
# only what the pages use from each kind of staff
F["TYPES"] = {k: {a: v[a] for a in ("n", "hp", "word", "big", "boss") if a in v} for k, v in F["TYPES"].items()}

# hearts and speed for each character: three come from data/geo.json, the rest are set in game.gd
geo = json.loads((GAME.parent / "data" / "geo.json").read_text())["heroes"]
stats = {k: [v["hp"], v["speed"]] for k, v in geo.items()}
for k, hp, sp in re.findall(r'HEROES\["(\w+)"\] = make_staff\(HEROES\["tock"\], (\d+), ([\d.]+)', SRC["game"]):
    stats[k] = [int(hp), float(sp)]
m = re.search(r'func make_rivet.*?h\["hp"\] = (\d+)\s+h\["speed"\] = ([\d.]+)', SRC["game"], re.S)
if not m:
    sys.exit("cannot find make_rivet")
stats["rivet"] = [int(m.group(1)), float(m.group(2))]
F["HERO_STATS"] = stats
if set(stats) != set(F["HERO_JOBS"]):
    sys.exit(f"characters do not match: {sorted(stats)} and {sorted(F['HERO_JOBS'])}")

G = "game"
F["NUM"] = {
    "shop_ask": num("hud", "SHOP_ASK", r"const SHOP_ASK := (\d+)"),
    "mission_slots": num("missions", "SLOTS", r"const SLOTS := (\d+)"),
    "mission_lap_gain": num("missions", "pay per lap", r"1\.0 \+ (\.\d+) \* mini\(lap, \d+\)"),
    "mission_lap_cap": num("missions", "lap cap", r"\* mini\(lap, (\d+)\)"),
    "overtime": num(G, "Overtime seconds", r"Pl\.over = ([\d.]+) \+ [\d.]+ \* int\(Pl\.up\.get\(\"long\""),
    "overtime_long": num(G, "Unpaid Hours seconds", r"Pl\.over = [\d.]+ \+ ([\d.]+) \* int\(Pl\.up\.get\(\"long\""),
    "overtime_otpay": num(G, "Paid Overtime seconds", r"\(([\d.]+) if SAVE\.owned\.has\(\"otpay\"\)"),
    "overtime_coil": num(G, "the chef's seconds", r"Pl\.over = .*\(([\d.]+) if SAVE\.hero == \"coil\" else 0\.0\)"),
    "overtime_boss_hit": num(G, "seconds a hit takes off Overtime in a boss fight", r"Pl\.over = maxf\(\.01, Pl\.over - ([\d.]+)\)"),
    "coffees": num(G, "coffees for Overtime", r"if Pl\.bats < (\d+) or Pl\.over > 0\.0"),
    "combo_step": num(G, "takedowns per combo step", r"G\.mult = mini\(\d+, 1 \+ int\(G\.combo / (\d+)\)\)"),
    "combo_max": num(G, "highest combo", r"G\.mult = mini\((\d+), 1 \+ int\(G\.combo"),
    "combo_time": num(G, "combo seconds", r"else ([\d.]+)\) \* \([\d.]+ if SAVE\.owned\.has\(\"deadline\"\)"),
    "combo_time_zip": num(G, "combo seconds, Sales", r"\(([\d.]+) if SAVE\.hero == \"zip\" else"),
    "combo_time_pip": num(G, "combo seconds, Design", r"else ([\d.]+) if SAVE\.hero == \"pip\" else"),
    "coins_boss": num(G, "coins for a boss", r"else (\d+)\) if e\.boss else \d+ if e\.big else \d+\n\t\tgainXp"),
    "coins_big": num(G, "coins for big staff", r"if e\.boss else (\d+) if e\.big else \d+\n\t\tgainXp"),
    "coins_kill": num(G, "coins for a takedown", r"if e\.boss else \d+ if e\.big else (\d+)\n\t\tgainXp"),
    "coins_boss_review": num(G, "coins for a boss with Performance Review", r"G\.scrap \+= \((\d+) if SAVE\.owned\.has\(\"review\"\)"),
    "coins_ceo": num(G, "coins for the last boss", r"func showWin\(\) -> void:\n\tG\.state = \"won\"\n\tG\.scrap \+= (\d+)"),
    "coin_pile": num(G, "Coin Pile", r"\"Coin Pile\",\"d\":\"Get (\d+) coins right now\""),
    "clear_bonus": num(G, "clear bonus", r"var bonus := (\d+) \* G\.mult"),
    "upgrade_every": num(G, "levels between upgrades", r"if G\.level % (\d+) == 0:"),
    "boss_every": num(G, "waves between bosses", r"bossFor\(w\) if w % (\d+) == 0"),
    "continue_coins": num(G, "share of coins when starting ahead", r"G\.scrapK = (\.\d+)"),
    "gun_long": num(G, "Unpaid Hours gun time", r"\* \(1\.0 \+ (\.\d+) \* int\(Pl\.up\.get\(\"long\", 0\)\)\)"),
    "tape_speed": num(G, "speed on the tape", r"s \*= [\d.]+ if Pl\.up\.has\(\"rails\"\) else ([\d.]+)"),
    "lap_boss_health": num(G, "boss health per lap", r"thp \* \(1\.0 \+ (\.\d+) \* rounds\)"),
}
(HERE / "facts.json").write_text(json.dumps(F, ensure_ascii=False, indent=1) + "\n")
print("facts.json:", ", ".join(f"{k} {len(v)}" for k, v in F.items()))
print(json.dumps(F["NUM"]))
