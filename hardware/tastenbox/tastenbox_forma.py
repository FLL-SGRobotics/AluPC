"""AluPC-Tastenbox – dasselbe Gehäuse (Entwurf 7) als Forma-Modell.

Liest alle Maße aus tastenbox_gehaeuse.py (eine Quelle für die Maße), schreibt daraus zwei Forma-Pipe-Skripte
(tastenbox_oberteil.forma, tastenbox_boden.forma) und – wenn Forma installiert ist – baut sie, prüft sie
(--strict: wasserdicht, keine Löcher im Netz) und exportiert STL/3MF/STEP und Vorschaubilder.

Forma: https://github.com/wrong-nebula/forma  (Befehl „forma“ im PATH oder FORMA=/pfad/zu/forma)
Start: python tastenbox_forma.py
"""

from __future__ import annotations

import os
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEGS = 64      # runde Bohrungen (LEDs, Buzzer, Poti) – fein genug für den Druck
ROUND = 6      # Stufen für gerundete Ecken


def params() -> dict:
    """Alle Maße aus dem CadQuery-Skript holen, ohne dass es selbst Dateien schreibt."""
    import cadquery as cq

    real = cq.exporters.export
    cq.exporters.export = lambda *a, **k: None
    try:
        return runpy.run_path(str(HERE / "tastenbox_gehaeuse.py"), run_name="params")
    finally:
        cq.exporters.export = real


def f(v: float) -> str:
    return f"{v:.3f}".rstrip("0").rstrip(".")


def pts(points) -> str:
    return "[" + ", ".join("(" + ", ".join(f(c) for c in p) + ")" for p in points) + "]"


