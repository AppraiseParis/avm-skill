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


def lancer(bien):
    tmp = tempfile.mkdtemp()
    av = {"date": "2026-01-15", "dvf_csv": [fabriquer(os.path.join(tmp, "dvf.csv"))],
          "bien": {"adresse": "1 rue de Test, 75011 Paris", "type": "appartement", "surface": 62, "pieces": 3,
                   "etage": 2, "ascenseur": True, "etat": "bon", "dpe": "D", "lat": LAT, "lon": LON,
                   "code_commune": "75111", **bien}}
    p = os.path.join(tmp, "avis.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(av, f)
    s = os.path.join(tmp, "s")
    r = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "avis.py"), p, "--sortie", s], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    with open(os.path.join(s, "resultat.json"), encoding="utf-8") as f:
        res = json.load(f)
    sys.path.insert(0, os.path.join(SKILL, "scripts"))
    from immo_commun import rapport as R
    with open(os.path.join(s, "rapport.json"), encoding="utf-8") as f:
        rap = json.load(f)
    R.pdf(rap, {}, {"nom": "Agence Test", "mentions_legales": "Carte T test"}, os.path.join(s, "avis.pdf"))
    return res


class TestAvis(unittest.TestCase):
    def test_fourchette_et_presentation(self):
        r = lancer({})
        bas, haut = r["fourchette"]
        self.assertLess(bas, r["valeur"])
        self.assertGreater(haut, r["valeur"])
        self.assertGreater(r["prix_presentation"], r["valeur"])

    def test_vue_degagee_plus_chere(self):
        self.assertGreater(lancer({"vue": "degagee"})["valeur"], lancer({})["valeur"])

    def test_dpe_g_moins_cher(self):
        self.assertLess(lancer({"dpe": "G"})["valeur"], lancer({})["valeur"])


if __name__ == "__main__":
    unittest.main()
