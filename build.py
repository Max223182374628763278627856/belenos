"""Génère la maquette en silos de belenos.services.

Entrée : data/crawl.json (export Screaming Frog du 26/11/2026, 87 pages HTML).
Sortie : site statique dans docs/ (servi par GitHub Pages).

Règles appliquées (architecture-silos-belenos.md) :
- l'accueil reste la page « serrurier Nantes » et coiffe tous les silos ;
- corps de page = liens du même silo uniquement (parent, sœurs logiques, filles) ;
- menu du haut = pages hub (Urgences, Communes, Services, À propos) ;
- pied de page fixe = À propos, Tarifs, Contact, mentions légales ;
- pied de page contextuel = liens vers d'autres silos selon le sujet ;
- fil d'Ariane = Accueil > Hub > Page ;
- les URL existantes ne changent pas.
"""
import html
import json
import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")

crawl = {p["path"]: p for p in json.load(open(os.path.join(ROOT, "data", "crawl.json"), encoding="utf-8"))}

# ---------------------------------------------------------------- silos
SILOS = {
    "nantes":    {"label": "Nantes",                "color": "#2563eb"},
    "quartiers": {"label": "Quartiers de Nantes",   "color": "#0891b2"},
    "urgences":  {"label": "Urgences",              "color": "#dc2626"},
    "communes":  {"label": "Communes",              "color": "#16a34a"},
    "services":  {"label": "Services",              "color": "#9333ea"},
    "apropos":   {"label": "À propos",              "color": "#d97706"},
    "produits":  {"label": "Produits",              "color": "#64748b"},
    "hors":      {"label": "Hors silo (pied de page fixe)", "color": "#6b7280"},
}

nodes = {}   # path -> dict
order = []


def add(path, silo, parent=None, kind="page", h1=None, query=None, note=None, todo=False,
        neighbors=None, ctx=None, label=None):
    c = crawl.get(path, {})
    if not todo and path not in crawl:
        raise SystemExit(f"URL absente du crawl : {path}")
    nodes[path] = dict(
        path=path, silo=silo, parent=parent, kind=kind, todo=todo,
        h1=h1 or c.get("h1") or label, title=c.get("title", ""), words=c.get("words"),
        inlinks=c.get("inlinks"), depth_old=c.get("depth"), query=query, note=note,
        neighbors=neighbors or [], ctx=ctx or [], label=label or short_label(c.get("h1") or h1 or path),
        children=[],
    )
    order.append(path)


def short_label(h1):
    s = h1.replace("Serrurier à ", "").replace("Serrurier au ", "Le ").replace("Serrurier aux ", "Les ")
    s = s.replace("Serrurier ", "")
    return s.split(" : ")[0]


# ---------------------------------------------------------------- accueil
add("/", "nantes", kind="home", query="serrurier nantes",
    note="Titre, H1 et contenu principal inchangés pendant la restructuration. Seule page non hermétique : "
         "elle est au sommet de tous les silos.", label="Accueil (Nantes)")

# ---------------------------------------------------------------- quartiers de Nantes
add("/serrurier-quartiers-nantes/", "quartiers", "/", "hub", query="serrurier quartiers de Nantes",
    note="Ne pas viser « serrurier Nantes » (réservé à l'accueil).", label="Quartiers de Nantes")

