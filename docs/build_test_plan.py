"""Build docs/eCal-Test-Plan.pdf from the tests below, using Edge's PDF printer.

Run:  python docs/build_test_plan.py
Needs: the qrcode package (python -m pip install --user qrcode) and Microsoft Edge.
"""
import io
import subprocess
import tempfile
import time
from pathlib import Path

import qrcode
import qrcode.image.svg

VERSION = "1.2.0"
DATE = "December 2026"
AUTHOR = "Choon-Lin Ke"
GUIDE = "https://kecl-dev.github.io/essential-calculator/docs/eCal-Installation-Guide.pdf"

DOCS = Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# (section, note, [(do this, you should see, devices)]);  devices: "both", "phone" or "pc"
SECTIONS = [
    ("Installation", "Use only the installation guide, so that the guide is tested too.", [
        ("Open the installation guide (link and QR code above).",
         "The guide opens and has steps for your device.", "both"),
        ("Follow the guide's steps for your device, without other help.",
         "Each step matches what is on your screen, and nothing is missing or unclear.", "both"),
        ("Look for eCal on the device.",
         "An icon named eCal: on the phone's home screen or app list, in the Start menu (Windows) or in the Dock (Mac).", "both"),
    ]),
    ("Opening the app", "", [
        ("Close the browser, then tap or click the eCal icon.", "eCal opens in its own window, with no web address bar. If an iPhone shows one, write an X, then add eCal again with “Open as Web App” on.", "both"),
        ("Look at the top of the screen.", "The correct time, with the seconds ticking, and today's date.", "both"),
        ("Tap Calculator, Units, Currency and Settings in turn.", "Each screen opens and nothing is cut off at the edges.", "both"),
        ("In Settings, look at the bottom of the screen. Then set decimal places to 2.", f"The version is {VERSION}. The 2 is highlighted.", "both"),
    ]),
    ("Calculator", "", [
        ("Enter 2 + 3 × 4, without pressing =.", "14 appears as you type.", "both"),
        ("Press C, then enter ( 2 + 3 ) × 4 = using the one ( ) key for both brackets.", "20. The key opens the bracket, then closes it.", "both"),
        ("Enter 0.1 + 0.2 =", "0.3", "both"),
        ("Enter 1234.5 × 1000 =", "1,234,500 (with commas)", "both"),
        ("Tap Copy, then paste into a message or note.", "The button shows “Copied ✓”. The pasted number is 1234500, without commas.", "both"),
        ("Enter 8000 − 15% =", "6,800 (15% off)", "both"),
        ("Enter 200 × 15% =", "30", "both"),
        ("Enter 5 ÷ 0 =", "“Cannot divide by zero”, and Copy is greyed out. The app keeps working after you press C.", "both"),
        ("Enter 128, then press ⌫ (beside the sum) once.", "12", "both"),
        ("Press C, enter 8 × 3, then press +/− twice.", "-24 after the first press, 24 after the second.", "both"),
        ("Press C, enter 10 +, then tap “(2+3)×4 = 20” in the history.", "10+20, with the result 30.", "both"),
        ("Tap Clear beside History, then tap Undo within 8 seconds.", "The history disappears, then comes back.", "both"),
        ("Use the keyboard: type 12.5+7.5 and press Enter. Press Ctrl+C (Mac: Cmd+C) and paste into a note.", "20, both in eCal and in the note.", "pc"),
        ("Back in eCal, press Esc.", "0", "pc"),
    ]),
    ("Units", "", [
        ("Length: enter 1 and choose m.", "3.28 ft and 39.37 in", "both"),
        ("Temperature: enter 100 and choose °F.", "37.78 °C", "both"),
        ("Area: enter 1000 and choose ft².", "92.9 m²", "both"),
        ("Area: enter 1 and choose tsubo. Tap Copy on the ft² row, then paste into a note.", "3.31 m² and 35.58 ft². The pasted number is 35.58, and tsubo is still the unit you convert from.", "both"),
        ("Weight: enter 1 and choose kg. Then tap the lb row (not its Copy button).", "2 jin, 1.65 catty and 2.2 lb. After the tap, lb becomes the unit you convert from.", "both"),
    ]),
    ("Currency", "Rates change daily, so compare with the rate shown on the screen.", [
        ("Enter 1000, from JPY to SGD.", "An S$ amount equal to 1,000 × the rate shown, with the rate's source and date.", "both"),
        ("Go to Calculator and enter 600 + 400.", "Under the result 1,000: “¥1,000 ≈ S$…”, the same amount as in Currency.", "both"),
        ("In Settings, turn “Currency line in Calculator” off, then on again.", "The line under the result disappears from Calculator, then comes back.", "both"),
        ("Back in Currency, read the quick tip and work it out in your head.", "Your answer matches the tip's example and is close to the exact amount. The error margin is shown.", "both"),
        ("Scroll to the price list and find 1,000.", "Ten prices from 100 to 100,000. The amount for 1,000 equals the result at the top.", "both"),
        ("Tap Copy, then paste into a note.", "The same S$ amount as on the screen.", "both"),
        ("Tap the swap button (⇅).", "It now converts S$ to yen, giving about ¥1,000 (small rounding difference).", "both"),
        ("Tap HKD, then USD, in the row at the top.", "The currency, result, tip and price list change each time.", "both"),
        ("Tap Refresh rates.", "“Rates saved” shows the current date and time.", "both"),
    ]),
    ("Settings and memory", "", [
        ("Set decimal places to 5. In Calculator, enter 2 ÷ 3 =", "0.66667. Set it back to 2 and it shows 0.67.", "both"),
        ("Change the clock to 24-hour, then back.", "The time at the top changes format straight away.", "both"),
        ("Go to Units, close eCal completely, and open it again.", "It opens on Units, and your calculator history is still there.", "both"),
    ]),
    ("Travel", "", [
        ("Turn on airplane mode (on a PC, turn off Wi-Fi). Close eCal, open it, go to Currency and tap Refresh rates.", "eCal opens and converts with the saved rates. It says “Offline: using rates saved…”.", "both"),
        ("Go back online. In the phone's date and time settings, set the time zone to Tokyo by hand, then open eCal.", "The clock shows Tokyo time, with Singapore time (no seconds) underneath.", "phone"),
        ("Set the time zone back to automatic.", "The Singapore line disappears.", "phone"),
    ]),
]

