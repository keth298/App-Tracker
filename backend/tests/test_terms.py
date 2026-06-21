from app.services.terms import detect_term, TERMS


def test_terms_constant():
    assert TERMS == ["Summer 2026", "Fall 2026", "Spring 2027", "Summer 2027"]


def test_detect_explicit_summer_2027():
    assert detect_term("Summer 2027 Intern - Software Engineer") == "Summer 2027"


def test_detect_explicit_fall_2026():
    assert detect_term("Software Engineer Internship, September-December 2026") == "Fall 2026"


def test_detect_explicit_spring_2027():
    assert detect_term("Spring 2027 Co-op, Data Engineering") == "Spring 2027"


def test_detect_summer_2026():
    assert detect_term("2026 Summer Intern, Fullstack") == "Summer 2026"


def test_detect_bare_2027_is_summer():
    assert detect_term("2027 Engineering Summer Analyst") == "Summer 2027"


def test_detect_returns_default_when_unknown():
    assert detect_term("Generalist Intern", default="Summer 2026") == "Summer 2026"
    assert detect_term("Generalist Intern") is None
