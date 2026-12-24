# eCal (Essential Calculator)

An installable web app (PWA) with a calculator, unit conversion and currency exchange.
No build step and no third-party libraries: plain HTML, CSS and JavaScript.

## Features
- **Calculator**: + − × ÷, % and brackets with normal precedence (8000 − 15% = 6800); exact fraction maths, so 0.1 + 0.2 = 0.3.
  History tape (tap a line to reuse its result). **+/−** changes the sign of the last number or bracket. The result is also shown converted with the current currency pair (can be turned off in Settings). **Clear** history offers **Undo** for 8 seconds. **Copy** (here, in Units and in Currency) puts the result on the clipboard without thousands separators. Keyboard works on Windows (Enter, Backspace, Esc, F9 for +/−, Ctrl+C to copy).
- **Units**: length, weight, temperature, volume, area, speed, plus jin, catty and tsubo. Type a value and all units are shown; tap a row to convert from it.
- **Currency**: any pair, with S$ as the default. Rates come from the ECB (via Frankfurter), plus open.er-api.com for currencies the ECB does not cover.
  Rates are saved on the device for offline use. A **price list** converts ten round prices at a glance. **Quick tips** give a mental-maths rule in both directions, with its error margin.
- Clock with seconds; when abroad in another time zone, Singapore time (hours and minutes) shows underneath. Decimal places setting (0–5), and the app reopens on the last-used screen.

## Run on Windows
```powershell
python -m http.server 8765 --bind 127.0.0.1
```
Open http://localhost:8765 in Edge or Chrome, then use **Install app** in the address bar.
Once installed it works offline. To pick up code changes, bump the version (below), run the server again and reopen the app: it updates and reloads itself once.

## Files
| File | Purpose |
|---|---|
| `js/exact.js` | Exact arithmetic (BigInt fractions), expression parser including %, number formatting |
| `js/units.js` | Unit tables (exact international definitions) |
| `js/currency.js` | Rate fetching and caching, quick-tip generator |
| `js/clock.js` | Singapore time line, shown when abroad |
| `js/app.js` | Screens, state, price list and Copy buttons |
| `sw.js` | Offline cache and updates |
| `docs/build_guide.py`, `docs/build_test_plan.py` | Build the two PDFs below |
| `tests/run_checks.py`, `tests/checks.html` | Automated checks, including the basic sums and conversions |

## Releasing
1. Set the same version in `js/app.js`, `sw.js`, `docs/build_guide.py` and `docs/build_test_plan.py`.
2. Run `python tests/run_checks.py` (needs Microsoft Edge). Every check must pass. Add checks for what is new.
3. If a new feature is not obvious, add a test for it in `docs/build_test_plan.py`. Then rebuild both PDFs.
4. Push to `main`. GitHub Pages publishes it, and installed apps update themselves when opened online.

## Installation guide
For everyone, and the first step for testers. Two-page PDF (installation steps, then a summary of the app): [docs/eCal-Installation-Guide.pdf](docs/eCal-Installation-Guide.pdf)
(web: https://kecl-dev.github.io/essential-calculator/docs/eCal-Installation-Guide.pdf).
Rebuild it with `python docs/build_guide.py` (needs the `qrcode` package and Microsoft Edge).

## Test plan
For testers, after installing. Two-page checklist of the less obvious features, on a phone or a PC, no technical knowledge needed: [docs/eCal-Test-Plan.pdf](docs/eCal-Test-Plan.pdf).
Rebuild it with `python docs/build_test_plan.py` (same needs).
