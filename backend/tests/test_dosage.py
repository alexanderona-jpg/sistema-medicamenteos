from models.dosage import Dosage


def test_dosage_str_without_form():
    """Verify dosage strings omit the form when not provided."""

    d = Dosage(amount=500, unit="mg")
    assert str(d) == "500|mg"


def test_dosage_str_with_form():
    """Verify dosage strings include the dosage form when present."""

    d = Dosage(amount=2.5, unit="ml", form="tablet")
    assert str(d) == "2.5|ml|tablet"


def test_from_string_without_form():
    """Verify dosage objects can be created from basic dosage strings."""
    d = Dosage.from_string("500|mg")

    assert isinstance(d, Dosage)
    assert d.amount == 500
    assert d.unit == "mg"
    assert d.form is None


def test_from_string_with_form():
    """Verify dosage objects can be created from dosage strings with forms."""

    d = Dosage.from_string("2.5|ml|capsule")

    assert isinstance(d, Dosage)
    assert d.amount == 2.5
    assert d.unit == "ml"
    assert d.form == "capsule"


def test_from_string_empty_returns_none():
    """Verify empty dosage strings return None."""

    assert Dosage.from_string("") is None
    assert Dosage.from_string(None) is None


def test_round_trip_serialisation():
    """Verify dosage objects support round-trip serialisation."""

    original = Dosage(amount=137.5, unit="mg", form="tablet")
    s = str(original)
    restored = Dosage.from_string(s)

    assert restored is not None

    assert restored.amount == original.amount
    assert restored.unit == original.unit 
    assert restored.form == original.form 
