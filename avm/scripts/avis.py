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
from immo_commun import marche as M  # noqa: E402
from immo_commun import donnees as DP  # noqa: E402
from immo_commun import types_bien as TB  # noqa: E402
from immo_commun import selection as S  # noqa: E402
from immo_commun.rapport import euros, nombre  # noqa: E402
import app_avis as APP  # noqa: E402

MENTION = ("Le présent avis de valeur est établi par un professionnel de la transaction à partir des "
           "informations communiquées et des ventes publiées (DVF). Il ne constitue pas une expertise en "
           "valeur vénale au sens de la Charte de l'expertise et n'est pas opposable à des tiers.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Avis de valeur")
    ap.add_argument("avis")
    ap.add_argument("--sortie", default="sortie")
    ap.add_argument("--bareme", default=os.path.join(RACINE, "bareme", "bareme.yaml"))
    ap.add_argument("--hors-ligne", action="store_true", help="sans carte ni données publiques (aucun appel réseau hors DVF)")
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
    try:
        TB.normaliser(bien)
    except TB.TypeNonCouvert as e:
        sys.exit(f"Avis refusé : {e}. L'avis de valeur traite les appartements et les maisons.")
    date_valeur = av.get("date") or dt.date.today().isoformat()
    dv_fr = dt.date.fromisoformat(date_valeur).strftime("%d/%m/%Y")

    if bien.get("lat") is None or not bien.get("code_commune"):
        from immo_commun.geocode import geocoder
        g = geocoder(bien["adresse"])
        if not g:
            sys.exit("Adresse introuvable : précisez-la ou donnez lat/lon/code_commune.")
        bien.update(lat=g["lat"], lon=g["lon"], code_commune=g["code_commune"], adresse_normalisee=g["label"])
    # Données publiques autour du bien, chacune avec sa source ; « indisponible » si l'appel échoue.
    pub = av.get("donnees_publiques")
    if pub is None and not a.hors_ligne:
        pub = DP.collecter(bien, "avm")
        with open(os.path.join(a.sortie, "donnees_publiques.json"), "w", encoding="utf-8") as f:
            json.dump(pub, f, ensure_ascii=False, indent=1)
    pub = pub or {}
    d_pub = pub.get("dpe") or {}
    if not bien.get("dpe") and d_pub.get("etat") == "ok" and not d_pub["detail"].get("ambigu"):
        bien["dpe"] = d_pub["valeur"]  # préremplissage depuis la base de l'ADEME, signalé dans l'avis
        bien["dpe_source"] = f"base des DPE de l'ADEME, n° {d_pub['detail'].get('numero')}"
    cf = av.get("comparables_fichier") or os.path.join(a.sortie, "comparables.json")
    # Choix des comparables : filtres + score de similarité (barème `selection`), puis le choix de
    # l'agent (`comparables_choix` : inclure / exclure par identifiant de mutation).
    choix = av.get("comparables_choix") or {}
    an = int(date_valeur[:4])
    try:
        comps = D.obtenir(bien, date_valeur, cf, av.get("dvf_fichiers") or av.get("dvf_csv"), av.get("rayon", 500),
                          range(an - 3, an + 1), S.config(b, choix.get("nombre")), choix)
    except S.ChoixRefuse as e:
        sys.exit(f"Choix des comparables refusé : {e}")

    res = C.evaluer(bien, comps, b, date_valeur)
    P = b["parametres"]
    ecart = P["fourchette"]["valeur"]["atypique" if bien.get("atypique") else "courant"]
    valeur = C.arrondi(res["valeur"])
    bas, haut = C.fourchette(valeur, ecart)
    marge = P["marge_negociation"]["valeur"][res["zone"]]
    presentation = C.arrondi(valeur / (1 - marge), 5000)

    resultat = {"valeur": valeur, "fourchette": [bas, haut], "prix_presentation": presentation, "marge_negociation": marge,
                "donnees_publiques": pub,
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
            desc.append([lib, str(bien[k]) + (f" (prérempli depuis la {bien['dpe_source']})" if k == "dpe" and bien.get("dpe_source") else "")])
    if res["annexes"]:
        desc.append(["Extérieurs", ", ".join(f"{x['libelle']} {nombre(x['surface'], 1)} m²" for x in res["annexes"])])
    if res["forfaits"]:
        desc.append(["Annexes", ", ".join(x["libelle"] for x in res["forfaits"])])
    st = res["stats"]
    carte_c = None
    if not getattr(a, "hors_ligne", False):
        try:
            from immo_commun import cartes as K
            pts = [(c.get("lat"), c.get("lon"), i) for i, c in enumerate(res["comparables"][:15], 1)]
            carte_c = K.carte((bien["lat"], bien["lon"]), os.path.join(a.sortie, "carte-comparables.png"), pts,
                              legende="ventes numérotées comme dans le tableau")["chemin"]
        except Exception as e:
            print(f"[cartes] non produite ({e})", file=sys.stderr)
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
            {"type": "texte", "texte": f"Les {st['n']} ventes les plus semblables au bien, choisies parmi "
                                       f"{(res.get('marche') or {}).get('n', st['n'])} ventes du même type dans un rayon de {res['rayon_m']} m "
                                       f"(proximité, date, surface, pièces) : médiane {nombre(st['mediane'])} €/m² ramenée au {dv_fr} "
                                       f"(la moitié des ventes entre {nombre(st['q1'])} et {nombre(st['q3'])} €/m²)."}]
            + ([{"type": "image", "chemin": carte_c, "hauteur_max_mm": 95,
                 "legende": "Ventes retenues, numérotées comme dans le tableau. Repère rouge : le bien. Fond : Plan IGN."}] if carte_c else [])
            + [C.tableau_selection(res["comparables"], 15)]},
        "ajustements": {"titre": "Ce qui distingue le bien", "blocs": [C.tableau_bareme(res["lignes_bareme"])]},
        "commentaire": {"titre": "L'avis de l'agent", "blocs": [{"type": "texte", "texte": t} for t in
                                                              ([av["commentaire"]] if isinstance(av.get("commentaire"), str) else av.get("commentaire", []))]},
        "mentions": {"titre": "Mentions", "blocs": [{"type": "texte", "texte": MENTION},
                                                    {"type": "texte", "texte": "Valeur exprimée net vendeur, hors honoraires de négociation et frais d'acquisition."}]},
    }
    try:  # étude de marché sourcée (marche.json), rubrique omise sans fichier
        note = M.charger(M.chemin(a.avis, a.sortie, av.get("marche")))
    except ValueError as e:
        sys.exit(f"Étude de marché refusée : {e}")
    if note:
        secs["marche_local"] = M.rubrique(note, "avm")
    if pub:
        secs["donnees_publiques"] = DP.rubrique(pub, "Le quartier en données publiques")
    client = av.get("client", {})
    rapport = {"titre": av.get("titre") or "Avis de valeur", "sous_titre": adr + (f" — pour {client['nom']}" if client.get("nom") else ""),
               "reference": av.get("reference"), "date": dv_fr,
               "valeur": {"libelle": f"Valeur estimée au {dv_fr}", "retenue": valeur, "bas": bas, "haut": haut,
                          "prix_m2": round(valeur / bien["surface"]), "mention": "Net vendeur, hors honoraires."},
               "sections": secs}
    # Même document que l'avis de valeur exporté par l'appli (forme « avis ») ; `--generique` garde la mise en page du modèle.
    rapport["app"] = APP.construire(av, bien, res, valeur, bas, haut, date_valeur, pub, MENTION)
    with open(os.path.join(a.sortie, "rapport.json"), "w", encoding="utf-8") as f:
        json.dump(rapport, f, ensure_ascii=False, indent=1)
    print(f"Valeur estimée : {euros(valeur)} ({euros(bas)} – {euros(haut)}), présentation {euros(presentation)}, "
          f"{st['n']} comparables → {a.sortie}/rapport.json")


if __name__ == "__main__":
    main()
