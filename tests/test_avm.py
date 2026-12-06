import json
import os
import subprocess
import sys
import tempfile
import unittest

ICI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(ICI), "avm")
sys.path.insert(0, ICI)
from fixtures import LAT, LON, fabriquer  # noqa: E402


def lancer(bien, marche=None, choix=None, rapport=False, refus=False, **avis):
    tmp = tempfile.mkdtemp()
    if marche is not None:
        with open(os.path.join(tmp, "marche.json"), "w", encoding="utf-8") as f:
            json.dump(marche, f)
    av = {"date": "2026-01-15", "horloge": "2026-01-15T10:00:00Z", "dvf_csv": [fabriquer(os.path.join(tmp, "dvf.csv"))],
          "bien": {"adresse": "1 rue de Test, 75011 Paris", "type": "appartement", "surface": 62, "pieces": 3,
                   "etage": 2, "ascenseur": True, "etat": "bon", "dpe": "D", "lat": LAT, "lon": LON,
                   "code_commune": "75111", **bien}}
    if choix:
        av["comparables_choix"] = choix
    av.update(avis)
    p = os.path.join(tmp, "avis.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(av, f)
    s = os.path.join(tmp, "s")
    r = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "avis.py"), p, "--sortie", s, "--hors-ligne"], capture_output=True, text=True)
    if refus:
        return r
    assert r.returncode == 0, r.stderr
    with open(os.path.join(s, "resultat.json"), encoding="utf-8") as f:
        res = json.load(f)
    sys.path.insert(0, os.path.join(SKILL, "scripts"))
    from immo_commun import rapport as R
    with open(os.path.join(s, "rapport.json"), encoding="utf-8") as f:
        rap = json.load(f)
    R.pdf(rap, {}, {"nom": "Agence Test", "mentions_legales": "Carte T test"}, os.path.join(s, "avis.pdf"))
    if rapport:
        with open(os.path.join(s, "comparables.json"), encoding="utf-8") as f:
            res["_comparables"] = json.load(f)
        res["_rapport"] = rap
    return res


NOTE = {"texte": "Les délais de vente approchent 80 jours [1].",
        "sources": [{"titre": "Baromètre", "url": "https://exemple.org/b", "date": "2026-09"}]}


class TestSelectionEtMarche(unittest.TestCase):
    def test_huit_a_douze_comparables_scores(self):
        r = lancer({}, rapport=True)
        n = len(r["_comparables"]["retenues"])
        self.assertTrue(8 <= n <= 12, n)
        self.assertIn("Score", r["_rapport"]["sections"]["marche"]["blocs"][-1]["colonnes"])

    def test_exclusion_par_l_agent(self):
        ex = lancer({}, rapport=True)["_comparables"]["retenues"][0]["id_mutation"]
        r = lancer({}, choix={"exclure": [ex]}, rapport=True)
        self.assertNotIn(ex, [v["id_mutation"] for v in r["_comparables"]["retenues"]])

    def test_etude_de_marche(self):
        self.assertNotIn("marche_local", lancer({}, rapport=True)["_rapport"]["sections"])
        r = lancer({}, NOTE, rapport=True)
        self.assertEqual(r["_rapport"]["sections"]["marche_local"]["titre"], "Le marché local")


class TestAvis(unittest.TestCase):
    def test_fourchette_et_presentation(self):
        r = lancer({})
        bas, haut = r["fourchette"]
        self.assertLess(bas, r["valeur"])
        self.assertGreater(haut, r["valeur"])
        self.assertGreater(r["prix_presentation"], r["valeur"])

    def test_vue_degagee_plus_chere(self):
        self.assertGreater(lancer({"vue": "degagee"})["valeur"], lancer({})["valeur"])

    def test_loft_atypique_fourchette_large(self):
        r, l = lancer({}), lancer({"type": "loft"})
        self.assertGreater(l["fourchette"][1] - l["fourchette"][0], r["fourchette"][1] - r["fourchette"][0])

    def test_dpe_g_moins_cher(self):
        self.assertLess(lancer({"dpe": "G"})["valeur"], lancer({})["valeur"])



# Réponses du dossier d'exemple d'Expertisia (10 rue Oberkampf), posées comme questions fermées.
OBERKAMPF = {"adresse": "10 rue Oberkampf, 75011 Paris", "type": "appartement", "surface": 62.4, "pieces": 3, "etage": 4,
             "etages_total": 6, "ascenseur": True, "etat": "bon", "vue": "standard", "vis_a_vis": "modere", "cote": "rue",
             "dpe": "E", "annexes": [{"categorie": "balcon", "surface": 4}], "cave": 1, "occupation": "libre",
             "bruit": "modere", "luminosite": "faible", "exposition": "nord"}


class TestMoteurApplication(unittest.TestCase):
    """L'avis passe par le moteur de l'application, le même qu'Expertisia."""

    def test_meme_valeur_qu_expertisia(self):
        """Avec les réponses du dossier d'Expertisia, l'avis remplit le formulaire de l'application comme
        l'expert l'a fait, et le moteur rend la valeur de l'application (595 233 €, banc figé), avant arrondi."""
        sys.path.insert(0, os.path.join(SKILL, "scripts"))
        import avis as AV
        from moteur_app import calculer_expertise, pont as PONT
        from moteur_app.decotes import appliquer_grille
        from moteur_app.js import date_parse
        with open(os.path.join(ICI, "moteur_app", "oberkampf.json"), encoding="utf-8") as f:
            d = json.load(f)
        now = date_parse(d["horloge"])
        av = {"finalite": "succession", "visite": "complete"}
        bien = dict(OBERKAMPF, environnement="boulevard")   # suggéré par les nuisances relevées à l'adresse
        AV.verifier_reponses(av, bien)
        dos = AV.dossier_application(av, bien, "2026-10-15")
        f_ = PONT.champs(dos, bien, "2026-10-15")
        # seule différence : le loyer de marché de l'expert (32 €/m²), que l'avis ne demande pas ; pour un
        # bien libre, la capitalisation est un contrôle sans poids et ne change pas la valeur.
        self.assertEqual({k: v for k, v in f_.items() if str(v) != str(d["entree"]["f"].get(k, ""))}, {"expLoyerMarche": ""})
        entree = dict(json.loads(json.dumps(d["entree"])), f=f_)
        r = calculer_expertise(json.loads(json.dumps(entree)), now)
        self.assertEqual(appliquer_grille(entree, r, now)["valeurFinale"], d["attendu"]["valeur_finale"])

    def test_valeur_arrondie_de_celle_du_moteur(self):
        r = lancer({"bruit": "fort"})
        self.assertEqual(r["moteur"], "application")
        self.assertEqual(r["valeur"], round(r["valeur_moteur"] / 1000) * 1000)
        self.assertEqual(r["fourchette"], [round(r["valeur"] * 0.92, -3), round(r["valeur"] * 1.08, -3)])
        self.assertLess(r["valeur"], lancer({"bruit": "calme"})["valeur"])

    def test_pas_de_reglage_libre(self):
        r = lancer({}, refus=True, decotes={"bruit": {"valeur": -0.02, "justification": "x"}})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("ne règle pas les curseurs", r.stderr)

    def test_reponse_hors_des_choix(self):
        r = lancer({"luminosite": "sombre"}, refus=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("faible, moyenne, bonne, excellente", r.stderr)


if __name__ == "__main__":
    unittest.main()