Q = "/serrurier-{}/"
quartiers = {
    "centre-ville-decre-cathedrale-nantes": ("Decré-Cathédrale", ["centre-ville-bretagne-a-nantes", "centre-ville-gloriette-feydeau-a-nantes", "malakoff-saint-donatien-a-nantes"], "ancien"),
    "centre-ville-graslin-commerce-nantes": ("Graslin-Commerce", ["centre-ville-guisthau-nantes", "centre-ville-gloriette-feydeau-a-nantes", "centre-ville-dobree-bon-port-a-nantes"], "ancien"),
    "centre-ville-gloriette-feydeau-a-nantes": ("Gloriette-Feydeau", ["centre-ville-graslin-commerce-nantes", "centre-ville-decre-cathedrale-nantes", "ile-de-nantes-a-nantes"], "ancien"),
    "centre-ville-guisthau-nantes": ("Guist'hau", ["centre-ville-graslin-commerce-nantes", "centre-ville-bretagne-a-nantes", "centre-ville-dobree-bon-port-a-nantes"], "ancien"),
    "centre-ville-bretagne-a-nantes": ("Bretagne", ["centre-ville-decre-cathedrale-nantes", "centre-ville-guisthau-nantes", "saint-felix-a-nantes"], "ancien"),
    "centre-ville-madeleine-a-nantes": ("Madeleine – Champ de Mars", ["centre-ville-decre-cathedrale-nantes", "ile-de-nantes-a-nantes", "malakoff-saint-donatien-a-nantes"], "ancien"),
    "centre-ville-dobree-bon-port-a-nantes": ("Dobrée-Bon Port", ["centre-ville-graslin-commerce-nantes", "centre-ville-guisthau-nantes", "chantenay-sainte-anne-a-nantes"], "ancien"),
    "ile-de-nantes-a-nantes": ("Île de Nantes", ["centre-ville-gloriette-feydeau-a-nantes", "centre-ville-madeleine-a-nantes", "nantes-sud"], "neuf"),
    "chantenay-sainte-anne-a-nantes": ("Chantenay – Sainte-Anne", ["centre-ville-dobree-bon-port-a-nantes", "bellevue-a-nantes", "zola-a-nantes"], "residentiel"),
    "bellevue-a-nantes": ("Bellevue", ["chantenay-sainte-anne-a-nantes", "dervallieres-a-nantes"], "collectif"),
    "dervallieres-a-nantes": ("Dervallières", ["bellevue-a-nantes", "zola-a-nantes", "barberie-a-nantes"], "collectif"),
    "barberie-a-nantes": ("Breil-Barberie", ["dervallieres-a-nantes", "zola-a-nantes", "nantes-nord-a-nantes"], "residentiel"),
    "nantes-nord-a-nantes": ("Nantes Nord", ["barberie-a-nantes", "nantes-erdre", "saint-felix-a-nantes"], "collectif"),
    "nantes-erdre": ("Nantes Erdre", ["nantes-nord-a-nantes", "doulon-nantes", "saint-felix-a-nantes"], "neuf"),
    "saint-felix-a-nantes": ("Hauts-Pavés – Saint-Félix", ["centre-ville-bretagne-a-nantes", "nantes-nord-a-nantes", "nantes-erdre"], "residentiel"),
    "malakoff-saint-donatien-a-nantes": ("Malakoff – Saint-Donatien", ["centre-ville-madeleine-a-nantes", "centre-ville-decre-cathedrale-nantes", "doulon-nantes"], "collectif"),
    "zola-a-nantes": ("Zola", ["chantenay-sainte-anne-a-nantes", "dervallieres-a-nantes", "barberie-a-nantes"], "residentiel"),
    "doulon-nantes": ("Doulon", ["bottiere-a-nantes", "malakoff-saint-donatien-a-nantes", "nantes-erdre"], "residentiel"),
    "bottiere-a-nantes": ("Bottière", ["doulon-nantes", "nantes-erdre"], "collectif"),
    "nantes-sud": ("Nantes Sud", ["ile-de-nantes-a-nantes"], "residentiel"),
}
POS_Q = {  # quartiers déjà bien positionnés (valeurs non publiées)
   "dervallieres-a-nantes": True, "centre-ville-graslin-commerce-nantes": True, "bellevue-a-nantes": True,
         "zola-a-nantes": True, "doulon-nantes": True, "chantenay-sainte-anne-a-nantes": True}

# contexte bâti -> liens de pied de page contextuel (autres silos)
CTX_ZONE = {
    "ancien":      ["/serrure-multipoints/", "/changement-de-cremone/", "/serrurier-syndic-copropriete-nantes/"],
    "neuf":        ["/double-de-cle-nantes/", "/serrure-connectee-nantes/", "/les-differents-types-de-cylindre/"],
    "collectif":   ["/ouverture-de-porte-claquee-a-nantes/", "/ouverture-changement-cylindre-boite-aux-lettres/", "/serrurier-syndic-copropriete-nantes/"],
    "residentiel": ["/securiser-son-domicile-nantes/", "/serrure-multipoints/", "/cambriolage-nantes/"],
    "maison":      ["/securiser-son-domicile-nantes/", "/changement-de-cremone/", "/cambriolage-nantes/"],
}

for slug, (lab, nb, zone) in quartiers.items():
    pos = POS_Q.get(slug)
    add(Q.format(slug), "quartiers", "/serrurier-quartiers-nantes/", query=f"serrurier {lab.lower()} nantes",
        neighbors=[Q.format(n) for n in nb], label=lab,
        ctx=["/serrurier-urgence-nantes/"] + CTX_ZONE[zone],
        note="Se positionne déjà bien malgré peu de liens entrants." if pos else None)

