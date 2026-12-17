/*
 * OTC / DAIHEN TEST-Mode Program Number - core logic (JavaScript).
 *
 * Mirrors otc_program_number.py. Source: DAIHEN Digital Welding Power Supply
 * Operator's Manual (B-83614EN), Section 10.2, Table 10.2.
 *
 * Layout (binary, 15 bits):  AAA BBBB CCC DDD 01
 *   AAA  = diameter, BBBB = material, CCC = gas, DDD = welding method,
 *   last two bits are always 01. The decimal value goes on the pendant.
 */
(function (root) {
  "use strict";

  var DIAMETERS = [
    ["0.8 mm", 0], ["0.9 mm", 1], ["1.0 mm", 2],
    ["1.2 mm", 3], ["1.4 mm", 4], ["1.6 mm", 5]
  ];
  var MATERIALS = [
    ["Steel", 0], ["Steel Cored", 1], ["Stainless Steel", 2],
    ["Stainless Ferrite", 3], ["Stainless Cored", 4],
    ["Al/Mg", 5], ["Al/Pure", 6]
  ];
  var GASES = [
    ["100% CO2", 0], ["80% Ar / 20% CO2", 1],
    ["98% Ar / 2% O2", 2], ["100% Ar", 3]
  ];
  var METHODS = [
    ["DC Pulse", 0], ["DC", 1], ["DC Low Spatter", 2], ["DC Wave Pulse", 3]
  ];

  function bits(value, width) {
    var s = value.toString(2);
    while (s.length < width) s = "0" + s;
    return s;
  }

  function codeOf(table, label, name) {
    for (var i = 0; i < table.length; i++) {
      if (table[i][0] === label) return table[i][1];
    }
    throw new Error("Unknown " + name + ": " + label);
  }

  function labelOf(table, code, name, number) {
    for (var i = 0; i < table.length; i++) {
      if (table[i][1] === code) return table[i][0];
    }
    throw new Error(number + " has an undefined " + name + " code.");
  }

  function encode(diameter, material, gas, method) {
    var groups = [
      bits(codeOf(DIAMETERS, diameter, "diameter"), 3),
      bits(codeOf(MATERIALS, material, "material"), 4),
      bits(codeOf(GASES, gas, "gas"), 3),
      bits(codeOf(METHODS, method, "method"), 3),
      "01"
    ];
    return {
      diameter: diameter, material: material, gas: gas, method: method,
      binary: groups.join(" "),
      decimal: parseInt(groups.join(""), 2)
    };
  }

  function decode(number) {
    if (!Number.isInteger(number) || number < 0 || number > 32767) {
      throw new Error("Program number must be a whole number from 0 to 32767.");
    }
    var raw = bits(number, 15);
    if (raw.slice(13) !== "01") {
      throw new Error(number + " is not a valid TEST-mode program number " +
                      "(it must end in binary 01).");
    }
    return encode(
      labelOf(DIAMETERS, parseInt(raw.slice(0, 3), 2), "diameter", number),
      labelOf(MATERIALS, parseInt(raw.slice(3, 7), 2), "material", number),
      labelOf(GASES, parseInt(raw.slice(7, 10), 2), "gas", number),
      labelOf(METHODS, parseInt(raw.slice(10, 13), 2), "method", number)
    );
  }

  var api = {
    DIAMETERS: DIAMETERS, MATERIALS: MATERIALS, GASES: GASES, METHODS: METHODS,
    encode: encode, decode: decode
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else {
    root.OTCProgramNumber = api;
  }
})(this);
