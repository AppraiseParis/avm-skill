#!/usr/bin/env python3
"""Avis de valeur d'un logement, pour une agence ou un mandataire.

  python scripts/avis.py avis.json [--sortie sortie/] [--hors-ligne]

Entrée : avis.json (voir exemples/avis-exemple.json). Sorties dans --sortie :
  comparables.json  ventes DVF retenues et écartées
  dvf-application.json / cerema.json  ventes lues (réutilisées si on relance, mêmes mutations)
  resultat.json     chiffres et détail du calcul
  rapport.json      contenu de l'avis, à mettre en forme avec immo_commun.rapport

Les nombres sortent du moteur de l'application Expertisia (copie dans moteur_app/), sans autre calcul.
Le modèle de langage rédige les commentaires qualitatifs, jamais un prix.
"""
import argparse
import datetime as dt
import json
import os
import sys
import threading

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
RACINE = os.path.dirname(ICI)

from immo_commun import comparaison as C  # noqa: E402
from immo_commun import dvf as D  # noqa: E402
from immo_commun import marche as M  # noqa: E402
from immo_commun import donnees as DP  # noqa: E402
from immo_commun import secteur as SE  # noqa: E402
from immo_commun import types_bien as TB  # noqa: E402
from immo_commun.rapport import euros, nombre  # noqa: E402
import app_avis as APP  # noqa: E402
from moteur_app import bareme as BA  # noqa: E402
from moteur_app import pont as PONT  # noqa: E402
from moteur_app import rapport as RAPP  # noqa: E402
from moteur_app import selection as SEL  # noqa: E402

# Questions fermées de l'avis : chaque réponse place le curseur de l'application à sa valeur pré-remplie.
# L'agent choisit une réponse ; il ne règle pas le pourcentage (réservé à l'expert, skill Expertisia).
QUESTIONS = {k: PONT.OPTIONS[i] for k, i in PONT.SELECTS.items()
             if k in ("etat", "vue", "vis_a_vis", "cote", "bruit", "luminosite", "exposition", "standing",
                      "environnement", "qualite_rue", "parties_communes", "hauteur")}
QUESTIONS.update(dpe=list("ABCDEFG"), occupation=["libre", "loue"], parking=[0, 1, 2])
OUI_NON = ("ascenseur", "cave", "piscine", "copro_fragile", "gros_travaux_prevus", "adresse_prime")

MENTION = ("Le présent avis de valeur est établi par un professionnel de la transaction à partir des "
           "informations communiquées et des ventes publiées (DVF). Il ne constitue pas une expertise en "
           "valeur vénale au sens de la Charte de l'expertise et n'est pas opposable à des tiers.")


def verifier_reponses(av, bien):
    """Refuse une réponse hors des choix proposés et tout réglage libre d'un curseur."""
    if av.get("decotes") or bien.get("ajustements"):
        sys.exit("Avis refusé : l'avis de valeur ne règle pas les curseurs à la main ; répondez aux questions "
                 "(le réglage fin est celui de l'expert, skill Expertisia).")
    err = []
    for k, choix in QUESTIONS.items():
        v = bien.get(k)
        if v in (None, "", []):
            continue
        if (str(v).upper() if k == "dpe" else v) not in choix and str(v) not in [str(c) for c in choix]:
            err.append(f"{k} = {v!r} : réponses possibles {', '.join(str(c) for c in choix if c != '')}")
    for k in OUI_NON:
        if bien.get(k) not in (None, True, False, 0, 1):
            err.append(f"{k} = {bien[k]!r} : oui (true) ou non (false)")
    if err:
        sys.exit("Réponse hors des choix proposés :\n- " + "\n- ".join(err))


def tableau_curseurs(res):
    """Curseurs de la grille de l'application placés par les réponses, puis le passage à la valeur."""
    lignes = [[l["libelle"], f"{l['retenue'] * 100:+.1f} %".replace(".", ","),
               "non cumulé en entier avec un facteur voisin" if l.get("non_cumul") else ""] for l in res["lignes_bareme"]]
    lignes += [[lib, euros(round(v)), ""] for lib, v in res.get("cascade") or [] if lib in ("Valeur de marché brute",)]
    return {"type": "tableau", "colonnes": ["Critère", "Effet", "Remarque"],
            "lignes": lignes or [["—", "aucun", "bien conforme à la référence des ventes"]], "largeurs": [0.45, 0.15, 0.40],
            "note": "Chaque réponse place le curseur à la valeur que propose la grille de l'application Expertisia ; "
                    "les facteurs corrélés ne se cumulent pas (le plus fort en entier, le suivant à moitié)."}


