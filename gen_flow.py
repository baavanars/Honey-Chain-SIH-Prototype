"""Honey Chain system flowchart — self-contained HTML + standalone SVG.

Generates, in the folder you run it from:
    honey-chain-flowchart.html   (openable in any browser, print-ready A3)
    honey-chain-flowchart.svg    (vector, for slides / posters / report)

No third-party libraries. Standard library only.

Run:
    python gen_flow.py            # writes into the current directory
    python gen_flow.py out/       # writes into ./out/

Requires Python 3.7 or newer.
"""

import html
import os
import sys

# Output folder: first CLI argument if given, otherwise the current directory.
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
os.makedirs(OUT_DIR, exist_ok=True)

# ------------------------------------------------------------------ palette
P = {
    'field':   {'fill': '#E4F3E9', 'stroke': '#8CC6A5', 'ink': '#1E4433'},   # mint
    'net':     {'fill': '#E4EFF8', 'stroke': '#93BEDD', 'ink': '#1D3A52'},   # sky
    'trust':   {'fill': '#EAE4F7', 'stroke': '#A99BD6', 'ink': '#33285C'},   # lavender
    'store':   {'fill': '#FBEFCF', 'stroke': '#DFC183', 'ink': '#4A3711'},   # butter
    'app':     {'fill': '#FBE2D8', 'stroke': '#E5A98E', 'ink': '#5A2E1D'},   # peach
    'except':  {'fill': '#FBDDE1', 'stroke': '#E39AA2', 'ink': '#5C2029'},   # rose
    'ok':      {'fill': '#DCEFDA', 'stroke': '#94C68C', 'ink': '#23431F'},   # green
    'neutral': {'fill': '#F4F1EC', 'stroke': '#CFC8BC', 'ink': '#3A342C'},
}
ARROW = '#8A7E70'
INK = '#201C17'
MUTED = '#6E655B'
MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace'
SANS = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'

W = 1760
H = 1200                       # decided after layout (must cover both charts)
parts = []


def esc(s):
    return html.escape(str(s), quote=True)


def add(s):
    parts.append(s)


# ------------------------------------------------------------------ primitives
def rect(x, y, w, h, fill='none', stroke='none', rx=14, sw=1.6, dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{sw}"{d} opacity="{op}"/>')


def band(x, y, w, h, kind, label, sub):
    """Tinted stage container with a dedicated 52px header strip."""
    c = P[kind]
    rect(x, y, w, h, fill=c['fill'], stroke=c['stroke'], rx=18, sw=1.2, op=0.55)
    add(f'<line x1="{x + 12}" y1="{y + 52}" x2="{x + w - 12}" y2="{y + 52}" '
        f'stroke="{c["stroke"]}" stroke-width="1" opacity="0.55"/>')
    add(f'<text x="{x + 18}" y="{y + 24}" font-family="{SANS}" font-size="11.6" font-weight="800" '
        f'letter-spacing="1.5" fill="{c["stroke"]}">{esc(label.upper())}</text>')
    add(f'<text x="{x + 18}" y="{y + 41}" font-family="{MONO}" font-size="10" fill="{MUTED}">{esc(sub)}</text>')


def node(x, y, w, kind, title, sub=None, tag=None, dash=None, chips=None):
    """Card whose height is derived from its content. Returns height."""
    h = 14 + 16                                   # padding + title line
    if tag:
        h += 20
    h += (len(title) - 1) * 17 if len(title) > 1 else 0
    if sub:
        h += 6 + (len(sub) - 1) * 13.5 + 13
    if chips:
        h += 30
    h += 12

    c = P[kind]
    rect(x, y, w, h, fill=c['fill'], stroke=c['stroke'], rx=13, sw=1.7, dash=dash)

    cy = y + 14
    if tag:
        tw = max(50, 6.9 * len(tag) + 18)
        rect(x + 14, y + 12, tw, 17, fill='#FFFFFF', stroke=c['stroke'], rx=8.5, sw=1, op=0.9)
        add(f'<text x="{x + 14 + tw / 2}" y="{y + 24.5}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="8.6" font-weight="700" letter-spacing="0.6" fill="{c["ink"]}">{esc(tag)}</text>')
        cy = y + 33

    t0 = cy + 4
    for i, line in enumerate(title):
        add(f'<text x="{x + 16}" y="{t0 + i * 17}" font-family="{SANS}" font-size="13.6" '
            f'font-weight="700" fill="{c["ink"]}">{esc(line)}</text>')
    y_after = t0 + (len(title) - 1) * 17

    if sub:
        for i, line in enumerate(sub):
            add(f'<text x="{x + 16}" y="{y_after + 15 + i * 13.5}" font-family="{MONO}" '
                f'font-size="10.1" fill="{c["ink"]}" opacity="0.72">{esc(line)}</text>')
        y_after += 15 + (len(sub) - 1) * 13.5

    if chips:
        cx = x + 16
        for text, ckind in chips:
            cw = max(46, 6.6 * len(text) + 18)
            cc = P[ckind]
            rect(cx, y_after + 8, cw, 19, fill='#FFFFFF', stroke=cc['stroke'], rx=9.5, sw=1.1, op=0.95)
            add(f'<text x="{cx + cw / 2}" y="{y_after + 21.5}" text-anchor="middle" font-family="{MONO}" '
                f'font-size="9" font-weight="600" fill="{cc["ink"]}">{esc(text)}</text>')
            cx += cw + 6
    return h


def diamond(cx, cy, w, h, kind, lines, tag=None):
    c = P[kind]
    add(f'<polygon points="{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}" '
        f'fill="{c["fill"]}" stroke="{c["stroke"]}" stroke-width="1.8"/>')
    n = len(lines)
    y0 = cy - (n - 1) * 8 + 4
    for i, line in enumerate(lines):
        add(f'<text x="{cx}" y="{y0 + i * 16}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="12.4" font-weight="700" fill="{c["ink"]}">{esc(line)}</text>')
    if tag:
        add(f'<text x="{cx - 14}" y="{cy + h / 2 + 17}" text-anchor="end" font-family="{MONO}" '
            f'font-size="9.2" fill="{MUTED}">{esc(tag)}</text>')


def arrow(pts, dash=None, sw=1.9, color=ARROW):
    d = 'M ' + ' L '.join(f'{x} {y}' for x, y in pts)
    dd = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" '
        f'stroke-linejoin="round" marker-end="url(#ah)"{dd}/>')


