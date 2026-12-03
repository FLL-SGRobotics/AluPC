"""AluPC-Tastenbox – Einbau-Gehäuse für ein Loch in einer Holzplatte (CadQuery). Entwurf 7.

Entwurf 7: kleines Poti (Gewindehals 8–9 mm, eigener Knopf) statt Zählwerk, zwei Buzzer (links und rechts, schauen
oben heraus), 40 mm hoch, nur 10 mm über dem Holz.
Ein dünner Rand (Flansch) läuft rundum 10 mm über – er liegt auf der Holzplatte auf; darüber schaut die Box
10 mm heraus (mit Rand), der Rest steckt unter dem Holz.

Oberseite von links nach rechts: Buzzer links → 9 Tastatur-Schalter (MX, 3 × 3) → Steckbrett darunter →
Poti (Gewindehals durch den Deckel, Zahnscheibe + Mutter oben, Knopf drauf) → Buzzer rechts. In jeder Ecke DREI 5-mm-LEDs in einer Reihe (rot, grün, blau).

Zwei Teile:
  * Oberteil mit Flansch. Druck: Oberseite nach UNTEN aufs Bett; Stützen NUR unter dem Rand
    (Baumstützen, „nur am Druckbett“) – lassen sich leicht abbrechen.
  * Boden: wird von unten eingesteckt, rastet mit zwei Federlaschen ein (Nasen bündig in Schlitzen der
    Seitenwand – nichts steht über, die Box passt ins Loch). Lösen: Nasen von außen eindrücken, Boden ziehen.
    Auf dem Boden: Rahmen fürs Steckbrett (400 Kontakte) mit Rastleiste für den Bügel aus klemme_pro_micro.py,
    Loch unter dem Zündschloss (falls es länger ist).
Kabel: USB-C des Pro Micro hinten (Fenster).
Buzzer: von OBEN in den Halter drücken (Beine voran, durch das Loch im Halterboden), bis er aufsitzt – dann steht
er 1 mm über der Oberseite. Raus: von unten durch das Loch drücken.
Poti und Buzzer: Maße geschätzt – mit „NACHMESSEN“ markierte Werte vor dem Druck prüfen.
Material: PETG empfohlen (Laschen federn). Alle Maße in mm.
"""

import cadquery as cq

# ============================================================
# PARAMETER
# ============================================================
box_h = 40.0           # Gesamthöhe (innen 37 mm): Zählwerk 26 mm + Luft, Steckbrett mit Pro Micro und Kabeln darunter
wall = 2.4
top_t = 3.0
corner_r = 8.0
flange = 10.0          # Rand rundum über die Box hinaus
flange_t = 2.5         # Dicke des Randes
above_wood = 10.0      # so weit schaut die Box über die Holzplatte (Oberkante Holz bis Oberseite Deckel)
flange_z = box_h - above_wood + flange_t / 2  # Höhe der Rand-Mitte über der Unterkante (Rand liegt auf dem Holz)
flange_edge_r = 1.2    # Kanten am Rand gerundet
top_r = 3.0            # obere Kante der Box gerundet (steht über die Holzplatte)

# LEDs in den 4 Ecken (5 mm). Halter innen am Deckel: LED von unten einstecken, bis der Kragen anliegt –
# die Kuppe schließt dann bündig mit der Oberseite ab. Beine zeigen nach innen (Kerbe), Kabel in die Haken.
led_d = 5.2            # Loch in der Deckplatte (Kuppe)
led_fit = 5.15         # Bohrung im Halter (5-mm-LED klemmt; zu stramm → 5,3)
led_len = 8.6          # LED vom Kragen bis zur Kuppe (Standard 5 mm)
led_boss_d = 9.0
led_inset = 7.0        # Abstand der Loch-Mitte (äußere LED) von den Außenkanten
led_pair = 10.0        # Abstand der LEDs einer Ecke (in einer Reihe entlang der langen Seite)
led_per_corner = 3
led_skin = 0.0         # > 0 (z. B. 0,6): Loch oben geschlossen, Licht scheint durch (nur helles Filament)

# Lichtleiste vorne über den Tasten (WS2812B-Streifen, 10 mm breit, z. B. 60 LEDs/m → 3 LEDs, 144/m → 7)
light_bar = False      # keine Lichtleiste (kein LED-Streifen vorhanden)
bar_shift = 5.0        # Leiste etwas nach rechts: Platz für den Halter der Eck-LED
bar_len = 42.0         # Schlitz-Länge (Eck-LED links vorn bleibt frei)
bar_w = 3.0            # Schlitz-Breite
bar_skin = 0.0         # > 0: geschlossen, diffus (helles Filament)
strip_w = 10.4         # Streifen 10 mm + Luft
strip_h = 3.2          # Streifen + LED-Höhe: Abstand Deckel → Boden der Schiene
rail_t = 1.2

