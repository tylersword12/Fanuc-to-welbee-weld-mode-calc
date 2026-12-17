"""
OTC / DAIHEN TEST-Mode Program Number - core logic.

Source: DAIHEN Digital Welding Power Supply Operator's Manual (B-83614EN),
Section 10.2, "Table 10.2 Setting Number for Program Number", used with a
FANUC CRX robot in Weld Mode #999 (TEST MODE).

Program number layout (binary, 15 bits):

    AAA  BBBB  CCC  DDD  01
    |    |     |    |    +-- always "01"
    |    |     |    +------- Welding method (3 bits)
    |    |     +------------ Gas            (3 bits)
    |    +------------------ Material       (4 bits)
    +----------------------- Diameter       (3 bits)

The binary number is converted to decimal, and that decimal value is what gets
typed into "Program Number" on the teach pendant.

This module has no GUI or third-party dependencies, so the same logic can be
reused for a desktop .exe, an Android app, or a web page.
"""

from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Table 10.2 - option label -> code value
# (codes in the manual are written in binary: 0, 1, 10, 11, 100, 101, 110)
# ---------------------------------------------------------------------------

DIAMETERS: dict[str, int] = {
    "0.8 mm": 0b000,
    "0.9 mm": 0b001,
    "1.0 mm": 0b010,
    "1.2 mm": 0b011,
    "1.4 mm": 0b100,
    "1.6 mm": 0b101,
}

MATERIALS: dict[str, int] = {
    "Steel": 0b0000,
    "Steel Cored": 0b0001,
    "Stainless Steel": 0b0010,
    "Stainless Ferrite": 0b0011,
    "Stainless Cored": 0b0100,
    "Al/Mg": 0b0101,
    "Al/Pure": 0b0110,
}

GASES: dict[str, int] = {
    "100% CO2": 0b000,
    "80% Ar / 20% CO2": 0b001,
    "98% Ar / 2% O2": 0b010,
    "100% Ar": 0b011,
}

METHODS: dict[str, int] = {
    "DC Pulse": 0b000,
    "DC": 0b001,
    "DC Low Spatter": 0b010,
    "DC Wave Pulse": 0b011,
}

# Field widths in bits
DIA_BITS, MAT_BITS, GAS_BITS, METH_BITS, TAIL_BITS = 3, 4, 3, 3, 2
TAIL = 0b01


@dataclass(frozen=True)
class ProgramNumber:
    diameter: str
    material: str
    gas: str
    method: str
    decimal: int
    binary: str          # grouped, e.g. "101 0110 011 000 01"

    @property
    def binary_plain(self) -> str:
        return self.binary.replace(" ", "")


def _bits(value: int, width: int) -> str:
    return format(value, f"0{width}b")


def encode(diameter: str, material: str, gas: str, method: str) -> ProgramNumber:
    """Build the program number from the four selections."""
    try:
        a = DIAMETERS[diameter]
        b = MATERIALS[material]
        c = GASES[gas]
        d = METHODS[method]
    except KeyError as exc:
        raise ValueError(f"Unknown option: {exc.args[0]!r}") from None

    groups = [
        _bits(a, DIA_BITS),
        _bits(b, MAT_BITS),
        _bits(c, GAS_BITS),
        _bits(d, METH_BITS),
        _bits(TAIL, TAIL_BITS),
    ]
    binary = " ".join(groups)
    return ProgramNumber(diameter, material, gas, method,
                         int("".join(groups), 2), binary)


def decode(number: int) -> ProgramNumber:
    """Turn a program number read off a pendant back into its settings."""
    if not 0 <= number < 2 ** 15:
        raise ValueError("Program number must be between 0 and 32767.")
    raw = _bits(number, 15)
    if raw[-2:] != "01":
        raise ValueError(f"{number} is not a valid TEST-mode program number "
                         f"(last two bits are {raw[-2:]}, expected 01).")

    a = int(raw[0:3], 2)
    b = int(raw[3:7], 2)
    c = int(raw[7:10], 2)
    d = int(raw[10:13], 2)

    def lookup(table: dict[str, int], code: int, name: str) -> str:
        for label, value in table.items():
            if value == code:
                return label
        raise ValueError(f"{number} has an undefined {name} code "
                         f"({_bits(code, 4 if name == 'material' else 3)}).")

    return encode(lookup(DIAMETERS, a, "diameter"),
                  lookup(MATERIALS, b, "material"),
                  lookup(GASES, c, "gas"),
                  lookup(METHODS, d, "method"))


if __name__ == "__main__":
    # Worked example from the manual: 1.6 mm, Al/Pure, 100% Ar, DC Pulse -> 22113
    pn = encode("1.6 mm", "Al/Pure", "100% Ar", "DC Pulse")
    print(pn.binary, "=", pn.decimal)