def label(x, y, text, size=9.6, color=MUTED, weight='400', anchor='start'):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO}" font-size="{size}" '
        f'font-weight="{weight}" fill="{color}">{esc(text)}</text>')


def edge_label(x, y, text, side='r'):
    """Small mono label sitting on an arrow."""
    w = 6.4 * len(text) + 12
    x0 = x if side == 'r' else x - w
    rect(x0, y - 9, w, 16, fill='#FFFFFF', stroke='none', rx=8, sw=0, op=0.92)
    add(f'<text x="{x0 + w / 2}" y="{y + 3}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="9.4" font-weight="600" fill="{MUTED}">{esc(text)}</text>')


# ================================================================== defs
add(f'<defs><marker id="ah" viewBox="0 0 10 10" refX="8.4" refY="5" markerWidth="6.2" '
    f'markerHeight="6.2" orient="auto-start-reverse">'
    f'<path d="M 0.6 1.4 L 9 5 L 0.6 8.6 z" fill="{ARROW}"/></marker></defs>')

GAP = 20

# ================================================================== CHART A
AX, AW = 56, 780
ACX = AX + 200                      # centre of the happy-path column
NW = 400                            # node width
NX = ACX - NW // 2
EX = AX + 452                       # exception column
EW = AW - 452 - 24

add(f'<text x="{AX}" y="60" font-family="{SANS}" font-size="17.5" font-weight="800" fill="{INK}">'
    f'A · From the hive to a signed ledger write</text>')
label(AX, 80, 'FIELD  →  INGESTION  →  MINT', 10.2, MUTED, '600')

b1y = 100
cur = b1y + 66
cur += node(NX, cur, NW, 'field', ['Hive sensors sample the colony'],
            ['DS18B20 · SHT31 · HX711 ×4 · MPU6050 + NEO-6M'], tag='STEP 01',
            chips=[('TEMP', 'field'), ('RH', 'field'), ('WEIGHT', 'field'), ('GNSS', 'field')])
a_sensor_mid = cur - 40
cur += GAP
y02 = cur
cur += node(NX, cur, NW, 'field', ['ESP32 signs the reading'],
            ['ECDSA P-256 device key — signed before it leaves the box'], tag='STEP 02')