# Kabelhaken innen am Deckel (für LED-Kabel zum Steckbrett)
hook_w = 6.0

# Tastatur-Schalter (MX-kompatibel, z. B. Outemu)
key_pitch = 19.05
mx_cut = 14.0
mx_plate_t = 1.5
mx_relief = 16.2

# Steckbrett 400 Kontakte (längs nach hinten), Rahmen wie die Wanne der Klemme
bb_len = 83.0
bb_w = 55.0
bb_clear = 0.6
rim_wall = 2.0
rim_h = 6.0            # Rahmenhöhe über dem Boden (wie Wanne der Klemme ohne deren Boden)
lip_out = 1.2
lip_h = 1.6

# Rechte Spalte
col_w = 41.0           # rechte Spalte: Poti + rechter Buzzer

# Poti (Bauart WH148/RV16) – Gewindehals durch den Deckel, Zahnscheibe + Mutter oben. Die kleine Nase neben dem
# Hals mit der Zange abbiegen (sonst liegt es nicht flach an).
pot_body_d = 16.0      # aus Fotos geschätzt – nur zur Kontrolle der Abstände
pot_neck_d = 9.0       # Gewindehals: gemessen 8–9 mm → Loch 9,4 (bei 8 mm hält die Mutter es trotzdem fest)

# Zwei Buzzer (links und rechts), Ø 12 × 9,5 mm (übliche Größe) – schauen oben aus dem Deckel heraus
bz_d = 12.0            # Buzzer-Durchmesser – NACHMESSEN
bz_h = 9.5             # Buzzer-Höhe ohne Beine – NACHMESSEN
bz_fit = 12.3          # Bohrung (klemmt leicht; zu stramm → 12,5)
bz_proud = 1.0         # so weit steht der Buzzer über die Oberseite
bz_wall = 1.6          # Wand des Halters
bz_floor_t = 1.0       # Boden des Halters (Buzzer sitzt darauf)
bz_floor_hole = 9.0    # Loch im Halterboden für die Beine (Abstand meist 7,6 mm)
bz_edge = 9.5          # Buzzer-Mitte ↔ Innenwand links bzw. rechts

# Abstände zwischen den Bereichen
gap = 3.0
key_margin = 19.0      # Abstand der Tasten von der linken Wand: links davon sitzt der Buzzer

# Boden
base_t = 3.0
base_clear = 0.3

# Rastlaschen (links und rechts, Mitte der Seite), Nase bündig in einem Schlitz
snap_w = 10.0
snap_t = 2.0
snap_len = 18.0
nose_h = 4.0           # Einführschräge
nose_hold = 1.5        # Halteschräge
slot_clear = 0.4

# Kabelausschnitte hinten
usb_win_w = 14.0       # Pro Micro USB-C
usb_win_h = 11.0

eps = 0.01

# ============================================================
# ABGELEITETE MASSE / LAGE
# ============================================================
keys_w = 2 * key_pitch + mx_relief
rim_in_w, rim_in_l = bb_w + 2 * bb_clear, bb_len + 2 * bb_clear
rim_out_w, rim_out_l = rim_in_w + 2 * rim_wall, rim_in_l + 2 * rim_wall
inner_w = key_margin + keys_w + gap + rim_out_w + 2 * lip_out + gap + col_w
inner_d = rim_out_l + 2.0
box_w = inner_w + 2 * wall
box_d = inner_d + 2 * wall
x0 = -inner_w / 2                                   # linke Innenwand
grid_cx = x0 + key_margin + keys_w / 2
bb_cx = x0 + key_margin + keys_w + gap + lip_out + rim_out_w / 2
col_cx = inner_w / 2 - col_w / 2 - 1.0
bz_r_out = bz_fit / 2 + bz_wall
buzzers = [(x0 + bz_edge, 0.0), (inner_w / 2 - bz_edge, 0.0)]
col_left = inner_w / 2 - 1.0 - col_w
pot_x, pot_y = (col_left + buzzers[1][0] - bz_r_out) / 2, 0.0   # mittig zwischen Steckbrett-Seite und Buzzer

# ============================================================
# OBERTEIL
# ============================================================
body = (cq.Workplane("XY").box(box_w, box_d, box_h, centered=(True, True, False)).edges("|Z").fillet(corner_r)
        .faces(">Z").edges().fillet(top_r))
rim_top = (cq.Workplane("XY").workplane(offset=flange_z - flange_t / 2)
           .rect(box_w + 2 * flange, box_d + 2 * flange).extrude(flange_t)
           .edges("|Z").fillet(corner_r + flange)
           .edges("not |Z").fillet(flange_edge_r))
shell = body.union(rim_top)
shell = shell.cut(cq.Workplane("XY").workplane(offset=-eps)
                  .box(inner_w, inner_d, box_h - top_t + eps, centered=(True, True, False))
                  .edges("|Z").fillet(corner_r - wall))

