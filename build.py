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
add("/serrurier-soir-nantes/", "urgences", "/serrurier-urgence-nantes/", todo=True, label="Le soir, jusqu'à 21 h",
    h1="Serrurier le soir à Nantes, jusqu'à 21 h", query="serrurier soir nantes",
    note="Le site affiche « pas d'intervention de nuit » : la page ne doit viser que le soir (jusqu'à 21 h), "
         "jamais « serrurier nuit ». URL proposée.",
    ctx=["/ouverture-de-porte-claquee-a-nantes/", "/arnaque-serrurier/"])
add("/serrurier-dimanche-nantes/", "urgences", "/serrurier-urgence-nantes/", todo=True, label="Le dimanche, de 18 h à 21 h",
    h1="Serrurier le dimanche à Nantes, de 18 h à 21 h", query="serrurier dimanche nantes",
    note="Horaires affichés sur le site : dimanche 18 h à 21 h, samedi fermé. Ne pas promettre les jours fériés "
         "sans confirmation. URL proposée.",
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
PHONE = "02 40 43 24 14"

PHOTOS = {
    "/": "hero-cylindre", "/ouverture-de-porte-nantes/": "porte-blindee",
    "/ouverture-de-porte-claquee-a-nantes/": "porte-claquee", "/ouvrir-une-porte-claquee/": "porte-claquee",
    "/ouverture-fine-nantes/": "atelier", "/ouverture-par-destruction-de-la-serrure-et-ou-cylindre/": "destruction",
    "/ouverture-changement-cylindre-boite-aux-lettres/": "boite-aux-lettres", "/changement-de-cremone/": "cremone",
    "/changement-de-serrure-a-nantes/": "serrure-bloquee", "/reparation-serrures-toutes-marques-fichet-kaba-bricard-vachette-serrurier-expert/": "reze",
    "/changement-de-cylindre/": "saint-herblain", "/les-differents-types-de-cylindre/": "hero-cylindre",
    "/serrure-multipoints/": "decre", "/serrure-fichet-remplacement-cylindre/": "guisthau",
    "/cambriolage-nantes/": "carquefou", "/securiser-son-domicile-nantes/": "guisthau",
    "/serrurier-urgence-nantes/": "nantes-sud", "/prestations/": "serrure-bloquee",
    "/serrurier-quartiers-nantes/": "decre", "/serrurier-communes-nantes/": "la-chapelle",
    "/perte-de-cles/": "saint-herblain", "/double-de-cle-nantes/": "hero-cylindre", "/cle-cassee-nantes/": "chantenay",
    "/serrurier-professionnels-nantes/": "boite-aux-lettres", "/serrurier-syndic-copropriete-nantes/": "boite-aux-lettres",
    "/ouverture-sur-requisition/": "destruction", "/tarif-serrurier-nantes/": "porte-claquee",
    "/serrurier-chantenay-sainte-anne-a-nantes/": "chantenay", "/serrurier-centre-ville-decre-cathedrale-nantes/": "decre",
    "/serrurier-centre-ville-guisthau-nantes/": "guisthau", "/serrurier-nantes-erdre/": "nantes-erdre",
    "/serrurier-nantes-sud/": "nantes-sud", "/serrurier-saint-herblain/": "saint-herblain",
    "/serrurier-carquefou/": "carquefou", "/serrurier-la-chapelle-sur-erdre/": "la-chapelle", "/serrurier-reze/": "reze",
}
CAPTIONS = {
    "chantenay": "Chantenay, septembre 2026 : ouverture et remplacement après cambriolage",
    "saint-herblain": "Saint-Herblain, mai 2025 : cylindre A2P remplacé",
    "carquefou": "Carquefou, août 2021 : serrure forcée remplacée après cambriolage",
    "la-chapelle": "La Chapelle-sur-Erdre, octobre 2024 : serrure de garage remplacée",
    "nantes-erdre": "Nantes Erdre, septembre 2026 : crémone et cylindre remplacés",
    "guisthau": "Guist'hau, août 2023 : porte resécurisée après tentative de cambriolage",
    "decre": "Decré-Cathédrale, janvier 2026 : nouvel ensemble de porte blindée",
    "nantes-sud": "Nantes Sud, septembre 2021 : porte d'appartement rouverte après cambriolage",
    "reze": "Rezé, mai 2021 : cylindres changés sur une serrure Kaba",
}
PLACE_PHOTOS = {"chantenay": "/serrurier-chantenay-sainte-anne-a-nantes/", "saint-herblain": "/serrurier-saint-herblain/",
                "carquefou": "/serrurier-carquefou/", "la-chapelle": "/serrurier-la-chapelle-sur-erdre/",
                "nantes-erdre": "/serrurier-nantes-erdre/", "guisthau": "/serrurier-centre-ville-guisthau-nantes/",
                "decre": "/serrurier-centre-ville-decre-cathedrale-nantes/", "nantes-sud": "/serrurier-nantes-sud/",
                "reze": "/serrurier-reze/"}
FALLBACK = {"quartiers": ["decre", "guisthau", "chantenay", "nantes-erdre", "nantes-sud"],
            "communes": ["la-chapelle", "carquefou", "saint-herblain", "reze"],
            "urgences": ["porte-claquee", "nantes-sud"], "services": ["serrure-bloquee", "porte-blindee"],
            "apropos": ["atelier"], "produits": ["hero-cylindre"], "hors": ["atelier"], "nantes": ["hero-cylindre"]}
PRICES = {"/ouverture-de-porte-nantes/": 96, "/ouverture-de-porte-claquee-a-nantes/": 96,
          "/ouverture-par-destruction-de-la-serrure-et-ou-cylindre/": 125,
          "/ouverture-changement-cylindre-boite-aux-lettres/": 96, "/changement-de-cremone/": 180,
          "/changement-de-cylindre/": 160}
SECTION_TITLES = {"Quartiers voisins": "Les quartiers voisins", "Communes voisines": "Les communes voisines",
                  "Pages sœurs": "Dans la même rubrique", "Autres familles": "Mes autres interventions",
                  "Pages filles": "Le détail de mes interventions", "Les 23 communes": "Mes communes d'intervention",
                  "Les 20 quartiers": "Mes quartiers d'intervention", "Têtes de silo": "Où et quand j'interviens",
                  "Services principaux": "Mes interventions", "Page parente": "Pour aller plus loin"}


def photo(p):
    if p in PHOTOS:
        return PHOTOS[p]
    fb = FALLBACK[nodes[p]["silo"]]
    return fb[sum(map(ord, p)) % len(fb)]


def esc(s):
    return html.escape(str(s or ""), quote=True)


def file_for(p):
    return os.path.join(OUT, *[x for x in p.split("/") if x], "index.html")


def rel(frm, to):
    depth = len([x for x in frm.split("/") if x])
    return ("../" * depth + to.lstrip("/")) or "./"


def link(frm, to, cls=""):
    n = nodes[to]
    c = f"silo-{n['silo']}" + (" todo" if n["todo"] else "") + (f" {cls}" if cls else "")
    return f'<a class="{c}" href="{rel(frm, to)}">{esc(n["label"])}</a>'


def h1_html(h1):
    """Met en orange le lieu de la première partie du H1, comme sur le site (« Serrurier à <b>Nantes</b> »)."""
    head, sep, tail = h1.partition(" : ")
    for kw in (" à ", " au ", " aux "):
        i = head.rfind(kw)
        if i != -1:
            place, comma, rest = head[i + len(kw):].partition(", ")
            return (esc(head[:i + len(kw)]) + f'<span class="hl">{esc(place)}</span>' + esc(comma + rest + sep + tail))
    return esc(h1)


def card(frm, to, big=True):
    n = nodes[to]
    img = rel(frm, f"/assets/img/{photo(to)}.jpg")
    price = PRICES.get(to)
    pr = f'<p class="price">À partir de <b>{price} € TTC</b></p>' if price else ""
    sub = esc(crawl[to]["meta"][:150] + ("…" if len(crawl[to]["meta"]) > 150 else "")) if to in crawl and crawl[to].get("meta") else \
        ("Page proposée, à créer seulement si elle correspond à une intervention réelle." if n["todo"] else "")
    cls = "card" + (" todo" if n["todo"] else "")
    return (f'<a class="{cls}" href="{rel(frm, to)}"><span class="ph-img" style="background-image:url({img})"></span>'
            f'<span class="cb"><span class="ct">{esc(n["label"])}</span><span class="cs">{sub}</span>{pr}'
            f'<span class="more">En savoir plus →</span></span></a>')


def chips(frm, xs):
    return '<ul class="chips">' + "".join(f"<li>{link(frm, x)}</li>" for x in xs) + "</ul>"


CSS = open(os.path.join(ROOT, "src", "style.css"), encoding="utf-8").read()
JS = open(os.path.join(ROOT, "src", "app.js"), encoding="utf-8").read()

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&display=swap" rel="stylesheet">')


def shell(frm, title, body, active=None, seo_panel=""):
    menu = "".join(f'<li>{link(frm, p, "on" if active == p else "")}</li>' for p, _ in MENU)
    fixed = " · ".join(link(frm, x) for x, _ in FOOT_FIXED[:4])
    legal = " · ".join(link(frm, x) for x, _ in FOOT_FIXED[4:])
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="robots" content="noindex,nofollow">{FONTS}
<link rel="stylesheet" href="{rel(frm, '/assets/style.css')}"></head>
<body>
<header class="hd" data-zone="Menu du haut : liens entre silos, vers les pages hub"><div class="wrap hd-in">
<a class="logo" href="{rel(frm, '/')}">BÉLÉNOS<small>Serrurier à Nantes depuis 2007</small></a>
<nav aria-label="Menu principal"><ul class="menu">{menu}</ul></nav>
<a class="btn btn-or btn-sm" href="tel:+33240432414">☎ Téléphone</a></div></header>
{body}
<footer class="ft" data-zone="Pied de page fixe : identique sur toutes les pages"><div class="wrap">
<div class="ft-cols">
<div><h4>Serrurier Nantes Bélénos</h4><p>1 rue du Benelux<br>44300 Nantes<br><b>{PHONE}</b></p>
<p class="small">Lundi au vendredi 7 h à 21 h<br>Dimanche 18 h à 21 h<br>Samedi fermé, pas d'intervention de nuit</p></div>
<div><h4>Bélénos</h4><p class="ft-links">{fixed}</p></div>
</div>
<p class="ft-legal">Serrurier à Nantes depuis 2007 · Formé chez Madelin SA, niveaux 1 à 3 · Serrures certifiées A2P · Assurance RC professionnelle et décennale<br>{legal}</p>
</div></footer>
<div class="mock" role="group" aria-label="Outils de la maquette"><span>Maquette</span>
<a href="{rel(frm, '/arborescence/')}">Arborescence</a>
<label><input type="checkbox" id="seo-toggle"> Vue SEO</label></div>
{seo_panel}
<script src="{rel(frm, '/assets/app.js')}"></script></body></html>"""


CHECKS = ["J'arrive en moins de 30 minutes, à Nantes et dans l'agglomération",
          "Prix annoncé = prix payé : dépannage à partir de 96 € TTC, devis gratuit par téléphone ou sur photos",
          "Du lundi au vendredi de 7 h à 21 h, le dimanche de 18 h à 21 h"]


def seo_panel(p):
    n = nodes[p]
    s = SILOS[n["silo"]]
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
    t = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in rows)
    return f'<aside class="seo-panel" aria-label="Annotations SEO"><h2>Annotations SEO</h2><table>{t}</table></aside>'


def render_page(p):
    n = nodes[p]
    crumbs = ""
    if n["parent"]:
        crumbs = " › ".join((link(p, c) if c != p else f"<span>{esc(nodes[c]['label'])}</span>") for c in chain(p))
        crumbs = f'<nav class="crumbs" aria-label="Fil d’Ariane" data-zone="Fil d’Ariane">{crumbs}</nav>'
    sub = crawl.get(p, {}).get("meta") or ("Page proposée dans la nouvelle architecture." if n["todo"] else "")
    img = rel(p, f"/assets/img/{photo(p)}.jpg")
    todo = (f'<p class="todo-banner">Page proposée : elle n’existe pas encore. À créer seulement si elle correspond '
            f'à une intervention réelle et à une demande visible.</p>') if n["todo"] else ""
    checks = "".join(f"<li>{esc(c)}</li>" for c in CHECKS)
    hero = f"""<section class="hero"><div class="wrap hero-in"><div class="hero-txt">
{crumbs}<span class="open"><i></i>Ouvert : intervention en moins de 30 minutes</span>
<h1>{h1_html(n['h1'])}</h1><p class="lead">{esc(sub)}</p>{todo}
<ul class="checks">{checks}</ul>
<p class="hero-btns"><a class="btn btn-or" href="tel:+33240432414">☎ Appeler le {PHONE}</a>
<a class="btn btn-ghost" href="{rel(p, '/contact/')}">Envoyer des photos</a></p></div>
<div class="hero-img" style="background-image:url({img})"><span class="g-badge"><b>✔ Noté 5/5 sur Google</b>
<span class="stars">★★★★★</span> Plus de 230 avis clients</span></div></div></section>
<div class="trust"><div class="wrap trust-in"><span><b class="g">G</b> <span class="stars">★★★★★</span> Sur plus de 230 avis 5/5</span>
<span>Par téléphone <b>{PHONE}</b></span><span>Par photos <b>Devis gratuit</b></span></div></div>"""

    # corps de page : même silo
    sections = []
    for g, xs in body_links(p):
        title = SECTION_TITLES.get(g, g)
        if g.startswith("Tarifs"):
            sections.append(f'<p class="tarif-link">Le prix de chaque intervention est affiché : {link(p, xs[0])} →</p>')
            continue
        many = len(xs) > 8 or n["silo"] in ("quartiers", "communes") and g != "Page parente"
        if g == "Page parente":
            sections.append(f'<p class="parent-link">← Retour : {link(p, xs[0])}</p>')
        elif many:
            sections.append(f'<div class="zone-box"><h3>📍 {esc(title)}</h3>{chips(p, xs)}</div>')
        else:
            sections.append(f'<h3 class="sec-h">{esc(title)}</h3><div class="cards">' + "".join(card(p, x) for x in xs) + "</div>")
    ph = photo(p)
    recent = ""
    if ph in CAPTIONS and PLACE_PHOTOS.get(ph) == p:
        recent = (f'<figure class="recent"><img src="{img}" alt=""><figcaption>Intervention récente : {esc(CAPTIONS[ph])}</figcaption></figure>')
    body_sec = (f'<section class="silo-body" data-zone="Corps de page : uniquement des liens du même silo"><div class="wrap">'
                f'{recent}{"".join(sections) or "<p>Page hors silo : elle n’est liée que depuis le pied de page fixe.</p>"}</div></section>')

    steps = """<section class="steps"><div class="wrap narrow"><h2>Comment se passe un dépannage avec moi</h2><ol>
<li><b>L'appel.</b> Vous m'expliquez ce qui arrive à votre porte ; une photo suffit souvent.</li>
<li><b>Le tarif.</b> Je vous annonce le tarif avant de partir ; le devis est gratuit.</li>
<li><b>Le déplacement.</b> J'arrive généralement en moins de 30 minutes.</li>
<li><b>L'intervention.</b> Ouverture fine en première intention, sans casse quand c'est possible.</li>
<li><b>La facture.</b> Détaillée, avec les pièces posées, utile pour votre assurance.</li></ol></div></section>"""

    ctx = [x for x in n["ctx"] if x in nodes]
    ctx_html = (f'<section class="ctx" data-zone="Pied de page contextuel : liens vers d’autres silos, liés au sujet">'
                f'<div class="wrap"><h2>À lire aussi</h2><div class="cards cards-sm">'
                + "".join(card(p, x) for x in ctx) + "</div></div></section>") if ctx else ""
    menu_active = next((m for m, _ in MENU if m in chain(p)), None)
    return shell(p, n["title"] or n["h1"], hero + body_sec + steps + ctx_html, menu_active, seo_panel(p))


def tree_html(p, frm="/arborescence/"):
    n = nodes[p]
    cls = f"node k-{n['kind']}" + (" todo" if n["todo"] else "")
    kids = "".join(f"<li>{tree_html(c, frm)}</li>" for c in n["children"])
    meta = "" if n["todo"] else f'<span class="m">{n["inlinks"]} liens aujourd’hui</span>'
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
        if not nodes[p]["todo"]:
            counts[nodes[p]["silo"]] = counts.get(nodes[p]["silo"], 0) + 1
    todo_n = sum(1 for p in order if nodes[p]["todo"])
    stat = "".join(f'<li><b style="color:{SILOS[k]["color"]}">{v}</b> {esc(SILOS[k]["label"])}</li>' for k, v in counts.items())
    old = ["/conseils-serrurier/", "/contact-belenos/", "/serrurier-centre-ville-champ-de-mars-a-nantes/", "/serrurier-beautour-a-vertou/"]
    oldl = "".join(f"<tr><td><code>{u}</code></td></tr>" for u in old)
    body = f"""<section class="hero hero-tree"><div class="wrap"><span class="open"><i></i>Nouvelle architecture du site</span>
<h1>L’arborescence de <span class="hl">belenos.services</span></h1>
<p class="lead">{len(crawl)} pages existantes et {todo_n} pages proposées, rangées en silos. Les adresses des pages ne changent pas : seuls les liens entre elles bougent.
Cliquez sur une case pour voir la page telle qu’elle serait organisée.</p>
<ul class="legend"><li><span class="lg-hub"></span>Page hub (tête de silo)</li><li><span class="lg-fam"></span>Tête de famille</li>
<li><span class="lg-page"></span>Page fille</li><li><span class="lg-todo"></span>À créer seulement si réalité</li></ul></div></section>
<div class="wrap tree-page">
<div class="root-node"><a class="node k-home silo-nantes" href="{rel(frm, '/')}">Accueil = Nantes<span class="m">« serrurier nantes »</span></a></div>
<div class="cols">{''.join(cols)}</div>
<div class="grid2">
<section class="box"><h2>Pages par silo</h2><ul class="stats">{stat}</ul></section>
<section class="box"><h2>Hors silo : pied de page fixe</h2><ul class="chips">{hors}</ul></section>
<section class="box"><h2>Navigation entre silos</h2><ul class="plain">
<li><b>Menu du haut :</b> Urgences, Communes, Services, À propos</li>
<li><b>Pied de page fixe :</b> À propos, Tarifs, Contact, mentions légales</li>
<li><b>Pied de page contextuel (« À lire aussi ») :</b> propre à chaque page, vers les autres silos selon le sujet</li>
<li><b>Fil d’Ariane :</b> Accueil › Hub › Page</li></ul></section>
<section class="box"><h2>Anciennes URL encore indexées</h2><table class="t"><tr><th>URL (absentes du crawl, à traiter)</th></tr>{oldl}
<tr><td>+ anciens quartiers de Rezé, Orvault, Bouguenais, Carquefou</td></tr></table></section>
</div>
<section class="box"><h2>Ordre de mise en œuvre</h2><ol>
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
shutil.copytree(os.path.join(ROOT, "src", "img"), os.path.join(OUT, "assets", "img"))
for p in order:
    write(file_for(p), render_page(p))
write(file_for("/arborescence/"), render_tree())

# export de l'arborescence (pour réutilisation)
export = [{k: nodes[p][k] for k in ("path", "silo", "parent", "kind", "todo", "label", "h1", "query", "neighbors", "ctx")}
          | {"niveau": level(p) if (nodes[p]["parent"] or p == "/") else None} for p in order]
write(os.path.join(ROOT, "data", "arborescence.json"), json.dumps(export, ensure_ascii=False, indent=1))
print(f"{len(order)} pages générées ({len(crawl)} existantes, {len(order) - len(crawl)} à créer) + arborescence")