def dossier_application(av, bien, date_valeur):
    """L'avis au format du dossier d'Expertisia : mêmes réponses, même formulaire de l'application."""
    dos = {"mission": {"finalite": av.get("finalite") or "vente", "date_valeur": date_valeur, "visite": av.get("visite")},
           "bien": bien, "droit": {"type": "pleine_propriete"}, "comparables_choix": av.get("comparables_choix")}
    if av.get("horloge"):
        dos["horloge"] = av["horloge"]
    return dos


def _lecteur_cerema(chemin):
    """Lecteur de l'API DVF du Cerema dont les réponses restent dans la sortie : une relance relit
    exactement les mêmes mutations."""
    memo, verrou = {}, threading.Lock()
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            memo = json.load(f)

    def lire(loc, annee, codtype, s_min, s_max):
        k = f"{loc}|{annee}|{codtype}|{s_min}|{s_max}"
        if k in memo:
            return [dict(m) for m in memo[k]]
        r = SEL.geomutations_cerema(loc, annee, codtype, s_min, s_max)
        if r:   # une réponse vide (année pas encore publiée, panne) n'est pas gardée
            with verrou:
                memo[k] = r
                with open(chemin, "w", encoding="utf-8") as f:
                    json.dump(memo, f, ensure_ascii=False)
        return [dict(m) for m in r]
    return lire


