# eCal (Essential Calculator)

An installable web app (PWA) with a calculator, unit conversion and currency exchange.
No build step and no third-party libraries: plain HTML, CSS and JavaScript.

## Features
- **Calculator**: + − × ÷, % and brackets with normal precedence (8000 − 15% = 6800); exact fraction maths, so 0.1 + 0.2 = 0.3.
  History tape (tap a line to reuse its result). **Copy** (here, in Units and in Currency) puts the result on the clipboard without thousands separators. Keyboard works on Windows (Enter, Backspace, Esc, Ctrl+C to copy).
- **Units**: length, weight, temperature, volume, area, speed, plus jin, catty and tsubo. Type a value and all units are shown; tap a row to convert from it.
- **Currency**: any pair, with S$ as the default. Rates come from the ECB (via Frankfurter), plus open.er-api.com for currencies the ECB does not cover.
  Rates are saved on the device for offline use. A **price list** converts ten round prices at a glance. **Quick tips** give a mental-maths rule in both directions, with its error margin.
- Clock with seconds; when abroad in another time zone, Singapore time (hours and minutes) shows underneath. Decimal places setting (0–5), and the app reopens on the last-used screen.

## Run on Windows
```powershell
python -m http.server 8765 --bind 127.0.0.1
```
Open http://localhost:8765 in Edge or Chrome, then use **Install app** in the address bar.
Once installed it works offline. To pick up code changes, run the server again and reopen the app twice.

## Files
| File | Purpose |
|---|---|
| `js/exact.js` | Exact arithmetic (BigInt fractions), expression parser, number formatting |
| `js/units.js` | Unit tables (exact international definitions) |
| `js/currency.js` | Rate fetching and caching, quick-tip generator |
| `js/app.js` | Screens and state |
| `sw.js` | Offline cache: bump `VERSION` on each release |

## Installation guide
One-page PDF: [docs/eCal-Installation-Guide.pdf](docs/eCal-Installation-Guide.pdf)
(web: https://kecl-dev.github.io/essential-calculator/docs/eCal-Installation-Guide.pdf).
Rebuild it with `python docs/build_guide.py` (needs the `qrcode` package and Microsoft Edge).
