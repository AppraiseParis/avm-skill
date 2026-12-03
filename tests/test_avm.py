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


def lancer(bien, marche=None, choix=None, rapport=False):
    tmp = tempfile.mkdtemp()
    if marche is not None:
        with open(os.path.join(tmp, "marche.json"), "w", encoding="utf-8") as f:
            json.dump(marche, f)
    av = {"date": "2026-01-15", "dvf_csv": [fabriquer(os.path.join(tmp, "dvf.csv"))],
          "bien": {"adresse": "1 rue de Test, 75011 Paris", "type": "appartement", "surface": 62, "pieces": 3,
                   "etage": 2, "ascenseur": True, "etat": "bon", "dpe": "D", "lat": LAT, "lon": LON,
                   "code_commune": "75111", **bien}}
    if choix:
        av["comparables_choix"] = choix
    p = os.path.join(tmp, "avis.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(av, f)
    s = os.path.join(tmp, "s")
    r = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "avis.py"), p, "--sortie", s, "--hors-ligne"], capture_output=True, text=True)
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


if __name__ == "__main__":
    unittest.main()