def moteur_application(a, av, bien, pub, date_valeur):
    """Valeur du moteur de l'application (le même qu'Expertisia), sur les réponses aux questions fermées.

    Ventes : celles fournies (`dvf_fichiers`), sinon, dans Paris, les lignes DVF du carré de 1 km (base
    interne de l'application), sinon l'API DVF du Cerema en cascade de rayons, comme l'application."""
    dos = dossier_application(av, bien, date_valeur)
    base = os.path.dirname(os.path.abspath(a.avis))
    fournis = av.get("dvf_fichiers") or av.get("dvf_csv")
    lire = None if a.hors_ligne else _lecteur_cerema(os.path.join(a.sortie, "cerema.json"))
    cache = os.path.join(a.sortie, "dvf-application.json")
    if fournis:   # ventes fournies (hors ligne) : elles rejouent la route de l'application
        lignes = D.lire([c if os.path.isabs(c) else os.path.join(base, c) for c in fournis])
    elif os.path.exists(cache):
        with open(cache, encoding="utf-8") as f:
            lignes = json.load(f)
    elif not a.hors_ligne and SEL.dans_base_interne(bien["lat"], bien["lon"]):
        an = dt.date.today().year
        lignes = D.charger(annees=range(an - 2, an + 1), lat=bien["lat"], lon=bien["lon"], rayon=1000)
        with open(cache, "w", encoding="utf-8") as f:
            json.dump(lignes, f, ensure_ascii=False)
    else:
        lignes = None
    try:
        return PONT.evaluer(dos, bien, pub, date_valeur, lignes, en_ligne=not a.hors_ligne, lire=lire)
    except PONT.ChampInconnu as e:
        sys.exit(f"Avis refusé : {e}.")
    except PONT.CalculImpossible as e:
        sys.exit(f"Calcul arrêté : {e}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Avis de valeur")
    ap.add_argument("avis")
    ap.add_argument("--sortie", default="sortie")
    ap.add_argument("--hors-ligne", action="store_true", help="sans carte ni données publiques (aucun appel réseau hors DVF)")
    a = ap.parse_args(argv)
    os.makedirs(a.sortie, exist_ok=True)
    with open(a.avis, encoding="utf-8") as f:
        av = json.load(f)
    bien = av["bien"]
    try:
        TB.normaliser(bien)
    except TB.TypeNonCouvert as e:
        sys.exit(f"Avis refusé : {e}. L'avis de valeur traite les appartements et les maisons.")
    verifier_reponses(av, bien)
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
    APPM = moteur_application(a, av, bien, pub, date_valeur)
    ra, info = APPM["resultat"], APPM["info"]
    ret, ec = RAPP.comparables(APPM["comparables"])
    st_ = RAPP.stats(ret)
    lignes = RAPP.lignes_decotes(APPM["grille"], {}, {}, {})
    for l in lignes:
        l.update(critere=l["cle"], libelle=f"{l['famille']} : {l['item']}", option_libelle="d'après vos réponses",
                 coef=round(1 + l["retenue"], 4), impact_pct=round(l["retenue"] * 100, 1), source="grille de l'application")
    zone = BA.zone_tension(APPM["entree"]["st"])
    rayon = (1000 if info.get("route") == "base" else
             None if info.get("rayon") in (None, "commune") else int(info["rayon"]) * 1000)
    perim = ("à moins de 1 km" if info.get("route") == "base" else
             "dans la commune" if info.get("rayon") == "commune" else f"dans un rayon de {info.get('rayon')} km")
    res = {"valeur": APPM["valeur"], "stats": st_, "comparables": ret, "ecartees": ec, "rayon_m": rayon,
           "lignes_bareme": lignes, "zone": zone, "zone_source": "tension du marché lue par l'application",
           "surface_ponderee": ra.get("surfaceUtilePonderee"), "indexation": APPM["meta"].get("tauxAnnuelSecteur"),
           "dispersion": round((st_["q3"] - st_["q1"]) / st_["mediane"], 3) if st_.get("mediane") else None,
           "marche": {"n": len(APPM["comparables"])}, "detail": list(ra.get("detailComp") or []),
           "cascade": APPM["grille"]["etapes"], "ventes_source": info,
           "fiabilite": ra.get("scoreFiabilite"), "fiabilite_detail": list(ra.get("fiabiliteDetails") or [])}
    with open(os.path.join(a.sortie, "comparables.json"), "w", encoding="utf-8") as f:
        json.dump({"retenues": ret, "ecartees": ec}, f, ensure_ascii=False, indent=1)
    valeur, (bas, haut) = APPM["valeur"], APPM["fourchette"]
    # Marge de négociation de l'application (prix affiché → prix signé) selon la tension du marché
    marge = BA.NEGO_MARGE[zone]
    presentation = C.arrondi(valeur / (1 - marge), 5000)

    resultat = {"valeur": valeur, "fourchette": [bas, haut], "prix_presentation": presentation, "marge_negociation": marge,
                "donnees_publiques": pub, "moteur_application": {"entree": APPM["entree"], "resultat": ra,
                                                                 "horloge_ms": APPM["horloge"]},
                **{k: res[k] for k in res if k not in ("comparables", "valeur")}}
    with open(os.path.join(a.sortie, "resultat.json"), "w", encoding="utf-8") as f:
        json.dump(resultat, f, ensure_ascii=False, indent=1)

    lib_type = {"appartement": "Appartement", "maison": "Maison"}.get(bien.get("type"), "Logement")
    adr = bien.get("adresse_normalisee") or bien.get("adresse", "")
    desc = [["Adresse", adr], ["Type", lib_type], ["Surface", f"{nombre(bien['surface'], 2)} m²"],
            ["Pièces", str(bien.get("pieces") or "—")]]
    if bien.get("type") != "maison" and bien.get("etage") is not None:
        desc.append(["Étage", f"{bien['etage']} / {bien.get('etages_total') or '?'}, {'avec' if bien.get('ascenseur') else 'sans'} ascenseur"])
    if bien.get("etat"):
        desc.append(["État", BA.EXPERTISE_COEFS["etat_label"].get(bien["etat"], bien["etat"])])
    for k, lib in (("dpe", "DPE"), ("terrain", "Terrain (m²)")):
        if bien.get(k):
            desc.append([lib, str(bien[k]) + (f" (prérempli depuis la {bien['dpe_source']})" if k == "dpe" and bien.get("dpe_source") else "")])
    if bien.get("annexes"):
        desc.append(["Extérieurs", ", ".join(f"{x.get('categorie', '').capitalize()} {nombre(float(x.get('surface') or 0), 1)} m²" for x in bien["annexes"])])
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
                                       f"{(res.get('marche') or {}).get('n', st['n'])} ventes du même type {perim} "
                                       f"(proximité, date, surface, pièces) : médiane {nombre(st['mediane'])} €/m² ramenée au {dv_fr} "
                                       f"(la moitié des ventes entre {nombre(st['q1'])} et {nombre(st['q3'])} €/m²)."}]
            + ([{"type": "image", "chemin": carte_c, "hauteur_max_mm": 95,
                 "legende": "Ventes retenues, numérotées comme dans le tableau. Repère rouge : le bien. Fond : Plan IGN."}] if carte_c else [])
            + [C.tableau_selection(res["comparables"], 15)]},
        "ajustements": {"titre": "Ce qui distingue le bien", "blocs": [tableau_curseurs(res)]},
        "commentaire": {"titre": "L'avis de l'agent", "blocs": [{"type": "texte", "texte": t} for t in
                                                              ([av["commentaire"]] if isinstance(av.get("commentaire"), str) else av.get("commentaire", []))]},
        "mentions": {"titre": "Mentions", "blocs": [{"type": "texte", "texte": MENTION},
                                                    {"type": "texte", "texte": "Valeur exprimée net vendeur, hors honoraires de négociation et frais d'acquisition."}]
},
    }
    try:  # étude de marché sourcée (marche.json), rubrique omise sans fichier
        note = M.charger(M.chemin(a.avis, a.sortie, av.get("marche")))
    except ValueError as e:
        sys.exit(f"Étude de marché refusée : {e}")
    if note:
        secs["marche_local"] = M.rubrique(note, "avm")
    if pub:
        secs["donnees_publiques"] = DP.rubrique(pub, "Le quartier en données publiques")
    if pub and av.get("note_secteur"):  # Note de secteur renta.immo : au choix de l'agent, hors calcul
        _ns = SE.note(pub)
        if _ns:
            secs["note_secteur"] = SE.rubrique(_ns)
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
