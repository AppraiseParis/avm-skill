"""Avis de valeur au format de l'export de l'appli Expertisia, forme « avis » (clé "app" de rapport.json).

L'appli exporte l'avis de valeur avec genererRapportHTML et la forme _FORME.avis : page de garde,
mission, référentiel et fiabilité, identification du bien, conclusion, hypothèses et réserves,
attestation et pied de page. Ce module range les résultats de avis.py dans ces rubriques et les met en
forme comme l'appli ; il ne calcule pas de valeur. Ce que le skill ne connaît pas (visite, pièces,
signature) n'est pas inventé : la ligne porte « — », « n.d. » ou « à compléter », comme dans l'appli.

Gabarits partagés : immo_commun/gabarits/expertisia/.
"""
import datetime as dt

from immo_commun.app_format import (FIN, VIS, VIS_LIB, DROIT, SOMMAIRE, brut, date_longue, esc, fiabilite_niveau,
                                    fmt, fmtE, methode_retenue, nombre_en_lettres, numeroter, situations, ville_cp)

# Textes de la norme charte_fr de l'appli (bareme/normes.yaml du skill Expertisia).
REFERENTIEL = "Charte de l'expertise en évaluation immobilière (6ᵉ édition, novembre 2025)"
VALEUR_DEF = ("La valeur vénale est la somme d'argent estimée contre laquelle des biens et droits immobiliers seraient "
              "échangés à la date de l'évaluation, entre un acheteur consentant et un vendeur consentant, dans une transaction "
              "équilibrée, après une commercialisation adéquate, et où les parties ont, l'une et l'autre, agi en toute "
              "connaissance, prudemment et sans pression (Charte de l'expertise en évaluation immobilière).")
EXPRESSION = "Net vendeur — hors droits de mutation et frais d'acquisition."
CONFORMITE = ("Établie selon les méthodes de la Charte, sans conformité revendiquée (expert non membre d'une organisation "
              "signataire).")
RESPONSABILITE = [
    "L'expert a fondé son avis sur les documents communiqués et les informations recueillies, présumés sincères et exacts, sans en garantir l'exhaustivité.",
    "Le présent rapport est remis sous les réserves de principe et d'usage, notamment quant aux défauts et vices cachés du bien au jour de la visite. La mission n'a pas comporté de vérification du fonctionnement des équipements ni d'étude technique de l'immeuble (fondations, planchers, couvertures, murs, canalisations), lesquelles supposeraient des sondages destructifs non prévus à la mission.",
    "En l'absence de visite intérieure complète, la valeur est donnée sous réserve de l'état réel non apparent (structure, installations, désordres cachés).",
    "Les coûts de travaux éventuellement provisionnés sont donnés à titre indicatif ; seuls des devis de professionnels permettraient de les chiffrer précisément.",
    "La valeur est exprimée en net vendeur, hors droits de mutation et frais d'acquisition (sauf mention contraire), dans une fourchette indicative de l'ordre de ± 10 %.",
    "Le présent rapport est établi pour la seule finalité indiquée et ne saurait être utilisé à d'autres fins ni opposé par des tiers.",
    "Le présent document forme un ensemble indissociable de pages numérotées ; toute reproduction partielle ou tronquée le rend caduc et non opposable à l'expert.",
    "Le présent rapport ne pourra être cité, en tout ou partie, ni mentionné dans aucun document, circulaire ou déclaration destinés à être publiés, et ne pourra être publié d'une quelconque manière sans l'accord écrit préalable de l'expert quant à la forme et aux circonstances de cette publication.",
    "La valeur effectivement obtenue lors d'une transaction peut différer de la valeur rapportée, selon l'habileté des parties, l'urgence à conclure ou d'éventuelles valeurs de convenance.",
]
CERTIF = ["Les faits exposés dans le présent rapport sont exacts à ma connaissance.",
          "Les analyses et conclusions n'engagent que l'expert soussigné et sont impartiales.",
          "L'expert n'a aucun intérêt dans le bien objet du présent rapport."]
INDEPENDANCE = ("L'évaluateur déclare avoir conduit la présente mission en toute indépendance et objectivité. Il atteste "
                "n'avoir aucun intérêt, présent ou futur, dans le bien évalué, ni de lien avec les parties susceptible "
                "d'affecter son impartialité. Sa rémunération n'est pas liée au résultat de l'évaluation. L'évaluateur "
                "dispose des compétences et de l'expérience requises pour la nature et l'usage de cette mission.")