cur += GAP
y03 = cur
h03 = node(NX, cur, NW, 'field', ['Edge rule engine evaluates thresholds'],
           ['R-01 weight · R-02 brood temperature · R-03 humidity'], tag='STEP 03')
cur += h03 + 34
y04 = cur
h04 = node(NX, cur, NW, 'field', ['LoRaWAN uplink, 4G fallback'],
           ['865–867 MHz · 15-min cadence · ~100 g/day'], tag='STEP 04')
cur += h04
b1h = cur + 22 - b1y
band(AX, b1y, AW, b1h, 'field', '1 · Field layer', 'Hive #TN-0417 · Nilgiris / Coimbatore')

# exception cards, right column of chart A
node(EX, y03 + 4, EW, 'except', ['Alert pushed to beekeeper app'],
     ['swarm · cold drop · high moisture'], dash='5 4', tag='EXCEPTION')
arrow([(NX + NW, y03 + 26), (EX, y03 + 26)], dash='5 4')
edge_label(NX + NW + 6, y03 + 19, 'breach')
node(EX, y04 + 4, EW, 'store', ['Store-and-forward buffer'],
     ['~30 days of readings held on local flash'], dash='5 4', tag='RESILIENCE')
arrow([(NX + NW, y04 + 26), (EX, y04 + 26)], dash='5 4')
edge_label(NX + NW + 6, y04 + 19, 'offline')

b2y = b1y + b1h + GAP
gate1_cy = b2y + 52 + 54
cur = gate1_cy + 50 + 30
y05 = cur
h05 = node(NX, cur, NW, 'net', ['Normalise + batch into a Merkle root'],
           ['one commitment per 15-minute interval'], tag='STEP 05')
cur += h05 + 34
y05b = cur
h05b = node(NX, cur, NW, 'net', ['Gateway countersigns the root'],
            ['queue in order · retry on uplink failure'], tag='STEP 05B')
cur += h05b
b2h = cur + 22 - b2y
band(AX, b2y, AW, b2h, 'net', '2 · Ingestion layer', 'edge gateway · 15-minute cadence')
diamond(ACX, gate1_cy, 344, 100, 'net', ['Device signature', 'valid?'], tag='gate 1 · verify')
arrow([(ACX, b1y + b1h), (ACX, gate1_cy - 50)])
arrow([(ACX, gate1_cy + 50), (ACX, y05)])
edge_label(ACX + 10, gate1_cy + 66, 'yes')
node(EX, gate1_cy - 40, EW, 'except', ['Drop & flag the frame'],
     ['unsigned data never reaches the ledger'], dash='5 4', tag='EXCEPTION')
arrow([(ACX + 172, gate1_cy), (EX, gate1_cy)], dash='5 4')
edge_label(ACX + 178, gate1_cy - 7, 'no')

b3y = b2y + b2h + GAP
cur = b3y + 66
y06 = cur
h06 = node(NX, cur, NW, 'trust', ['registerBatch(id, hiveId, date)'],
           ['mint · batch identity created on-chain'], tag='STEP 06')
cur += h06
b3h = cur + 24 - b3y
band(AX, b3y, AW, b3h, 'trust', '3 · Trust layer', 'HoneyBatch.sol · mint')
node(EX, y06 + 6, EW, 'trust', ['Batch struct is written'],
     ['id · hiveId · date · root', 'beekeeper · state = REGISTERED'],
     tag='ON-CHAIN RECORD')
arrow([(ACX, b2y + b2h - 22), (ACX, y06)])

# ---- A → B ribbon
busX = AX + AW + 34
by = y06 + h06 / 2
arrow([(NX + NW, by), (busX, by), (busX, 0), (0, 0)], sw=0)   # placeholder replaced below

parts.pop()                                   # drop the placeholder path
# real ribbon drawn after chart B is laid out (we know target y then)
ribbon_from = (ACX, y06 + h06)

# ================================================================== CHART B
BX, BW = 918, 772
BXX = BX + 420                              # side column x
BWX = BW - 420 - 26                         # side column width
BNW = 384                                   # main column width
BCX = BX + 24 + BNW // 2                    # centre of main column
BNX = BX + 24

add(f'<text x="{BX}" y="60" font-family="{SANS}" font-size="17.5" font-weight="800" fill="{INK}">'
    f'B · From the ledger write to a verified jar</text>')
label(BX, 80, 'RECORD  →  QUALITY GATE  →  CUSTODY  →  CONSUMER', 10.2, MUTED, '600')