# ---------------------------------------------------------------- urgences
add("/serrurier-urgence-nantes/", "urgences", "/", "hub", query="serrurier urgence nantes",
    note="Cible les variantes « serrurier nantes urgence », « serrurier urgence nantes », « urgence serrurier nantes ». Ne pas viser « serrurier Nantes » ni dupliquer "
         "le silo Services. Vérifier le lien PagesJaunes (nofollow ou redirection).",
    label="Urgences", ctx=["/ouverture-de-porte-nantes/", "/arnaque-serrurier/", "/depannage-serrurier-quelle-prise-en-charge-assurance-habitation/"])
add("/cambriolage-nantes/", "urgences", "/serrurier-urgence-nantes/", query="serrurier après cambriolage nantes",
    label="Après un cambriolage",
    note="Page fille « après cambriolage ». H1 actuel orienté prévention, title orienté urgence : à aligner sur l'urgence.",
    ctx=["/securiser-son-domicile-nantes/", "/depannage-serrurier-quelle-prise-en-charge-assurance-habitation/", "/changement-de-serrure-a-nantes/"])
add("/serrurier-nuit-nantes/", "urgences", "/serrurier-urgence-nantes/", todo=True, label="Le soir et la nuit",
    h1="Serrurier le soir et la nuit à Nantes", query="serrurier nuit nantes",
    note="À créer seulement si les interventions de nuit sont réellement pratiquées. URL proposée.",
    ctx=["/ouverture-de-porte-claquee-a-nantes/", "/arnaque-serrurier/"])
add("/serrurier-dimanche-nantes/", "urgences", "/serrurier-urgence-nantes/", todo=True, label="Dimanche et jours fériés",
    h1="Serrurier le dimanche et les jours fériés à Nantes", query="serrurier dimanche nantes",
    note="À créer seulement si les interventions du dimanche sont réellement pratiquées. URL proposée.",
    ctx=["/ouverture-de-porte-claquee-a-nantes/", "/arnaque-serrurier/"])

# ---------------------------------------------------------------- communes
add("/serrurier-communes-nantes/", "communes", "/", "hub", query="serrurier agglomération nantaise / autour de Nantes",
    note="Jamais « serrurier Nantes ».", label="Communes")
C = "/serrurier-{}/"
communes = {
    "basse-goulaine": ("Basse-Goulaine", ["saint-sebastien-sur-loire", "vertou", "sainte-luce-sur-loire"]),
    "sautron": ("Sautron", ["orvault", "saint-herblain", "coueron"]),
    "orvault": ("Orvault", ["sautron", "saint-herblain", "la-chapelle-sur-erdre"]),
    "indre": ("Indre", ["coueron", "saint-herblain", "la-montagne", "bouguenais"]),
    "thouare-sur-loire": ("Thouaré-sur-Loire", ["sainte-luce-sur-loire", "carquefou", "mauves-sur-loire"]),
    "saint-aignan-de-grandlieu": ("Saint-Aignan-de-Grandlieu", ["bouguenais", "bouaye"]),
    "la-montagne": ("La Montagne", ["saint-jean-de-boiseau", "bouguenais", "indre"]),
    "vertou": ("Vertou", ["reze", "les-sorinieres", "saint-sebastien-sur-loire", "basse-goulaine"]),
    "mauves-sur-loire": ("Mauves-sur-Loire", ["thouare-sur-loire", "carquefou"]),
    "saint-jean-de-boiseau": ("Saint-Jean-de-Boiseau", ["la-montagne", "le-pellerin", "brains", "bouguenais"]),
    "le-pellerin": ("Le Pellerin", ["saint-jean-de-boiseau", "brains", "saint-leger-les-vignes"]),
    "brains": ("Brains", ["bouaye", "saint-leger-les-vignes", "saint-jean-de-boiseau", "le-pellerin"]),
    "bouaye": ("Bouaye", ["brains", "saint-aignan-de-grandlieu", "saint-leger-les-vignes", "bouguenais"]),
    "carquefou": ("Carquefou", ["la-chapelle-sur-erdre", "thouare-sur-loire", "sainte-luce-sur-loire", "mauves-sur-loire"]),
    "sainte-luce-sur-loire": ("Sainte-Luce-sur-Loire", ["thouare-sur-loire", "carquefou", "basse-goulaine"]),
    "reze": ("Rezé", ["bouguenais", "vertou", "les-sorinieres", "saint-sebastien-sur-loire"]),
    "les-sorinieres": ("Les Sorinières", ["reze", "vertou"]),
    "bouguenais": ("Bouguenais", ["reze", "saint-aignan-de-grandlieu", "la-montagne", "bouaye"]),
    "saint-sebastien-sur-loire": ("Saint-Sébastien-sur-Loire", ["reze", "vertou", "basse-goulaine"]),
    "la-chapelle-sur-erdre": ("La Chapelle-sur-Erdre", ["carquefou", "orvault"]),
    "coueron": ("Couëron", ["saint-herblain", "indre", "sautron"]),
    "saint-leger-les-vignes": ("Saint-Léger-les-Vignes", ["brains", "bouaye", "le-pellerin"]),
    "saint-herblain": ("Saint-Herblain", ["orvault", "coueron", "indre", "sautron"]),
}
for slug, (lab, nb) in communes.items():
    add(C.format(slug), "communes", "/serrurier-communes-nantes/", query=f"serrurier {lab.lower()}",
        neighbors=[C.format(n) for n in nb], label=lab, ctx=["/serrurier-urgence-nantes/"] + CTX_ZONE["maison"],
        note="Hub de ses propres quartiers. Quartiers fusionnés en septembre 2026 pour 10 communes : "
             "n'en recréer qu'avec intervention réelle et demande visible." if slug == "vertou" else None)

