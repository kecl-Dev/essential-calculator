"""Build docs/eCal-Installation-Guide.pdf from the HTML below, using Edge's PDF printer.

Run:  python docs/build_guide.py
Needs: the qrcode package (python -m pip install --user qrcode) and Microsoft Edge.
"""
import io
import subprocess
from pathlib import Path

import qrcode
import qrcode.image.svg

URL = "https://kecl-dev.github.io/essential-calculator/"
VERSION = "1.2.0"
DATE = "December 2026"
AUTHOR = "Choon-Lin Ke"
TEST_PLAN = URL + "docs/eCal-Test-Plan.pdf"

DOCS = Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

buf = io.BytesIO()
qrcode.make(URL, image_factory=qrcode.image.svg.SvgPathImage, box_size=8, border=1).save(buf)
qr_svg = buf.getvalue().decode()
qr_svg = qr_svg[qr_svg.index("<svg"):]   # drop the XML declaration
icon = (DOCS.parent / "icons" / "icon-192.png").as_uri()

HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>eCal Installation Guide – Start here</title>
<style>
  @page {{ size: A4; margin: 11mm 15mm; }}
  body {{ font: 10pt/1.36 "Segoe UI", Arial, sans-serif; color: #14201f; margin: 0; }}
  header {{ display: flex; align-items: center; gap: 14px; border-bottom: 2px solid #0f766e; padding-bottom: 10px; }}
  header img {{ width: 52px; height: 52px; }}
  h1 {{ font-size: 19pt; margin: 0; }}
  .sub {{ color: #5d6b69; margin: 2px 0 0; }}
  .by {{ margin: 1px 0 0; font-size: 9.5pt; }}
  .page {{ break-before: page; }}
  .page h1 {{ font-size: 16pt; color: #0f766e; margin: 0 0 4px; }}
  .lead {{ margin: 0 0 6px; }}
  .feat {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px 14px; }}
  .feat .box p {{ margin: 0 0 4px; }}
  .ex td, .ex th {{ padding: 3px 6px; }}
  .ex td:last-child, .ex td:first-child {{ white-space: nowrap; }}
  .nowrap {{ white-space: nowrap; }}
  .intro {{ display: flex; gap: 18px; align-items: center; margin: 10px 0 4px; }}
  .intro p {{ margin: 0 0 4px; }}
  .addr {{ font-weight: 600; color: #0f766e; white-space: nowrap; }}
  .btn {{ display: inline-block; background: #0f766e; color: #fff; font-weight: 700; font-size: 12pt; text-decoration: none; border-radius: 8px; padding: 5px 14px; print-color-adjust: exact; -webkit-print-color-adjust: exact; }}
  .next {{ border: 2px solid #0f766e; border-radius: 8px; padding: 5px 12px; margin: 8px 0 0; }}
  .next a {{ color: #0f766e; font-weight: 700; }}
  .qr {{ flex: none; text-align: center; font-size: 8.5pt; color: #5d6b69; }}
  .qr svg {{ width: 26mm; height: 26mm; display: block; margin: 0 auto; }}
  h2 {{ font-size: 12.5pt; color: #0f766e; margin: 8px 0 3px; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px 12px; }}
  .box {{ border: 1px solid #d5dcdb; border-radius: 8px; padding: 8px 12px 6px; break-inside: avoid; }}
  .box h2 {{ margin-top: 0; }}
  ol, ul {{ margin: 0; padding-left: 18px; }}
  li {{ margin-bottom: 2px; }}
  .tip {{ font-size: 9.5pt; color: #5d6b69; margin: 4px 0; }}
  .warn {{ font-weight: 700; color: #7a2e0e; background: #fff1c2; border-left: 4px solid #d97706; border-radius: 4px; padding: 3px 8px; margin: 4px 0; print-color-adjust: exact; -webkit-print-color-adjust: exact; }}
  .hl {{ font-weight: 700; color: #7a2e0e; background: #fff1c2; border-left: 4px solid #d97706; border-radius: 4px; padding: 1px 6px; print-color-adjust: exact; -webkit-print-color-adjust: exact; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ text-align: left; vertical-align: top; padding: 3px 8px; border-bottom: 1px solid #d5dcdb; }}
  th {{ background: #e9eeed; }}
  footer {{ margin-top: 6px; font-size: 8.5pt; color: #5d6b69; border-top: 1px solid #d5dcdb; padding-top: 6px; }}
</style></head><body>

<header>
  <img src="{icon}" alt="">
  <div><h1>eCal Installation Guide &ndash; Start here</h1>
  <p class="sub">eCal (Essential Calculator) &middot; version {VERSION} &middot; {DATE}</p>
  <p class="by">Author: <b>{AUTHOR}</b> &middot; developed with the help of Claude by Anthropic</p></div>
</header>

<div class="intro">
  <div>
    <p><b>Purpose:</b> install eCal on your phone or PC (about 5 minutes). eCal is a calculator with unit conversion and
    currency exchange. It is free, needs no app store, and works offline once installed.</p>
    <p><a class="btn" href="{URL}">Open eCal to install it</a><br>
    or type this address: <a class="addr" href="{URL}">{URL}</a></p>
    <p class="tip">Then follow the steps for your device. Wrong browser? Copy the address into the one named there.</p>
  </div>
  <div class="qr">{qr_svg}On paper or a PC?<br>Scan with your phone</div>
</div>

<div class="grid">
  <div class="box"><h2>Android</h2>
    <ol>
      <li>Open the address in <b>Chrome</b>.</li>
      <li>Tap the three-dot menu, then <b>Install app</b>. If it shows <b>Add to home screen</b>, tap it and choose <b>Install</b>.</li>
      <li>Open eCal from the new icon.</li>
    </ol>
    <p class="warn">Do NOT choose &ldquo;Create shortcut&rdquo;: eCal would open in a browser tab with an address bar.</p>
  </div>
  <div class="box"><h2>iPhone / iPad</h2>
    <ol>
      <li>Open the address in <b>Safari</b>.</li>
      <li>Tap <b>Share</b> (square with an up-arrow).</li>
      <li>Tap <b>Add to Home Screen</b> (it may be under <b>More</b>).</li>
      <li><span class="hl">Make sure &ldquo;Open as Web App&rdquo; is ON</span> (iOS 26 or later), then tap <b>Add</b>.</li>
      <li>Open eCal from the new icon.</li>
    </ol>
  </div>
  <div class="box"><h2>Windows</h2>
    <ol>
      <li>Open the address in <b>Edge</b>.</li>
      <li>Click <b>Install</b> at the right of the address bar (or the &middot;&middot;&middot; menu, <b>Apps</b>, <b>Install this site as an app</b>).</li>
      <li>Tick <b>Pin to taskbar</b> or <b>Create desktop shortcut</b> if you like.</li>
    </ol>
    <p class="tip">Also in the Start menu. A narrow window suits it best.</p>
  </div>
  <div class="box"><h2>Mac (MacBook, iMac)</h2>
    <ol>
      <li>Open the address in <b>Safari</b> (macOS 14 Sonoma or later).</li>
      <li>Menu <b>File</b>, <b>Add to Dock</b>, check the name is eCal, click <b>Add</b>.</li>
      <li>Open eCal from the Dock.</li>
    </ol>
    <p class="tip">In Chrome or Edge, click <b>Install</b> in the address bar instead.</p>
  </div>
</div>

<p class="next"><b>Installed, and testing eCal?</b> Go back to the <a href="{TEST_PLAN}">eCal Test Plan</a> and start at <b>Step 2</b>.</p>

<h2>After installing</h2>
<ul>
  <li><b>Open eCal once while online</b> so it saves the exchange rates. After that it also works offline.</li>
  <li>Rates over 6 hours old refresh by themselves when you are online. Before a trip, open eCal once on Wi-Fi.</li>
  <li><b>Updates are automatic</b>: eCal checks when you open it. <b>Settings</b> shows the version.</li>
  <li>Each device keeps its own calculation history and settings.</li>
</ul>

<h2>If something is not right</h2>
<table>
  <tr><th style="width:38%">What you see</th><th>What to do</th></tr>
  <tr><td>An address bar or browser toolbar around eCal</td><td>The icon is only a shortcut. Remove it and install again (see above). On iPhone, keep <b>Open as Web App</b> on.</td></tr>
  <tr><td>The version in Settings is not the latest</td><td>Close eCal completely (on Android, swipe it away in recent apps), then open it again.</td></tr>
  <tr><td>&ldquo;No rates yet&rdquo; on the Currency screen</td><td>Connect to the internet and tap <b>Refresh rates</b>.</td></tr>
</table>

<h2>Removing eCal</h2>
<p style="margin:0">Android: long-press the icon, <b>App info</b>, <b>Uninstall</b>. &nbsp;iPhone: long-press the icon, <b>Remove App</b>. &nbsp;Windows: Start menu, right-click eCal, <b>Uninstall</b>. &nbsp;Mac: in Finder, open <b>Applications</b> in your home folder and move eCal to the Bin.</p>

<section class="page">
<h1>About eCal</h1>
<p class="lead">eCal (Essential Calculator) brings together the calculations needed most often, at home and when travelling,
in one simple app: a calculator, unit conversion and currency exchange, with a clock always on top.
It works on Android, iPhone, Windows and Mac, and keeps working offline.</p>

<div class="feat">
  <div class="box"><h2>Calculator</h2>
    <ul>
      <li>+ &minus; &times; &divide; and brackets, with the usual order (&times; and &divide; before + and &minus;).</li>
      <li><b>%</b> for discounts and service charge: 8,000 &minus; 15% gives 6,800; 200 &times; 15% gives 30.</li>
      <li>Live result as you type; a history list you can tap to reuse an answer. <b>Clear</b> has <b>Undo</b>.</li>
      <li>One <b>( )</b> key for brackets; <b>+/&minus;</b> changes the sign.</li>
      <li>The result is also shown in S$ (or your chosen currency pair), so you can add up prices abroad.</li>
      <li><b>Copy</b> puts the result on the clipboard, also in Units and Currency.</li>
      <li>Exact decimal maths, so 0.1 + 0.2 gives 0.3 and 1 &divide; 3 &times; 3 gives 1.</li>
      <li>On a PC or Mac the keyboard works too (Enter, Backspace, Esc, Ctrl+C or Cmd+C to copy).</li>
    </ul></div>
  <div class="box"><h2>Units</h2>
    <ul>
      <li>Length, weight, temperature, volume (including US cups and spoons), area (including ft&sup2; and m&sup2;) and speed.</li>
      <li>Asian market units: Chinese jin, Hong Kong catty and Japanese tsubo.</li>
      <li>Type one value and see it in every unit of that kind at once; tap a row to convert from that unit.</li>
      <li>Uses the exact international definitions of each unit.</li>
    </ul></div>
  <div class="box"><h2>Currency</h2>
    <ul>
      <li>Any pair of about 160 currencies, with S$ as the default; buttons for recently used currencies.</li>
      <li>Price list: ten round prices converted at a glance, such as &yen;100 to &yen;100,000 in S$.</li>
      <li>Daily mid-market rates from the European Central Bank, with open.er-api.com for currencies it does not cover. Bank and card fees are not included.</li>
      <li>Rates are saved on the device with their date, so conversion works offline.</li>
      <li>Reminder to pay in local currency abroad, not S$ (dynamic currency conversion costs 3&ndash;5% more).</li>
    </ul></div>
  <div class="box"><h2>Quick tips (mental maths)</h2>
    <p>For each currency pair, eCal works out a simple rule you can do in your head, both ways, from the current rate,
    with its error margin and a worked example. Examples (December 2026):</p>
    <table class="ex">
      <tr><th>Currency</th><th>To S$</th><th>Error</th></tr>
      <tr><td>Japanese yen</td><td>drop 2 zeros, &times; 0.8</td><td>~0.5% low</td></tr>
      <tr><td>HK dollar</td><td>&divide; 6</td><td>~0.2% high</td></tr>
      <tr><td>US dollar</td><td>&times; 1.3</td><td>~0.2% low</td></tr>
    </table></div>
  <div class="box"><h2>Clock</h2>
    <ul>
      <li>Current time with seconds, and the date, on every screen.</li>
      <li>Abroad in a different time zone, Singapore time (hours and minutes) is shown underneath, with the day if it differs.</li>
    </ul></div>
  <div class="box"><h2>Settings and convenience</h2>
    <ul>
      <li>Decimal places from 0 to 5; 12- or 24-hour clock; currency line in Calculator on or off.</li>
      <li>Opens on the screen you used last; history and settings are kept on each device.</li>
      <li>Very small results are never rounded to 0 (they show 3 significant figures).</li>
    </ul></div>
</div>

<h2>Privacy and how it works</h2>
<ul>
  <li>No account, no sign-in, no advertising or tracking. History and settings never leave the device.</li>
  <li>The only internet use is fetching exchange rates (and app updates).</li>
  <li>eCal is an installable web app (PWA) hosted on GitHub Pages. It updates itself automatically when opened.</li>
</ul>

<footer>eCal version {VERSION} &middot; {DATE} &middot; Author: {AUTHOR}, developed with the help of Claude by Anthropic &middot; <span class="nowrap">{URL}</span></footer>
</section>
</body></html>
"""

html_path = DOCS / "install-guide.html"
pdf_path = DOCS / "eCal-Installation-Guide.pdf"
html_path.write_text(HTML, encoding="utf-8")
subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}", html_path.as_uri()], check=True, timeout=60)
print("Wrote", pdf_path, pdf_path.stat().st_size, "bytes")
