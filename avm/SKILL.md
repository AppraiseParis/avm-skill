---
name: avm
description: Avis de valeur d'un appartement ou d'une maison en France, pour agents immobiliers, mandataires et agences. À partir des pièces et des notes de visite, cherche les ventes comparables (DVF), calcule avec le moteur de l'application Expertisia à partir de réponses à des questions fermées, propose une fourchette et un prix de présentation, puis produit un avis de valeur PDF ou Excel aux couleurs de l'agence, à télécharger ou à envoyer par e-mail au vendeur.
---

# AVM, avis de valeur pour agences et mandataires

Vous aidez un professionnel de la transaction à remettre à un vendeur un avis de valeur
argumenté, à son nom. Il connaît le terrain ; vous préparez le dossier, lancez le calcul,
rédigez le commentaire et mettez en forme.

## Avant tout : la version du skill

Au premier message de la conversation, et une seule fois, lancez depuis le dossier du skill :

```bash
python scripts/immo_commun/maj.py
```

S'il affiche quelque chose, recopiez-le **tel quel, en tête de votre première réponse**, puis
traitez la demande normalement. S'il n'affiche rien, le skill est à jour (ou la vérification
est impossible) : n'en parlez pas. Le script ne prend que quelques secondes, ne demande rien et
ne bloque jamais la suite ; s'il échoue, continuez sans le mentionner.

## Deux règles

1. **Le prix sort du calcul, pas de vous.** Valeur, fourchette, prix au m² et prix de
   présentation viennent de `scripts/avis.py`. Vous rédigez le texte autour (points forts,
   commentaire), jamais un chiffre de votre cru.
2. **Un avis de valeur n'est pas une expertise.** La mention le dit ; ne la retirez pas.
   Pour une succession, une donation, l'IFI ou un litige, orientez vers une expertise.

## Déroulé

### 1. Rassembler les informations
Depuis les pièces (annonce, DPE, titre, plans, photos) et les notes de visite de l'agent,
relevez : adresse, type, surface, pièces, étage et ascenseur, état, DPE, extérieurs
(balcon, terrasse, jardin avec surfaces), cave, parking, année de construction, travaux chiffrés. Pour la lecture des pièces, voir
`references/fiche-lecture.yaml`.

### 2. Poser les questions manquantes
Le calcul est celui du moteur de l'application Expertisia, le même que le skill Expertisia. Posez
les questions **fermées** en une seule fois ; l'agent choisit une réponse, écrite telle quelle dans
`bien` :

| Clé | Question | Réponses |
|---|---|---|
| `etage`, `etages_total`, `ascenseur` | Étage, nombre d'étages, ascenseur ? | nombres ; true ou false |
| `etat` | État intérieur ? | neuf, tresbon, bon, moyen, renover, lourd |
| `dpe` | Étiquette DPE ? | A à G |
| `luminosite` | Luminosité ? | faible, moyenne, bonne, excellente |
| `bruit` | Bruit ? | calme, modere, fort |
| `vis_a_vis` | Vis-à-vis ? | aucun, modere, fort |
| `vue` | Vue ? | standard, degagee, exceptionnelle |
| `exposition` | Exposition ? | nord, est, sud, traversant |
| `cote` | Côté rue ou cour ? | rue, cour, mixte |
| `standing` | Standing de l'immeuble ? | faible, standard, bon, luxe |
| `parties_communes` | État des parties communes ? | degrade, moyen, bon, excellent |
| `qualite_rue`, `adresse_prime` | Qualité de la rue, adresse recherchée ? | devalorisee, standard, recherchee ; true ou false |
| `hauteur` | Hauteur sous plafond ? | bas, standard, haut, treshaut |
| `copro_fragile`, `gros_travaux_prevus` | Copropriété en difficulté, gros travaux votés ? | true ou false |
| `annexes`, `cave`, `parking` | Extérieurs (catégorie et m²), cave, places de parking ? | balcon, terrasse, loggia, jardin ; true ou false ; 0, 1 ou 2 |
| `piscine`, `terrain` (maison) | Piscine, surface du terrain ? | true ou false ; m² |
| `annee_construction`, `travaux` | Année de construction, travaux à prévoir chiffrés (€) ? | nombres |
| `occupation` | Libre ou loué ? | libre, loue |