add("/serrurier-beautour-a-vertou/", "communes", "/serrurier-vertou/", todo=True, label="Beautour (Vertou)",
    h1="Serrurier à Beautour, Vertou", query="serrurier beautour vertou",
    note="Ancienne URL encore indexée, absente du crawl. Seul quartier de commune candidat : "
         "à recréer uniquement si intervention réelle et demande visible (règles « doorway pages », EEAT). "
         "Sinon, redirection 301 vers /serrurier-vertou/.",
    ctx=["/serrurier-urgence-nantes/"] + CTX_ZONE["maison"])

# ---------------------------------------------------------------- services
add("/prestations/", "services", "/", "hub", query="prestations serrurerie nantes",
    note="Les familles sont portées par des pages existantes (URL inchangées).", label="Services")
FAM = {
    "/ouverture-de-porte-nantes/": ("Ouverture", ["/ouverture-de-porte-claquee-a-nantes/", "/ouvrir-une-porte-claquee/",
                                                   "/ouverture-fine-nantes/", "/ouverture-par-destruction-de-la-serrure-et-ou-cylindre/",
                                                   "/coffre-fort-bloque-serrurier/"],
                                    ["/serrurier-urgence-nantes/", "/arnaque-serrurier/"]),
    "/changement-de-serrure-a-nantes/": ("Serrures", ["/changement-de-cylindre/", "/les-differents-types-de-cylindre/",
                                                        "/serrure-multipoints/", "/reparation-serrures-toutes-marques-fichet-kaba-bricard-vachette-serrurier-expert/",
                                                        "/serrure-fichet-remplacement-cylindre/", "/changement-de-cremone/",
                                                        "/ouverture-changement-cylindre-boite-aux-lettres/", "/changer-ses-serrures-demenagement/"],
                                         ["/cambriolage-nantes/", "/presse/partenaires-belenos-serrurerie/"]),
    "/perte-de-cles/": ("Clés", ["/double-de-cle-nantes/", "/cle-cassee-nantes/"],
                        ["/serrurier-urgence-nantes/", "/depannage-serrurier-quelle-prise-en-charge-assurance-habitation/"]),
    "/securiser-son-domicile-nantes/": ("Sécurisation", ["/serrure-connectee-nantes/"],
                                        ["/cambriolage-nantes/", "/depannage-serrurier-quelle-prise-en-charge-assurance-habitation/"]),
    "/serrurier-professionnels-nantes/": ("Professionnels", ["/ouverture-sur-requisition/", "/serrurier-syndic-copropriete-nantes/"],
                                          ["/presse/serrurier-certifie-madelin-sa/", "/serrurier-communes-nantes/"]),
}
SERV_CTX = {
    "/ouverture-de-porte-claquee-a-nantes/": ["/serrurier-urgence-nantes/", "/arnaque-serrurier/"],
    "/ouvrir-une-porte-claquee/": ["/serrurier-urgence-nantes/", "/arnaque-serrurier/"],
    "/ouverture-fine-nantes/": ["/serrurier-urgence-nantes/", "/presse/serrurier-certifie-madelin-sa/"],
    "/ouverture-par-destruction-de-la-serrure-et-ou-cylindre/": ["/serrurier-urgence-nantes/", "/arnaque-serrurier/"],
    "/coffre-fort-bloque-serrurier/": ["/presse/serrurier-certifie-madelin-sa/"],
    "/changement-de-cylindre/": ["/cambriolage-nantes/"],
    "/serrure-multipoints/": ["/cambriolage-nantes/", "/presse/partenaires-belenos-serrurerie/"],
    "/reparation-serrures-toutes-marques-fichet-kaba-bricard-vachette-serrurier-expert/": ["/presse/partenaires-belenos-serrurerie/"],
    "/serrure-fichet-remplacement-cylindre/": ["/presse/partenaires-belenos-serrurerie/"],
    "/changer-ses-serrures-demenagement/": ["/serrurier-communes-nantes/"],
    "/double-de-cle-nantes/": ["/presse/partenaires-belenos-serrurerie/"],
    "/cle-cassee-nantes/": ["/serrurier-urgence-nantes/"],
    "/serrure-connectee-nantes/": ["/cambriolage-nantes/"],
    "/ouverture-sur-requisition/": ["/presse/serrurier-certifie-madelin-sa/"],
    "/serrurier-syndic-copropriete-nantes/": ["/serrurier-quartiers-nantes/"],
}
famkeys = list(FAM)
for fpath, (flab, kids, fctx) in FAM.items():
    add(fpath, "services", "/prestations/", "family", label=f"{flab}", query=crawl[fpath]["title"].split(" | ")[0].lower(),
        neighbors=[k for k in famkeys if k != fpath], ctx=fctx,
        note=f"Tête de la famille « {flab} ». Aujourd'hui {crawl[fpath]['inlinks']} liens entrants : "
             "surveiller la position dans la Search Console après chaque étape.")
    for k in kids:
        add(k, "services", fpath, neighbors=[x for x in kids if x != k][:3], ctx=SERV_CTX.get(k, []),
            query=crawl[k]["title"].split(" | ")[0].lower())
