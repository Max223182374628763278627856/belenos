# Bélénos : maquette de l'architecture en silos

Maquette cliquable, à la charte graphique du site, de la restructuration du maillage interne de belenos.services.

- **Arborescence :** `docs/arborescence/index.html`
- **Site maquette :** `docs/index.html` (accueil), puis chaque page à son URL réelle (`/serrurier-reze/`, `/prestations/`…)

## Ce que montre chaque page

- **Menu du haut :** les pages hub (Urgences, Communes, Services, À propos).
- **Fil d'Ariane :** Accueil › Hub › Page.
- **Corps de page :** uniquement les liens du même silo (parent, pages sœurs ou voisines, pages filles). Les pages services lient les Tarifs.
- **Pied de page contextuel :** liens vers d'autres silos, en lien avec le sujet de la page.
- **Pied de page fixe :** À propos, Tarifs, Contact, pages légales.
- **Vue SEO** (bouton en bas à gauche, ou `?seo=1` dans l'URL) : zones de maillage encadrées et panneau d'annotations avec silo, rôle, URL, requête visée, données du crawl, notes.
- **Pointillés :** pages à créer seulement si elles correspondent à une réalité (intervention réelle et demande visible).

## Silos

| Silo | Tête de silo | Contenu |
|---|---|---|
| Nantes | Accueil `/` | Sommet de tous les silos |
| Quartiers de Nantes | `/serrurier-quartiers-nantes/` | 20 quartiers |
| Urgences | `/serrurier-urgence-nantes/` | Après cambriolage ; soir (jusqu'à 21 h) et dimanche (18 h à 21 h) à créer |
| Communes | `/serrurier-communes-nantes/` | 23 communes ; Beautour (Vertou) à valider |
| Services | `/prestations/` | 5 familles (Ouverture, Serrures, Clés, Sécurisation, Professionnels) + Tarifs |
| À propos | `/a-propos/` (à créer) | Avis, garanties (à créer), Madelin, arnaques, assurance, presse, partenaires, actualités |
| Produits | `/produits/` (à créer) | À définir |

Les URL existantes ne changent pas : seuls les liens bougent.

## Régénérer

```
python build.py
```

Source : `data/crawl.json` (export Screaming Frog du 26/11/2026, 87 pages HTML). La structure est définie dans `build.py` ; `data/arborescence.json` en est l'export.