def fiabilite(res, visite):
    """Même barème que le skill Expertisia (expertise.fiabilite), sans les pièces lues."""
    pts, det = 40, []
    n = res["stats"]["n"]
    if n >= 15:
        pts += 20; det.append(f"+20 : {n} ventes comparables")
    elif n >= 8:
        pts += 12; det.append(f"+12 : {n} ventes comparables")
    else:
        pts += 4; det.append(f"+4 : seulement {n} ventes comparables")
    d = res.get("dispersion")
    if d is not None and d < 0.20:
        pts += 10; det.append(f"+10 : ventes homogènes (écart interquartile {d:.0%} de la médiane)")
    elif d is not None:
        det.append(f"+0 : ventes dispersées (écart interquartile {d:.0%})")
    if (res.get("rayon_m") or 9999) <= 500:
        pts += 10; det.append(f"+10 : ventes à moins de {res['rayon_m']} m")
    else:
        det.append(f"+0 : rayon élargi à {res.get('rayon_m')} m")
    if visite == "interieure":
        pts += 15; det.append("+15 : visite intérieure complète")
    else:
        det.append("+0 : pas de visite intérieure complète")
    return min(100, pts), det


def construire(av, bien, res, valeur, bas, haut, date_valeur, pub, mention):
    adresse = bien.get("adresse_normalisee") or bien.get("adresse", "")
    adresse = adresse.replace(",", "")
    ville, cp = ville_cp(adresse)
    client = av.get("client") or {}
    fin = FIN.get(av.get("finalite"), str(av.get("finalite") or "—").capitalize())
    vis = VIS.get(av.get("visite"))
    droit = DROIT.get(av.get("droit") or "pleine_propriete", "Pleine propriété")
    loue = bool(av.get("loue"))
    type_bien = {"appartement": "Appartement", "maison": "Maison"}.get(bien.get("type"), "Logement")
    surf = bien["surface"]
    nb = res["stats"]["n"]
    S = {}

    S["cover"] = {"titre": av.get("titre") or "Avis de valeur", "type_bien": type_bien.lower(), "adresse": adresse,
                  "type_rapport": "Avis de valeur", "finalite": fin,
                  "note": "Document établi sur les éléments communiqués. La valeur est donnée sous ces réserves.",
                  "lieu_date": f"{ville}, le {date_longue(date_valeur)}"}

    apres = ("Les conditions de la visite restent à préciser." if not vis else
             "Après " + {"interieure": "s'être rendu sur place", "partielle": "une visite partielle des lieux",
                         "exterieure": "une visite extérieure"}.get(vis, "examen du dossier") + ", l'expert a rédigé le présent rapport.")
    lm = []
    if client.get("nom"):
        lm.append(["Demandeur / Mandant", esc(client["nom"])])
    lm += [["Finalité", esc(fin)], ["Date de valeur", date_longue(date_valeur)], ["Type de visite", VIS_LIB.get(vis, "n.d.")]]
    if av.get("date_visite"):
        lm.append(["Date de visite", date_longue(av["date_visite"])])
    lm += [["Niveau de rapport", "Avis de valeur"], ["Droit évalué", droit]]
    if av.get("reference"):
        lm.append(["Référence du dossier", esc(av["reference"])])
    lm += [["Nature de la mission", "Avis de valeur"], ["Situation d'occupation", "Occupé / Loué" if loue else "Libre / Vacant"]]
    S["mission"] = {"valeur_terme": "valeur vénale", "adresse": adresse, "apres_visite": apres, "lignes": lm}

    score, det = fiabilite(res, vis)
    niveau, fond = fiabilite_niveau(score)
    S["bases_valeur"] = {"referentiel": REFERENTIEL, "valeur_terme": "Valeur vénale", "valeur_def": VALEUR_DEF,
                         "cadre_hypotheses": "Hypothèses · Réserves", "expression": EXPRESSION, "conformite": CONFORMITE,
                         "fiabilite": score, "fiabilite_niveau": niveau, "fiabilite_fond": fond, "scores": [],
                         "fiabilite_detail": det, "atypique": bool(bien.get("atypique"))}

    li = [["Type", type_bien], ["Adresse", esc(adresse)]]
    if bien.get("code_commune"):
        li.append(["Commune / Code INSEE", f"{esc(ville)} / {bien['code_commune']}"])
    if bien.get("lat") is not None:
        li.append(["Coordonnées", f"{bien['lat']:.5f}, {bien['lon']:.5f}"])
    li.append(["Surface Carrez" if bien.get("type") == "appartement" else "Surface habitable", f"{brut(surf)} m²"])
    li.append(["Nombre de pièces", str(bien.get("pieces") or "—")])
    if bien.get("type") != "maison" and bien.get("etage") is not None:
        li.append(["Étage", f"{bien['etage']}/{bien.get('etages_total') or '?'}"])
    li.append(["Année de construction", str(bien.get("annee_construction") or "—")])
    if bien.get("terrain"):
        li.append(["Terrain", f"{brut(bien['terrain'])} m²"])
    rec = []
    d_pub = (pub or {}).get("dpe") or {}
    if d_pub.get("etat") == "ok":
        dd = d_pub.get("detail") or {}
        if dd.get("surface"):
            e = abs(surf - dd["surface"]) / surf
            rec.append(["Surface habitable", f"saisie {brut(surf)} m² · DPE {brut(dd['surface'])} m²"
                        + (f" <span style=\"color:#b91c1c;font-weight:600;\">⚠ écart {e:.0%}</span>" if e > 0.10 else "")])
        if bien.get("dpe") and not bien.get("dpe_source"):
            rec.append(["Étiquette énergie", f"saisie {esc(bien['dpe'])} · DPE publié {esc(d_pub['valeur'])} (n° {esc(dd.get('numero', ''))})"
                        + ("" if str(bien["dpe"]).upper() == str(d_pub["valeur"]).upper()
                           else " <span style=\"color:#b91c1c;font-weight:600;\">⚠ classe différente</span>")])
    S["identification"] = {"lignes": li, "recoupement": rec,
                           "recoupement_note": "Recoupement automatique entre la saisie et le DPE publié à l'adresse "
                                               "(ADEME). Les ⚠ signalent un écart à vérifier."}

    S["conclusion"] = {"methode_html": methode_retenue([{"id": "comparaison", "nom": "Comparaison", "poids": 1, "valeur": valeur}],
                                                       nb, loue, bool(bien.get("atypique"))),
                       "valeur_terme": "valeur vénale", "valeur": fmtE(valeur), "en_lettres": nombre_en_lettres(valeur),
                       "prix_m2": f"{fmt(round(valeur / surf))} €/m²", "bas": fmtE(bas), "haut": fmtE(haut),
                       "vente_forcee": f"{fmtE(round(valeur * 0.8))} — {fmtE(round(valeur * 0.9))}", "viager": None,
                       "situations": situations(valeur)}

    # Réserves que le dossier déclenche (_reservesConditionnelles de l'appli)
    cond = []
    if not av.get("attestation_surface"):
        cond.append("<strong>Surfaces</strong> — la superficie retenue n'est pas garantie par une attestation de mesurage "
                    "établie par un professionnel. Elle est reprise des éléments communiqués ; un métrage contradictoire "
                    "pourrait la modifier, et la valeur avec elle.")
    if not av.get("urbanisme"):
        cond.append("<strong>Urbanisme</strong> — le zonage du plan local d'urbanisme applicable n'a pas été porté au dossier. "
                    "L'évaluation retient l'usage actuel du bien et ne préjuge d'aucune constructibilité résiduelle ni "
                    "d'aucune servitude d'urbanisme.")
    cond.append("<strong>Environnement</strong> — aucune investigation de sol ni recherche de pollution n'entrait dans la "
                "mission. La valeur est exprimée <em>hors coûts de dépollution éventuels</em>.")
    pieces = av.get("pieces") or []
    doc_html = f"La présente évaluation s'appuie sur les pièces transmises ({esc(', '.join(pieces)) if pieces else 'aucune pièce justificative'})."
    resp = [r for r in RESPONSABILITE if not (vis == "interieure" and r.startswith("En l'absence de visite"))]
    S["hypotheses_reserves"] = {"conditionnelles": cond, "documents_html": doc_html,
                                "hypotheses": (av.get("hypotheses") or "").strip(), "hypotheses_titre": "Hypothèses et réserves",
                                "limitations": (av.get("limitations") or mention).strip(), "responsabilite": resp}

    S["attestation_independance"] = {"certif": CERTIF, "independance": INDEPENDANCE, "visiteur": av.get("visiteur"),
                                     "visite": vis in ("interieure", "partielle", "exterieure"),
                                     "date_visite": date_longue(av["date_visite"]) if av.get("date_visite") else None,
                                     "outils": "Calcul déterministe (barème, comparables DVF) ; aucune valeur proposée par une IA",
                                     "date": dt.date.today().strftime("%d/%m/%Y")}

    sources = ["DVF (DGFiP, Cerema)"]
    for k, lib in (("loyers_annonce", "DHUP"), ("dpe", "ADEME"), ("population", "INSEE")):
        if ((pub or {}).get(k) or {}).get("etat") == "ok":
            sources.append(lib)
    S["footer"] = {"date": dt.date.today().strftime("%d/%m/%Y"), "sources": ", ".join(sources)}

    cles, romains = numeroter(set(S), "avis")
    sections = []
    for k in cles:
        d = dict(S[k])
        d["cle"], d["romain"] = k, romains.get(k, "")
        sections.append(d)
    _ = SOMMAIRE  # l'avis n'a pas de sommaire (_FORME.avis)
    return {"gabarit": "expertisia", "forme": "avis", "titre_document": f"Avis de valeur — {adresse}", "sections": sections}
