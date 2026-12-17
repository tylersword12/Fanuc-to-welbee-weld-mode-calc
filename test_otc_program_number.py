import itertools

import pytest

from otc_program_number import (DIAMETERS, GASES, MATERIALS, METHODS, decode,
                                encode)


def test_manual_example():
    # Worked example in DAIHEN manual section 10.2
    pn = encode("1.6 mm", "Al/Pure", "100% Ar", "DC Pulse")
    assert pn.binary == "101 0110 011 000 01"
    assert pn.decimal == 22113


def test_pendant_screenshot_value():
    # 12293 shown on the CRX pendant screenshot in the FAC document
    pn = decode(12293)
    assert (pn.diameter, pn.material, pn.gas, pn.method) == (
        "1.2 mm", "Steel", "100% CO2", "DC")


def test_round_trip_all_combinations():
    seen = set()
    for combo in itertools.product(DIAMETERS, MATERIALS, GASES, METHODS):
        pn = encode(*combo)
        assert pn.decimal % 4 == 1          # always ends in binary 01
        assert pn.decimal not in seen
        seen.add(pn.decimal)
        back = decode(pn.decimal)
        assert (back.diameter, back.material, back.gas, back.method) == combo


@pytest.mark.parametrize("bad", [22112, 40000, -1])
def test_decode_rejects_invalid(bad):
    with pytest.raises(ValueError):
        decode(bad)