buf = io.BytesIO()
qrcode.make(GUIDE, image_factory=qrcode.image.svg.SvgPathImage, box_size=8, border=1).save(buf)
qr_svg = buf.getvalue().decode()
qr_svg = qr_svg[qr_svg.index("<svg"):]   # drop the XML declaration

rows, n = [], 0
for title, note, tests in SECTIONS:
    extra = f' <span class="note">{note}</span>' if note else ""
    body = ""
    for do, see, dev in tests:
        n += 1
        cell = lambda d: '<td class="t"><i></i></td>' if dev in ("both", d) else '<td class="t na">n/a</td>'
        body += f'<tr><td class="n">{n}</td><td>{do}</td><td>{see}</td>{cell("phone")}{cell("pc")}</tr>'
    rows.append(f'<tbody><tr class="sec"><td colspan="5">{title}{extra}</td></tr>{body}</tbody>')

# Estimated minutes per device: (all tests, without installation tests 1 to 3). Not measured.
TIMES = [("Android phone", "phone", 35, 30), ("iPhone / iPad", "phone", 35, 30),
         ("Windows PC", "pc", 30, 25), ("Mac", "pc", 30, 25)]
count = lambda d: sum(dev in ("both", d) for _, _, tests in SECTIONS for _, _, dev in tests)
time_rows = (
    "<tr><th>Estimated time</th>" + "".join(f"<th>{t[0]}</th>" for t in TIMES) + "</tr>"
    + f"<tr><td>All tests</td>" + "".join(f"<td>{t[2]} min ({count(t[1])} tests)</td>" for t in TIMES) + "</tr>"
    + f"<tr><td>eCal already installed</td>" + "".join(f"<td>{t[3]} min ({count(t[1]) - 3} tests)</td>" for t in TIMES) + "</tr>")

HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>eCal test plan</title>
<style>
  @page {{ size: A4; margin: 11mm 15mm; }}
  body {{ font: 10pt/1.35 "Segoe UI", Arial, sans-serif; color: #14201f; margin: 0; }}
  header {{ display: flex; align-items: center; gap: 14px; border-bottom: 2px solid #0f766e; padding-bottom: 10px; }}
  header img {{ width: 52px; height: 52px; }}
  h1 {{ font-size: 19pt; margin: 0; }}
  h2 {{ font-size: 12.5pt; color: #0f766e; margin: 14px 0 4px; }}
  .sub {{ color: #5d6b69; margin: 2px 0 0; }}
  ul {{ margin: 0 0 10px; padding-left: 18px; }}
  li {{ margin-bottom: 2px; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ text-align: left; vertical-align: top; padding: 3.5px 8px; border-bottom: 1px solid #d5dcdb; }}
  th {{ background: #0f766e; color: #fff; }}
  tr {{ break-inside: avoid; }}
  .sec {{ break-after: avoid; }}
  .sec td {{ background: #e9eeed; font-weight: 600; color: #0f766e; }}
  .intro {{ display: flex; gap: 18px; align-items: center; }}
  .intro h2 {{ margin-top: 8px; }}
  .intro > div:first-child {{ flex: 1; }}
  .intro a {{ color: #0f766e; font-size: 9pt; }}
  .qr {{ flex: none; text-align: center; font-size: 8.5pt; color: #5d6b69; }}
  .qr svg {{ width: 26mm; height: 26mm; display: block; margin: 0 auto; }}
  .times {{ margin: 2px 0 10px; }}
  .times th {{ background: #e9eeed; color: #0f766e; }}
  .note {{ font-weight: 400; color: #5d6b69; }}
  .n {{ width: 18px; color: #5d6b69; }}
  .t {{ width: 44px; text-align: center; }}
  .t i {{ display: inline-block; width: 13px; height: 13px; border: 1.3px solid #14201f; border-radius: 2px; }}
  .na {{ color: #5d6b69; font-size: 8.5pt; }}
  .end {{ break-inside: avoid; }}
  .fill td {{ height: 22px; }}
  .sign {{ margin: 14px 0 0; }}
</style></head><body>
<header>
  <img src="{(DOCS.parent / 'icons' / 'icon-192.png').as_uri()}" alt="">
  <div><h1>eCal test plan</h1>
  <p class="sub">Version {VERSION} &middot; {DATE} &middot; Author: {AUTHOR}, with the help of Claude by Anthropic</p></div>
</header>

<div class="intro"><div>
<h2>Before you start</h2>
<ul>
  <li>You need an internet connection and the installation guide. Scan the QR code, or open:<br><a href="{GUIDE}">{GUIDE}</a></li>
  <li>If eCal is already on the device, skip tests 1 to 3, or remove it first (the guide says how). Removing it may erase its history and settings.</li>
  <li>Do the tests in order. Tick the box if you see what is described; if not, write an <b>X</b> and note it at the end.</li>
</ul></div>
<div class="qr">{qr_svg}Installation guide</div></div>
<table class="times">{time_rows}</table>

<table>
<thead><tr><th></th><th style="width:40%">Do this</th><th>You should see</th><th class="t">Phone</th><th class="t">PC</th></tr></thead>
{''.join(rows)}
</table>

<div class="end">
<h2>Problems found</h2>
<table class="fill">
<tr><th style="width:52px">Test no.</th><th style="width:100px">Device</th><th>What happened instead</th></tr>
{'<tr><td></td><td></td><td></td></tr>' * 4}
</table>
<p class="sign">Tested by: __________________ &nbsp; Date: ______________ &nbsp; eCal version: __________ &nbsp; Time taken: ______ min</p>
</div>
</body></html>
"""

pdf_path = DOCS / "eCal-Test-Plan.pdf"
pdf_path.unlink(missing_ok=True)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    html_path = Path(tmp) / "test-plan.html"
    html_path.write_text(HTML, encoding="utf-8")
    subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={tmp}/edge", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", html_path.as_uri()], check=True, timeout=60)
    for _ in range(60):            # Edge can return before the file is written
        if pdf_path.exists() and pdf_path.stat().st_size:
            break
        time.sleep(0.5)
    else:
        raise SystemExit("Edge did not write the PDF")
print("Wrote", pdf_path, n, "tests")