add("/tarif-serrurier-nantes/", "services", "/prestations/", query="tarif serrurier nantes", label="Tarifs",
    note="Liée depuis le contenu "
         "de chaque page services et depuis le pied de page fixe.",
    ctx=["/arnaque-serrurier/", "/depannage-serrurier-quelle-prise-en-charge-assurance-habitation/"])

# ---------------------------------------------------------------- à propos
add("/a-propos/", "apropos", "/", "hub", todo=True, label="À propos", h1="À propos de Bélénos, serrurier à Nantes depuis 2007",
    query="bélénos serrurier", note="Hub à créer (décision ouverte n° 2). Pages de confiance (EEAT), "
                                   "liées depuis le pied de page fixe.",
    ctx=["/prestations/", "/serrurier-urgence-nantes/"])
add("/avis/", "apropos", "/a-propos/", todo=True, label="Avis clients", h1="Avis clients de Bélénos",
    query="avis serrurier bélénos", note="L'entrée « Avis » du menu pointe aujourd'hui vers Google. Décision ouverte : "
                                          "en faire une page du site.", ctx=["/prestations/"])
add("/garanties/", "apropos", "/a-propos/", todo=True, label="Garanties", h1="Nos garanties d'intervention",
    query="garantie serrurier nantes", note="Page de confiance citée dans le document, à créer.",
    ctx=["/tarif-serrurier-nantes/", "/prestations/"])
add("/presse/serrurier-certifie-madelin-sa/", "apropos", "/a-propos/", label="Formation Madelin",
    ctx=["/coffre-fort-bloque-serrurier/", "/ouverture-fine-nantes/"])
add("/arnaque-serrurier/", "apropos", "/a-propos/", label="Arnaques",
    ctx=["/serrurier-urgence-nantes/", "/tarif-serrurier-nantes/"])
add("/depannage-serrurier-quelle-prise-en-charge-assurance-habitation/", "apropos", "/a-propos/", label="Assurance habitation",
    ctx=["/cambriolage-nantes/", "/ouverture-de-porte-nantes/"])
add("/presse/", "apropos", "/a-propos/", label="Presse", ctx=["/prestations/"])
add("/presse/partenaires-belenos-serrurerie/", "apropos", "/presse/", label="Partenaires",
    ctx=["/serrure-fichet-remplacement-cylindre/", "/serrure-multipoints/"])
add("/category/actualites/", "apropos", "/presse/", label="Actualités", ctx=["/prestations/"])

# ---------------------------------------------------------------- produits
add("/produits/", "produits", "/", "hub", todo=True, label="Produits", h1="Produits",
    note="Silo évoqué, contenu à préciser (décision ouverte n° 3).")

# ---------------------------------------------------------------- hors silo
for p, lab in [("/contact/", "Contact"), ("/assistant/", "Une question avant d'appeler ?"),
               ("/mentions-legales/", "Mentions légales"),
               ("/conditions-generales-de-vente-et-dintervention/", "CGV et d'intervention"),
               ("/politique-de-confidentialite/", "Politique de confidentialité"),
               ("/politique-de-cookies-ue/", "Politique de cookies"),
               ("/conditions-generales-utilisation/", "CGU"),
               ("/declaration-de-confidentialite-ue/", "Déclaration de confidentialité (UE)")]:
    add(p, "hors", None, "util", label=lab)
