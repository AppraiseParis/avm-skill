<p align="center"><img src="docs/banniere.png" alt="AVM : pour les agents et mandataires" width="100%"></p>

# AVM

AVM prépare l'avis de valeur d'un appartement ou d'une maison à partir des ventes DVF du quartier, avec le moteur de calcul de l'application Expertisia et des réponses à des questions fermées.

> Avant usage, lisez [l'avertissement](AVERTISSEMENT.md).

## Pour qui

Les agents immobiliers, les mandataires et les agences, pour estimer un bien avant le mandat. L'avis n'est pas une expertise, et il le dit.

## Le rapport en images

Avis de valeur d'un deux-pièces fictif à Paris 11e, calculé sur de vraies ventes DVF. Cliquez pour agrandir.

<table>
<tr>
<td width="33%" valign="top"><a href="docs/captures/valeur.png"><img src="docs/captures/valeur.png" alt="Conclusion de l'avis : valeur estimée, prix au m² et fourchette"></a></td>
<td width="33%" valign="top"><a href="docs/captures/carte-ventes.jpg"><img src="docs/captures/carte-ventes.jpg" alt="Carte Plan IGN des ventes retenues autour du bien"></a></td>
<td width="33%" valign="top"><a href="docs/captures/fiabilite.png"><img src="docs/captures/fiabilite.png" alt="Score de fiabilité détaillé et identification du bien"></a></td>
</tr>
<tr>
<td valign="top"><b>La valeur</b>, en chiffres et en lettres, avec le prix au m² et la fourchette de ± 8 %.</td>
<td valign="top"><b>La carte des ventes retenues</b>, fournie à côté du PDF. En rouge, le bien.</td>
<td valign="top"><b>Le score de fiabilité</b>, point par point, et la fiche du bien.</td>
</tr>
</table>


## Ce que fait le skill

**Les biens.** Appartements et maisons. Studio, duplex, triplex, loft et souplex comptent comme appartements (loft et souplex sont marqués atypiques), pavillon et villa comme maisons. Tout autre type est refusé avec le message « type non couvert par cette version » ; il relève du skill Expertisia. L'avis porte sur la pleine propriété : ni démembrement, ni viager.

**Le calcul.** C'est le moteur de l'application Expertisia 2.28.7, recopié en Python dans `avm/scripts/moteur_app/`, le même que celui du skill Expertisia. Avec les mêmes réponses, l'avis donne la même valeur que l'application, à l'euro. Il n'y a pas d'autre calcul dans le skill.

**Les méthodes et leur pondération.** La comparaison directe est la méthode principale. Pour un appartement, la pondération suit l'occupation, comme dans l'application : libre, comparaison seule ; loué au marché, 60 % comparaison et 40 % capitalisation ; loué sous le marché (loyer sous 90 % du marché), 50/50 ; loué très sous le marché (sous 75 %), 40/60. Pour une maison libre, comparaison seule, le coût de remplacement servant de contrôle quand il y a moins de trois ventes. Un écart de plus de 20 % entre deux méthodes est signalé.

**Les critères et les curseurs.** L'agent répond à des questions fermées : étage, ascenseur, état, DPE, luminosité, bruit, vis-à-vis, vue, exposition, côté rue ou cour, standing, parties communes, qualité de la rue, adresse recherchée, hauteur sous plafond, copropriété en difficulté, gros travaux votés, extérieurs, cave, parking, piscine, terrain, année de construction, travaux chiffrés, occupation. Chaque réponse place le curseur de la grille de l'application à sa valeur pré-remplie. La grille est celle de l'application : commercialité (étage, bruit, vis-à-vis, luminosité, vue, plan, standing, exposition, typologie, localisation), coûts objectivables (état du bien, état de l'immeuble, DPE, copropriété), droit et risque (occupation, risque juridique, risques techniques, liquidité). Les facteurs corrélés ne se cumulent pas en entier, et la commercialité est bornée à −45 % et +30 %. L'environnement sonore est déduit des nuisances relevées autour de l'adresse. L'agent ne règle aucun pourcentage : le réglage fin est celui de l'expert, dans Expertisia.