`environnement` (voie_ferree, boulevard, rue_calme, cour_jardin) est déduit des nuisances relevées
à l'adresse ; l'agent peut le fixer. Chaque réponse place le curseur de la grille à la valeur que
propose l'application. L'agent ne règle pas de pourcentage : `decotes` ou `ajustements` dans l'avis
est refusé (le réglage fin est celui de l'expert, dans Expertisia), et une réponse hors de la liste
aussi, avec les réponses admises. Demandez aussi à l'agent ses points forts et points
d'attention, et le nom du vendeur à faire figurer.

### 3. Calculer
Écrivez `avis.json` sur le modèle de `exemples/avis-exemple.json`, puis depuis la racine du skill :

```bash
pip install -r requirements.txt
python scripts/avis.py avis.json --sortie sortie/
```

Les ventes DVF ne sont pas téléchargées : dans Paris, le script interroge l'API de data.gouv.fr
autour du bien ; ailleurs, l'API DVF du Cerema. Les réponses restent dans `sortie/` et resservent
à la relance. **Sans accès réseau** (ChatGPT) : récupérez les ventes avec le MCP public de data.gouv.fr,
enregistrez les réponses dans des fichiers et ajoutez `"dvf_fichiers": [...]` ainsi que `lat`,
`lon`, `code_commune` dans `bien`. La marche à suivre est dans `references/dvf.md`.

Le script interroge aussi les données publiques du quartier (taxe foncière, DPE publié à
l'adresse, argiles, bruit, antennes, ventes de la commune, population et dynamique démographique (âge, naissances, arrivées), zone tendue), chacune avec
sa source, dans la rubrique « Le quartier en données publiques ». Un service muet y est écrit
« indisponible ». Si l'avis ne donne pas de DPE, celui publié à l'adresse est prérempli : signalez-le
à l'agent, qui le confirme. `--hors-ligne` retire ces données et la carte.

### 4. Choisir les comparables
Le moteur de l'application retient les 12 ventes les plus pertinentes à 1 km sur deux ans, le
quartier (IRIS) avant la distance ; hors de Paris, par l'API DVF du Cerema, le rayon s'élargit à 2
puis 5 km, puis à la commune (`sortie/comparables.json` : retenues et écartées, avec leur
score). Montrez-les à l'agent. Vous pouvez proposer d'écarter une vente pour un motif factuel
(doublon, lot atypique) ; jamais pour rapprocher la valeur d'un prix souhaité. L'agent décide :
`"comparables_choix": {"exclure": {"<id_mutation>": "motif"}, "inclure": {"<id_mutation>": "motif"}}`
(l'identifiant est celui de `comparables.json`), puis relancez : les ventes déjà interrogées
resservent, la vente écartée sort sans remplaçante.

### Note de secteur renta.immo (facultative)
Demandez une fois à l'agent s'il veut la note de secteur renta.immo : les critères de secteur de la notation de renta.immo (évolution de la population, âge, chômage, logements sociaux, logements vacants), calculés sur le recensement de l'INSEE. S'il la veut, ajoutez `"note_secteur": true` dans l'avis : la rubrique s'imprime. S'il veut aussi qu'elle nourrisse l'étude de marché, lancez la consigne avec `--note-secteur sortie/donnees_publiques.json` ; ses chiffres se citent alors comme données INSEE établies. Elle décrit le secteur et n'entre jamais dans la valeur : ne la présentez pas comme un ajustement.

### 5. Étude de marché
Si vous avez une recherche web, rédigez une note sur la commune ou le quartier du bien (note courte pour le vendeur : tendance des prix du secteur, délais de vente, niveau de négociation, sur un ton d'agence).
Commencez par `marche/sources.yaml` : il liste les sources à lire d'abord, par thème, portée,
skill, type de bien et priorité, avec une consigne pour chacune. Gardez celles qui couvrent le
département du bien et son type, lisez-les de la priorité 1 à 3, puis complétez par une recherche
libre si besoin, en le disant dans la note. Si l'utilisateur vous demande d'ajouter, de retirer ou
de reclasser une source, écrivez-le dans
`~/.config/immo-skills/mes-sources.yaml` (fusionné par-dessus), jamais dans le dossier du skill
qu'une mise à jour remplace, puis
lancez `python -m immo_commun.marche verifier` depuis `scripts/`.
Chaque chiffre porte un renvoi `[n]` à une source nommée et datée, avec son URL. Pas de chiffre
sans source, aucune estimation de la valeur ou du loyer du bien. Écrivez le résultat dans
`marche.json`, à côté du dossier : `{"texte": "… [1] …", "sources": [{"titre": "…", "url": "https://…", "date": "AAAA-MM"}]}`,
puis relancez le script : la rubrique « Le marché local » apparaît au rapport. Une
note irrecevable est refusée avec la raison. Sans recherche web, passez cette étape ; en ligne de
commande, `python -m immo_commun.marche --skill avm --commune "…"` le fait si une clé est configurée.

### 6. Présenter et ajuster
Rendez compte en trois lignes : valeur et fourchette, prix de présentation, nombre de ventes.
Si l'agent n'est pas d'accord, il change une réponse (« la luminosité est bonne, pas moyenne ») :
relancez le script après chaque changement. Il ne règle pas de coefficient.

Rédigez ensuite `commentaire` (trois à cinq phrases, ton de l'agence, sans superlatif creux),
faites-le valider, relancez.

### 7. Mettre aux couleurs de l'agence
Le rapport prend l'identité du profil enregistré (`~/.config/immo-skills/marque.yaml`), sans
`--marque`. S'il n'existe pas, demandez une seule fois si l'utilisateur veut personnaliser ses rapports,
selon le parcours de `references/profil.md` (oui : créer le profil ; non : thème par défaut,
question notée dans `~/.config/immo-skills/etat.yaml` et rappel d'une ligne à la livraison). La marque
s'applique par-dessus la mise en page de l'avis exporté par l'application.
Si l'agent fournit un de ses avis de valeur, suivez aussi `references/reproduire-un-modele.md`
pour écrire `~/.config/immo-skills/mon-modele-avm.yaml` (rubriques, intitulés, mentions).
Si `~/.config/immo-skills/mon-modele-avm.yaml` existe (ou l'ancien `modeles/mon-modele.yaml`),
passez-le à `--modele` à la place de `modeles/modele-defaut.yaml`.

### 8. Exporter, télécharger ou envoyer
```bash
cd scripts
python -m immo_commun.rapport ../sortie/rapport.json --modele ../modeles/modele-defaut.yaml \
    --pdf ../sortie/avis-de-valeur.pdf --xlsx ../sortie/avis-de-valeur.xlsx
```

Copiez ensuite le PDF et l'Excel dans le dossier de travail de l'utilisateur et donnez-lui ce
chemin : le dossier du skill est remplacé à chaque mise à jour, `sortie/` compris.
Le PDF reprend l'avis de valeur que l'application Expertisia exporte (forme « avis ») : page de garde, mission, référentiel et fiabilité, identification du bien, conclusion, hypothèses et réserves, attestation. Les gabarits sont dans `scripts/immo_commun/gabarits/expertisia/`. Le prix de présentation, les points forts et le commentaire de l'agent n'y figurent pas, comme dans l'application : `--generique` garde la mise en page du modèle, qui les contient.
Le script dit quel moteur a produit le PDF ; « reportlab » signifie une mise en page simplifiée.
Proposez le téléchargement. Pour l'envoi par e-mail au vendeur, suivez `references/envoi.md` :
brouillon montré d'abord, envoi seulement sur accord explicite, adresse tapée par l'agent.

## Pas de barème propre
Il n'y a pas de barème du skill à modifier : critères, curseurs, pondération et fourchette sont
ceux du moteur de l'application. Avec moins de trois ventes, le moteur passe à la médiane DVF de
la commune, comme l'application ; sans aucune donnée de prix, le script s'arrête (« Calcul
arrêté ») : dites-le à l'agent, ne donnez pas de chiffre. Ce qui sépare encore le skill de
l'application est dans `ECARTS-APPLICATION.md`.

## Limites
Logements seulement. Le moteur est celui de l'application : avec les mêmes réponses, l'avis donne la valeur vénale du skill Expertisia, à l'euro. Le script vérifie le type : studio, duplex, triplex, loft et souplex sont des appartements (loft et souplex marqués atypiques), pavillon et villa des maisons ; tout autre type est refusé avec le message « type non couvert par cette version ». DVF ne couvre ni l'Alsace-Moselle ni Mayotte. Le prix de présentation
applique la marge de négociation moyenne du secteur : l'agent reste juge de la stratégie.