nodes["/conditions-generales-utilisation/"]["note"] = ("Doublon probable avec la politique de confidentialité. "
                                                        "Liée seulement depuis les mentions légales.")
nodes["/declaration-de-confidentialite-ue/"]["note"] = nodes["/conditions-generales-utilisation/"]["note"]
nodes["/mentions-legales/"]["neighbors"] = ["/conditions-generales-utilisation/", "/declaration-de-confidentialite-ue/"]

missing = set(crawl) - set(nodes)
if missing:
    raise SystemExit(f"Pages du crawl non classées : {sorted(missing)}")

for p in order:
    par = nodes[p]["parent"]
    if par:
        nodes[par]["children"].append(p)

# ---------------------------------------------------------------- navigation
MENU = [("/serrurier-urgence-nantes/", "Urgences"), ("/serrurier-communes-nantes/", "Communes"),
        ("/prestations/", "Services"), ("/a-propos/", "À propos")]
FOOT_FIXED = [("/a-propos/", "À propos"), ("/tarif-serrurier-nantes/", "Tarifs"), ("/contact/", "Contact"),
              ("/assistant/", "Une question ?"), ("/mentions-legales/", "Mentions légales"),
              ("/conditions-generales-de-vente-et-dintervention/", "CGV"),
              ("/politique-de-confidentialite/", "Confidentialité"), ("/politique-de-cookies-ue/", "Cookies")]


def chain(p):
    c = []
    while p:
        c.append(p)
        p = nodes[p]["parent"]
    return list(reversed(c))


def level(p):
    return len(chain(p)) - 1


def body_links(p):
    """Liens du corps : même silo uniquement (sauf accueil)."""
    n = nodes[p]
    groups = []
    if p == "/":
        groups.append(("Têtes de silo", ["/serrurier-quartiers-nantes/", "/serrurier-urgence-nantes/",
                                         "/serrurier-communes-nantes/", "/prestations/"]))
        groups.append(("Services principaux", famkeys))
        return groups
    if n["parent"] and n["parent"] != "/":
        groups.append(("Page parente", [n["parent"]]))
    if n["neighbors"]:
        lab = {"quartiers": "Quartiers voisins", "communes": "Communes voisines"}.get(n["silo"],
              "Autres familles" if n["kind"] == "family" else "Pages sœurs")
        groups.append((lab, n["neighbors"]))
    if n["children"]:
        lab = {"/serrurier-communes-nantes/": "Les 23 communes", "/serrurier-quartiers-nantes/": "Les 20 quartiers"}.get(p, "Pages filles")
        groups.append((lab, n["children"]))
    if n["silo"] == "services" and p != "/tarif-serrurier-nantes/":
        groups.append(("Tarifs (lien dans le contenu)", ["/tarif-serrurier-nantes/"]))
    return groups


# ---------------------------------------------------------------- rendu
def esc(s):
    return html.escape(str(s or ""), quote=True)


def file_for(p):
    return os.path.join(OUT, *[x for x in p.split("/") if x], "index.html")


def rel(frm, to):
    depth = len([x for x in frm.split("/") if x])
    pre = "../" * depth
    tgt = to.lstrip("/")
    return (pre + tgt) or "./"


def link(frm, to, cls=""):
    n = nodes[to]
    c = f"silo-{n['silo']}" + (" todo" if n["todo"] else "") + (f" {cls}" if cls else "")
    return f'<a class="{c}" href="{rel(frm, to)}">{esc(n["label"])}</a>'


CSS = open(os.path.join(ROOT, "src", "style.css"), encoding="utf-8").read()
JS = open(os.path.join(ROOT, "src", "app.js"), encoding="utf-8").read()


