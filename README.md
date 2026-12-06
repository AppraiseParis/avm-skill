<p align="center"><img src="docs/banniere.png" alt="AVM : pour les agents et mandataires" width="100%"></p>

# AVM

AVM prépare l'avis de valeur d'un appartement ou d'une maison à partir des ventes DVF du quartier, avec le moteur de calcul de l'application Expertisia et des réponses à des questions fermées.

> Avant usage, lisez [l'avertissement](AVERTISSEMENT.md).

## Pour qui

Les agents immobiliers, les mandataires et les agences, pour estimer un bien avant le mandat. L'avis n'est pas une expertise, et il le dit.

## Ce que vous pouvez en faire

- Partir des notes de visite et des pièces dont vous disposez.
- Retrouver les ventes comparables du secteur dans DVF, avec le motif de chaque choix.
- Décrire le bien par des questions fermées (étage, état, DPE, luminosité, bruit, vis-à-vis, vue, exposition, standing, copropriété, extérieurs, stationnement, occupation), dont chaque réponse fixe la plus-value ou la moins-value.
- Obtenir une valeur, une fourchette et un prix de présentation qui tient compte de la marge de négociation du secteur.
- Produire l'avis en PDF ou en Excel aux couleurs de l'agence, avec ses mentions légales, et l'envoyer au vendeur après relecture.

## Installation

Le dépôt est privé : il faut y avoir accès et que `git` sache s'identifier sur GitHub (`gh auth login` puis `gh auth setup-git`).

**Claude Code, ce skill seul.** Dans une session :

```
/plugin marketplace add AppraiseParis/immo-skills
/plugin install avm@immo-skills
```

**Claude Code, les trois skills d'un coup**, copiés dans `~/.claude/skills/` (macOS, Linux) :

```bash
gh api repos/AppraiseParis/immo-skills/contents/installer.sh -H "Accept: application/vnd.github.raw" | bash
```

Sous Windows, dans PowerShell :

```powershell
gh api repos/AppraiseParis/immo-skills/contents/installer.ps1 -H "Accept: application/vnd.github.raw" | Out-String | Invoke-Expression
```

Relancer la même commande met les skills à jour sans toucher à vos fichiers propres (barème, modèle, marque, sources).

**Claude (application web ou de bureau) et ChatGPT.** Ces plateformes n'ont pas d'installation en une commande. Téléchargez `avm.zip` dans la dernière [release](https://github.com/AppraiseParis/avm-skill/releases) (ou produisez-le avec `bash outils/empaqueter.sh`), puis ajoutez-le dans Réglages, Capacités, Skills. ChatGPT lit le même format `SKILL.md` et importe le même `.zip`.

## La famille de skills

| Skill | Pour qui | Ce qu'il fait | Dépôt |
|---|---|---|---|
| Renta | particuliers investisseurs | rentabilité locative, impôt, revente, TRI | [AppraiseParis/renta-skill](https://github.com/AppraiseParis/renta-skill) |
| AVM | agents et mandataires | avis de valeur d'un appartement ou d'une maison | [AppraiseParis/avm-skill](https://github.com/AppraiseParis/avm-skill) |
| Expertisia | experts, notaires et fiscalistes | expertise en valeur vénale, onze types de biens | [AppraiseParis/expertisia-skill](https://github.com/AppraiseParis/expertisia-skill) |

Les trois s'installent d'un coup depuis [AppraiseParis/immo-skills](https://github.com/AppraiseParis/immo-skills).

## Auteur

Anthony Aouate, expert immobilier, cabinet [Appraise Paris](https://www.appraiseparis.com). Pour le joindre, passez par le formulaire de contact du site.

## En détail

Avis de valeur d'un appartement ou d'une maison pour les agents immobiliers, les mandataires et les agences, à faire tourner dans Claude, ChatGPT ou en ligne de commande.

L'agent donne ses notes de visite et les pièces dont il dispose. Le skill pose des questions fermées sur le bien, cherche les ventes comparables dans DVF, calcule avec le moteur de l'application Expertisia et propose une valeur, une fourchette et un prix de présentation qui tient compte de la marge de négociation du secteur. L'avis sort en PDF ou en Excel aux couleurs de l'agence, avec ses mentions légales. On le télécharge ou on l'envoie au vendeur par e-mail, après relecture.

C'est une version simplifiée d'Expertisia, sur le même moteur. Chaque réponse place le curseur de décote ou de surcote à la valeur que propose l'application ; l'agent ne règle pas le pourcentage, l'expert le peut dans Expertisia. Avec les mêmes réponses, l'avis donne la valeur vénale d'Expertisia, arrondie au millier ; il ajoute la fourchette et le prix de présentation. Pas de démembrement, pas de viager. L'avis porte une mention qui précise qu'il ne s'agit pas d'une expertise.

## Le moteur de l'application

`avm/scripts/moteur_app/` est le moteur de l'application Expertisia recopié en Python, à l'identique de celui du skill Expertisia (même code, même version, tendance du marché corrigée en 2.26.1 comprise) : choix des ventes à 1 km sur deux ans, les 12 plus pertinentes avec le quartier IRIS avant la distance ; étage, DPE et localisation dans la comparaison ; grille de décotes avec non-cumul des facteurs corrélés. Le pont (`pont.py`) change les réponses de l'avis en formulaire de l'application. Un test (`tests/test_avm.py`, `TestMoteurApplication`) vérifie que les réponses du dossier d'exemple d'Expertisia donnent, ventes et état figés, la valeur de l'application à l'euro (595 233 €).

Le 10 rue Oberkampf, avec les mêmes réponses, donne 552 981 € dans Expertisia et 553 000 € dans l'AVM le 6 décembre 2026 (fourchette 509 000 à 597 000 €, présentation 570 000 €).

Une réponse hors de la liste est refusée avec les réponses admises, comme tout réglage libre (`decotes`, `ajustements`). Quand il y a moins de trois ventes à 1 km, l'application passe à une autre source que le skill n'a pas : l'avis reprend alors l'ancien calcul du barème YAML et le dit. `"moteur": "skill"` force cet ancien calcul.

## Ce qui est dans le dossier

| Fichier | Rôle |
|---|---|
| `SKILL.md` | le déroulé que suit l'assistant |
| `scripts/moteur_app/` | moteur de l'application Expertisia, partagé avec le skill Expertisia |
| `bareme/bareme.yaml` | marge de négociation par zone et fourchette ; pour l'ancien calcul, coefficients par critère et forfaits |
| `modeles/` | trame de l'avis et identité de l'agence (logo, couleurs, carte T, signataire) |
| `references/` | champs à lire dans les pièces, reproduction d'un modèle d'avis, envoi par e-mail |
| `exemples/avis-exemple.json` | un avis complet pour essayer |

## Personnaliser le rapport

Le PDF reprend par défaut la présentation du rapport que l'application Renta exporte : même page de garde, mêmes polices, mêmes couleurs, mêmes tableaux. Vous n'avez rien à régler pour l'obtenir. Trois fichiers permettent de le mettre à votre image.

### Votre profil, enregistré une fois

Votre nom, vos coordonnées, vos numéros (SIRET, carte professionnelle ou RSAC), votre assurance RCP, vos logos et votre signature vivent dans un seul fichier : `~/.config/immo-skills/marque.yaml`, c'est-à-dire le dossier `.config/immo-skills` de votre dossier personnel. Au premier rapport, le skill vous demande si vous voulez personnaliser vos rapports. Si vous répondez oui, il vous pose les questions et enregistre le profil. Si vous répondez non, il utilise le thème par défaut, ne vous reposera plus la question (il le note dans `~/.config/immo-skills/etat.yaml`) et vous rappelle d'une ligne que vous pouvez personnaliser à tout moment en le demandant. Une fois le profil créé, chaque avis le reprend sans rien redemander, et les trois skills (avm, expertisia, renta) partagent le même profil. Pour le changer, dites-le simplement : « change mon adresse », « voici mon nouveau logo ». Le patron du fichier est `avm/modeles/marque-exemple.yaml` (données fictives).

### Couleurs, logo, police et style

Dans ce même fichier :

- `logo` : l'image de votre logo (PNG ou JPG) ;
- `couleur_principale` et `couleur_secondaire` : vos couleurs, à la place de celles du thème (titres, fonds de tableau) ;
- `police` : le nom d'une police installée sur votre ordinateur ;
- `css` : une feuille de style à vous, appliquée après le thème, pour aller plus loin (marges, tailles, encadrés).

Sans ces lignes, le thème par défaut s'applique tel quel.

### Les rubriques et leur ordre

Le fichier de modèle (`modeles/modele-defaut.yaml`) règle ce que contient le avis : quelles rubriques, dans quel ordre, avec quels intitulés, et les textes qui reviennent à chaque fois (réserves, mentions). Copiez-le sous le nom `modeles/mon-modele.yaml` pour le modifier. Si l'agence a déjà un modèle d'avis de valeur, donnez-en un exemplaire au skill : il en recopie les rubriques, les intitulés et les mentions dans ce fichier.

### Reprendre le style d'un de vos rapports

À venir : vous donnerez au skill un PDF de vos rapports, et il en reprendra la mise en page (couleurs, polices, disposition) dans une feuille de style à votre nom.

### Mise en page du PDF

Par défaut, le PDF reproduit l'avis de valeur de l'application Expertisia : mêmes rubriques dans le même ordre, mêmes titres, mêmes tableaux. Les gabarits Jinja2 sont dans `avm/scripts/immo_commun/gabarits/`, une rubrique par fichier, et chacun cite la fonction de l'application qu'il recopie. Votre marque (`--marque`) remplace le nom de l'application : nom, logo, couleur des titres, police. L'option `--generique` revient à la mise en page du modèle (`--modele`).

### Ce qu'il faut pour le PDF

Le PDF est produit à partir d'une page HTML. Le moteur utilisé est WeasyPrint, installé par `requirements.txt` ; sur Mac, il a besoin de la bibliothèque Pango (`brew install pango`), et sur Linux des paquets Pango habituels. À défaut, le skill se sert de Chrome ou Chromium s'il en trouve un sur l'ordinateur (la variable `IMMO_CHROME` peut indiquer son chemin). Sans aucun des deux, il produit une version plus simple de la mise en page avec reportlab, et le dit. L'option `--html fichier.html` garde aussi la page HTML, qui s'ouvre dans un navigateur.

## Envoi par e-mail

Avec un connecteur de messagerie branché dans Claude, le skill prépare un brouillon et n'envoie qu'après votre accord. En ligne de commande, `immo_commun.envoi` passe par votre serveur SMTP (variables `IMMO_SMTP_*`) et n'envoie rien sans l'option `--confirmer`.

## Ligne de commande et données DVF

Les ventes DVF ne sont jamais téléchargées. Le script interroge l'API de data.gouv.fr et ne demande que les ventes du secteur du bien, année par année. Quand l'environnement d'exécution n'a pas accès à internet (c'est le cas de ChatGPT), l'assistant passe par le serveur MCP public de data.gouv.fr (`https://mcp.data.gouv.fr/mcp`), à ajouter comme connecteur. La marche à suivre est dans `avm/references/dvf.md`.

En ligne de commande, sans assistant :

```bash
cd avm
pip install -r requirements.txt
python scripts/avis.py exemples/avis-exemple.json --sortie sortie/
cd scripts && python -m immo_commun.rapport ../sortie/rapport.json \
    --modele ../modeles/modele-defaut.yaml --marque ../modeles/marque-exemple.yaml --pdf ../sortie/avis.pdf
```

La lecture automatique des pièces en ligne de commande demande une clé d'API, facultative, et le fournisseur de votre choix : voir « Modèle d'IA testé et politique d'usage ». Dans Claude ou ChatGPT, aucune clé n'est nécessaire : le modèle de votre abonnement lit les pièces.

## Choix des comparables

Avec le moteur de l'application, ce sont les ventes de l'application : 1 km, deux ans, les 12 plus pertinentes, le quartier IRIS avant la distance ; une vente se retire ou se réintègre par son identifiant dans `comparables.json`. Ce qui suit vaut pour l'ancien calcul.

Les ventes du quartier se comptent souvent par centaines. Le skill n'en garde que les 8 à 12 ventes les plus semblables au bien :

1. Il écarte celles qui ne se comparent pas : vente de plus de 24 mois, surface hors de ± 15 %,
   écart de plus d'une pièce, vente avec cave ou parking quand le bien n'en a pas, prix au m²
   aberrant. En zone peu dense, les seuils passent à 36 mois et ± 30 %.
2. Il note les autres de 0 à 100 selon la distance, la date, l'écart de surface, les pièces, et
   l'étage quand il est connu (DVF ne le donne pas).
3. Il garde les meilleures notes. S'il en manque, il élargit le rayon, puis l'ancienneté, puis la
   surface, et l'écrit.

Poids et seuils sont dans le barème, sous `selection:`, chacun avec sa justification. Le même
dossier donne toujours la même sélection. L'avis montre les ventes retenues sur une carte numérotée, avec leur score et la raison de leur choix. `comparables.json` garde aussi chaque vente proche écartée et son motif.

L'agent peut écarter ou imposer une vente par son identifiant de mutation :

```json
"comparables_choix": {
  "exclure": {"2025-1382686": "vente entre apparentés, acte consulté"},
  "inclure": {"2026-607766": "même immeuble, même étage"},
  "nombre": [10, 15]
}
```
Le motif est facultatif, mais il figure au dossier s'il est donné.

## Étude de marché

Une note sur la commune ou le quartier (tendance des prix du secteur, délais de vente, niveau de négociation, sur un ton d'agence) peut s'ajouter au rapport, rubrique
« Le marché local ». Chaque chiffre y renvoie à une source nommée, datée, avec son adresse
web. La note n'entre pas dans le calcul et ne donne jamais la valeur du bien.

Dans Claude ou ChatGPT, l'assistant la rédige avec la recherche web de l'hôte et l'écrit dans
`marche.json`, à côté du dossier : `{"texte": "… [1] …", "sources": [{"titre", "url", "date"}]}`.
En ligne de commande, depuis `scripts/` :

```bash
python -m immo_commun.marche --skill avm --commune "Paris 11e" --sortie ../marche.json
```

Les sources à lire d'abord sont dans `marche/sources.yaml` : notaires (nationaux et chambres
régionales de Paris, Lyon, Marseille et Bordeaux), INSEE, Banque de France (taux moyens par durée,
taux d'usure), courtiers, ADIL et observatoires des loyers, logements vacants, permis de construire,
prix des terrains à bâtir, observatoires de l'immobilier d'entreprise, projets urbains, avec pour chacune sa portée (nationale ou liste de
départements), les skills et types de biens concernés, une priorité, une fraîcheur maximale et une
consigne de lecture. L'assistant les lit dans l'ordre et signale ce qu'il a trouvé ailleurs ; la
commande en ligne les transmet au modèle de la même façon (`--insee` pour retenir les sources
locales). Le fichier se modifie à la main ou en le demandant à l'assistant ; un `mes-sources.yaml`
posé à côté est fusionné par-dessus (même nom : remplacée ; `retirer: true` : écartée).
`python -m immo_commun.marche verifier` contrôle le tout.

Sans clé d'API, la commande ne fait rien et affiche la consigne. Une note dont un chiffre n'a pas
de source, ou qui estime le bien, est refusée. Sans `marche.json`, la rubrique est omise.

## Données publiques

Le script interroge aussi, autour du bien, des sources publiques en accès libre, sans clé ni inscription. Elles alimentent la rubrique « Le quartier en données publiques » de l'avis.

| Donnée | Source | Ce qu'en fait le skill |
|---|---|---|
| Taux global de taxe foncière | DGFiP, fiscalité locale (data.gouv.fr) | pour information |
| DPE publié à l'adresse | base des DPE de l'ADEME | prérempli si l'avis n'en donne pas et qu'un seul DPE correspond à la surface |
| Encadrement du niveau des loyers | loyers de référence de la Ville de Paris (opendata.paris.fr) ; ailleurs, référentiel national des loyers de référence (data.gouv.fr, ODbL) | contexte |
| Retrait-gonflement des argiles | BRGM | contexte |
| Bruit des routes et voies ferrées (Lden) | cartes de bruit stratégiques de l'État | contexte |
| Antennes de téléphonie à moins de 500 m | ANFR | contexte |
| Ventes et prix médian de la commune | statistiques DVF (data.gouv.fr) | contexte |
| Population et son évolution | INSEE | contexte |
| Zone tendue (zonage TLV) | décret n° 2025-1267 (data.gouv.fr) | contexte |

Chaque donnée porte sa source, son adresse web, son millésime et sa date de consultation. Un appel qui échoue est écrit « indisponible » avec la raison : le script ne comble pas le trou et continue. En dehors des usages indiqués, ces données n'entrent pas dans le calcul.

Sans réseau, `--hors-ligne` les retire. Pour figer un avis, recopiez `sortie/donnees_publiques.json` sous la clé `donnees_publiques` de l'avis.

L'encadrement couvre les neuf territoires concernés : Paris ; Lyon et Villeurbanne ; Lille, Hellemmes et Lomme ; Bordeaux ; Montpellier ; Plaine Commune ; Est Ensemble ; Grenoble-Alpes Métropole ; Pays basque. À Grenoble même, la carte des deux secteurs n'est pas publiée : le rapport donne le plafond le plus élevé et le signale.

Ne sont pas repris : la qualité de l'air (le service régional demande des identifiants), les indices des Notaires (publiés en PDF, sans interface de données), la délinquance (écartée volontairement) et les annonces immobilières.

## Modèle d'IA testé et politique d'usage

La lecture des pièces a été testée en conditions réelles avec `google/gemini-3.5-flash-lite`,
appelé par une clé OpenRouter, et `google/gemini-3.1-flash-lite` en secours. Pour l'étude de
marché, nous conseillons le même modèle, avec `mistralai/mistral-medium-3.1` en secours. Sonar a
été écarté parce qu'il ne figure pas au catalogue européen d'OpenRouter.

La clé est facultative : dans Claude ou ChatGPT, le modèle de votre abonnement fait ce travail.
En ligne de commande, chacun configure son propre fournisseur, compatible « chat completions ».
Le code n'a aucune valeur par défaut et n'est lié à aucune clé ni à aucun compte de l'auteur :

| Variable | Rôle |
|---|---|
| `IMMO_LLM_API_KEY` | votre clé ; sans elle, rien n'est appelé |
| `IMMO_LLM_URL` | adresse de l'API, obligatoire dès qu'une clé est posée |
| `IMMO_LLM_MODELE` | nom du modèle, obligatoire dès qu'une clé est posée |
| `IMMO_LLM_OPTIONS` | objet JSON ajouté tel quel à la requête (paramètres propres au fournisseur) |
| `IMMO_LLM_OPTIONS_MARCHE` | remplace le précédent pour l'étude de marché seule |

Pour notre propre usage, nous demandons au fournisseur de ne pas collecter les données
(`provider.data_collection = "deny"` : ni entraînement, ni journalisation) et de ne rien conserver
(`provider.zdr = true`), et nous ne choisissons que des modèles du catalogue européen
d'OpenRouter. Nous vous recommandons les mêmes réglages :

```bash
export IMMO_LLM_API_KEY="…"   # votre clé, jamais versionnée
export IMMO_LLM_URL="https://openrouter.ai/api/v1/chat/completions"
export IMMO_LLM_MODELE="google/gemini-3.5-flash-lite"
export IMMO_LLM_OPTIONS='{"provider": {"data_collection": "deny", "zdr": true}}'
# étude de marché : même politique, plus la recherche web
export IMMO_LLM_OPTIONS_MARCHE='{"provider": {"data_collection": "deny", "zdr": true}, "plugins": [{"id": "web"}]}'
```

Nous utilisons l'adresse mondiale d'OpenRouter parce que l'adresse européenne,
`eu.openrouter.ai`, est réservée à son offre Enterprise. Le lieu d'hébergement effectif dépend donc
du fournisseur que le routeur retient pour chaque requête : l'outil ne le garantit pas, et nous
n'affirmons pas que les données restent en Europe.

## Choix techniques et leurs raisons

- Données publiques interrogées en direct à leur source officielle, chacune avec son millésime ; une source muette est écrite « indisponible », jamais remplacée par une valeur par défaut.
- DVF interrogé par l'API publique de data.gouv.fr, sans téléchargement : seules les ventes du secteur du bien sont demandées, et les données sont celles du dernier millésime publié.
- Moteur de calcul déterministe. L'IA lit et met en forme ; elle ne donne jamais de valeur. Le même dossier donne toujours le même résultat.
- Comparables choisis par un score documenté, pas par l'IA : on sait pourquoi chaque vente est retenue ou écartée.
- Chaque information lue porte son document et sa page. Une citation introuvable dans la pièce est marquée « non vérifiée », jamais effacée.
- Même moteur qu'Expertisia et que l'application : un même bien, décrit de la même façon, a la même valeur vénale partout.
- Questions fermées plutôt que pourcentages libres : l'avis reste rapide et constant d'un agent à l'autre.
- Cartes sur la Géoplateforme de l'IGN, sans clé ni inscription : le PDF les embarque et ne dépend plus d'aucun service une fois produit.
- Export PDF et Excel, sans interface graphique : le skill tourne dans un assistant ou en ligne de commande, sans serveur à maintenir.
- Aucun e-mail ne part sans confirmation de l'utilisateur, qui tape lui-même l'adresse.

## Le socle commun

`avm/scripts/immo_commun/` est partagé par les trois skills (Renta, AVM, Expertisia) et recopié à l'identique dans chacun pour qu'ils s'installent seuls. Il contient l'interrogation des ventes DVF, le géocodage, le chargement du barème YAML, la consigne de lecture des pièces, l'export PDF (thèmes `rapport_html.py` et `themes/`, polices sous licence OFL) et Excel et l'envoi par e-mail. Il porte aussi le choix des comparables (`selection.py`) l'étude de marché (`marche.py`) et les données publiques (`donnees.py`). Sa version est dans `immo_commun/VERSION`. Une correction faite ici doit être reportée dans les deux autres dépôts. `avm/scripts/moteur_app/` suit la même règle avec le skill Expertisia.

## Tests

```bash
IMMO_SCRIPTS=avm/scripts python -m unittest discover -s tests
```

Les tests tournent sur des ventes fictives et sans réseau, plus le banc figé du 10 rue Oberkampf (`tests/moteur_app/`). Ils passent aussi à chaque push (GitHub Actions).

## Licence

AGPL-3.0, voir `LICENSE`. Lisez aussi [l'avertissement](AVERTISSEMENT.md) : absence de garantie, responsabilité de l'utilisateur, données personnelles et obligations de la licence.