# ---- band 3 cont: trust
c3y = 100
cur = c3y + 66
y07 = cur
h07 = node(BNX, cur, BNW, 'trust', ['logHarvest(id, kg, moisture, ipfsHash)'],
           ['onlyBeekeeper role modifier'], tag='STEP 07')
cur += h07
gate2_cy = cur + 30 + 50
cur = gate2_cy + 50 + 32
y08 = cur
h08 = node(BNX, cur, BNW, 'trust', ['transferCustody(id, to, role)'],
           ['beekeeper → processor → packer → retail'], tag='STEP 08')
cur += h08
gate3_cy = cur + 30 + 50
cur = gate3_cy + 50 + 32
y09 = cur
h09 = node(BNX, cur, BNW, 'trust', ['lotSeal(batchId → jar lots)'],
           ['lots 01–24 · batch-to-jar mapping written on-chain'], tag='STEP 09')
cur += h09
c3h = cur + 24 - c3y
band(BX, c3y, BW, c3h, 'trust', '3 · Trust layer, continued', 'logHarvest · transferCustody · lotSeal')

arrow([(BCX, c3y + 52), (BCX, y07)])
node(BXX, y07, BWX, 'store', ['IPFS: lab report + telemetry'],
     ['pinned content id (CID) returned'], dash='5 4', tag='OFF-CHAIN')
arrow([(BNX + BNW, y07 + 24), (BXX, y07 + 24)], dash='5 4')
edge_label(BNX + BNW + 5, y07 + 17, 'pin')

diamond(BCX, gate2_cy, 340, 100, 'trust', ['moisture ≤ 20 %?'], tag='gate 2 · require()')
arrow([(BCX, y07 + h07), (BCX, gate2_cy - 50)])
arrow([(BCX, gate2_cy + 50), (BCX, y08)])
edge_label(BCX + 10, gate2_cy + 66, 'yes')
node(BXX, gate2_cy - 36, BWX, 'except', ['REVERT — nothing is written'],
     ['require(moisture <= MAX_MOISTURE)'], dash='5 4', tag='EXCEPTION')
arrow([(BCX + 170, gate2_cy), (BXX, gate2_cy)], dash='5 4')
edge_label(BCX + 176, gate2_cy - 7, 'no')

diamond(BCX, gate3_cy, 340, 100, 'trust', ['both custody', 'signatures present?'], tag='gate 3 · twoSignatures')
arrow([(BCX, y08 + h08), (BCX, gate3_cy - 50)])
arrow([(BCX, gate3_cy + 50), (BCX, y09)])
edge_label(BCX + 10, gate3_cy + 66, 'yes')
node(BXX, gate3_cy - 36, BWX, 'store', ['Hold in current custodian'],
     ['batch cannot move on one signature'], dash='5 4', tag='HOLD')
arrow([(BCX + 170, gate3_cy), (BXX, gate3_cy)], dash='5 4')
edge_label(BCX + 176, gate3_cy - 7, 'no')

# ---- band 4: application
c4y = c3y + c3h + GAP
cur = c4y + 66
y10 = cur
h10 = node(BNX, cur, BNW, 'app', ['QR printed on every lot label'],
           ['static URL: /verify/<batchId> · no app install'], tag='STEP 10')
cur += h10
y11 = cur
h11 = node(BNX, cur, BNW, 'app', ['Consumer scans → verify(id)'],
           ['public · read-only · gas 0'], tag='STEP 11')
cur += h11
gate4_cy = cur + 30 + 50
cur = gate4_cy + 50 + 30
c4h = cur + 12 - c4y
band(BX, c4y, BW, c4h, 'app', '4 · Application layer', 'QR on the jar · public read')
arrow([(BCX, c3y + c3h), (BCX, y10)])
arrow([(BCX, y10 + h10), (BCX, y11)])
node(BXX, y10 + 4, BWX, 'app', ['Printable lot sheet'],
     ['24 labels · QR cached offline'], dash='5 4', tag='OFFLINE-FIRST')
arrow([(BNX + BNW, y10 + 28), (BXX, y10 + 28)], dash='5 4')
edge_label(BNX + BNW + 5, y10 + 21, 'print')

diamond(BCX, gate4_cy, 340, 100, 'app', ['hash chain valid?'], tag='gate 4 · recompute hashes')
arrow([(BCX, y11 + h11), (BCX, gate4_cy - 50)])
node(BXX, gate4_cy - 36, BWX, 'except', ['Batch quarantined & flagged'],
     ['every block after the edit fails'], dash='5 4', tag='TAMPER')
