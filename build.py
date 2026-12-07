"""Construit data/chapitres.json à partir des fichiers src/NN_nom.txt.

Format d'un fichier :
  # Titre du chapitre | domaine (algebre, analyse, probas)
  bloc séparé par une ligne vide :
    QCM: question            VF: affirmation            TROU: énoncé avec ___
    - mauvaise réponse        R: V   (ou F)               - mauvais morceau
    + bonne réponse           E: justification            + bon morceau
    E: explication                                        E: explication
"""
import glob, json, os, re, sys

chapters, errors = [], []
for path in sorted(glob.glob(os.path.join(os.path.dirname(__file__), "src", "*.txt"))):
    base = os.path.basename(path)[:-4]
    text = open(path, encoding="utf-8").read()
    head, *blocks = re.split(r"\n\s*\n", text.strip())
    m = re.match(r"#\s*(.+?)\s*\|\s*(algebre|analyse|probas)\s*$", head.strip())
    if not m:
        errors.append(f"{base}: en-tête invalide"); continue
    items = []
    for k, blk in enumerate(blocks):
        lines = [l.rstrip() for l in blk.strip().split("\n")]
        mm = re.match(r"(QCM|VF|TROU):\s*(.*)", lines[0])
        if not mm:
            errors.append(f"{base} bloc {k+1}: type manquant: {lines[0][:50]}"); continue
        typ, q = mm.group(1).lower(), [mm.group(2)]
        opts, good, ans, expl, mode = [], [], None, [], "q"
        for l in lines[1:]:
            if l.startswith("- ") or l.startswith("+ "):
                if l[0] == "+": good.append(len(opts))
                opts.append(l[2:].strip()); mode = "o"
            elif l.startswith("R:"):
                ans = l[2:].strip().upper().startswith("V"); mode = "r"
            elif l.startswith("E:"):
                expl.append(l[2:].strip()); mode = "e"
            elif mode == "q":
                q.append(l)
            elif mode == "e":
                expl.append(l)
            else:
                errors.append(f"{base} bloc {k+1}: ligne inattendue: {l[:50]}")
        item = {"id": f"{base}-{k+1}", "t": typ, "q": " ".join(q).strip(), "e": " ".join(expl).strip()}
        if typ == "vf":
            if ans is None: errors.append(f"{base} bloc {k+1}: R: manquant")
            item["a"] = ans
        else:
            if len(good) != 1 or len(opts) < 3:
                errors.append(f"{base} bloc {k+1}: il faut 3 options au moins et une seule bonne ({len(opts)}, {len(good)})")
            item["o"], item["a"] = opts, good[0] if good else 0
            if typ == "trou" and item["q"].split("___")[0].count("$") % 2:
                errors.append(f"{base} bloc {k+1}: le ___ est dans une formule")
            if typ == "trou" and "___" not in item["q"]:
                errors.append(f"{base} bloc {k+1}: pas de ___ dans l'énoncé à trous")
        if not item["e"]:
            errors.append(f"{base} bloc {k+1}: explication manquante")
        for fld in [item["q"], item["e"]] + item.get("o", []):
            if fld.count("$") % 2:
                errors.append(f"{base} bloc {k+1}: nombre impair de $ : {fld[:60]}")
        items.append(item)
    chapters.append({"id": base, "titre": m.group(1), "dom": m.group(2), "items": items})

if errors:
    print("\n".join(errors), file=sys.stderr); sys.exit(1)
os.makedirs("data", exist_ok=True)
with open("data/chapitres.json", "w", encoding="utf-8") as f:
    json.dump(chapters, f, ensure_ascii=False, separators=(",", ":"))
n = sum(len(c["items"]) for c in chapters)
print(f"{len(chapters)} chapitres, {n} questions :", ", ".join(f"{c['id']} ({len(c['items'])})" for c in chapters))