def oberteil(g: dict) -> str:
    eps = 0.05
    bw, bd, bh = g["box_w"], g["box_d"], g["box_h"]
    iw, idp, under, top_t = g["inner_w"], g["inner_d"], g["under"], g["top_t"]
    fl, ft, fz = g["flange"], g["flange_t"], g["flange_z"]
    L = ['units("mm")', "# Oberteil (Entwurf 7) – erzeugt von tastenbox_forma.py, Maße aus tastenbox_gehaeuse.py"]
    L.append(f"_body = box({f(bw)}, {f(bd)}, {f(bh)}, z0=0) | bevel(vertical, {f(g['corner_r'])}, segs={ROUND})"
             f" | bevel(top_rim, {f(g['top_r'])}, segs=3)")
    L.append(f"_rand = box({f(bw + 2 * fl)}, {f(bd + 2 * fl)}, {f(ft)}, z0={f(fz - ft / 2)})"
             f" | bevel(vertical, {f(g['corner_r'] + fl)}, segs={ROUND})")
    L.append(f"_innen = box({f(iw)}, {f(idp)}, {f(under + eps)}, z0={f(-eps)})"
             f" | bevel(vertical, {f(g['corner_r'] - g['wall'])}, segs={ROUND})")
    L.append("deckel = _body | add(_rand) | cut(_innen)")
    # LED-Halter (Rohr unter dem Deckel, Kerbe zur Box-Mitte für die Beine)
    bh_led = g["boss_h"]
    leds = g["leds"]
    L.append(f"deckel = deckel | add(cyl({f(g['led_boss_d'] / 2)}, {f(bh_led + eps)}, segs={SEGS}), at="
             f"{pts([(x, y, under - bh_led / 2 + eps / 2) for x, y in leds])})")
    notches = [(x, y + (1 if y < 0 else -1) * g["led_boss_d"] / 2, under - bh_led + 2.5 / 2 - eps) for x, y in leds]
    L.append(f"deckel = deckel | cut(box(2.2, {f(g['led_boss_d'] * 0.5)}, 2.5), at={pts(notches)})")
    L.append(f"deckel = deckel | cut(cyl({f(g['led_fit'] / 2)}, {f(bh_led + 2 * eps)}, segs={SEGS}), at="
             f"{pts([(x, y, under - bh_led / 2) for x, y in leds])})")
    led_top = top_t - g["led_skin"] + (2 * eps if g["led_skin"] == 0 else 0)
    L.append(f"deckel = deckel | cut(cyl({f(g['led_d'] / 2)}, {f(led_top)}, segs={SEGS}), at="
             f"{pts([(x, y, under + led_top / 2 - eps) for x, y in leds])})")
    # Tasten: Durchbruch 14 × 14 und Absatz 16,2 × 16,2 von unten (Platte 1,5 mm)
    keys = g["keys"]
    L.append(f"deckel = deckel | cut(box({f(g['mx_cut'])}, {f(g['mx_cut'])}, {f(bh + 2)}), at="
             f"{pts([(x, y, bh / 2) for x, y in keys])})")
    rel_h = top_t - g["mx_plate_t"] + eps
    L.append(f"deckel = deckel | cut(box({f(g['mx_relief'])}, {f(g['mx_relief'])}, {f(rel_h)}), at="
             f"{pts([(x, y, under - eps + rel_h / 2) for x, y in keys])})")
    # Poti
    L.append(f"deckel = deckel | cut(cyl({f((g['pot_neck_d'] + 0.4) / 2)}, {f(bh + 2)}, segs={SEGS}), at="
             f"{pts([(g['pot_x'], g['pot_y'], bh / 2)])})")
    # Buzzer-Halter: Rohr, oben offen, Boden mit Loch für die Beine
    seat, floor_t, r_out = g["bz_seat"], g["bz_floor_t"], g["bz_r_out"]
    hz0 = seat - floor_t
    bz = g["buzzers"]
    L.append(f"deckel = deckel | add(cyl({f(r_out)}, {f(under - hz0 + eps)}, segs={SEGS}), at="
             f"{pts([(x, y, hz0 + (under - hz0 + eps) / 2) for x, y in bz])})")
    bore_h = bh - seat + 1
    L.append(f"deckel = deckel | cut(cyl({f(g['bz_fit'] / 2)}, {f(bore_h)}, segs={SEGS}), at="
             f"{pts([(x, y, seat + bore_h / 2) for x, y in bz])})")
    L.append(f"deckel = deckel | cut(cyl({f(g['bz_floor_hole'] / 2)}, {f(floor_t + 2 * eps)}, segs={SEGS}), at="
             f"{pts([(x, y, hz0 + floor_t / 2) for x, y in bz])})")
    # Kabelhaken an den Längswänden
    hooks, slots = [], []
    for hx in (g["x0"] + 36, g["bb_cx"] + g["rim_out_w"] / 2 + g["lip_out"] + g["gap"] / 2):
        for sy in (-1, 1):
            wy = sy * idp / 2
            hooks.append((hx, wy - sy * 2.4, under - 3.5 + eps / 2))
            slots.append((hx, wy - sy * 2.0, under - 5.5 + 4.5 / 2))
    L.append(f"deckel = deckel | add(box({f(g['hook_w'])}, 5.2, {f(7 + eps)}), at={pts(hooks)})")
    L.append(f"deckel = deckel | cut(box({f(g['hook_w'] + 1)}, 3.2, 4.5), at={pts(slots)})")
    # Rastschlitze links/rechts, USB-C-Fenster hinten
    sh = g["nose_hold"] + g["nose_h"] + 2 * g["slot_clear"]
    sz = g["nose_z"] - g["slot_clear"] + sh / 2
    L.append(f"deckel = deckel | cut(box({f(g['wall'] * 3)}, {f(g['snap_w'] + 2 * g['slot_clear'])}, {f(sh)}), at="
             f"{pts([(s * (bw / 2 - g['wall'] / 2), 0, sz) for s in (-1, 1)])})")
    L.append(f"deckel = deckel | cut(box({f(g['usb_win_w'])}, {f(g['wall'] * 3)}, {f(g['usb_win_h'])}), at="
             f"{pts([(g['bb_cx'], bd / 2 - g['wall'] / 2, g['usb_z'])])})")
    L.append('deckel = deckel | mat("PETG", color=(0.30, 0.36, 0.46), roughness=0.55)')
    return "\n".join(L) + "\n"