def shell(frm, title, body, active=None):
    css_href = rel(frm, "/assets/style.css")
    js_href = rel(frm, "/assets/app.js")
    menu = "".join(
        f'<li>{link(frm, p, "on" if active == p else "")}</li>' for p, _ in MENU)
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="robots" content="noindex,nofollow">
<link rel="stylesheet" href="{css_href}"></head>
<body>
<div class="mock-bar"><span>Maquette belenos.services · architecture en silos</span>
<span><a href="{rel(frm, '/arborescence/')}">Arborescence</a>
<label><input type="checkbox" id="ann-toggle" checked> Annotations SEO</label></span></div>
<header class="site-head"><a class="logo" href="{rel(frm, '/')}">Bélénos<small>Serrurier à Nantes</small></a>
<nav aria-label="Menu principal" class="menu"><ul>{menu}</ul></nav>
<span class="cta">Appeler</span></header>
{body}
<script src="{js_href}"></script></body></html>"""


def render_page(p):
    n = nodes[p]
    s = SILOS[n["silo"]]
    crumbs = " <span>›</span> ".join(
        (link(p, c) if c != p else f"<strong>{esc(nodes[c]['label'])}</strong>") for c in chain(p)) if n["parent"] else ""
    groups = body_links(p)
    gl = "".join(
        f'<div class="lg"><h3>{esc(g)}</h3><ul>' + "".join(f"<li>{link(p, x)}</li>" for x in xs) + "</ul></div>"
        for g, xs in groups)
    ctx = "".join(f"<li>{link(p, x)}</li>" for x in n["ctx"] if x in nodes)
    ctx_html = (f'<div class="foot-ctx"><div class="wrap"><h4>Pied de page contextuel <em>(liens vers d\'autres silos, '
                f'liés au sujet)</em></h4><ul>{ctx}</ul></div></div>') if ctx else ""
    fixed = "".join(f"<li>{link(p, x)}</li>" for x, _ in FOOT_FIXED)
    menu_active = next((m for m, _ in MENU if m in chain(p)), None)
    # annotations
    rows = [("Silo", f'<b style="color:{s["color"]}">{esc(s["label"])}</b>'),
            ("Rôle", {"home": "Accueil, sommet de tous les silos", "hub": "Page hub (tête de silo)",
                      "family": "Tête de famille", "page": "Page fille", "util": "Hors silo"}[n["kind"]]),
            ("URL", f"<code>{esc(p)}</code>" + (" <em>(proposée)</em>" if n["todo"] else " <em>(inchangée)</em>")),
            ("Niveau dans l'arbre", str(level(p)) if n["parent"] or p == "/" else "pied de page fixe")]
    if n["query"]:
        rows.append(("Requête visée", esc(n["query"])))
    if not n["todo"]:
        rows += [("Title actuel", esc(n["title"])), ("Mots", str(n["words"])),
                 ("Liens entrants (crawl)", str(n["inlinks"])), ("Profondeur actuelle", str(n["depth_old"]))]
    else:
        rows.append(("Statut", "<b>À créer seulement si réalité (intervention réelle et demande visible)</b>"))
    if n["note"]:
        rows.append(("Note", esc(n["note"])))
    ann = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in rows)
    todo_banner = '<p class="todo-banner">Page à créer (pointillés) : rien n\'existe encore à cette URL.</p>' if n["todo"] else ""
    body = f"""
<div class="wrap layout">
<main style="--silo:{s['color']}">
{f'<nav class="crumbs" aria-label="Fil d’Ariane">{crumbs}</nav>' if crumbs else ''}
<span class="badge">{esc(s['label'])}</span>
{todo_banner}
<h1>{esc(n['h1'])}</h1>
<div class="ph"><i></i><i></i><i class="s"></i></div>
<div class="cta-box">Bloc d'appel : téléphone, délai d'intervention, devis</div>
<div class="ph"><i></i><i></i><i></i><i class="s"></i></div>
<section class="links"><h2>Maillage du corps de page <em>(même silo)</em></h2>{gl or '<p class="muted">Aucun lien de silo (page hors silo).</p>'}</section>
<div class="ph"><i></i><i class="s"></i></div>
</main>
<aside class="ann"><h2>Annotations</h2><table>{ann}</table></aside>
</div>
{ctx_html}
<footer class="foot-fixed"><div class="wrap"><h4>Pied de page fixe <em>(identique partout)</em></h4><ul>{fixed}</ul>
<p class="muted">Bélénos · Serrurier à Nantes depuis 2007</p></div></footer>"""
    return shell(p, n["title"] or n["h1"], body, menu_active)


def tree_html(p, frm="/arborescence/"):
    n = nodes[p]
    cls = f"node k-{n['kind']}" + (" todo" if n["todo"] else "")
    kids = "".join(f"<li>{tree_html(c, frm)}</li>" for c in n["children"])
    meta = "" if n["todo"] else f'<span class="m">{n["inlinks"]} liens</span>'
    inner = f'<a class="{cls} silo-{n["silo"]}" href="{rel(frm, p)}">{esc(n["label"])}{meta}</a>'
    if kids:
        return f'<details open><summary>{inner}<span class="cnt">{len(n["children"])}</span></summary><ul>{kids}</ul></details>'
    return inner


def render_tree():
    frm = "/arborescence/"
    cols = []
    for hub in nodes["/"]["children"]:
        s = SILOS[nodes[hub]["silo"]]
        cols.append(f'<div class="col" style="--silo:{s["color"]}"><h3>{esc(s["label"])}</h3><ul class="tree"><li>{tree_html(hub)}</li></ul></div>')
    hors = "".join(f"<li>{link(frm, p)}</li>" for p in order if nodes[p]["silo"] == "hors")
    counts = {}
    for p in order:
        n = nodes[p]
        if not n["todo"]:
            counts[n["silo"]] = counts.get(n["silo"], 0) + 1
    todo_n = sum(1 for p in order if nodes[p]["todo"])
    stat = "".join(f'<li><b style="color:{SILOS[k]["color"]}">{v}</b> {esc(SILOS[k]["label"])}</li>' for k, v in counts.items())
    old = ["/conseils-serrurier/", "/contact-belenos/", "/serrurier-centre-ville-champ-de-mars-a-nantes/", "/serrurier-beautour-a-vertou/"]
    oldl = "".join(f"<tr><td><code>{u}</code></td></tr>" for u in old)
    body = f"""
