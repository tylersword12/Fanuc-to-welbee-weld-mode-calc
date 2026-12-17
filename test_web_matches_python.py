"""Checks that the JavaScript version (web/, Android) gives the same numbers
as the Python version for every combination. Skipped if Node.js is missing."""

import itertools
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from otc_program_number import DIAMETERS, GASES, MATERIALS, METHODS, encode

JS = Path(__file__).parent / "web" / "otc-program-number.js"


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not installed")
def test_js_matches_python():
    combos = list(itertools.product(DIAMETERS, MATERIALS, GASES, METHODS))
    script = (
        f"const P = require({json.dumps(str(JS))});"
        f"const combos = {json.dumps(combos)};"
        "console.log(JSON.stringify(combos.map(c => {"
        "  const r = P.encode(...c);"
        "  return [r.decimal, r.binary, P.decode(r.decimal).decimal];"
        "})));"
    )
    out = subprocess.run(["node", "-e", script], capture_output=True,
                         text=True, check=True).stdout
    for combo, (dec, binary, round_trip) in zip(combos, json.loads(out)):
        expected = encode(*combo)
        assert dec == expected.decimal, combo
        assert binary == expected.binary, combo
        assert round_trip == dec, combo
