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
VERSION = "1.0.4"
DATE = "December 2026"

DOCS = Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

buf = io.BytesIO()
qrcode.make(URL, image_factory=qrcode.image.svg.SvgPathImage, box_size=8, border=1).save(buf)
qr_svg = buf.getvalue().decode()
qr_svg = qr_svg[qr_svg.index("<svg"):]   # drop the XML declaration
icon = (DOCS.parent / "icons" / "icon-192.png").as_uri()

HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>eCal installation guide</title>
<style>
  @page {{ size: A4; margin: 13mm 16mm; }}
  body {{ font: 10.3pt/1.4 "Segoe UI", Arial, sans-serif; color: #14201f; margin: 0; }}
  header {{ display: flex; align-items: center; gap: 14px; border-bottom: 2px solid #0f766e; padding-bottom: 10px; }}
  header img {{ width: 52px; height: 52px; }}
  h1 {{ font-size: 19pt; margin: 0; }}
  .sub {{ color: #5d6b69; margin: 2px 0 0; }}
  .intro {{ display: flex; gap: 18px; align-items: center; margin: 14px 0 6px; }}
  .intro p {{ margin: 0 0 6px; }}
  .addr {{ font-weight: 600; color: #0f766e; font-size: 11.5pt; }}
  .qr {{ flex: none; text-align: center; font-size: 8.5pt; color: #5d6b69; }}
  .qr svg {{ width: 30mm; height: 30mm; display: block; }}
  h2 {{ font-size: 12.5pt; color: #0f766e; margin: 11px 0 4px; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }}
  .box {{ border: 1px solid #d5dcdb; border-radius: 8px; padding: 8px 12px 6px; break-inside: avoid; }}
  .box h2 {{ margin-top: 0; }}
  ol, ul {{ margin: 0; padding-left: 18px; }}
  li {{ margin-bottom: 3px; }}
  .tip {{ font-size: 9.5pt; color: #5d6b69; margin: 4px 0; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ text-align: left; vertical-align: top; padding: 5px 8px; border-bottom: 1px solid #d5dcdb; }}
  th {{ background: #e9eeed; }}
  footer {{ margin-top: 10px; font-size: 8.5pt; color: #5d6b69; border-top: 1px solid #d5dcdb; padding-top: 6px; }}
</style></head><body>

<header>
  <img src="{icon}" alt="">
  <div><h1>eCal &ndash; Essential Calculator</h1>
  <p class="sub">Installation guide &middot; version {VERSION} &middot; {DATE}</p></div>
</header>

<div class="intro">
  <div>
    <p>eCal is a calculator with unit conversion and currency exchange, including quick mental-maths tips for currencies.
    It installs from its web address: no app store, free, and it works offline once installed.</p>
    <p>Address: <span class="addr">{URL}</span></p>
    <p class="tip">On a phone, scan the QR code with the camera to open the address.</p>
  </div>
  <div class="qr">{qr_svg}Scan to open</div>
</div>

<div class="grid">
  <div class="box"><h2>Android</h2>
    <ol>
      <li>Open the address in <b>Chrome</b>.</li>
      <li>Tap the three-dot menu, then <b>Install app</b>. If it shows <b>Add to home screen</b>, tap it and choose <b>Install</b>.</li>
      <li>Open eCal from the new icon.</li>
    </ol>
    <p class="tip">Do not choose &ldquo;Create shortcut&rdquo;: that opens eCal as a browser tab with an address bar.</p>
  </div>
  <div class="box"><h2>iPhone / iPad</h2>
    <ol>
      <li>Open the address in <b>Safari</b>.</li>
      <li>Tap <b>Share</b> (square with an up-arrow).</li>
      <li>Tap <b>Add to Home Screen</b>, check the name is eCal, tap <b>Add</b>.</li>
      <li>Open eCal from the new icon.</li>
    </ol>
  </div>
  <div class="box"><h2>Windows</h2>
    <ol>
      <li>Open the address in <b>Edge</b>.</li>
      <li>Click <b>Install</b> at the right of the address bar (or the &middot;&middot;&middot; menu, <b>Apps</b>, <b>Install this site as an app</b>).</li>
      <li>Tick <b>Pin to taskbar</b> or <b>Create desktop shortcut</b> if you like.</li>
    </ol>
    <p class="tip">eCal is also in the Start menu. A tall, narrow window suits it best.</p>
  </div>
</div>

<h2>After installing</h2>
<ul>
  <li><b>Open eCal once while online</b> so it saves the exchange rates. After that it works offline, using the saved rates (their date is shown).</li>
  <li>Rates refresh by themselves when you are online and the saved ones are over 6 hours old. Before a trip, open eCal once on Wi-Fi.</li>
  <li><b>Updates are automatic</b>: eCal checks when you open it or switch back to it, and reloads itself once. <b>Settings</b> shows the version.</li>
  <li>Each device keeps its own calculation history and settings.</li>
</ul>

<h2>If something is not right</h2>
<table>
  <tr><th style="width:38%">What you see</th><th>What to do</th></tr>
  <tr><td>An address bar or browser toolbar around eCal</td><td>The icon is a shortcut, not the installed app. Remove it and install again (see above).</td></tr>
  <tr><td>The version in Settings is not the latest</td><td>Close eCal completely (on Android, swipe it away in recent apps), then open it again.</td></tr>
  <tr><td>&ldquo;No rates yet&rdquo; on the Currency screen</td><td>Connect to the internet and tap <b>Refresh rates</b>.</td></tr>
</table>

<h2>Removing eCal</h2>
<p style="margin:0">Android: long-press the icon, <b>App info</b>, <b>Uninstall</b>. &nbsp;iPhone: long-press the icon, <b>Remove App</b>. &nbsp;Windows: Start menu, right-click eCal, <b>Uninstall</b>.</p>

<footer>Exchange rates: European Central Bank (via Frankfurter), with open.er-api.com for other currencies. Mid-market rates, without bank or card fees.</footer>
</body></html>
"""

html_path = DOCS / "install-guide.html"
pdf_path = DOCS / "eCal-Installation-Guide.pdf"
html_path.write_text(HTML, encoding="utf-8")
subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}", html_path.as_uri()], check=True, timeout=60)
print("Wrote", pdf_path, pdf_path.stat().st_size, "bytes")