<div class="wrap tree-page">
<h1>Arborescence en silos</h1>
<p class="lead">87 pages existantes (crawl du 26/11/2026), {todo_n} pages proposées en pointillés. Les URL ne changent pas : seuls les liens bougent.
Chaque case mène à la page de la maquette.</p>
<ul class="legend"><li><span class="lg-hub"></span>Page hub (tête de silo)</li><li><span class="lg-fam"></span>Tête de famille (Services)</li>
<li><span class="lg-page"></span>Page fille</li><li><span class="lg-todo"></span>À créer seulement si réalité</li></ul>
<div class="root-node"><a class="node k-home silo-nantes" href="{rel(frm, '/')}">Accueil = Nantes<span class="m">« serrurier nantes »</span></a></div>
<div class="cols">{''.join(cols)}</div>
<div class="grid2">
<section class="card"><h2>Pages par silo</h2><ul class="stats">{stat}</ul></section>
<section class="card"><h2>Hors silo : pied de page fixe</h2><ul class="flat">{hors}</ul></section>
<section class="card"><h2>Navigation entre silos</h2><ul class="flat">
<li><b>Menu du haut :</b> Urgences, Communes, Services, À propos</li>
<li><b>Pied de page fixe :</b> À propos, Tarifs, Contact, mentions légales</li>
<li><b>Pied de page contextuel :</b> propre à chaque page, vers les autres silos selon le sujet</li>
<li><b>Fil d'Ariane :</b> Accueil › Hub › Page</li></ul></section>
<section class="card"><h2>Anciennes URL encore indexées</h2><table class="t"><tr><th>URL (absentes du crawl, à traiter)</th></tr>{oldl}
<tr><td>+ anciens quartiers de Rezé, Orvault, Bouguenais, Carquefou</td></tr></table></section>
</div>
<section class="card"><h2>Ordre de mise en œuvre</h2><ol>
<li>Pied de page à deux étages (fixe + contextuel)</li><li>Menu du haut : pages hub</li>
<li>Repositionner les hubs Quartiers de Nantes et Communes sur leurs requêtes</li><li>Maillage du corps de page, silo par silo</li>
<li>Silo Urgences : pages filles</li><li>Silo À propos, puis Produits</li></ol>
<p class="muted">3 à 4 semaines de mesure entre chaque étape, avec « serrurier nantes » comme indicateur de référence.</p></section>
</div>"""
    return shell(frm, "Arborescence en silos · Bélénos", body)


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


if os.path.isdir(OUT):  # vide docs/ sans supprimer le dossier (il peut être servi en local)
    for e in os.scandir(OUT):
        shutil.rmtree(e.path) if e.is_dir() else os.remove(e.path)
write(os.path.join(OUT, "assets", "style.css"), CSS)
write(os.path.join(OUT, "assets", "app.js"), JS)
write(os.path.join(OUT, ".nojekyll"), "")
for p in order:
    write(file_for(p), render_page(p))
write(file_for("/arborescence/"), render_tree())

# export de l'arborescence (pour réutilisation)
export = [{k: nodes[p][k] for k in ("path", "silo", "parent", "kind", "todo", "label", "h1", "query", "neighbors", "ctx")}
          | {"niveau": level(p) if (nodes[p]["parent"] or p == "/") else None} for p in order]
write(os.path.join(ROOT, "data", "arborescence.json"), json.dumps(export, ensure_ascii=False, indent=1))
print(f"{len(order)} pages générées ({len(crawl)} existantes, {len(order) - len(crawl)} à créer) + arborescence")
