#!/usr/bin/env python3
"""Avis de valeur d'un logement, pour une agence ou un mandataire.

  python scripts/avis.py avis.json [--sortie sortie/] [--bareme bareme/bareme.yaml]

Entrée : avis.json (voir exemples/avis-exemple.json). Sorties dans --sortie :
  comparables.json  ventes DVF retenues (réutilisées si on relance)
  resultat.json     chiffres et détail du calcul
  rapport.json      contenu de l'avis, à mettre en forme avec immo_commun.rapport

Les nombres sortent d'ici. Le modèle de langage rédige les commentaires qualitatifs, jamais un prix.
"""
import argparse
import datetime as dt
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
RACINE = os.path.dirname(ICI)

import yaml  # noqa: E402

from immo_commun import bareme as B  # noqa: E402
from immo_commun import comparaison as C  # noqa: E402
from immo_commun import dvf as D  # noqa: E402
from immo_commun.rapport import euros, nombre  # noqa: E402

MENTION = ("Le présent avis de valeur est établi par un professionnel de la transaction à partir des "
           "informations communiquées et des ventes publiées (DVF). Il ne constitue pas une expertise en "
           "valeur vénale au sens de la Charte de l'expertise et n'est pas opposable à des tiers.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Avis de valeur")
    ap.add_argument("avis")
    ap.add_argument("--sortie", default="sortie")
    ap.add_argument("--bareme", default=os.path.join(RACINE, "bareme", "bareme.yaml"))
    a = ap.parse_args(argv)
    os.makedirs(a.sortie, exist_ok=True)
    with open(a.avis, encoding="utf-8") as f:
        av = json.load(f)
    b = B.charger(a.bareme)
    perso = os.path.join(RACINE, "bareme", "mon-bareme.yaml")
    if os.path.exists(perso):
        with open(perso, encoding="utf-8") as f:
            b = B.fusionner(b, yaml.safe_load(f) or {})
        err = B.verifier(b)
        if err:
            sys.exit("Barème personnel invalide :\n- " + "\n- ".join(err))
    bien = av["bien"]
    date_valeur = av.get("date") or dt.date.today().isoformat()
    dv_fr = dt.date.fromisoformat(date_valeur).strftime("%d/%m/%Y")

    if bien.get("lat") is None or not bien.get("code_commune"):
        from immo_commun.geocode import geocoder
        g = geocoder(bien["adresse"])
        if not g:
            sys.exit("Adresse introuvable : précisez-la ou donnez lat/lon/code_commune.")
        bien.update(lat=g["lat"], lon=g["lon"], code_commune=g["code_commune"], adresse_normalisee=g["label"])
    cf = av.get("comparables_fichier") or os.path.join(a.sortie, "comparables.json")
    if os.path.exists(cf):
        with open(cf, encoding="utf-8") as f:
            comps = json.load(f)
    else:
        an = int(date_valeur[:4])
        crit = dict(surface=bien["surface"], pieces=bien.get("pieces"), date_valeur=date_valeur)
        fichiers = av.get("dvf_fichiers") or av.get("dvf_csv")
        if fichiers:  # lignes déjà obtenues (MCP data.gouv.fr) : pas d'appel réseau
            comps = D.comparables(D.lire(fichiers), bien.get("type", "appartement"), bien["lat"], bien["lon"],
                                  av.get("rayon", 500), **crit)
        else:  # API tabulaire data.gouv.fr, carré autour du bien
            comps = D.rechercher(bien.get("type", "appartement"), bien["lat"], bien["lon"],
                                 range(an - 3, an + 1), av.get("rayon", 500), **crit)
        with open(cf, "w", encoding="utf-8") as f:
            json.dump(comps, f, ensure_ascii=False, indent=1)

    res = C.evaluer(bien, comps, b, date_valeur)
    P = b["parametres"]
    ecart = P["fourchette"]["valeur"]["atypique" if bien.get("atypique") else "courant"]
    valeur = C.arrondi(res["valeur"])
    bas, haut = C.fourchette(valeur, ecart)
    marge = P["marge_negociation"]["valeur"][res["zone"]]
    presentation = C.arrondi(valeur / (1 - marge), 5000)

    resultat = {"valeur": valeur, "fourchette": [bas, haut], "prix_presentation": presentation, "marge_negociation": marge,
                **{k: res[k] for k in res if k != "comparables"}}
    with open(os.path.join(a.sortie, "resultat.json"), "w", encoding="utf-8") as f:
        json.dump(resultat, f, ensure_ascii=False, indent=1)

    lib_type = {"appartement": "Appartement", "maison": "Maison"}.get(bien.get("type"), "Logement")
    adr = bien.get("adresse_normalisee") or bien.get("adresse", "")
    desc = [["Adresse", adr], ["Type", lib_type], ["Surface", f"{nombre(bien['surface'], 2)} m²"],
            ["Pièces", str(bien.get("pieces") or "—")]]
    if bien.get("type") != "maison" and bien.get("etage") is not None:
        desc.append(["Étage", f"{bien['etage']} / {bien.get('etages_total') or '?'}, {'avec' if bien.get('ascenseur') else 'sans'} ascenseur"])
    if bien.get("etat"):
        desc.append(["État", b["criteres"]["etat"]["options"].get(bien["etat"], {}).get("libelle", bien["etat"])])
    for k, lib in (("dpe", "DPE"), ("terrain", "Terrain (m²)")):
        if bien.get(k):
            desc.append([lib, str(bien[k])])
    if res["annexes"]:
        desc.append(["Extérieurs", ", ".join(f"{x['libelle']} {nombre(x['surface'], 1)} m²" for x in res["annexes"])])
    if res["forfaits"]:
        desc.append(["Annexes", ", ".join(x["libelle"] for x in res["forfaits"])])
    st = res["stats"]
    secs = {
        "synthese": {"titre": "En résumé", "blocs": [{"type": "cles", "paires": [
            ["Valeur estimée", euros(valeur)], ["Fourchette", f"{euros(bas)} à {euros(haut)}"],
            ["Prix au m²", f"{nombre(round(valeur / bien['surface']))} €/m²"],
            ["Prix de présentation conseillé", f"{euros(presentation)} (marge de négociation moyenne du secteur : {nombre(marge * 100, 1)} %)"]]}]},
        "bien": {"titre": "Le bien", "blocs": [{"type": "cles", "paires": desc}]
                 + [{"type": "image", "chemin": p} for p in av.get("photos", [])[:4]]},
        "atouts": {"titre": "Points forts et points d'attention", "blocs":
                   ([{"type": "texte", "texte": "<b>Points forts</b>"}, {"type": "liste", "elements": av["points_forts"]}] if av.get("points_forts") else [])
                   + ([{"type": "texte", "texte": "<b>Points d'attention</b>"}, {"type": "liste", "elements": av["points_attention"]}] if av.get("points_attention") else [])},
        "marche": {"titre": "Ventes récentes comparables", "blocs": [
            {"type": "texte", "texte": f"{st['n']} ventes de logements comparables dans un rayon de {res['rayon_m']} m, "
                                       f"médiane {nombre(st['mediane'])} €/m² ramenée au {dv_fr} "
                                       f"(la moitié des ventes entre {nombre(st['q1'])} et {nombre(st['q3'])} €/m²)."},
            C.tableau_comparables(res["comparables"], 10)]},
        "ajustements": {"titre": "Ce qui distingue le bien", "blocs": [C.tableau_bareme(res["lignes_bareme"])]},
        "commentaire": {"titre": "L'avis de l'agent", "blocs": [{"type": "texte", "texte": t} for t in
                                                              ([av["commentaire"]] if isinstance(av.get("commentaire"), str) else av.get("commentaire", []))]},
        "mentions": {"titre": "Mentions", "blocs": [{"type": "texte", "texte": MENTION},
                                                    {"type": "texte", "texte": "Valeur exprimée net vendeur, hors honoraires de négociation et frais d'acquisition."}]},
    }
    client = av.get("client", {})
    rapport = {"titre": av.get("titre") or "Avis de valeur", "sous_titre": adr + (f" — pour {client['nom']}" if client.get("nom") else ""),
               "reference": av.get("reference"), "date": dv_fr,
               "valeur": {"libelle": f"Valeur estimée au {dv_fr}", "retenue": valeur, "bas": bas, "haut": haut,
                          "prix_m2": round(valeur / bien["surface"]), "mention": "Net vendeur, hors honoraires."},
               "sections": secs}
    with open(os.path.join(a.sortie, "rapport.json"), "w", encoding="utf-8") as f:
        json.dump(rapport, f, ensure_ascii=False, indent=1)
    print(f"Valeur estimée : {euros(valeur)} ({euros(bas)} – {euros(haut)}), présentation {euros(presentation)}, "
          f"{st['n']} comparables → {a.sortie}/rapport.json")


if __name__ == "__main__":
    main()
