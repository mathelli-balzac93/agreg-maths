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

# --- Annales guidées : src/annales/*.txt -> data/annales.json ---
# En-tête : # titre | thème | clé du sujet (25-ep1) | partie traitée
# == titre de partie, puis des lignes d'introduction
# Q: numéro | titre court, puis des rubriques N: énoncé, C: exemple concret, L: rappel de cours,
# R: rédaction, J: rapport du jury, S: conseil (J ou S obligatoire). Une ligne = un paragraphe.
annales, errors = [], []
for path in sorted(glob.glob(os.path.join(os.path.dirname(__file__), "src", "annales", "*.txt")), reverse=True):
    base = os.path.basename(path)[:-4]
    lines = [l.rstrip() for l in open(path, encoding="utf-8") if l.strip()]
    titre, theme, cle, couv = [x.strip() for x in lines[0].lstrip("# ").split("|")]
    parts, cur = [], None
    for l in lines[1:]:
        if l.startswith("== "):
            parts.append({"titre": l[3:], "intro": [], "qs": []}); cur = parts[-1]["intro"]; continue
        m = re.match(r"([QNCLRJS]):\s*(.*)", l)
        if not m:
            cur.append(l); continue
        k, v = m.groups()
        if k == "Q":
            num, t = [x.strip() for x in v.split("|", 1)]
            q = {"id": f"{base}-{num}", "num": num, "titre": t}; parts[-1]["qs"].append(q); cur = None
        else:
            if k in q: errors.append(f"{q['id']}: rubrique {k} en double")
            cur = q[k] = [v]
    for p in parts:
        for l in p["intro"]:
            if l.count("$") % 2: errors.append(f"{base}: $ impair : {l[:60]}")
        for q in p["qs"]:
            for k in "NCLR":
                if k not in q: errors.append(f"{q['id']}: rubrique {k} manquante")
            if "J" not in q and "S" not in q: errors.append(f"{q['id']}: rubrique J ou S manquante")
            for k in "NCLRJS":
                for l in q.get(k, []):
                    if l.count("$") % 2 or l.count("**") % 2: errors.append(f"{q['id']} {k}: $ ou ** impair : {l[:60]}")
    annales.append({"id": base, "titre": titre, "theme": theme, "cle": cle, "couv": couv, "parts": parts})
if errors:
    print("\n".join(errors), file=sys.stderr); sys.exit(1)
with open("data/annales.json", "w", encoding="utf-8") as f:
    json.dump(annales, f, ensure_ascii=False, separators=(",", ":"))
print("Annales :", ", ".join(f"{a['id']} ({sum(len(p['qs']) for p in a['parts'])})" for a in annales))
