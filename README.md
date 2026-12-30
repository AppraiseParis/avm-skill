<p align="center"><img src="docs/banniere.png" alt="AVM : pour les agents et mandataires" width="100%"></p>

# AVM

**À quel prix mettre ce bien en vente ?** Décrivez l'appartement ou la maison : AVM trouve les ventes comparables, calcule la valeur et sort un avis de valeur à votre marque, en PDF et en Excel.

Pour les agents immobiliers et les mandataires.

[Installer](#installer) · [Première demande](#première-demande) · [Guide complet](docs/guide.md) · [Avertissement](AVERTISSEMENT.md)

## Le rapport en images

<p align="center"><a href="docs/captures/valeur.png"><img src="docs/captures/valeur.png" alt="Conclusion de l'avis : valeur estimée, prix au m² et fourchette" width="720"></a></p>

**La valeur**, en chiffres et en lettres, avec le prix au m² et la fourchette de ± 8 %.

<table>
<tr>
<td width="50%" valign="top"><a href="docs/captures/carte-ventes.jpg"><img src="docs/captures/carte-ventes.jpg" alt="Carte Plan IGN des ventes retenues autour du bien" width="100%"></a><br><br><b>Les ventes retenues</b>, sur une carte fournie à côté du PDF. En rouge, le bien.</td>
<td width="50%" valign="top"><a href="docs/captures/fiabilite.png"><img src="docs/captures/fiabilite.png" alt="Score de fiabilité détaillé et identification du bien" width="100%"></a><br><br><b>Le score de fiabilité</b>, point par point, et la fiche du bien.</td>
</tr>
</table>

<sub>Avis de valeur d'un deux-pièces fictif à Paris 11e, calculé sur de vraies ventes DVF. Cliquez pour agrandir.</sub>

## Ce qu'il fait

- **Trouve les ventes comparables** dans DVF et garde les 12 plus pertinentes. Vous pouvez en écarter ou en réintégrer.
- **Calcule** la valeur, la fourchette, un indice de fiabilité et un prix de présentation.
- **Pose des questions fermées** (étage, état, DPE, bruit, vue…). Chaque réponse a un effet connu sur le prix.
- **Lit vos pièces** : annonce, DPE, titre, plans, notes de visite.
- **Ajoute les données publiques** de l'adresse : taxe foncière, bruit, argiles, population.

**Biens couverts.** Appartement et maison, en pleine propriété. Pour les autres biens, voyez [Expertisia](https://github.com/AppraiseParis/expertisia-skill).

**Le rôle de l'IA.** L'assistant ne propose jamais de prix : il lit les pièces et rédige. La valeur vient du moteur de l'application Expertisia, et les mêmes réponses donnent la même valeur, à l'euro.

## Installer

**Comme plugin**, pour rester à jour sans réinstaller. À faire une seule fois :

- **Claude (web, bureau, Cowork)** : ouvrez [la page des plugins](https://claude.ai/customize/plugins), Add, Add marketplace, saisissez `AppraiseParis/immo-skills`, puis ajoutez avm. Activez « Sync automatically » si l'option vous est proposée ; sinon, « Check for updates » récupère la dernière version.
- **Claude Code** : les deux commandes ci-dessous, puis `/plugin`, onglet Marketplaces, immo-skills, et activez la mise à jour automatique (elle est coupée par défaut).

```
/plugin marketplace add AppraiseParis/immo-skills
/plugin install avm@immo-skills
```

<details>
<summary><b>En une ligne de commande</b> (macOS, Linux, Windows)</summary>

Sous macOS et Linux. Si Claude Code est présent, la commande installe le plugin et active sa mise à jour automatique ; sinon, elle copie le skill dans `~/.claude/skills/` :

```bash
curl -fsSL https://raw.githubusercontent.com/AppraiseParis/immo-skills/main/installer.sh | bash -s -- avm
```

Sans `-s -- avm`, la commande installe les trois skills (renta, avm, expertisia).

Sous Windows, dans PowerShell :

```powershell
$env:IMMO_SKILLS="avm"; irm https://raw.githubusercontent.com/AppraiseParis/immo-skills/main/installer.ps1 | iex
```

Aucun compte GitHub n'est nécessaire. Un skill copié se met à jour en relançant la commande. Gardez une seule méthode par ordinateur, pour ne pas avoir le skill en double.

</details>

<details>
<summary><b>Par le zip, pour ChatGPT</b> ou Claude sans plugin</summary>

Le zip ne se met pas à jour seul, il faut réimporter chaque version. Téléchargez `avm.zip` dans la dernière [release](https://github.com/AppraiseParis/avm-skill/releases), ou produisez-le avec `bash outils/empaqueter.sh`, puis ajoutez-le dans Réglages, Capacités, Skills. ChatGPT lit le même format et importe le même `.zip`. ChatGPT n'a pas d'accès à internet pour les scripts : ajoutez-y le connecteur public de data.gouv.fr (`https://mcp.data.gouv.fr/mcp`) pour les ventes DVF (voir `avm/references/dvf.md`).

</details>

## Première demande

> Prépare un avis de valeur pour un 3 pièces de 62 m² au 10 rue Oberkampf à Paris 11e, 4e étage sur 6 avec ascenseur, bon état, DPE D, balcon de 4 m², vendu libre. Le vendeur est M. et Mme Exemple.

1. L'assistant pose en une fois les questions qui manquent.
2. Il annonce la valeur, la fourchette, le prix de présentation et les ventes retenues.
3. Vous corrigez une réponse ou écartez une vente, il relance le calcul.
4. Vous validez le commentaire et récupérez le PDF. L'envoi au vendeur attend votre accord.

Au premier rapport, l'assistant vous propose d'ajouter votre nom, votre logo et vos couleurs. Ce profil sert aux trois skills.

## Aller plus loin

- [Tout ce que fait le skill](docs/guide.md#ce-que-fait-le-skill)
- [Ce qui distingue l'avis d'Expertisia](docs/guide.md#ce-qui-distingue-lavis-dexpertisia)
- [Personnaliser le rapport (logo, couleurs, rubriques)](docs/guide.md#personnaliser-le-rapport)
- [Choix des comparables](docs/guide.md#choix-des-comparables)
- [Ligne de commande et données DVF](docs/guide.md#ligne-de-commande-et-données-dvf)

## Les trois skills

| Skill | Pour qui | Ce qu'il fait |
|---|---|---|
| [Renta](https://github.com/AppraiseParis/renta-skill) | particuliers investisseurs | rentabilité locative, impôt, revente |
| [AVM](https://github.com/AppraiseParis/avm-skill) | agents et mandataires | avis de valeur, appartement ou maison |
| [Expertisia](https://github.com/AppraiseParis/expertisia-skill) | experts, notaires, fiscalistes | expertise en valeur vénale |

Le [tableau comparatif](https://github.com/AppraiseParis/immo-skills#ce-que-fait-chaque-skill) et l'installation des trois d'un coup sont dans [immo-skills](https://github.com/AppraiseParis/immo-skills).

## Auteur et licence

Anthony Aouate, expert immobilier, cabinet [Appraise Paris](https://www.appraiseparis.com). Pour le joindre, passez par le formulaire de contact du site.

AGPL-3.0, voir `LICENSE`. Lisez aussi [l'avertissement](AVERTISSEMENT.md) : absence de garantie, responsabilité de l'utilisateur, données personnelles et obligations de la licence.
