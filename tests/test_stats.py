from gestion_notes.stats import ecart, mediane, statistiques, taux_reussite


def test_ecart():
    assert ecart([8, 12, 17]) == 9


def test_mediane():
    assert mediane([12, 8, 17]) == 12
    assert mediane([8, 10, 12, 14]) == 11


def test_taux_reussite():
    assert taux_reussite([8, 10, 12, 14]) == 0.75


def test_statistiques():
    assert statistiques([8, 10, 12, 14]) == {
        "moyenne": 11,
        "mediane": 11,
        "ecart": 6,
        "taux_reussite": 0.75,
    }
