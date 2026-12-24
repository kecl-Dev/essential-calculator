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

# Only the less obvious features: tests/run_checks.py covers the basic sums and conversions.
# (section, note, [(do this, you should see, good to know, devices)]);  devices: "both", "phone" or "pc"
SECTIONS = [
    ("Installed correctly?", "", [
        ("Close the browser, then open eCal from its icon. In Settings, look at the version at the bottom, and set decimal places to 2.",
         f"eCal fills its own window, with no web address bar. The version is {VERSION}.",
         "An address bar means that only a shortcut was made. Remove it and install again: see “If something is not right” in the guide.", "both"),
    ]),
    ("Calculator", "Press C before each new sum.", [
        ("Restaurant bill: enter 88 + 10% + 9% =", "105.51",
         "Each % is taken from the running total, so this adds 10% service charge, then 9% GST.", "both"),
        ("Enter 8000 − 15% =<br>Then enter 200 × 15% =", "6,800, then 30",
         "After + or −, % adds or takes off that share. After ×, it gives the share itself.", "both"),
        ("Enter 100 +, then tap the 6,800 line in the history.", "100+6,800, with the result 6,900.",
         "Any earlier result can be reused in a new sum. Swipe or scroll the history to see older ones.", "both"),
        ("Enter 8 + 3, then press +/− twice.", "8−3 (result 5), then 8+3 again (result 11).",
         "+/− changes the sign of the last number, not of the whole sum.", "both"),
        ("Enter 1234.5 × 1000 =, tap Copy, then paste into a message or note.", "eCal shows 1,234,500. The pasted number is 1234500.",
         "Commas are left out so that the number also works in bank apps and spreadsheets.", "both"),
        ("Tap Clear above the history, then tap Undo within 8 seconds.", "The history disappears, then comes back.",
         "C clears only the current sum. Clear removes the history.", "both"),
        ("Type 12.5+7.5 on the keyboard and press Enter. Press Ctrl+C (Mac: Cmd+C), then paste into a note.", "20, both in eCal and in the note.",
         "Backspace and Esc (clear) work too.", "pc"),
    ]),
    ("Units", "", [
        ("Choose Area, enter 1 and choose tsubo. Tap Copy on the m² row and paste into a note. Then tap the ft² row itself.",
         "The pasted number is 3.31. After the second tap, you are converting from 35.58 ft².",
         "Tsubo is used for floor area in Japan. Copy takes one value; tapping a row converts from that unit.", "both"),
        ("Still in Area, enter 1 and choose m². Look at the acre (ac) row.", "0.000247, not 0",
         "Very small results show extra decimal places, whatever you chose in Settings.", "both"),
    ]),
    ("Currency", "Rates change daily, so there are no fixed answers here.", [
        ("In Currency, convert 1000 from JPY to SGD and note the S$ amount. In Calculator, enter 600 + 400.",
         "Under the result: “¥1,000 ≈ S$…”, with the same S$ amount.",
         "Add up prices abroad and see the total in S$. It uses the currencies last chosen in Currency.", "both"),
        ("Back in Currency, read the first quick tip and work out ¥1,000 in your head. Then find 1,000 in the price list.",
         "Your answer matches the tip, and is close to the price list.",
         "The tip shows how far off it is, so you know when it is good enough in a shop.", "both"),
    ]),
    ("Travel", "", [
        ("Stay in Currency. Turn on airplane mode (PC: turn off Wi-Fi or unplug the network cable). Close eCal completely, open it again and tap Refresh rates.",
         "eCal opens on Currency and still converts. At the bottom: “Offline: using rates saved…”.",
         "eCal opens on the screen you used last. Open it once on Wi-Fi before a trip to save the latest rates.", "both"),
        ("Go back online. In the phone's date and time settings, set the time zone to Tokyo, then open eCal. Afterwards, set it back to automatic.",
         "Tokyo time, with Singapore time underneath. The Singapore line goes away once you are back on automatic.",
         "You always see the time at home when you are in another time zone.", "phone"),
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
    for do, see, learn, dev in tests:
        n += 1
        cell = lambda d: '<td class="t" rowspan="2"><i></i></td>' if dev in ("both", d) else '<td class="t na" rowspan="2">n/a</td>'
        body += (f'<tr class="test"><td class="n" rowspan="2">{n}</td><td>{do}</td><td>{see}</td>{cell("phone")}{cell("pc")}</tr>'
                 f'<tr><td class="learn" colspan="2"><b>Good to know:</b> {learn}</td></tr>')
    rows.append(f'<tbody><tr class="sec"><td colspan="5">{title}{extra}</td></tr>{body}</tbody>')

count = lambda d: sum(dev in ("both", d) for _, _, tests in SECTIONS for *_, dev in tests)

HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>eCal Test Plan – After installing</title>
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
  .purpose {{ font-size: 11.5pt; margin: 10px 0; }}
  .step {{ display: flex; gap: 18px; align-items: center; background: #fff1c2; border: 2px solid #d97706; border-radius: 8px; padding: 8px 14px; break-inside: avoid; }}
  .step > div:first-child {{ flex: 1; }}
  .step h2, .step2 {{ font-size: 15pt; margin: 0 0 4px; }}
  .step h2 {{ color: #7a2e0e; }}
  .step2 {{ margin-top: 14px; }}
  .step ol {{ margin: 0; padding-left: 18px; }}
  .btn {{ display: inline-block; background: #0f766e; color: #fff; font-weight: 700; font-size: 12pt; text-decoration: none; border-radius: 8px; padding: 6px 16px; margin: 3px 0; }}
  .url {{ font-size: 8.5pt; color: #5d6b69; }}
  .already {{ margin: 6px 0 0; }}
  .qr {{ flex: none; width: 34mm; text-align: center; font-size: 8.5pt; }}
  .qr svg {{ width: 28mm; height: 28mm; display: block; margin: 0 auto 3px; background: #fff; }}
  .how {{ margin: 0 0 8px; }}
  .test {{ break-after: avoid; }}
  .test td:not([rowspan]) {{ border-bottom: 0; padding-bottom: 0; }}
  .learn {{ color: #0b5a54; font-size: 9pt; padding-top: 1px; }}
  * {{ print-color-adjust: exact; -webkit-print-color-adjust: exact; }}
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
  <div><h1>eCal Test Plan &ndash; After installing</h1>
  <p class="sub">Version {VERSION} &middot; {DATE} &middot; Author: {AUTHOR}, with the help of Claude by Anthropic</p></div>
</header>

<p class="purpose"><b>Purpose:</b> try eCal's less obvious features, and tell us what does not work or is unclear.</p>

<div class="step"><div>
<h2>STEP 1: Install eCal first</h2>
<ol>
  <li>Open the <b>eCal Installation Guide</b>:<br><a class="btn" href="{GUIDE}">Open the Installation Guide</a><br><span class="url">{GUIDE}</span></li>
  <li>Follow its steps for your phone or PC (about 5 minutes).</li>
  <li><b>Come back here</b> for Step 2.</li>
</ol>
<p class="already">Already installed? Go straight to Step 2.</p>
</div>
<div class="qr">{qr_svg}Reading this on paper or a PC? Scan with your phone&rsquo;s camera.</div></div>

<h2 class="step2">STEP 2: Do the tests</h2>
<p class="how">About 20 minutes per device ({count("phone")} tests on a phone, {count("pc")} on a PC or Mac). Do them in order.
Tick the box if you see what is described. If not, write an <b>X</b> and describe it under &ldquo;Problems found&rdquo;.</p>

<table>
<thead><tr><th></th><th style="width:40%">Do this</th><th>You should see</th><th class="t">Phone</th><th class="t">PC</th></tr></thead>
{''.join(rows)}
</table>

<div class="end">
<h2>Problems found</h2>
<p class="how">Include anything unclear in the Installation Guide (write &ldquo;Guide&rdquo; as the test number). Then send this page, or a photo of it, to the person who gave you this plan.</p>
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
