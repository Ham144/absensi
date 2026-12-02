from app.ldap_client import USERNAME_RE, normalize_username


def test_normalize_strips_domain_and_case():
    assert normalize_username("CSI\\Joko") == "joko"
    assert normalize_username("csi\\andi.p") == "andi.p"
    assert normalize_username("  Budi  ") == "budi"


def test_username_pattern():
    assert USERNAME_RE.match(normalize_username("user.name-1"))
    assert not USERNAME_RE.match(normalize_username("bad user"))