def boden(g: dict) -> str:
    eps = 0.05
    iw, idp, bt, clr = g["inner_w"], g["inner_d"], g["base_t"], g["base_clear"]
    bw, bd = iw - 2 * clr, idp - 2 * clr
    L = ['units("mm")', "# Boden (Entwurf 7) – erzeugt von tastenbox_forma.py, Maße aus tastenbox_gehaeuse.py"]
    L.append(f"boden = box({f(bw)}, {f(bd)}, {f(bt)}, z0=0)"
             f" | bevel(vertical, {f(g['corner_r'] - g['wall'] - clr)}, segs={ROUND})")
    # Federlaschen mit Nase (Profil in x/z, in y {snap_w} breit)
    st, sw, sl = g["snap_t"], g["snap_w"], g["snap_len"]
    nz, nh, nho = g["nose_z"], g["nose_h"], g["nose_hold"]
    x_face, x_out = iw / 2 - 0.2, g["box_w"] / 2 - 0.3
    for s in (-1, 1):
        L.append(f"boden = boden | add(box({f(st)}, {f(sw)}, {f(sl + eps)}), at="
                 f"{pts([(s * (x_face - st / 2), 0, bt - eps + (sl + eps) / 2)])})")
        prof = [(x_face - st, nz - 0.01), (x_face, nz - 0.01), (x_out, nz + nho), (x_out, nz + nho + 0.8),
                (x_face, nz + nho + nh), (x_face - st, nz + nho + nh)]
        prof = [(s * x, z) for x, z in prof]
        if s < 0:
            prof = prof[::-1]  # gegen den Uhrzeigersinn bleiben
        L.append(f"_nase = extrude2d({pts(prof)}, {f(-sw / 2)}, {f(sw / 2)}) | rot(90, 0, 0)")
        L.append("boden = boden | add(_nase)")
    # Steckbrett-Rahmen mit Rastleiste
    ow, ol, iw2, il = g["rim_out_w"], g["rim_out_l"], g["rim_in_w"], g["rim_in_l"]
    rh, cx = g["rim_h"], g["bb_cx"]
    L.append(f"_rahmen = box({f(ow)}, {f(ol)}, {f(rh)}, at=({f(cx)}, 0, {f(bt + rh / 2 - eps / 2)}))"
             f" | cut(box({f(iw2)}, {f(il)}, {f(rh + 2)}, at=({f(cx)}, 0, {f(bt + rh / 2)})))")
    lip_z = bt + rh - g["lip_h"] / 2
    lips = [(cx + s * (ow / 2 + g["lip_out"] / 2 - eps / 2), 0, lip_z) for s in (-1, 1)]
    L.append(f"_rahmen = _rahmen | add(box({f(g['lip_out'] + eps)}, {f(ol - 8)}, {f(g['lip_h'])}), at={pts(lips)})")
    L.append("boden = boden | add(_rahmen)")
    L.append('boden = boden | mat("PETG", color=(0.42, 0.56, 0.40), roughness=0.55)')
    return "\n".join(L) + "\n"


def run(forma: str, script: Path, outs: list[str], render: str | None = None, view: str = "quad") -> None:
    cmd = [forma, "eval", "--strict"]
    for o in outs:
        cmd += ["--out", o]
    if render:
        cmd += ["--render", render, "--view", view, "--size", "1024"]
    cmd.append(str(script))
    res = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    print(res.stdout.strip() or res.stderr.strip())
    if res.returncode != 0:
        print(res.stderr.strip())
        sys.exit(res.returncode)


if __name__ == "__main__":
    g = params()
    top, base = HERE / "tastenbox_oberteil.forma", HERE / "tastenbox_boden.forma"
    top.write_text(oberteil(g), encoding="utf-8")
    base.write_text(boden(g), encoding="utf-8")
    forma = os.environ.get("FORMA") or shutil.which("forma")
    if not forma:
        print("Forma nicht gefunden – nur die .forma-Skripte geschrieben.")
        sys.exit(0)
    # Forma schreibt nur eine Datei je --out; nacheinander exportieren
    for out in ("forma_oberteil.stl", "forma_oberteil.3mf", "forma_oberteil.step"):
        run(forma, top, [out])
    for out in ("forma_boden.stl", "forma_boden.3mf", "forma_boden.step"):
        run(forma, base, [out])
    run(forma, top, [], render="forma_oberteil.png")
    run(forma, base, [], render="forma_boden.png")