**Le choix des comparables.** Ceux de l'application : ventes à 1 km sur deux ans, surface de 55 à 145 % de celle du bien, puis les 12 plus pertinentes, le quartier IRIS passant avant la distance. Dans Paris, les ventes viennent des fichiers DVF publics du carré de 1 km ; ailleurs, de l'API DVF du Cerema, avec des rayons croissants (1, 2 puis 5 km, puis la commune) jusqu'à trouver assez de ventes. L'agent peut écarter ou réintégrer une vente par son identifiant. Avec moins de trois ventes, le moteur passe à la médiane DVF de la commune, comme l'application ; sans aucune donnée de prix, le calcul s'arrête et le dit.

**Le résultat.** Une valeur, une fourchette de ± 8 % (± 15 % pour un bien atypique), le prix au m², un indice de fiabilité sur 100 et un prix de présentation. Ce prix ajoute à la valeur la marge de négociation de l'application selon la tension du marché : 3,2 % en marché tendu, 5,4 % en marché moyen, 8 % en marché détendu.

**Les données publiques.** Autour du bien : taxe foncière, DPE publié à l'adresse (prérempli s'il manque), encadrement des loyers, argiles, bruit des routes et voies ferrées, antennes, ventes de la commune, population et son âge (dynamique démographique), zone tendue. Chaque donnée porte sa source et sa date ; un service muet est écrit « indisponible ».

**La lecture des pièces.** Annonce, DPE, titre, plans, notes de visite : l'assistant relève les champs de `avm/references/fiche-lecture.yaml`, chacun avec son document, sa page et sa citation. Il ne propose jamais de prix.

**L'étude de marché.** Si l'assistant a une recherche web, une note sur le marché local (tendance, délais de vente, négociation) s'ajoute à l'avis. Chaque chiffre renvoie à une source nommée et datée. La note n'entre pas dans le calcul.

**La note de secteur renta.immo.** Facultative : avec `"note_secteur": true` dans l'avis, une rubrique reprend les critères de secteur de la notation de renta.immo (évolution de la population, âge, chômage, logements sociaux, logements vacants), calculés sur le recensement de l'INSEE. L'agent l'affiche ou non, et peut la donner à l'étude de marché (`--note-secteur sortie/donnees_publiques.json`). Elle n'entre pas dans le calcul.

**Le rapport.** Un PDF au format de l'avis de valeur exporté par l'application Expertisia, et un fichier Excel. La carte des ventes retenues, sur le Plan IGN, est fournie à part, en image.

**Le profil et la personnalisation.** Nom, coordonnées, numéros, assurance, logo, couleurs et signataire de l'agence, enregistrés une fois et repris à chaque avis. Un modèle d'avis de l'agence peut servir de trame (rubriques, intitulés, mentions).

**L'envoi.** Par e-mail au vendeur, depuis un connecteur de messagerie ou votre serveur SMTP, seulement après votre accord.

## Mode d'emploi

### 1. Installer le skill

**Comme plugin**, pour rester à jour sans réinstaller. À faire une seule fois :