keys = [(grid_cx + (c - 1) * key_pitch, (1 - r) * key_pitch) for r in range(3) for c in range(3)]
shell = shell.cut(cq.Workplane("XY").pushPoints(keys).rect(mx_cut, mx_cut).extrude(box_h + 1))
shell = shell.cut(cq.Workplane("XY").workplane(offset=box_h - top_t - eps)
                  .pushPoints(keys).rect(mx_relief, mx_relief).extrude(top_t - mx_plate_t + eps))
leds = [(sx * (box_w / 2 - led_inset - k * led_pair), sy * (box_d / 2 - led_inset))
        for sx in (-1, 1) for sy in (-1, 1) for k in range(led_per_corner)]  # je Ecke: außen (k=0) … innen
under = box_h - top_t                                 # Unterseite der Deckplatte
boss_h = led_len - top_t                              # Kuppe bündig mit der Oberseite
footprint = (cq.Workplane("XY").rect(inner_w, inner_d).extrude(box_h).edges("|Z").fillet(corner_r - wall))
for (lx, ly) in leds:
    boss = cq.Workplane("XY").workplane(offset=under - boss_h).center(lx, ly).circle(led_boss_d / 2).extrude(boss_h + eps)
    # Kerbe zur Box-Mitte (quer zur Wand): dort kommen die Beine heraus, die Nachbar-LED ist nicht im Weg
    to_mid = 1 if ly < 0 else -1
    boss = boss.cut(cq.Workplane("XY").workplane(offset=under - boss_h - eps).center(lx, ly + to_mid * led_boss_d / 2)
                    .rect(2.2, led_boss_d * 0.5).extrude(2.5))
    shell = shell.union(boss.intersect(footprint))
    shell = shell.cut(cq.Workplane("XY").workplane(offset=under - boss_h - eps).center(lx, ly)
                      .circle(led_fit / 2).extrude(boss_h + 2 * eps))
shell = shell.cut(cq.Workplane("XY").workplane(offset=under).pushPoints(leds).circle(led_d / 2)
                  .extrude(top_t - led_skin + (eps if led_skin == 0 else 0)))
# Poti: Loch für den Gewindehals
shell = shell.cut(cq.Workplane("XY").center(pot_x, pot_y).circle((pot_neck_d + 0.4) / 2).extrude(box_h + 1))
# Buzzer-Halter: Rohr unter dem Deckel, oben offen, unten Boden mit Loch für die Beine
bz_seat = box_h + bz_proud - bz_h                    # hier sitzt die Unterseite des Buzzers auf
for bx, by in buzzers:
    holder = (cq.Workplane("XY").workplane(offset=bz_seat - bz_floor_t).center(bx, by)
              .circle(bz_r_out).extrude(under - (bz_seat - bz_floor_t) + eps))
    shell = shell.union(holder.intersect(footprint))
    shell = shell.cut(cq.Workplane("XY").workplane(offset=bz_seat).center(bx, by).circle(bz_fit / 2)
                      .extrude(box_h - bz_seat + 1))
    shell = shell.cut(cq.Workplane("XY").workplane(offset=bz_seat - bz_floor_t - eps).center(bx, by)
                      .circle(bz_floor_hole / 2).extrude(bz_floor_t + 2 * eps))

# Lichtleiste: Schlitz vor den Tasten + Schiene darunter (Streifen von rechts einschieben, Klebeseite nach unten)
bar_y = -(19.05 + mx_relief / 2 + (box_d / 2 - wall - 19.05 - mx_relief / 2) / 2)  # Mitte zwischen Tasten und Wand
if light_bar:
    shell = shell.cut(cq.Workplane("XY").workplane(offset=under - eps).center(grid_cx + bar_shift, bar_y)
                      .slot2D(bar_len, bar_w).extrude(top_t - bar_skin + (2 * eps if bar_skin == 0 else eps)))
    rail_len = bar_len + 8
    bx = grid_cx + bar_shift
    rail = (cq.Workplane("XY").workplane(offset=under - strip_h - rail_t).center(bx, bar_y)
            .rect(rail_len, strip_w + 2 * rail_t).extrude(strip_h + rail_t + eps)
            .cut(cq.Workplane("XY").workplane(offset=under - strip_h).center(bx + 2, bar_y)
                 .rect(rail_len, strip_w).extrude(strip_h + eps)))          # rechts offen zum Einschieben
    # Fenster im Schienenboden: Kabel des Streifens nach unten
    rail = rail.cut(cq.Workplane("XY").workplane(offset=under - strip_h - rail_t - eps)
                    .center(bx + rail_len / 2 - 6, bar_y).rect(6, strip_w - 2).extrude(rail_t + 2 * eps))
    shell = shell.union(rail.intersect(footprint))

