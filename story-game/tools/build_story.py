#!/usr/bin/env python3
"""Compile the sealed script into game/assets/story.js, checking and simulating it.
  build_story.py SCRIPT.txt WORLD.json   (both live sealed in sealed/)"""
import base64, json, random, re, sys
W = json.load(open(sys.argv[2], encoding="utf-8")); nodes = {}; cur = None
for no, raw in enumerate(open(sys.argv[1], encoding="utf-8"), 1):
    l = raw.strip()
    if not l: continue
    if l[0] == "#": cur = nodes.setdefault(l[1:].strip(), []); assert not cur, f"duplicate node, line {no}"; continue
    if l[0] == "*": t, n = l[1:].rsplit("->", 1); cur[-1][1].append([t.strip(), n.strip(), ""]); continue
    if l[0] == "@":
        c, _, a = l[1:].partition(" "); a = a.strip()
        if c == "if": k, n = a.split("->"); cur.append(["if", k.strip(), n.strip()])
        elif c == "add": v, n = a.split(); cur.append(["add", v, int(n)])
        elif c == "go": q = a.split(); cur.append(["go", q[0]] + [int(i) for i in q[1:]])
        elif c == "card": cur.append(["card"] + a.split("|"))
        elif c == "choice": cur.append(["choice", []])
        elif c in ("set", "unset", "jump", "obj", "sfx", "puzzle", "solved", "clue", "pet", "end"): cur.append([c, a] if a else [c])
        else: sys.exit(f"unknown command, line {no}")
        continue
    m = re.match(r"^([^:]{0,8}):\s*(.+)$", l); assert m, f"bad line {no}"
    who = m[1]; e = re.match(r"(.+)\((.+)\)$", who); cur.append(["say", e[1] if e else who, m[2]] + ([e[2]] if e else []))
W["nodes"] = nodes

def ins(p, x, y):
    c, j = False, len(p) - 1
    for i in range(len(p)):
        (a, b), (d, e) = p[i], p[j]
        if (b > y) != (e > y) and x < (d-a)*(y-b)/(e-b)+a: c = not c
        j = i
    return c
free = lambda S, x, y: any(ins(p, x, y) for p in S["walk"]) and not any(b[0] < x < b[2] and b[1] < y < b[3] for b in S.get("block", []))
used, err, entry = {"start"}, [], {}
for n, L in nodes.items():
    for c in L:
        for t in ([c[2]] if c[0] == "if" else [c[1]] if c[0] == "jump" else [o[1] for o in c[1]] if c[0] == "choice" else []): used.add(t); t in nodes or err.append(f"{n}: no node {t}")
        if c[0] == "clue" and c[1] not in W["clues"]: err.append(f"no clue {c[1]}")
        if c[0] == "go":
            S = W["scenes"].get(c[1]); entry.setdefault(c[1], []).append(c[2:4])
            if not S: err.append(f"no scene {c[1]}")
            elif not S.get("hide") and not free(S, c[2], c[3]): err.append(f"{n}: blocked arrival {c[1:]}")
entry.setdefault(W["start"]["scene"], []).append([W["start"]["x"], W["start"]["y"]])
for sid, S in W["scenes"].items():
    spots = S.get("things", []) + S.get("npcs", []); [used.add(i["node"]) for i in spots + S.get("auto", []) if i.get("node")]
    if S.get("hide") or sid not in entry: continue
    for start in entry[sid]:
        seen, st = {tuple(start)}, [tuple(start)]
        while st:
            x, y = st.pop()
            for a, b in ((8,0),(-8,0),(0,8),(0,-8)):
                q = (x+a, y+b)
                if q not in seen and free(S, *q): seen.add(q); st.append(q)
        for i in spots:
            if not i.get("node"): continue
            for X, Y in i.get("shy", [[i.get("x"), i.get("y")]]):
                d = min(((x-X)**2 + ((y-Y)*1.2)**2)**.5 for x, y in seen)
                if d > 60: err.append(f"{sid}: {i['node']} unreachable {round(d)}")
for p in W["puzzles"].values(): used |= set(p["pairs"].values()) | {p["wrong"]}
err += [f"missing {n}" for n in used - set(nodes)] + [f"unused {n}" for n in set(nodes) - used]
if err: sys.exit("\n".join(err))

def test(c, f, v):
    if not c: return True
    for p in c.split("&"):
        p = p.strip(); m = re.match(r"^(\w+)\s*(>=|<)\s*(-?\d+)$", p)
        ok = (v.get(m[1], 0) >= int(m[3]) if m[2] == ">=" else v.get(m[1], 0) < int(m[3])) if m else ((p[1:] not in f) if p[0] == "!" else p in f)
        if not ok: return False
    return True
def play(rng):
    f, v, cl, scene, pz, vis, chars, trace = set(), {}, set(), W["start"]["scene"], None, set(), 0, []
    def run(n):
        nonlocal scene, pz, chars
        L, i = nodes[n], 0; vis.add(n)
        while i < len(L):
            c = L[i]; i += 1; t = None
            if c[0] == "say": chars += len(c[2])
            elif c[0] == "set": f.add(c[1])
            elif c[0] == "add": v[c[1]] = v.get(c[1], 0) + c[2]
            elif c[0] == "clue": cl.add(c[1])
            elif c[0] == "puzzle": pz = c[1]
            elif c[0] == "solved": pz = None
            elif c[0] == "go": scene = c[1]
            elif c[0] == "end": return True
            elif c[0] == "if" and test(c[1], f, v): t = c[2]
            elif c[0] == "jump": t = c[1]
            elif c[0] == "choice": k = rng.randrange(len(c[1])); t = c[1][k][1]; trace.append(["pick", k])
            if t: L, i = nodes[t], 0; vis.add(t)
    for step in range(3000):
        S = W["scenes"][scene]; a = [x for x in S.get("auto", []) if test(x.get("if"), f, v)]
        if a:
            if run(a[0]["node"]): return True, vis, chars, trace
            continue
        o = [x for x in S.get("things", []) + S.get("npcs", []) if x.get("node") and test(x.get("if"), f, v)]
        if pz and rng.random() < .3: q = rng.sample(sorted(cl), 2); P = W["puzzles"][pz]; trace.append(["link"] + q); n = P["pairs"].get("+".join(sorted(q)), P["wrong"])
        elif not o: sys.exit(f"dead end in {scene}")
        else: x = rng.choice(o); n = x["node"]; trace.append(["use", scene, n])
        if run(n): return True, vis, chars, trace
    return False, vis, chars, trace
seen, runs = set(), []
for r in range(400): ok, vis, ch, tr = play(random.Random(r)); seen |= vis; runs.append((ok, ch, tr))
print("random runs finished:", sum(r[0] for r in runs), "/ 400; nodes seen:", len(seen), "/", len(nodes), "; never seen:", len(set(nodes) - seen), sorted(set(nodes) - seen))
print("text in script:", sum(len(c[2]) for L in nodes.values() for c in L if c[0] == "say"), "chars; median run:", sorted(r[1] for r in runs)[200])
best = min((r for r in runs if r[0]), key=lambda r: len(r[2]), default=None)
if best: json.dump(best[2], open(sys.argv[1] + ".trace.json", "w"))
open("game/assets/story.js", "w").write("window.STORY='" + base64.b64encode(json.dumps(W, ensure_ascii=False, separators=(",", ":")).encode()).decode() + "';\n")
