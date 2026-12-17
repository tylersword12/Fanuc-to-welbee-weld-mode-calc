# OTC TEST Mode Program Number Calculator

Calculates the **Program Number** to enter on a FANUC CRX teach pendant when
using an OTC/DAIHEN welder in **Weld Mode #999 (TEST MODE)**.

Pick the wire type, wire diameter, shielding gas and welding method, and the
calculator gives the decimal Program Number plus its binary breakdown. It can
also decode an existing program number back into its settings.

Available as:

- **Windows** desktop app (`OTC_Program_Number.exe`)
- **Android** app (`OTC_Program_Number.apk`)
- **Web page** (`web/`), ready to drop onto a website

Source: DAIHEN Digital Welding Power Supply Operator's Manual (B-83614EN),
Section 10.2, Table 10.2.

## How the number is built

```
Binary:  AAA  BBBB  CCC  DDD  01   ->  converted to decimal
         Dia  Mat   Gas  Mode (always 01)
```

| Code | Diameter | Material          | Gas              | Method         |
|------|----------|-------------------|------------------|----------------|
| 000  | 0.8 mm   | Steel             | 100% CO2         | DC Pulse       |
| 001  | 0.9 mm   | Steel Cored       | 80% Ar / 20% CO2 | DC             |
| 010  | 1.0 mm   | Stainless Steel   | 98% Ar / 2% O2   | DC Low Spatter |
| 011  | 1.2 mm   | Stainless Ferrite | 100% Ar          | DC Wave Pulse  |
| 100  | 1.4 mm   | Stainless Cored   |                  |                |
| 101  | 1.6 mm   | Al/Mg             |                  |                |
| 110  |          | Al/Pure           |                  |                |

Material uses 4 bits (e.g. Al/Pure = `0110`).

Example from the manual: 1.6 mm, Al/Pure, 100% Ar, DC Pulse
→ `101 0110 011 000 01` → **22113**

> Not every combination is a process the power supply supports. Make sure the
> welder supports the combination you pick.

## Download

Tagged versions (e.g. `v1.0.0`) publish the `.exe` and `.apk` on the
[Releases](../../releases) page. Every push to `main` also builds both; the
files are attached to each run on the [Actions](../../actions) page.

To publish a new release:

```
git tag v1.0.0
git push origin v1.0.0
```

## Project layout

| Path | Purpose |
|---|---|
| `otc_program_number.py` | Core table + encode/decode logic (Python, no dependencies). |
| `otc_program_number_gui.py` | Windows/desktop app (Tkinter). |
| `web/otc-program-number.js` | Same logic in JavaScript. |
| `web/index.html` | Calculator page, used by the website and the Android app. |
| `android/` | Android app that shows the `web/` page. |
| `test_*.py` | Tests, including a check that the Python and JavaScript versions agree on every combination. |
| `.github/workflows/build.yml` | Runs the tests and builds the `.exe` and `.apk`. |

The option table lives in two places: `otc_program_number.py` and
`web/otc-program-number.js`. If you change one, change the other. The tests
fail if the two disagree.

## Run locally

Desktop app:

```
python otc_program_number_gui.py
```

Web page: open `web/index.html` in a browser.

Tests (Node.js is needed for the JavaScript check):

```
pip install pytest
pytest
```

## Build locally

Windows `.exe`:

```
pip install pyinstaller
pyinstaller --onefile --windowed --name OTC_Program_Number otc_program_number_gui.py
```

Android `.apk` (needs Android Studio or the Android SDK and JDK 17):

```
cd android
./gradlew assembleDebug
```

The APK is written to `android/app/build/outputs/apk/debug/app-debug.apk`.

## Adding to a website

Copy `web/index.html` and `web/otc-program-number.js` to your site and keep
them in the same folder. To embed it in an existing page, use an iframe:

```html
<iframe src="/otc/index.html" style="width:100%;max-width:480px;height:820px;border:0"></iframe>
```