# Kabelhaken an den Längswänden innen: LED-Kabel von den Ecken zum Steckbrett führen
for hx in (x0 + 36, bb_cx + rim_out_w / 2 + lip_out + gap / 2):  # neben den linken LED-Paaren, rechts neben dem Steckbrett
    for sy in (-1, 1):
        wy = sy * (inner_d / 2)
        hook = (cq.Workplane("XY").workplane(offset=under - 7).center(hx, wy - sy * 2.5)
                .rect(hook_w, 5).extrude(7 + eps)
                .cut(cq.Workplane("XY").workplane(offset=under - 5.5).center(hx, wy - sy * 2.0)
                     .rect(hook_w + 1, 3.2).extrude(4.5)))
        shell = shell.union(hook.intersect(footprint))

nose_z = base_t + snap_len - nose_h - nose_hold
for sx in (-1, 1):
    shell = shell.cut(cq.Workplane("XY").workplane(offset=nose_z - slot_clear)
                      .center(sx * (box_w / 2 - wall / 2), 0)
                      .rect(wall * 3, snap_w + 2 * slot_clear).extrude(nose_hold + nose_h + 2 * slot_clear))

# Pro Micro steckt am hinteren Ende des Steckbretts, USB-C zeigt nach hinten
usb_z = base_t + 8.5 + 2.5 + 1.6 + 1.6               # Mitte USB-C über dem Boden
shell = shell.cut(cq.Workplane("XY").workplane(offset=usb_z - usb_win_h / 2)
                  .center(bb_cx, box_d / 2 - wall / 2).rect(usb_win_w, wall * 3).extrude(usb_win_h))

# ============================================================
# BODEN
# ============================================================
bw, bd = inner_w - 2 * base_clear, inner_d - 2 * base_clear
base = (cq.Workplane("XY").box(bw, bd, base_t, centered=(True, True, False))
        .edges("|Z").fillet(corner_r - wall - base_clear))

for sx in (-1, 1):
    x_face = inner_w / 2 - 0.2
    base = base.union(cq.Workplane("XY").workplane(offset=base_t - eps)
                      .center(sx * (x_face - snap_t / 2), 0).rect(snap_t, snap_w).extrude(snap_len + eps))
    x_out = box_w / 2 - 0.3                         # Nase endet knapp vor der Außenfläche: nichts steht über
    profile = [(x_face - snap_t, nose_z - 0.01), (x_face, nose_z - 0.01), (x_out, nose_z + nose_hold),
               (x_out, nose_z + nose_hold + 0.8), (x_face, nose_z + nose_hold + nose_h),
               (x_face - snap_t, nose_z + nose_hold + nose_h)]
    base = base.union(cq.Workplane("XZ", origin=(0, snap_w / 2, 0))
                      .polyline([(sx * x, z) for x, z in profile]).close().extrude(snap_w))

# Steckbrett-Rahmen mit Rastleiste (gleiche Maße wie die Wanne der Klemme → derselbe Bügel passt)
frame = (cq.Workplane("XY").workplane(offset=base_t).center(bb_cx, 0)
         .rect(rim_out_w, rim_out_l).extrude(rim_h)
         .cut(cq.Workplane("XY").workplane(offset=base_t - eps).center(bb_cx, 0)
              .rect(rim_in_w, rim_in_l).extrude(rim_h + 2 * eps)))
for s in (-1, 1):
    frame = frame.union(cq.Workplane("XY").workplane(offset=base_t + rim_h - lip_h)
                        .center(bb_cx + s * (rim_out_w / 2 + lip_out / 2), 0)
                        .rect(lip_out, rim_out_l - 8).extrude(lip_h))
base = base.union(frame)

# ============================================================
# EXPORT
# ============================================================
cq.exporters.export(shell, "tastenbox_oberteil.stl", tolerance=0.01, angularTolerance=0.1)
cq.exporters.export(base, "tastenbox_boden.stl", tolerance=0.01, angularTolerance=0.1)
cq.exporters.export(shell, "tastenbox_oberteil.step")
cq.exporters.export(base, "tastenbox_boden.step")
cq.exporters.export(shell.union(base), "tastenbox_zusammen.stl", tolerance=0.01, angularTolerance=0.1)
print(f"LED-Halter: {boss_h:.1f} mm unter dem Deckel · Lichtleiste {bar_len:.0f} × {bar_w:.0f} mm bei y={bar_y:.1f}")
print(f"Box {box_w:.1f} × {box_d:.1f} × {box_h} mm, mit Rand {box_w + 2 * flange:.1f} × {box_d + 2 * flange:.1f} mm · "
      f"Loch in der Holzplatte: {box_w + 1:.0f} × {box_d + 1:.0f} mm, Ecken R{corner_r:.0f}")
