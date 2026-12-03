# AVM (skill)

Avis de valeur d'un appartement ou d'une maison pour les agents immobiliers, les mandataires et les agences, à faire tourner dans Claude, ChatGPT ou en ligne de commande.

L'agent donne ses notes de visite et les pièces dont il dispose. Le skill cherche les ventes comparables dans DVF, applique un barème de plus-values et moins-values (état, étage, ascenseur, vue, DPE, extérieurs, cave, parking) et propose une valeur, une fourchette et un prix de présentation qui tient compte de la marge de négociation du secteur. L'avis sort en PDF ou en Excel aux couleurs de l'agence, avec ses mentions légales. On le télécharge ou on l'envoie au vendeur par e-mail, après relecture.

C'est une version allégée d'Expertisia : pas de décotes d'appréciation, pas de capitalisation, pas de démembrement. L'avis porte une mention qui précise qu'il ne s'agit pas d'une expertise.

## Ce qui est dans le dossier

| Fichier | Rôle |
|---|---|
| `SKILL.md` | le déroulé que suit l'assistant |
| `bareme/bareme.yaml` | coefficients par critère avec plage, justification et source ; forfaits ; marge de négociation par zone |
| `modeles/` | trame de l'avis et identité de l'agence (logo, couleurs, carte T, signataire) |
| `references/` | champs à lire dans les pièces, reproduction d'un modèle d'avis, envoi par e-mail |
| `exemples/avis-exemple.json` | un avis complet pour essayer |

## Votre propre trame

Si l'agence a déjà un modèle d'avis de valeur, donnez-en un exemplaire au skill. Il en recopie les rubriques, les intitulés et les mentions dans `modeles/mon-modele.yaml`, et l'identité dans `modeles/ma-marque.yaml`.

## Envoi par e-mail

Avec un connecteur de messagerie branché dans Claude, le skill prépare un brouillon et n'envoie qu'après votre accord. En ligne de commande, `immo_commun.envoi` passe par votre serveur SMTP (variables `IMMO_SMTP_*`) et n'envoie rien sans l'option `--confirmer`.

## Installer le skill

Le dossier `avm/` est le skill : un fichier `SKILL.md`, des scripts Python et des fichiers YAML. Il s'installe tel quel.

Dans Claude (application web ou de bureau) : compressez le dossier `avm/` en `.zip` (ou lancez `bash outils/empaqueter.sh`, qui produit `dist/avm.zip`), puis ajoutez-le dans Réglages, Capacités, Skills.

Dans Claude Code : copiez le dossier dans `~/.claude/skills/` (pour tous vos projets) ou dans `.claude/skills/` d'un projet.

Dans ChatGPT : le format `SKILL.md` est le même, importez le même `.zip`.

Les ventes DVF ne sont jamais téléchargées. Le script interroge l'API de data.gouv.fr et ne demande que les ventes du secteur du bien, année par année. Quand l'environnement d'exécution n'a pas accès à internet (c'est le cas de ChatGPT), l'assistant passe par le serveur MCP public de data.gouv.fr (`https://mcp.data.gouv.fr/mcp`), à ajouter comme connecteur. La marche à suivre est dans `avm/references/dvf.md`.

En ligne de commande, sans assistant :

```bash
cd avm
pip install -r requirements.txt
python scripts/avis.py exemples/avis-exemple.json --sortie sortie/
cd scripts && python -m immo_commun.rapport ../sortie/rapport.json \
    --modele ../modeles/modele-defaut.yaml --marque ../modeles/marque-exemple.yaml --pdf ../sortie/avis.pdf
```

La lecture automatique des pièces en ligne de commande demande une clé d'API compatible OpenAI, facultative : `IMMO_LLM_API_KEY`, et si besoin `IMMO_LLM_URL` et `IMMO_LLM_MODELE`. Le modèle par défaut est celui des applications d'origine. Dans Claude ou ChatGPT, aucune clé n'est nécessaire : le modèle de votre abonnement lit les pièces.

## Le socle commun

`avm/scripts/immo_commun/` est partagé par les trois skills (Renta, AVM, Expertisia) et recopié à l'identique dans chacun pour qu'ils s'installent seuls. Il contient l'interrogation des ventes DVF, le géocodage, le chargement du barème YAML, la consigne de lecture des pièces, l'export PDF et Excel et l'envoi par e-mail. Sa version est dans `immo_commun/VERSION`. Une correction faite ici doit être reportée dans les deux autres dépôts.

## Tests

```bash
IMMO_SCRIPTS=avm/scripts python -m unittest discover -s tests
```

Les tests tournent sur des ventes fictives et sans réseau. Ils passent aussi à chaque push (GitHub Actions).

## Licence

MIT, voir `LICENSE`.
