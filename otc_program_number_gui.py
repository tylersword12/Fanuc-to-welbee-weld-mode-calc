"""
OTC / DAIHEN TEST-Mode Program Number Calculator - desktop GUI (Tkinter).

Pick wire diameter, wire type, gas and welding method; the program number to
enter on the FANUC CRX teach pendant (Weld Mode #999 TEST MODE) is shown
in decimal, along with its binary breakdown.

Run:        python otc_program_number_gui.py
Build .exe: pyinstaller --onefile --windowed --name OTC_Program_Number otc_program_number_gui.py
"""

import tkinter as tk
from tkinter import ttk

from otc_program_number import (DIAMETERS, GASES, MATERIALS, METHODS,
                                decode, encode)

APP_TITLE = "OTC TEST Mode Program Number"


class App(ttk.Frame):
    def __init__(self, master: tk.Tk):
        super().__init__(master, padding=16)
        self.grid(sticky="nsew")
        master.columnconfigure(0, weight=1)
        master.rowconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        big = ("Segoe UI", 28, "bold")
        mono = ("Consolas", 13)

        # --- selections ------------------------------------------------------
        ttk.Label(self, text="Select weld conditions",
                  font=("Segoe UI", 11, "bold")).grid(row=0, column=0,
                                                       columnspan=2, sticky="w",
                                                       pady=(0, 8))

        self.vars = {}
        fields = [
            ("Wire type (material)", "material", MATERIALS, "Steel"),
            ("Wire diameter", "diameter", DIAMETERS, "1.2 mm"),
            ("Shielding gas", "gas", GASES, "80% Ar / 20% CO2"),
            ("Welding method (mode)", "method", METHODS, "DC Pulse"),
        ]
        for row, (label, key, table, default) in enumerate(fields, start=1):
            ttk.Label(self, text=label).grid(row=row, column=0, sticky="w",
                                             padx=(0, 12), pady=4)
            var = tk.StringVar(value=default)
            box = ttk.Combobox(self, textvariable=var, values=list(table),
                               state="readonly", width=24)
            box.grid(row=row, column=1, sticky="ew", pady=4)
            box.bind("<<ComboboxSelected>>", lambda _e: self.update_result())
            self.vars[key] = var

        ttk.Separator(self).grid(row=5, column=0, columnspan=2, sticky="ew",
                                 pady=12)

        # --- result ----------------------------------------------------------
        ttk.Label(self, text="Program Number (enter on pendant):").grid(
            row=6, column=0, columnspan=2, sticky="w")
        self.decimal_var = tk.StringVar()
        ttk.Label(self, textvariable=self.decimal_var, font=big,
                  foreground="#0b5cad").grid(row=7, column=0, sticky="w")
        ttk.Button(self, text="Copy", command=self.copy).grid(
            row=7, column=1, sticky="e")

        ttk.Label(self, text="Binary  (Dia | Material | Gas | Method | 01):").grid(
            row=8, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self.binary_var = tk.StringVar()
        ttk.Label(self, textvariable=self.binary_var, font=mono).grid(
            row=9, column=0, columnspan=2, sticky="w")

        ttk.Label(self, text="Use with Weld Mode #999 (TEST MODE).",
                  foreground="#666").grid(row=10, column=0, columnspan=2,
                                          sticky="w", pady=(6, 0))

        ttk.Separator(self).grid(row=11, column=0, columnspan=2, sticky="ew",
                                 pady=12)

        # --- reverse lookup --------------------------------------------------
        ttk.Label(self, text="Decode an existing program number:").grid(
            row=12, column=0, columnspan=2, sticky="w")
        self.decode_entry = ttk.Entry(self, width=10)
        self.decode_entry.grid(row=13, column=0, sticky="w", pady=4)
        self.decode_entry.bind("<Return>", lambda _e: self.do_decode())
        ttk.Button(self, text="Decode", command=self.do_decode).grid(
            row=13, column=1, sticky="w", pady=4)
        self.decode_msg = tk.StringVar()
        ttk.Label(self, textvariable=self.decode_msg, wraplength=360,
                  foreground="#444").grid(row=14, column=0, columnspan=2,
                                          sticky="w")

        self.update_result()

    def update_result(self):
        pn = encode(self.vars["diameter"].get(), self.vars["material"].get(),
                    self.vars["gas"].get(), self.vars["method"].get())
        self.decimal_var.set(str(pn.decimal))
        self.binary_var.set(pn.binary)

    def copy(self):
        self.clipboard_clear()
        self.clipboard_append(self.decimal_var.get())

    def do_decode(self):
        text = self.decode_entry.get().strip()
        try:
            pn = decode(int(text))
        except ValueError as exc:
            self.decode_msg.set(str(exc) if text.isdigit()
                                else "Enter a whole number, e.g. 12293.")
            return
        for key in ("diameter", "material", "gas", "method"):
            self.vars[key].set(getattr(pn, key))
        self.update_result()
        self.decode_msg.set(f"{pn.decimal} = {pn.material}, {pn.diameter}, "
                            f"{pn.gas}, {pn.method}  (selections updated)")


def main():
    root = tk.Tk()
    root.title(APP_TITLE)
    root.resizable(False, False)
    try:
        ttk.Style().theme_use("vista")
    except tk.TclError:
        pass
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