- **Claude (web, bureau, Cowork)** : ouvrez [la page des plugins](https://claude.ai/customize/plugins), Add, Add marketplace, saisissez `AppraiseParis/immo-skills`, puis ajoutez avm. Activez « Sync automatically » si l'option vous est proposée ; sinon, « Check for updates » récupère la dernière version.
- **Claude Code** : les deux commandes ci-dessous, puis `/plugin`, onglet Marketplaces, immo-skills, et activez la mise à jour automatique (elle est coupée par défaut).

```
/plugin marketplace add AppraiseParis/immo-skills
/plugin install avm@immo-skills
```

**En une ligne de commande** (macOS, Linux). Si Claude Code est présent, elle installe le plugin et active sa mise à jour automatique ; sinon, elle copie le skill dans `~/.claude/skills/` :

```bash
curl -fsSL https://raw.githubusercontent.com/AppraiseParis/immo-skills/main/installer.sh | bash -s -- avm
```

Sans `-s -- avm`, la commande installe les trois skills (renta, avm, expertisia). Sous Windows, dans PowerShell :

```powershell
$env:IMMO_SKILLS="avm"; irm https://raw.githubusercontent.com/AppraiseParis/immo-skills/main/installer.ps1 | iex
```

Aucun compte GitHub n'est nécessaire. Un skill copié se met à jour en relançant la commande. Gardez une seule méthode par ordinateur, pour ne pas avoir le skill en double.

**Par le zip, pour ChatGPT** (ou Claude sans plugin) : le zip ne se met pas à jour seul, il faut réimporter chaque version. Téléchargez `avm.zip` dans la dernière [release](https://github.com/AppraiseParis/avm-skill/releases), ou produisez-le avec `bash outils/empaqueter.sh`, puis ajoutez-le dans Réglages, Capacités, Skills. ChatGPT lit le même format et importe le même `.zip`. ChatGPT n'a pas d'accès à internet pour les scripts : ajoutez-y le connecteur public de data.gouv.fr (`https://mcp.data.gouv.fr/mcp`) pour les ventes DVF (voir `avm/references/dvf.md`).

### 2. Faire une première demande

Écrivez simplement ce que vous voulez, avec ce que vous savez du bien. Par exemple :

> Prépare un avis de valeur pour un 3 pièces de 62 m² au 10 rue Oberkampf à Paris 11e, 4e étage sur 6 avec ascenseur, bon état, DPE D, balcon de 4 m², vendu libre. Le vendeur est M. et Mme Exemple.

Vous pouvez joindre l'annonce, le DPE, des plans, des photos ou vos notes de visite : l'assistant y relève ce qu'il faut, avec la page et la citation.

### 3. Répondre aux questions

L'assistant pose en une fois les questions fermées qui manquent, chacune avec ses réponses possibles. Par exemple : luminosité (faible, moyenne, bonne, excellente), bruit (calme, modéré, fort), vis-à-vis (aucun, modéré, fort), vue (standard, dégagée, exceptionnelle), exposition (nord, est, sud, traversant), état (neuf, très bon, bon, moyen, à rénover, rénovation lourde). Il demande aussi vos points forts et points d'attention, et le nom du vendeur. Une réponse hors de la liste est refusée, avec les réponses admises.

### 4. Lire le résultat et ajuster

L'assistant rend compte en trois lignes : valeur et fourchette, prix de présentation, nombre de ventes retenues. Il vous montre les ventes, avec leur note et leur carte. Pour changer le résultat, changez une réponse (« la luminosité est bonne, pas moyenne ») ou écartez une vente pour un motif factuel ; il relance le calcul. Il rédige ensuite le commentaire de l'agence et vous le fait valider.

### 5. Accepter ou non la personnalisation

Au premier avis, l'assistant vous demande si vous voulez personnaliser vos rapports. Si vous répondez oui, il vous demande le nom de l'agence, l'adresse, le téléphone, l'e-mail, le site, le SIRET, la carte professionnelle, l'assurance RCP, le logo, les couleurs et le signataire (tout est facultatif sauf le nom), et enregistre le profil dans `~/.config/immo-skills/marque.yaml`. Si vous répondez non, l'avis sort au thème par défaut et la question n'est plus reposée. Le profil sert aux trois skills.

### 6. Récupérer le PDF ou l'Excel

L'assistant produit `avis-de-valeur.pdf` et, si vous le demandez, `avis-de-valeur.xlsx`, et vous propose de les télécharger.

### 7. Envoyer l'avis

Demandez l'envoi au vendeur. L'assistant prépare un brouillon (destinataire que vous tapez, objet, message court), vous le montre, et n'envoie qu'après votre accord. En ligne de commande, l'envoi passe par votre serveur SMTP et ne part qu'avec l'option `--confirmer`.

### 8. Modifier le profil ou le modèle

Dites ce qui change : « change mon adresse », « voici mon nouveau logo », « mets le montant de la garantie ». Seul le champ concerné est modifié. Pour changer les rubriques, leur ordre ou les mentions, donnez un de vos avis de valeur à l'assistant : il en recopie la trame dans `~/.config/immo-skills/mon-modele-avm.yaml`. Il n'y a pas de barème à modifier : les critères et leurs effets sont ceux de l'application.

## La famille de skills

| Skill | Pour qui | Ce qu'il fait | Dépôt |
|---|---|---|---|
| Renta | particuliers investisseurs | rentabilité locative, impôt, revente, TRI | [AppraiseParis/renta-skill](https://github.com/AppraiseParis/renta-skill) |
| AVM | agents et mandataires | avis de valeur d'un appartement ou d'une maison | [AppraiseParis/avm-skill](https://github.com/AppraiseParis/avm-skill) |
| Expertisia | experts, notaires et fiscalistes | expertise en valeur vénale, onze types de biens | [AppraiseParis/expertisia-skill](https://github.com/AppraiseParis/expertisia-skill) |

Les trois s'installent d'un coup depuis [AppraiseParis/immo-skills](https://github.com/AppraiseParis/immo-skills).

## Ce que fait chaque skill

| | Renta | AVM | Expertisia |
|---|---|---|---|
| Pour qui | particuliers investisseurs | agents et mandataires | experts, notaires, fiscalistes |
| Question posée | l'investissement locatif est-il rentable ? | à quel prix mettre le bien en vente ? | quelle est la valeur vénale, défendable ? |
| Biens | appartement, maison, immeuble, commerce, bureaux | appartement, maison | onze types : logement, immeuble, terrain, commerce, bureaux, hôtel, exploitation, exception, rural, viager |
| Calcul | rentabilité, crédit, fiscalité (4 régimes), revente, TRI, notation sur 100 | moteur de l'application Expertisia, réglages par questions fermées | moteur de l'application Expertisia, curseurs réglés par l'expert |
| Méthodes de valeur | prix comparé aux ventes DVF du quartier | comparaison, capitalisation si loué | toutes celles de la Charte de l'expertise, pondérées |
| Résultat | cash-flow, rendements, DSCR, scénarios, note | valeur, fourchette ± 8 %, prix de présentation, fiabilité | valeur vénale, fourchette, décotes justifiées, réserves |
| Données publiques | taxe foncière, zone tendue, encadrement, loyers, DPE, vacance, population et dynamique démographique, logements et emploi, ventes, IRL | taxe foncière, DPE, argiles, bruit, antennes, ventes, population et dynamique démographique, logements et emploi, zone tendue, encadrement | les mêmes, plus PLU, risques, IRL |
| Âge de la population | note : malus si plus de seniors que de jeunes | ligne de contexte | ligne de contexte |
| Logements, emploi, revenus (INSEE) | note : chômage réel, malus si chômage ou vacance élevés | ligne de contexte | ligne de contexte |
| Note de secteur renta.immo | dans la note sur 100 | rubrique facultative, au choix de l'agent | rubrique facultative, au choix de l'expert |
| Lecture des pièces | annonce, dossier d'investisseur | annonce, DPE, titre, plans, notes de visite | titre, diagnostics, bail, PV d'AG, plans, comptes ; extraits surlignés en annexe |
| Rapport | PDF d'étude d'investissement + Excel | PDF d'avis de valeur + Excel | PDF de rapport d'expertise ou d'avis court + Excel |
| Envoi par e-mail | oui, après accord | oui, au vendeur, après accord | oui, après accord |

L'IA ne fixe jamais la valeur ni le loyer : elle lit les pièces et rédige, le calcul est déterministe.

## Auteur

Anthony Aouate, expert immobilier, cabinet [Appraise Paris](https://www.appraiseparis.com). Pour le joindre, passez par le formulaire de contact du site.

## Ce qui distingue l'avis d'Expertisia

C'est une version simplifiée d'Expertisia, sur le même moteur. L'agent répond à des questions fermées ; l'expert, dans Expertisia, règle lui-même le pourcentage de chaque curseur, choisit la méthode pour un bien loué et traite le démembrement. Avec les mêmes réponses, les deux donnent la même valeur. L'avis ajoute le prix de présentation et porte une mention qui précise qu'il ne s'agit pas d'une expertise.

Le moteur est vérifié par `tests/test_moteur_app.py` (cas de test de l'application) et `tests/test_avm.py` (le dossier du 10 rue Oberkampf, ventes et état figés, redonne la valeur de l'application à l'euro, 595 233 €). Ce qui sépare encore le skill de l'application, et pourquoi, est dans [avm/ECARTS-APPLICATION.md](avm/ECARTS-APPLICATION.md).

## Ce qui est dans le dossier

| Fichier | Rôle |
|---|---|
| `SKILL.md` | le déroulé que suit l'assistant |
| `ECARTS-APPLICATION.md` | ce qui sépare encore le skill de l'application |
| `scripts/avis.py` | le calcul de l'avis |
| `scripts/moteur_app/` | moteur de l'application Expertisia, partagé avec le skill Expertisia |
| `modeles/` | trame de l'avis et identité de l'agence (logo, couleurs, carte T, signataire) |
| `references/` | champs à lire dans les pièces, profil, reproduction d'un modèle d'avis, envoi par e-mail, DVF sans réseau |
| `exemples/avis-exemple.json` | un avis complet pour essayer |

## Personnaliser le rapport

Le PDF reprend par défaut l'avis de valeur que l'application Expertisia exporte : même page de garde, mêmes rubriques, mêmes tableaux. Vous n'avez rien à régler pour l'obtenir. Deux fichiers permettent de le mettre à votre image : votre profil et le modèle.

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

Le fichier de modèle (`modeles/modele-defaut.yaml`) règle ce que contient l'avis : quelles rubriques, dans quel ordre, avec quels intitulés, et les textes qui reviennent à chaque fois (réserves, mentions). Copiez-le sous le nom `~/.config/immo-skills/mon-modele-avm.yaml` pour le modifier : hors du dossier du skill, il survit aux mises à jour. Si l'agence a déjà un modèle d'avis de valeur, donnez-en un exemplaire au skill : il en recopie les rubriques, les intitulés et les mentions dans ce fichier.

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

Les ventes sont celles que retient l'application : 1 km, deux ans, surface de 55 à 145 % de celle du bien, puis les 12 plus pertinentes, le quartier IRIS avant la distance. Hors de Paris, le rayon s'élargit à 2 puis 5 km, puis à la commune, et l'avis le dit. Le même dossier donne toujours la même sélection : les ventes lues sont gardées dans la sortie (`dvf-application.json`, `cerema.json`) et relues à chaque relance. L'avis montre les ventes retenues sur une carte numérotée ; `comparables.json` garde aussi les ventes écartées et leur motif.

L'agent peut écarter ou imposer une vente par son identifiant de mutation :

```json
"comparables_choix": {
  "exclure": {"2025-1382686": "vente entre apparentés, acte consulté"},
  "inclure": {"2026-607766": "même immeuble, même étage"}
}
```
Le motif est facultatif, mais il figure au dossier s'il est donné. Une vente écartée sort sans remplaçante, comme dans l'application.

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
locales). Pour ajouter ou retirer une source, demandez-le à l'assistant ou écrivez
`~/.config/immo-skills/mes-sources.yaml` : il est fusionné par-dessus et survit aux mises à jour (même nom : remplacée ; `retirer: true` : écartée).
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
| Âge de la population : seniors (65 ans et plus) pour 100 jeunes (moins de 20 ans), évolution annuelle, soldes naturel et migratoire | INSEE, recensement (API Melodi) | contexte |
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

`avm/scripts/immo_commun/` est partagé par les trois skills (Renta, AVM, Expertisia) et recopié à l'identique dans chacun pour qu'ils s'installent seuls. Il contient l'interrogation des ventes DVF, le géocodage, la consigne de lecture des pièces, l'export PDF (thèmes `rapport_html.py` et `themes/`, polices sous licence OFL) et Excel et l'envoi par e-mail. Il porte aussi l'étude de marché (`marche.py`) et les données publiques (`donnees.py`). Sa version est dans `immo_commun/VERSION`. Une correction faite ici doit être reportée dans les deux autres dépôts. `avm/scripts/moteur_app/` suit la même règle avec le skill Expertisia.

## Tests

```bash
IMMO_SCRIPTS=avm/scripts python -m unittest discover -s tests
```

Les tests tournent sur des ventes fictives et sans réseau, plus le banc figé du 10 rue Oberkampf (`tests/moteur_app/`). Ils passent aussi à chaque push (GitHub Actions).

## Licence

AGPL-3.0, voir `LICENSE`. Lisez aussi [l'avertissement](AVERTISSEMENT.md) : absence de garantie, responsabilité de l'utilisateur, données personnelles et obligations de la licence.