arrow([(BCX + 170, gate4_cy), (BXX, gate4_cy)], dash='5 4')
edge_label(BCX + 176, gate4_cy - 7, 'no')

# ---- band 5: outcome
c5y = c4y + c4h + GAP
cur = c5y + 68
y12 = cur
h12 = node(BNX, cur, BNW, 'ok', ['Digital Honey Passport · 5 hops'],
           ['hive → harvest → processor → packer → retail'], tag='STEP 12')
cur += h12 + GAP
y13 = cur
h13 = node(BNX, cur, BNW, 'ok', ['Consumer trusts the jar — or does not buy it'],
           ['every claim above is read straight from the chain'], tag='OUTCOME')
cur += h13
c5h = cur + 24 - c5y
band(BX, c5y, BW, c5h, 'ok', '5 · Outcome', 'consumer-side proof')
arrow([(BCX, gate4_cy + 50), (BCX, y12)], sw=1.9)
edge_label(BCX + 10, gate4_cy + 66, 'yes')
arrow([(BCX, y12 + h12), (BCX, y13)])

# ---- draw the A → B ribbon now that we know the destination
busX = AX + AW + 34
target_y = y07 + 26
bend = ribbon_from[1] + 22
arrow([ribbon_from, (ACX, bend), (busX, bend), (busX, target_y), (BX, target_y)], sw=2.4)
edge_label(ACX + 12, bend - 10, 'batch minted →')

# ================================================================== legend
LY = b3y + b3h + 46
band(AX, LY, AW, 214, 'neutral', 'Legend', 'colour = layer of the system')
lx, ly = AX + 22, LY + 70
items = [
    ('field', 'Field / IoT', 'sensors, ESP32, radio'),
    ('net', 'Ingestion', 'gateway, validation, Merkle'),
    ('trust', 'Trust / chain', 'HoneyBatch.sol, gates'),
    ('store', 'Off-chain store', 'IPFS, buffer, holds'),
    ('app', 'Application', 'QR, verify, passport'),
    ('except', 'Exception path', 'revert, alert, tamper'),
]
for i, (k, name, sub) in enumerate(items):
    col, row = i % 2, i // 2
    x = lx + col * 372
    y = ly + row * 34
    rect(x, y, 27, 18, fill=P[k]['fill'], stroke=P[k]['stroke'], rx=6, sw=1.5)
    add(f'<text x="{x + 37}" y="{y + 13}" font-family="{SANS}" font-size="12" font-weight="700" '
        f'fill="{P[k]["ink"]}">{esc(name)}</text>')
    add(f'<text x="{x + 37 + 128}" y="{y + 13}" font-family="{MONO}" font-size="9.6" '
        f'fill="{MUTED}">{esc(sub)}</text>')

ky = ly + 122
add(f'<polygon points="{lx + 13},{ky} {lx + 26},{ky + 11} {lx + 13},{ky + 22} {lx},{ky + 11}" '
    f'fill="{P["neutral"]["fill"]}" stroke="{P["neutral"]["stroke"]}" stroke-width="1.6"/>')
add(f'<text x="{lx + 37}" y="{ky + 15}" font-family="{SANS}" font-size="12" font-weight="700" fill="{INK}">Decision gate</text>')
add(f'<text x="{lx + 165}" y="{ky + 15}" font-family="{MONO}" font-size="9.6" fill="{MUTED}">a contract rule or a validity check</text>')

okx = lx + 372
rect(okx, ky + 1, 27, 18, fill=P['ok']['fill'], stroke=P['ok']['stroke'], rx=6, sw=1.5)
add(f'<text x="{okx + 37}" y="{ky + 14}" font-family="{SANS}" font-size="12" font-weight="700" fill="{P["ok"]["ink"]}">Outcome</text>')
add(f'<text x="{okx + 165}" y="{ky + 14}" font-family="{MONO}" font-size="9.6" fill="{MUTED}">verified consumer proof</text>')

