import csv
import html
import spacy
from collections import Counter
from lxml import etree
from spacy.tokens import Doc

XML_IN   = "xml_pos_corr/DP002_Tertapol_pos_id.xml"
CSV_OUT  = "csv/NER-2-Tertapol_latincy.csv"
HTML_OUT = "html_viz/Tertapol_latincy.html"
MODELE   = "la_core_web_lg"

NS     = {"cc": "http://mlat.uzh.ch/2.0"}
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"

# Couleurs par catégorie ; les catégories absentes de cette liste reçoivent
# automatiquement une couleur de la palette de secours.
COULEURS = {
    "PERSON":    "#f4a6a6",
    "LOC":       "#a6d8f4",
    "GPE":       "#a6c4f4",
    "NORP":      "#f4dca6",
    "ORG":       "#c9f4a6",
    "DEITY":     "#e0a6f4",
    "DEITY_DER": "#f4a6e0",
}
SECOURS = ["#a6f4e0", "#f4c9a6", "#d0d0d0", "#c4a6f4", "#f4f0a6", "#a6f4b8"]

PONCTUATION = set(".,;:!?)]»")

nlp = spacy.load(MODELE)
print("Composants du modèle :", nlp.pipe_names)

tree    = etree.parse(XML_IN)
phrases = tree.xpath("//cc:s", namespaces=NS)
n_total = len(tree.xpath("//cc:w", namespaces=NS))
print(len(phrases), "phrases,", n_total, "mots dans le XML")

lignes_csv = []
phrases_html = []        # une liste de mots par phrase
position = 0

for s in phrases:
    mots = s.xpath(".//cc:w", namespaces=NS)
    if not mots:
        continue

    formes = ["".join(w.itertext()).strip() for w in mots]
    pour_modele = [f.replace(" ", "_") or "_" for f in formes]

    doc = Doc(nlp.vocab, words=pour_modele)
    for i, tok in enumerate(doc):
        tok.is_sent_start = (i == 0)
    for nom, composant in nlp.pipeline:
        doc = composant(doc)

    mots_phrase = []
    for w, forme, tok in zip(mots, formes, doc):
        position += 1
        iob   = tok.ent_iob_ if tok.ent_iob_ in ("B", "I") else "O"
        label = tok.ent_type_ if iob != "O" else ""
        id_xml = w.get(XML_ID)

        mots_phrase.append({"forme": forme, "iob": iob, "label": label,
                            "id_xml": id_xml, "lemme": w.get("lemma")})

        if iob != "O":
            lignes_csv.append({
                "ID":             position,
                "ID_XML":         id_xml,
                "Token":          forme,
                "Lemma":          w.get("lemma"),
                "Entity LatinCy": f"{iob}-{label}",
                "Entity corr":    "",
            })

    phrases_html.append({"n": s.get("n"), "mots": mots_phrase})

print(position, "mots traités,", len(lignes_csv), "lignes avec entité")
if position != n_total:
    print("ATTENTION : des mots ne sont pas dans une phrase <cc:s>")

# --- CSV -----------------------------------------------------------------
if lignes_csv:
    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes_csv[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(lignes_csv)
else:
    print("Aucune entité reconnue : le CSV n'est pas écrit.")

# --- HTML ----------------------------------------------------------------
labels = Counter(m["label"] for p in phrases_html for m in p["mots"]
                 if m["iob"] == "B" or (m["iob"] == "I" and m["label"]))
couleur = dict(COULEURS)
reserve = iter(SECOURS)
for lab in labels:
    if lab not in couleur:
        couleur[lab] = next(reserve, "#dddddd")

def span_entite(mots_ent):
    lab   = mots_ent[0]["label"]
    texte = " ".join(html.escape(m["forme"]) for m in mots_ent)
    ids   = ", ".join(str(m["id_xml"]) for m in mots_ent)
    lem   = " ".join(str(m["lemme"]) for m in mots_ent)
    info  = html.escape(f"{lab} | lemme : {lem} | ID_XML : {ids}", quote=True)
    return (f'<span class="ent" style="background:{couleur[lab]}" title="{info}">'
            f'{texte}<span class="lab">{html.escape(lab)}</span></span>')

morceaux = []
for p in phrases_html:
    mots = p["mots"]
    sortie, i = [], 0
    while i < len(mots):
        m = mots[i]
        if m["iob"] == "O":
            sortie.append(html.escape(m["forme"]))
            i += 1
        else:
            groupe = [m]
            j = i + 1
            while j < len(mots) and mots[j]["iob"] == "I" and mots[j]["label"] == m["label"]:
                groupe.append(mots[j])
                j += 1
            sortie.append(span_entite(groupe))
            i = j
    texte = ""
    for k, morceau in enumerate(sortie):
        if k > 0 and morceau not in PONCTUATION:
            texte += " "
        texte += morceau
    num = html.escape(str(p["n"])) if p["n"] else ""
    morceaux.append(f'<p><span class="num">{num}</span> {texte}</p>')

legende = "".join(
    f'<span class="ent" style="background:{couleur[lab]}">{html.escape(lab)} '
    f'({n})</span> ' for lab, n in sorted(labels.items(), key=lambda x: -x[1]))

page = f"""<!DOCTYPE html>
<html lang="la">
<head>
<meta charset="utf-8">
<title>Entités nommées - {html.escape(XML_IN)}</title>
<style>
  body {{ font-family: Georgia, serif; max-width: 52rem; margin: 2rem auto;
         padding: 0 1rem; line-height: 2; color: #222; background: #fff; }}
  h1 {{ font-size: 1.2rem; }}
  .legende {{ margin: 1rem 0 2rem; line-height: 2.2; }}
  .ent {{ padding: 2px 5px; border-radius: 4px; }}
  .lab {{ font-size: 0.65rem; font-family: sans-serif; font-weight: bold;
          margin-left: 4px; text-transform: uppercase; opacity: 0.7; }}
  .num {{ font-family: sans-serif; font-size: 0.7rem; color: #888; margin-right: 6px; }}
  p {{ margin: 0 0 0.6rem; }}
</style>
</head>
<body>
<h1>Entités nommées reconnues par LatinCy</h1>
<p>Fichier : {html.escape(XML_IN)} - modèle : {html.escape(MODELE)}</p>
<div class="legende">{legende}</div>
{chr(10).join(morceaux)}
</body>
</html>
"""

with open(HTML_OUT, "w", encoding="utf-8") as f:
    f.write(page)
print("HTML écrit :", HTML_OUT)