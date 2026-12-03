import pytest

from gestion_notes.notes import admis, mention, moyenne


def test_moyenne_simple():
    assert moyenne([10, 12, 14]) == 12


def test_mentions():
    assert mention(8) == "Ajourné"
    assert mention(11) == "Passable"
    assert mention(13) == "Assez bien"
    assert mention(15) == "Bien"
    assert mention(17.5) == "Très bien"


def test_admis():
    assert admis(10)
    assert not admis(9.99)


def test_mention_excellent():
    assert mention(17.99) == "Très bien"
    assert mention(18) == "Excellent"
    assert mention(20) == "Excellent"


def test_mention_excellent_moyenne_arrondie():
    assert moyenne([18, 18, 17.99]) == 18
    assert mention(moyenne([18, 18, 17.99])) == "Excellent"


def test_moyenne_liste_vide():
    with pytest.raises(ValueError, match="aucune note"):
        moyenne([])


def test_moyenne_ponderee():
    assert moyenne([10, 20], coefficients=[1, 3]) == 17.5
    assert moyenne([12, 15], coefficients=None) == moyenne([12, 15])


def test_moyenne_ponderee_erreurs():
    with pytest.raises(ValueError, match="coefficients"):
        moyenne([10, 12], coefficients=[1])
    with pytest.raises(ValueError, match="nulle"):
        moyenne([10, 12], coefficients=[0, 0])