dy = ky + 30
add(f'<line x1="{lx}" y1="{dy + 8}" x2="{lx + 40}" y2="{dy + 8}" stroke="{ARROW}" stroke-width="1.8"/>')
add(f'<text x="{lx + 50}" y="{dy + 12}" font-family="{MONO}" font-size="9.6" fill="{MUTED}">solid = happy path</text>')
add(f'<line x1="{lx + 190}" y1="{dy + 8}" x2="{lx + 230}" y2="{dy + 8}" stroke="{ARROW}" stroke-width="1.8" stroke-dasharray="5 4"/>')
add(f'<text x="{lx + 240}" y="{dy + 12}" font-family="{MONO}" font-size="9.6" fill="{MUTED}">dashed = failure / exception path</text>')

# ================================================================== compose
H = LY + 214 + 34
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
       f'role="img" aria-label="Honey Chain end-to-end system flowchart">'
       f'<rect width="{W}" height="{H}" fill="#FCFAF7"/>' + ''.join(parts) + '</svg>')

with open(os.path.join(OUT_DIR, 'honey-chain-flowchart.svg'), 'w') as f:
    f.write(svg)

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Honey Chain — System Flowchart</title>
<style>
  :root{{ --ink:#201C17; --muted:#6E655B; --line:#E2DCD2; --paper:#FCFAF7; }}
  *{{ box-sizing:border-box; }}
  body{{ margin:0; background:#F4F0EA; color:var(--ink);
        font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif; }}
  .sheet{{ background:var(--paper); max-width:1880px; margin:22px auto; padding:26px 30px 18px;
          border:1px solid var(--line); border-radius:16px; box-shadow:0 20px 48px -34px rgba(40,30,15,.55); }}
  .head{{ display:flex; align-items:flex-start; justify-content:space-between; gap:24px;
         border-bottom:1px solid var(--line); padding-bottom:16px; margin-bottom:14px; flex-wrap:wrap; }}
  .eyebrow{{ font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:10.5px;
            letter-spacing:.22em; text-transform:uppercase; color:#9A7B2E; font-weight:700; }}
  h1{{ margin:7px 0 0; font-size:26px; letter-spacing:-.02em; }}
  h1 span{{ color:#B98A12; }}
  .sub{{ margin:6px 0 0; color:var(--muted); font-size:13.5px; max-width:86ch; line-height:1.55; }}
  .meta{{ text-align:right; font-family:ui-monospace,Menlo,monospace; font-size:11px;
         color:var(--muted); line-height:1.9; }}
  .meta b{{ color:var(--ink); }}
  .canvas{{ width:100%; overflow-x:auto; }}
  .canvas svg{{ width:100%; min-width:1240px; height:auto; display:block; }}
  .foot{{ display:flex; justify-content:space-between; gap:18px; flex-wrap:wrap;
          border-top:1px solid var(--line); margin-top:12px; padding-top:12px;
          font-family:ui-monospace,Menlo,monospace; font-size:10.5px; color:var(--muted); }}
  @media print{{
    @page{{ size:A3 landscape; margin:7mm; }}
    body{{ background:#fff; }}
    .sheet{{ margin:0; border:0; box-shadow:none; border-radius:0; padding:0; max-width:none; }}
    .canvas svg{{ min-width:0; }}
  }}
</style>
</head>
<body>
<div class="sheet">
  <div class="head">
    <div>
      <div class="eyebrow">Smart India Hackathon · System Design</div>
      <h1>Honey Chain — <span>end-to-end system flowchart</span></h1>
      <p class="sub">Every jar is a chain of signed events: sensors at the hive, a gateway that validates,
      a contract that refuses bad honey, and a public read a consumer can check in one scan.
      Colour marks the layer; solid arrows are the happy path, dashed arrows are failure and exception paths.</p>
    </div>
    <div class="meta">
      <div><b>5</b> layers · <b>4</b> decision gates</div>
      <div>hive #TN-0417 · batch TN-2026-0417</div>
      <div>v1.1 · prints on A3 landscape</div>
    </div>
  </div>
  <div class="canvas">
    {svg}
  </div>
  <div class="foot">
    <span>Honey Chain · blockchain traceability &amp; smart beekeeping management</span>
    <span>read left → right · chart A ends where chart B begins</span>
  </div>
</div>
</body>
</html>'''

with open(os.path.join(OUT_DIR, 'honey-chain-flowchart.html'), 'w') as f:
    f.write(page)

print('wrote', os.path.join(OUT_DIR, 'honey-chain-flowchart.html'))
print('wrote', os.path.join(OUT_DIR, 'honey-chain-flowchart.svg'))
print('canvas height =', H)
