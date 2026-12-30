# Ce qui sépare encore le skill de l'application

L'avis de valeur calcule avec le moteur de l'application Expertisia, recopié dans `scripts/moteur_app/` (version relevée dans `SOURCE.json`) (le même que le skill Expertisia) : même choix des comparables, même grille de curseurs, même fourchette (± 8 %, ± 15 % pour un bien atypique), même indice de fiabilité. Les tests `tests/test_moteur_app.py` comparent le moteur à l'application sur ses 100 cas de test, à l'euro.

Ce qui suit distingue l'avis de l'application.

## Ce que l'avis fait autrement, par choix

- Il traite les appartements et les maisons. Les autres biens (commerce, bureaux, terrain, immeuble…) relèvent du skill Expertisia.
- L'agent répond à des questions fermées ; chaque réponse place le curseur de l'application à sa valeur pré-remplie. Le réglage fin d'un curseur reste celui de l'expert (skill Expertisia).
- Il ajoute un prix de présentation : la valeur divisée par (1 − marge de négociation). La marge est celle de l'application selon la tension du marché : 3,2 % en marché tendu, 5,4 % en marché moyen, 8 % en marché détendu (table datée du T1 2026).

## Ce qui dépend des données reçues

1. **L'emplacement chiffré.** L'application interroge un service privé (équipements à pied, desserte) pour pré-régler les curseurs « transport » et « commerces ». L'avis ne l'interroge pas : ces deux curseurs gardent leur valeur par défaut.
2. **Les données lues le jour du calcul.** Tendance du secteur, zonage, risques et ventes sont lus le jour du calcul. Dans Paris, l'application et l'avis lisent les mêmes fichiers publics DVF autour du bien, avec la même règle : le cercle s'élargit jusqu'à 30 ventes semblables (surface à ±15 %, moins de deux ans), 1 km au plus. Ailleurs, les deux interrogent l'API DVF du Cerema avec la même cascade de rayons (1, 2 puis 5 km, puis la commune). Pour qu'une relance donne le même chiffre, l'avis garde ce qu'il a lu (`dvf-application.json`, `cerema.json`) et le relit.
3. **Les réglages du cabinet.** La page Paramètres de l'application permet de changer la pondération et les taux par défaut ; l'avis part des valeurs d'origine.
4. **Les annonces en vente.** Dans l'application, cette recherche se lance à la main (service payant) et compte alors pour 10 % de la base de prix. L'avis ne la lance pas : il rend la valeur de l'application sans annonces, ce qui est son réglage par défaut.

Il n'y a plus de barème propre au skill. Avec moins de trois ventes comparables, l'avis suit le repli de l'application (médiane DVF de la commune) ; sans aucune donnée de prix, il s'arrête et le dit, comme l'application.
