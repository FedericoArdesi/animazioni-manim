"""
Il Ciclo di Carnot — Animazione didattica in Manim Community (v0.22+).

Struttura della scena (`CicloDiCarnot`):
  - Atto 0: Titolo introduttivo.
  - Atto 1: Diagramma p-V simbolico (proiezioni V_A, V_D, V_B, V_C), cilindro CAD
            a biella-manovella, barre live orizzontali minimaliste (V, p, T),
            guscio adiabatico in isolamento, bilancio areale espansione vs
            compressione e ciclo continuo a velocità angolare ω costante.
  - Atto 2: Derivazione del rendimento η_C = 1 - T_1/T_2 = ΔT/T_2 su una sola
            equazione centrale con sotto-dimostrazioni animate.
  - Atto 3: Primo principio sul ciclo e derivazione di Q_1/Q_2 = -T_1/T_2.

Convenzioni adottate (da testo di riferimento):
  - T_2 > T_1 (T_2 sorgente calda, T_1 sorgente fredda).
  - Q_2 > 0 calore assorbito, Q_1 < 0 calore ceduto.
  - L > 0 lavoro compiuto dal sistema sull'ambiente.
"""

from manim import *
import numpy as np


# ==============================================================================
# Palette e configurazione globale
# ==============================================================================
BG = "#0e1117"
FG = "#e8eaf0"
MUT = "#8a93a6"
HOT = "#ff6257"      # Sorgente calda T_2 / Q_2 / L_AB
COLD = "#4da3ff"     # Sorgente fredda T_1 / Q_1 / L_CD
ADIA = "#ffd84d"     # Trasformazioni adiabatiche L_BC, L_DA e guscio Q = 0
WORK = "#34d399"     # Lavoro netto L / ΔT
NEGW = "#fb923c"     # Lavoro negativo in compressione
VOL_COL = "#94a3b8"  # Grigio-ardesia neutro per V
PRES_COL = "#e8eaf0" # Bianco-avorio neutro per p
SLASH = "#f472b6"    # Colore unico per tutte le sbarrature del video
GRID = "#1c2334"
AXIS = "#9aa3b5"

STEEL_LIGHT = "#cbd5e1"
STEEL_MID = "#7c889e"
STEEL_DARK = "#242c3d"
BRASS = "#e5b869"
PLATE_NEUT = "#5b6478"

config.background_color = BG


# ==============================================================================
# Parametri termodinamici e geometrici del ciclo
# Ordinamento fedele al libro: V_A < V_D < V_B < V_C  e  p_C < p_D < p_B < p_A
# ==============================================================================
GAMMA = 5.0 / 3.0
T1 = 1.0
T2 = 1.60
VA = 0.80
VB = 2.30

RATIO_ADIAB = (T2 / T1) ** (1.0 / (GAMMA - 1.0))
VD = VA * RATIO_ADIAB
VC = VB * RATIO_ADIAB

PA = T2 / VA
PB = T2 / VB
PD = T1 / VD
PC = T1 / VC

FRAC_B = (VB - VA) / (VC - VA)
FRAC_D = (VD - VA) / (VC - VA)

SYMBOL_COLOR = {
    r"T_2": HOT,
    r"Q_2": HOT,
    r"L_{AB}": HOT,
    r"T_1": COLD,
    r"Q_1": COLD,
    r"L_{CD}": COLD,
    r"L_{BC}": ADIA,
    r"L_{DA}": ADIA,
    "L": WORK,
    r"\Delta T": WORK,
}

PHASE_COLOR_MAP = {
    r"T_2": HOT,
    r"Q_2": HOT,
    r"L_{AB}": HOT,
    r"T_1": COLD,
    r"Q_1": COLD,
    r"L_{CD}": COLD,
    r"L_{BC}": ADIA,
    r"L_{DA}": ADIA,
}

# Geometria del gruppo cilindro CAD originale (spostata a sinistra per equilibrio visivo)
CYL_X = 1.85
HEAD_Y = -1.20
HEAD_POS = np.array([CYL_X, HEAD_Y, 0.0])
R_CRANK = 0.40
L_ROD = 1.24
H_MIN = 0.44
H_MAX = H_MIN + 2.0 * R_CRANK
CYL_INNER_W = 1.48
WALL_T = 0.14
PIST_T = 0.30
WRIST_OFF = 0.16
R_WHEEL = 0.54
CYL_LEN = H_MAX + PIST_T + 0.08
CRANK_POS = HEAD_POS + UP * (H_MIN + WRIST_OFF + L_ROD + R_CRANK)

# Quota fissa condivisa da sorgenti e isolante
GAP_THERMAL = 0.36
RES_W, RES_H = 2.55, 0.48
RES_POS = HEAD_POS + DOWN * (0.10 + GAP_THERMAL + RES_H / 2)

# Barre orizzontali minimaliste (V, p, T) ben staccate dal cilindro e ravvicinate tra loro
BAR_X0 = 4.42
BAR_W = 1.82
BAR_H = 0.15
BAR_YS = (0.62, 0.10, -0.42)
MIN_F = 0.14
MAX_F = 0.92


# ==============================================================================
# Curve temporali disaccoppiate per evitare sovrapposizioni
# ==============================================================================
def early_fade(t: float) -> float:
    """Completa la dissolvenza entro il primo 34% della durata dell'animazione."""
    return float(rush_into(np.clip(t / 0.34, 0.0, 1.0)))


def late_emerge(t: float) -> float:
    """Avvia la comparsa dei nuovi termini solo dopo il 32% della durata."""
    return float(smooth(np.clip((t - 0.32) / 0.68, 0.0, 1.0)))


def late_move(t: float) -> float:
    """Avvia lo scorrimento dei termini superstiti dopo il 24% della durata."""
    return float(smooth(np.clip((t - 0.24) / 0.76, 0.0, 1.0)))


# ==============================================================================
# Modello termodinamico e cinematica biella-manovella
# ==============================================================================
def carnot_state(t: float):
    """Restituisce (V, p, T) lungo il ciclo per t in [0, 4] (1 unità per fase)."""
    t = float(np.clip(t, 0.0, 4.0))
    if t <= 1.0:
        v = VA + (VB - VA) * t
        return v, T2 / v, T2
    if t <= 2.0:
        v = VB + (VC - VB) * (t - 1.0)
        p = PB * (VB / v) ** GAMMA
        return v, p, p * v
    if t <= 3.0:
        v = VC + (VD - VC) * (t - 2.0)
        return v, T1 / v, T1
    v = VD + (VA - VD) * (t - 3.0)
    p = PA * (VA / v) ** GAMMA
    return v, p, p * v


def slider_crank_angle(frac: float, expanding: bool) -> float:
    """Inverte esattamente la cinematica biella-manovella dato `frac` in [0, 1]."""
    d = L_ROD + R_CRANK - 2.0 * R_CRANK * float(np.clip(frac, 0.0, 1.0))
    cos_phi = np.clip((L_ROD ** 2 - R_CRANK ** 2 - d ** 2) / (2.0 * d * R_CRANK), -1.0, 1.0)
    ang = float(np.arccos(cos_phi))
    return -ang if expanding else ang


def crank_forward_state(u: float):
    """
    Cinematica diretta a velocità angolare costante (`u` in giri):
    ricava la corsa reale del pistone e il corrispondente stato di Carnot.
    """
    u_mod = float(u % 1.0)
    phi = -np.pi + 2.0 * np.pi * u_mod
    d = -R_CRANK * np.cos(phi) + np.sqrt(max(1e-9, L_ROD ** 2 - (R_CRANK * np.sin(phi)) ** 2))
    frac = float(np.clip((L_ROD + R_CRANK - d) / (2.0 * R_CRANK), 0.0, 1.0))
    v = VA + frac * (VC - VA)

    if u_mod <= 0.5:
        if frac <= FRAC_B:
            q = np.sin(np.pi * np.clip(frac / max(FRAC_B, 1e-4), 0.0, 1.0)) ** 0.45
            return phi, frac, v, T2 / v, T2, "hot", float(q), 0
        p = PB * (VB / v) ** GAMMA
        return phi, frac, v, p, p * v, "ins", 0.0, 1

    if frac >= FRAC_D:
        s = (1.0 - frac) / max(1.0 - FRAC_D, 1e-4)
        q = np.sin(np.pi * np.clip(s, 0.0, 1.0)) ** 0.45
        return phi, frac, v, T1 / v, T1, "cold", float(q), 2
    p = PA * (VA / v) ** GAMMA
    return phi, frac, v, p, p * v, "ins", 0.0, 3


def lerp_hex(c1: str, c2: str, a: float) -> str:
    """Interpola linearmente tra due colori esadecimali #RRGGBB."""
    a = float(np.clip(a, 0.0, 1.0))
    v1 = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    v2 = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(x + (y - x) * a)) for x, y in zip(v1, v2))


def plate_color_from_val(pv: float) -> str:
    """Mappa pv in [-1, +1] sul colore della piastra (+1=HOT, 0=neutra, -1=COLD)."""
    if pv >= 0.0:
        return lerp_hex(PLATE_NEUT, HOT, pv)
    return lerp_hex(PLATE_NEUT, COLD, -pv)


def build_curve(axes: Axes, t0: float, t1: float, color: str, stroke_width: float = 2.6):
    """Genera un arco parametrico continuo sul diagramma p-V tra `t0` e `t1`."""
    if t1 <= t0 + 1e-4:
        return VGroup()
    n_pts = max(12, int(64 * (t1 - t0)))
    ts = np.linspace(t0, t1, n_pts)
    pts = [axes.c2p(*carnot_state(ti)[:2]) for ti in ts]
    return VMobject(color=color, stroke_width=stroke_width).set_points_smoothly(pts)


# ==============================================================================
# Primitive CAD originali del cilindro/pistone, flussi termici e barre
# ==============================================================================
def make_hatch_lines(x0: float, x1: float, y0: float, y1: float,
                     step: float = 0.14, color: str = "#3a455e",
                     stroke_width: float = 1.0) -> VGroup:
    """Genera tratteggio tecnico a 45° dentro il rettangolo [x0, x1] x [y0, y1]."""
    lines = VGroup()
    c_min = (y0 - x1) + step * 0.5
    c_max = (y1 - x0) - step * 0.5
    eps = 1e-6
    for c in np.arange(c_min, c_max, step):
        pts = []
        for x in (x0, x1):
            y = x + c
            if y0 - eps <= y <= y1 + eps:
                pts.append(np.array([x, y, 0.0]))
        for y in (y0, y1):
            x = y - c
            if x0 - eps <= x <= x1 + eps:
                p = np.array([x, y, 0.0])
                if not any(np.linalg.norm(p - q) < 1e-4 for q in pts):
                    pts.append(p)
        if len(pts) >= 2:
            lines.add(Line(pts[0], pts[1], color=color, stroke_width=stroke_width))
    return lines


def make_conrod(p_wrist: np.ndarray, p_crank: np.ndarray,
                r_small: float = 0.055, r_big: float = 0.082) -> VGroup:
    """Costruisce la biella rastremata con boccole e perni di piede e testa."""
    vec = p_crank - p_wrist
    dist = float(np.linalg.norm(vec))
    u = vec / max(dist, 1e-6)
    n = np.array([-u[1], u[0], 0.0])
    w_s, w_b = r_small * 0.72, r_big * 0.76

    shaft = Polygon(
        p_wrist + n * w_s, p_crank + n * w_b,
        p_crank - n * w_b, p_wrist - n * w_s,
        fill_color=STEEL_MID, fill_opacity=1.0,
        stroke_color=STEEL_LIGHT, stroke_width=1.4,
    )
    flute = Line(
        p_wrist + u * (r_small * 1.4), p_crank - u * (r_big * 1.4),
        color=STEEL_DARK, stroke_width=2.2,
    )
    small_end = Circle(
        radius=r_small, fill_color=STEEL_MID, fill_opacity=1.0,
        stroke_color=STEEL_LIGHT, stroke_width=1.4,
    ).move_to(p_wrist)
    big_end = Circle(
        radius=r_big, fill_color=STEEL_MID, fill_opacity=1.0,
        stroke_color=STEEL_LIGHT, stroke_width=1.4,
    ).move_to(p_crank)
    pin_s = Dot(p_wrist, radius=r_small * 0.48, color=BRASS)
    pin_b = Dot(p_crank, radius=r_big * 0.46, color=HOT)
    return VGroup(shaft, flute, small_end, big_end, pin_s, pin_b)


def make_flywheel(center: np.ndarray, r_wheel: float, r_crank: float,
                  pin_vec: np.ndarray, n_spokes: int = 5) -> VGroup:
    """Costruisce volano a 5 razze e braccio manovella solidali al perno."""
    rim = Annulus(
        inner_radius=r_wheel * 0.78, outer_radius=r_wheel,
        fill_color=STEEL_DARK, fill_opacity=0.92,
        stroke_color=STEEL_LIGHT, stroke_width=1.8,
    ).move_to(center)
    web = Circle(
        radius=r_wheel * 0.78, fill_color="#171d29", fill_opacity=0.72, stroke_width=0,
    ).move_to(center)

    phi_vis = np.arctan2(pin_vec[1], pin_vec[0])
    spokes = VGroup(*[
        Line(
            center,
            center + r_wheel * 0.78 * np.array([
                np.cos(phi_vis + k * 2 * np.pi / n_spokes),
                np.sin(phi_vis + k * 2 * np.pi / n_spokes),
                0.0,
            ]),
            color="#4a556b", stroke_width=2.6,
        )
        for k in range(n_spokes)
    ])

    u_pin = pin_vec / max(float(np.linalg.norm(pin_vec)), 1e-6)
    n_pin = np.array([-u_pin[1], u_pin[0], 0.0])
    crank_arm = Polygon(
        center - u_pin * (r_crank * 0.35) + n_pin * 0.085,
        center + pin_vec + n_pin * 0.055,
        center + pin_vec - n_pin * 0.055,
        center - u_pin * (r_crank * 0.35) - n_pin * 0.085,
        fill_color="#4c576e", fill_opacity=1.0,
        stroke_color=STEEL_LIGHT, stroke_width=1.2,
    )
    axle = Dot(center, radius=0.065, color=STEEL_LIGHT)
    axle_core = Dot(center, radius=0.025, color=BG)
    return VGroup(web, spokes, rim, crank_arm, axle, axle_core)


def make_piston_body(center: np.ndarray, width: float, thickness: float) -> VGroup:
    """Costruisce il pistone originale con due fasce elastiche e bordo di tenuta."""
    body = RoundedRectangle(
        corner_radius=0.03, width=width, height=thickness,
        fill_color="#94a3b8", fill_opacity=1.0,
        stroke_color=STEEL_LIGHT, stroke_width=1.6,
    ).move_to(center)
    rings = VGroup(*[
        Line(
            center + off * UP - RIGHT * (width * 0.48),
            center + off * UP + RIGHT * (width * 0.48),
            color=STEEL_DARK, stroke_width=2.0,
        )
        for off in (-thickness * 0.34, -thickness * 0.20)
    ])
    crown_line = Line(
        center - (thickness * 0.47) * UP - RIGHT * (width * 0.46),
        center - (thickness * 0.47) * UP + RIGHT * (width * 0.46),
        color="#e2e8f0", stroke_width=1.2,
    )
    return VGroup(body, rings, crown_line)


def make_vertical_chevrons(x_center: float, y_bot: float, y_top: float,
                           entering: bool, color: str, q: float,
                           t_clk: float) -> VGroup:
    """Genera chevron direzionali animati nello spazio fisso tra sorgente e base."""
    span = y_top - y_bot
    dir_s = 1.0 if entering else -1.0
    chevrons = VGroup()
    for k in range(3):
        phase = (k / 3.0 + dir_s * 0.95 * t_clk) % 1.0
        cy = y_bot + phase * span
        alpha_edge = float(np.sin(np.pi * phase) ** 0.5)
        for dx in (-0.42, 0.0, 0.42):
            cx = x_center + dx
            dy_tip = 0.072 * dir_s
            ch = VMobject(color=color, stroke_width=2.4)
            ch.set_points_as_corners([
                [cx - 0.08, cy - dy_tip, 0],
                [cx, cy + dy_tip, 0],
                [cx + 0.08, cy - dy_tip, 0],
            ])
            ch.set_stroke(opacity=q * alpha_edge)
            chevrons.add(ch)
    return chevrons


def make_adiabatic_jacket(y_gap_bot: float, y_gap_top: float, x_q_tag: float,
                          opacity: float = 1.0) -> VGroup:
    """Guscio adiabatico a U attorno a base e pareti del cilindro + etichetta Q = 0."""
    y_mid = (y_gap_bot + y_gap_top) / 2
    x_out = CYL_INNER_W / 2 + WALL_T + 0.105
    y_top_j = HEAD_Y + CYL_LEN + 0.02
    y_bot_j = HEAD_Y - 0.135
    jacket = VMobject(color=ADIA, stroke_width=3.2)
    jacket.set_points_as_corners([
        [CYL_X - x_out, y_top_j, 0],
        [CYL_X - x_out, y_bot_j, 0],
        [CYL_X + x_out, y_bot_j, 0],
        [CYL_X + x_out, y_top_j, 0],
    ])
    jacket.set_stroke(opacity=opacity)
    tag = MathTex("Q = 0", font_size=24, color=ADIA).set_opacity(opacity).move_to([x_q_tag + 0.06, y_mid, 0])
    return VGroup(jacket, tag)


def make_telemetry_panel() -> VGroup:
    """Costruisce le 3 barre orizzontali vuote con contorno sottile e tacche allineate."""
    panel = VGroup()
    ticks_spec = [
        ((MIN_F, "V_A", VOL_COL), (MAX_F, "V_C", VOL_COL)),
        ((MIN_F, "p_C", PRES_COL), (MAX_F, "p_A", PRES_COL)),
        ((MIN_F, "T_1", COLD),     (MAX_F, "T_2", HOT)),
    ]

    for by, sym, col, t_pair in zip(BAR_YS, ("V", "p", "T"), (VOL_COL, PRES_COL, FG), ticks_spec):
        frame = Rectangle(
            width=BAR_W, height=BAR_H,
            fill_opacity=0.0,
            stroke_color="#334155", stroke_width=0.8,
        ).move_to([BAR_X0 + BAR_W / 2, by, 0]).set_z_index(2)
        lbl = MathTex(sym, font_size=24, color=col).move_to([BAR_X0 - 0.28, by, 0])
        panel.add(frame, lbl)

        for ft, ts, tc in t_pair:
            xt = BAR_X0 + ft * BAR_W
            tick = Line(
                [xt, by - BAR_H / 2 - 0.02, 0],
                [xt, by - BAR_H / 2 - 0.08, 0],
                color=tc, stroke_width=1.4,
            ).set_opacity(0.88)
            tl = MathTex(ts, font_size=15, color=tc).next_to(tick, DOWN, buff=0.035)
            panel.add(tick, tl)

    return panel


# ==============================================================================
# Helper per costruzione, scomposizione e sbarramento delle equazioni
# ==============================================================================
def build_eq(spec, font_size: int = 40):
    """Costruisce un `MathTex` indicizzato da una lista di tuple `(chiave, tex[, colore])`."""
    texes = [s[1] for s in spec]
    eq = MathTex(*texes, font_size=font_size, color=FG)
    keys = {}
    for i, s in enumerate(spec):
        key, tex = s[0], s[1]
        keys[key] = i
        col = s[2] if len(s) > 2 else SYMBOL_COLOR.get(tex)
        if col is not None:
            eq[i].set_color(col)
    return eq, keys


def ln_spec(p: str, num_k: str, num_tex: str, den_k: str, den_tex: str):
    """Restituisce i sotto-termini di ln(num/den) tenendo separate le tonde."""
    return [
        (f"{p}_ln", r"\ln"),
        (f"{p}_lp", r"\left("),
        (f"{p}_ob", "{"),
        (num_k, num_tex),
        (f"{p}_bar", r"\over"),
        (den_k, den_tex),
        (f"{p}_cb", "}"),
        (f"{p}_rp", r"\right)"),
    ]


def ln_moves(po: str, no: str, do: str, pn: str, nn: str, dn: str):
    """Restituisce le coppie di corrispondenza diretta tra due blocchi `ln_spec`."""
    return [
        (f"{po}_ln", f"{pn}_ln"),
        (f"{po}_lp", f"{pn}_lp"),
        (f"{po}_ob", f"{pn}_ob"),
        (no, nn),
        (f"{po}_bar", f"{pn}_bar"),
        (do, dn),
        (f"{po}_cb", f"{pn}_cb"),
        (f"{po}_rp", f"{pn}_rp"),
    ]


def make_slash(mob: Mobject, pad: float = 0.03, stroke_width: float = 2.6) -> Line:
    """Sbarramento uniforme in colore e spessore per tutte le semplificazioni."""
    return Line(
        mob.get_corner(DL) + DL * pad,
        mob.get_corner(UR) + UR * pad,
        color=SLASH,
        stroke_width=stroke_width,
    )


def split_vx(mob: Mobject):
    """Separa il glifo `V` dal suo pedice all'interno di un singolo termine `V_X`."""
    if len(mob) >= 2:
        return mob[0], (mob[1] if len(mob) == 2 else VGroup(*mob[1:]))
    return mob, None


# ==============================================================================
# Scena principale
# ==============================================================================
class CicloDiCarnot(Scene):
    # Atti da renderizzare: 0 intro, 1 ciclo, 2 rendimento, 3 calori.
    ATTI = (0, 1, 2, 3)

    def _atto(self, n: int) -> bool:
        """Apre l'atto n. Gli atti precedenti vengono calcolati senza produrre
        video, quelli successivi all'ultimo richiesto non vengono eseguiti."""
        if n > max(self.ATTI):
            return False
        self.next_section(f"atto{n}", skip_animations=n not in self.ATTI)
        return True

    def swap_header(self, old_header: Mobject, new_text: str, font_size: int = 44) -> Mobject:
        """Sostituisce il titolo superiore con dissolvenza pulita (senza morphing)."""
        new_h = Tex(new_text, font_size=font_size, color=FG).move_to([0, 3.55, 0])
        self.play(
            FadeOut(old_header, shift=UP * 0.14),
            FadeIn(new_h, shift=DOWN * 0.14),
            run_time=0.65,
        )
        return new_h

    def morph(self, old, OK, new, NK, *, moves=(), copy_old=(),
              expand=(), collapse=(), fade_out=(), fade_in=(),
              extra=(), reserved_old=(), reserved_new=(),
              cleanup_extra=(), early_fade_out: bool = False,
              slash_fade=(), run_time: float = 1.35, arc: float = 0.0):
        """
        Esegue una transizione strutturata sui singoli sotto-termini tra `old` e `new`,
        evitando sovrapposizioni durante espansioni, collassi e sbarramenti.
        """
        old_vis = {k: i for k, i in OK.items() if old[i].width > 1e-3 or old[i].height > 1e-3}
        new_vis = {k: i for k, i in NK.items() if new[i].width > 1e-3 or new[i].height > 1e-3}
        used_old = set(reserved_old)
        used_new = set(reserved_new)
        anims = []

        move_rf = late_move if early_fade_out else smooth

        self.remove(old)
        for k, i in old_vis.items():
            if k not in reserved_old:
                self.add(old[i])

        for ko, kn in moves:
            anims.append(ReplacementTransform(old[OK[ko]], new[NK[kn]], path_arc=arc, rate_func=move_rf))
            used_old.add(ko)
            used_new.add(kn)

        for ko, kn in copy_old:
            anims.append(TransformFromCopy(old[OK[ko]], new[NK[kn]], path_arc=arc, rate_func=move_rf))
            used_old.add(ko)
            used_new.add(kn)

        for ks, dsts in expand:
            src_c = old[OK[ks]].get_center()
            dsts_vis = [d for d in dsts if d in new_vis]
            dst_c = np.mean([new[NK[d]].get_center() for d in dsts_vis], axis=0)
            anims.append(
                FadeOut(old[OK[ks]], shift=(dst_c - src_c) * 0.25, scale=0.75, rate_func=early_fade)
            )
            for d in dsts_vis:
                anims.append(
                    FadeIn(new[NK[d]], shift=new[NK[d]].get_center() - src_c, scale=0.68, rate_func=late_emerge)
                )
            used_old.add(ks)
            used_new.update(dsts)

        for srcs, kd in collapse:
            dst_c = new[NK[kd]].get_center()
            srcs_vis = [s for s in srcs if s in old_vis]
            src_c = np.mean([old[OK[s]].get_center() for s in srcs_vis], axis=0)
            for s in srcs_vis:
                anims.append(
                    FadeOut(old[OK[s]], shift=dst_c - old[OK[s]].get_center(), scale=0.35, rate_func=early_fade)
                )
            anims.append(
                FadeIn(new[NK[kd]], shift=dst_c - src_c, scale=0.72, rate_func=late_emerge)
            )
            used_old.update(srcs)
            used_new.add(kd)

        for sl_mob, target_key in slash_fade:
            if target_key is not None and target_key in NK:
                dst_c = new[NK[target_key]].get_center()
                anims.append(
                    FadeOut(sl_mob, shift=dst_c - sl_mob.get_center(), scale=0.15, rate_func=early_fade)
                )
            else:
                anims.append(FadeOut(sl_mob, scale=0.35, rate_func=early_fade))

        fo_rf = early_fade if early_fade_out else smooth
        for ko in fade_out:
            if ko in used_old:
                continue
            anims.append(FadeOut(old[OK[ko]], scale=0.55 if early_fade_out else 0.8, rate_func=fo_rf))
            used_old.add(ko)

        for kn in fade_in:
            if kn in used_new:
                continue
            anims.append(FadeIn(new[NK[kn]], scale=0.9, rate_func=late_emerge if early_fade_out else smooth))
            used_new.add(kn)

        anims.extend(extra)

        for k, i in old_vis.items():
            if k not in used_old:
                anims.append(FadeOut(old[i], rate_func=fo_rf))
        for k, i in new_vis.items():
            if k not in used_new:
                anims.append(FadeIn(new[i]))

        self.play(*anims, run_time=run_time)
        self.remove(*old, *new, *cleanup_extra)
        self.add(new)

    def telescope(self, old, OK, new, NK, *, moves=(), fade_in=(),
                  extra=(), reserved_new=(), run_time: float = 0.95):
        """Estensione progressiva centrata "a cannocchiale"."""
        old_right = old.get_right()
        extra_anims = list(extra)
        used_in = set(reserved_new)
        for kn in fade_in:
            if kn in used_in:
                continue
            m = new[NK[kn]]
            if m.width > 1e-3 or m.height > 1e-3:
                dx = max(0.25, m.get_center()[0] - old_right[0])
                extra_anims.append(
                    FadeIn(m, shift=RIGHT * min(dx, 0.55), scale=0.88, rate_func=late_emerge)
                )
                used_in.add(kn)

        self.morph(
            old, OK, new, NK,
            moves=moves,
            extra=extra_anims,
            reserved_new=used_in,
            run_time=run_time,
        )

    def construct(self):
        self.camera.background_color = BG

        if not self._atto(0):
            return

        # ======================================================================
        # ATTO 0 — Titolo introduttivo
        # ======================================================================
        intro_title = Tex(r"Il Ciclo di Carnot", font_size=92).set_color_by_gradient(HOT, COLD)
        intro_title.move_to(UP * 0.55)
        divider = (
            Line(LEFT * 1.9, RIGHT * 1.9, stroke_width=4)
            .set_stroke(color=[HOT, COLD])
            .next_to(intro_title, DOWN, buff=0.42)
        )
        subtitle = Tex(
            r"Il ciclo reversibile di una macchina termica ideale",
            font_size=34, color=MUT,
        ).next_to(divider, DOWN, buff=0.34)

        self.play(FadeIn(intro_title, shift=UP * 0.3, scale=1.05), run_time=1.2)
        self.play(Create(divider), FadeIn(subtitle, shift=UP * 0.15), run_time=0.8)
        self.wait(1.3)

        header = Tex(r"Il Ciclo di Carnot", font_size=44).set_color_by_gradient(HOT, COLD)
        header.move_to([0, 3.55, 0])
        self.play(
            FadeOut(intro_title, divider, subtitle, shift=UP * 0.2),
            FadeIn(header, shift=DOWN * 0.15),
            run_time=0.8,
        )

        if not self._atto(1):
            return

        # ======================================================================
        # ATTO 1 — Diagramma p-V simbolico, cilindro CAD e barre orizzontali
        # ======================================================================
        axes = Axes(
            x_range=[0, 5.1, 1],
            y_range=[0, 2.25, 0.5],
            x_length=4.85,
            y_length=4.05,
            tips=True,
            axis_config={
                "color": AXIS, "stroke_width": 1.9,
                "include_numbers": False, "include_ticks": False,
                "tip_width": 0.13, "tip_height": 0.13,
            },
        )
        axes.shift(np.array([-6.48, -2.35, 0.0]) - axes.c2p(0, 0))
        axes.set_z_index(3)

        grid = VGroup(*[
            Line(axes.c2p(v, 0), axes.c2p(v, 2.25), color=GRID, stroke_width=1.0)
            for v in (1, 2, 3, 4, 5)
        ], *[
            Line(axes.c2p(0, p), axes.c2p(5.1, p), color=GRID, stroke_width=1.0)
            for p in (0.5, 1.0, 1.5, 2.0)
        ]).set_z_index(0)

        x_name = MathTex(r"V\;(\text{m}^3)", font_size=25, color=FG).next_to(axes.c2p(5.1, 0), RIGHT, buff=0.08).set_z_index(3)
        y_name = MathTex(r"p\;(\text{Pa})", font_size=25, color=FG).next_to(axes.c2p(0, 2.25), UP, buff=0.08).set_z_index(3)

        def make_iso(temp_val: float, v0: float, v1: float, color: str):
            curve = VMobject(color=color, stroke_width=1.4)
            curve.set_points_smoothly([axes.c2p(v, temp_val / v) for v in np.linspace(v0, v1, 60)])
            return DashedVMobject(curve, num_dashes=28, dashed_ratio=0.55).set_stroke(opacity=0.45).set_z_index(3)

        iso_hot = make_iso(T2, 0.74, 4.85, HOT)
        iso_cold = make_iso(T1, 0.48, 4.85, COLD)
        t2_tag = MathTex("T_2", font_size=26, color=HOT).next_to(axes.c2p(4.85, T2 / 4.85), UR, buff=0.05).set_z_index(4)
        t1_tag = MathTex("T_1", font_size=26, color=COLD).next_to(axes.c2p(4.85, T1 / 4.85), DR, buff=0.05).set_z_index(4)

        dot_A = Dot(axes.c2p(VA, PA), radius=0.05, color=HOT).set_z_index(5)
        dot_B = Dot(axes.c2p(VB, PB), radius=0.05, color=HOT).set_z_index(5)
        dot_C = Dot(axes.c2p(VC, PC), radius=0.05, color=COLD).set_z_index(5)
        dot_D = Dot(axes.c2p(VD, PD), radius=0.05, color=COLD).set_z_index(5)
        lbl_A = MathTex("A", font_size=27, color=FG).next_to(dot_A, UR, buff=0.05).set_z_index(5)
        lbl_B = MathTex("B", font_size=27, color=FG).next_to(dot_B, UR, buff=0.06).set_z_index(5)
        lbl_C = MathTex("C", font_size=27, color=FG).next_to(dot_C, UR, buff=0.06).set_z_index(5)
        lbl_D = MathTex("D", font_size=27, color=FG).next_to(dot_D, DL, buff=0.06).set_z_index(5)

        def make_v_proj(v_val: float, p_val: float, tex_str: str) -> VGroup:
            v_line = DashedVMobject(
                Line(axes.c2p(v_val, 0), axes.c2p(v_val, p_val), color=AXIS, stroke_width=1.1),
                num_dashes=max(4, int(10 * p_val)),
                dashed_ratio=0.55,
            ).set_stroke(opacity=0.45)
            tick = Line(
                axes.c2p(v_val, 0) + DOWN * 0.05,
                axes.c2p(v_val, 0) + UP * 0.05,
                color=AXIS, stroke_width=1.8,
            )
            lbl = MathTex(tex_str, font_size=22, color="#b4bdd0").next_to(
                axes.c2p(v_val, 0), DOWN, buff=0.14
            )
            return VGroup(v_line, tick, lbl).set_z_index(3)

        proj_A = make_v_proj(VA, PA, "V_A")
        proj_B = make_v_proj(VB, PB, "V_B")
        proj_C = make_v_proj(VC, PC, "V_C")
        proj_D = make_v_proj(VD, PD, "V_D")

        # Pareti CAD originali con tratteggio, flange e supporto superiore del volano
        cyl_static = VGroup()
        chamber_bg = Rectangle(
            width=CYL_INNER_W, height=CYL_LEN,
            fill_color="#121722", fill_opacity=0.95, stroke_width=0,
        ).move_to(HEAD_POS + UP * (CYL_LEN / 2))
        cyl_static.add(chamber_bg)

        for side in (-1, 1):
            wx0 = HEAD_POS[0] + side * (CYL_INNER_W / 2)
            wx1 = wx0 + side * WALL_T
            x_min, x_max = min(wx0, wx1), max(wx0, wx1)
            y_min, y_max = HEAD_POS[1] - 0.08, HEAD_POS[1] + CYL_LEN
            wall = Rectangle(
                width=WALL_T, height=y_max - y_min,
                fill_color="#192030", fill_opacity=1.0,
                stroke_color=STEEL_LIGHT, stroke_width=1.6,
            ).move_to([(x_min + x_max) / 2, (y_min + y_max) / 2, 0])
            hatch = make_hatch_lines(x_min, x_max, y_min, y_max, step=0.14)
            flange = Line(
                [HEAD_POS[0] + side * (CYL_INNER_W / 2), HEAD_POS[1] + CYL_LEN, 0],
                [HEAD_POS[0] + side * (CYL_INNER_W / 2 + WALL_T + 0.08), HEAD_POS[1] + CYL_LEN, 0],
                color=STEEL_LIGHT, stroke_width=2.2,
            )
            cyl_static.add(wall, hatch, flange)

        cap = RoundedRectangle(
            corner_radius=0.04, width=0.56, height=0.14,
            fill_color=STEEL_DARK, fill_opacity=1.0,
            stroke_color=STEEL_MID, stroke_width=1.2,
        ).move_to(CRANK_POS + UP * (R_WHEEL + 0.14))
        stem = Line(CRANK_POS, CRANK_POS + UP * (R_WHEEL + 0.07), color=STEEL_MID, stroke_width=2.5)
        cyl_static.add(stem, cap)

        # Sorgenti di stato condivise
        progress = ValueTracker(0.0)
        plate_val = ValueTracker(1.0)  # +1 HOT, 0 neutra, -1 COLD (sfumatura fluida)
        fast_u = ValueTracker(0.0)
        clock_t = ValueTracker(0.0)
        clock_t.add_updater(lambda m, dt: m.increment_value(min(dt, 0.05)))
        self.add(clock_t)

        drive = {"fast": False}

        def get_kin():
            if not drive["fast"]:
                t = float(np.clip(progress.get_value(), 0.0, 4.0))
                v, p, temp = carnot_state(t)
                frac = (v - VA) / (VC - VA)
                phi = slider_crank_angle(frac, t <= 2.0)
                if t < 1.0:
                    hm, q = "hot", 1.0
                elif t < 2.0:
                    hm, q = "ins", 0.0
                elif t < 3.0:
                    hm, q = "cold", 1.0
                else:
                    hm, q = "ins", 0.0
                return phi, frac, v, p, temp, hm, q
            phi, frac, v, p, temp, hm, q, _ = crank_forward_state(fast_u.get_value())
            return phi, frac, v, p, temp, hm, q

        def make_diathermal_plate():
            if not drive["fast"]:
                col = plate_color_from_val(plate_val.get_value())
            else:
                _, _, _, _, _, hm, q = get_kin()
                if hm == "hot":
                    col = lerp_hex(PLATE_NEUT, HOT, q)
                elif hm == "cold":
                    col = lerp_hex(PLATE_NEUT, COLD, q)
                else:
                    col = PLATE_NEUT
            return Rectangle(
                width=CYL_INNER_W + 2 * WALL_T, height=0.09,
                fill_color=col, fill_opacity=0.95,
                stroke_color=STEEL_LIGHT, stroke_width=1.3,
            ).move_to(HEAD_POS + DOWN * 0.045)

        def make_gas_rect():
            _, frac, _, _, temp, _, _ = get_kin()
            h = H_MIN + frac * (2.0 * R_CRANK)
            alpha = (temp - T1) / (T2 - T1)
            return Rectangle(
                width=CYL_INNER_W, height=h,
                fill_color=lerp_hex(COLD, HOT, alpha), fill_opacity=0.54, stroke_width=0,
            ).move_to(HEAD_POS + UP * (h / 2))

        def make_mechanism():
            phi, frac, _, _, _, _, _ = get_kin()
            h = H_MIN + frac * (2.0 * R_CRANK)
            piston_center = HEAD_POS + UP * (h + PIST_T / 2)
            wrist_pos = HEAD_POS + UP * (h + WRIST_OFF)
            pin_vec = R_CRANK * (np.cos(phi) * UP - np.sin(phi) * LEFT)
            crank_pin = CRANK_POS + pin_vec
            return VGroup(
                make_flywheel(CRANK_POS, R_WHEEL, R_CRANK, pin_vec),
                make_piston_body(piston_center, CYL_INNER_W - 0.02, PIST_T),
                make_conrod(wrist_pos, crank_pin),
            )

        diathermal_plate = always_redraw(make_diathermal_plate)
        gas_rect = always_redraw(make_gas_rect)
        mechanism = always_redraw(make_mechanism)

        # Particelle interne ad alta escursione termica (~5.4x più veloci a T_2 rispetto a T_1)
        rng = np.random.default_rng(42)
        n_particles = 14
        p_uv = rng.uniform(0.08, 0.92, size=(n_particles, 2))
        angles = rng.uniform(0, 2 * np.pi, size=n_particles)
        p_vel = np.column_stack([np.cos(angles), np.sin(angles)]) * 1.35
        particles = VGroup(*[Dot(radius=0.032, color=WHITE, fill_opacity=0.72) for _ in range(n_particles)])

        def update_particles(mob, dt):
            _, frac, _, _, temp, _, _ = get_kin()
            h = H_MIN + frac * (2.0 * R_CRANK)
            t_alpha = np.clip((temp - T1) / (T2 - T1), 0.0, 1.0)
            scale = 0.35 + 1.55 * t_alpha
            step = min(dt, 0.04) * scale
            for i, dot in enumerate(mob):
                p_uv[i] += p_vel[i] * step
                for ax in (0, 1):
                    if p_uv[i, ax] < 0.07:
                        p_uv[i, ax] = 0.07
                        p_vel[i, ax] *= -1
                    elif p_uv[i, ax] > 0.93:
                        p_uv[i, ax] = 0.93
                        p_vel[i, ax] *= -1
                dot.move_to([
                    (CYL_X - CYL_INNER_W / 2) + p_uv[i, 0] * CYL_INNER_W,
                    HEAD_Y + p_uv[i, 1] * h,
                    0.0,
                ])

        particles.add_updater(update_particles)
        update_particles(particles, 0.0)

        # Barre orizzontali minimaliste (contenitore vuoto + contorno sottile + tag allineati)
        bars_static = make_telemetry_panel()

        def make_live_bars():
            _, frac, _, p, temp, _, _ = get_kin()
            p_norm = float(np.clip((p - PC) / (PA - PC), 0.0, 1.0))
            t_norm = float(np.clip((temp - T1) / (T2 - T1), 0.0, 1.0))

            span = MAX_F - MIN_F
            v_f = MIN_F + span * frac
            p_f = MIN_F + span * p_norm
            t_f = MIN_F + span * t_norm
            t_col = lerp_hex(COLD, HOT, t_norm)

            bars = VGroup()
            for by, f_val, col in (
                (BAR_YS[0], v_f, VOL_COL),
                (BAR_YS[1], p_f, PRES_COL),
                (BAR_YS[2], t_f, t_col),
            ):
                fw = max(0.03, f_val * (BAR_W - 0.02))
                bar = Rectangle(
                    width=fw, height=BAR_H - 0.02,
                    fill_color=col, fill_opacity=0.92, stroke_width=0,
                ).move_to([BAR_X0 + 0.01 + fw / 2, by, 0]).set_z_index(1)
                bars.add(bar)
            return bars

        live_bars = always_redraw(make_live_bars)

        # Sorgenti a quota fissa tutte con contorno continuo
        def make_res(label_mob: Mobject, color: str) -> VGroup:
            box = RoundedRectangle(
                corner_radius=0.02, width=RES_W, height=RES_H,
                fill_color=color, fill_opacity=0.18,
                stroke_color=color, stroke_width=2.0,
            ).move_to(RES_POS)
            label_mob.move_to(RES_POS)
            return VGroup(box, label_mob)

        lbl_hot = MathTex(r"\text{Sorgente calda }", "T_2", font_size=25)
        lbl_hot[0].set_color(FG)
        lbl_hot[1].set_color(HOT)
        lbl_cold = MathTex(r"\text{Sorgente fredda }", "T_1", font_size=25)
        lbl_cold[0].set_color(FG)
        lbl_cold[1].set_color(COLD)
        lbl_ins = MathTex(r"\text{Isolante }(", "Q = 0", ")", font_size=24)
        lbl_ins[0].set_color(FG)
        lbl_ins[1].set_color(ADIA)
        lbl_ins[2].set_color(FG)

        res_hot = make_res(lbl_hot, HOT)
        res_cold = make_res(lbl_cold, COLD)
        res_insul = make_res(lbl_ins, ADIA)

        y_gap_bot = RES_POS[1] + RES_H / 2 + 0.03
        y_gap_top = HEAD_Y - 0.11
        y_mid = (y_gap_bot + y_gap_top) / 2
        x_q_tag = CYL_X + CYL_INNER_W / 2 + WALL_T + 0.42

        def make_heat_chevrons_slow(entering: bool, color: str) -> VGroup:
            tag = MathTex("Q_2" if entering else "Q_1", font_size=32, color=color).move_to([x_q_tag, y_mid, 0])
            return VGroup(
                make_vertical_chevrons(CYL_X, y_gap_bot, y_gap_top, entering, color, 1.0, clock_t.get_value()),
                tag,
            )

        chev_in = always_redraw(lambda: make_heat_chevrons_slow(True, HOT))
        chev_out = always_redraw(lambda: make_heat_chevrons_slow(False, COLD))
        adiab_jacket = make_adiabatic_jacket(y_gap_bot, y_gap_top, x_q_tag, opacity=1.0)

        wx = CYL_X - CYL_INNER_W / 2 - WALL_T - 0.38
        wy0, wy1 = HEAD_Y + 0.30, HEAD_Y + 1.50
        work_up = VGroup(
            Arrow([wx, wy0, 0], [wx, wy1, 0], buff=0, color=WORK, stroke_width=4.2,
                  tip_length=0.18, max_tip_length_to_length_ratio=0.3),
        )
        work_up.add(MathTex("L > 0", font_size=28, color=WORK).next_to(work_up[0], LEFT, buff=0.10))

        work_down = VGroup(
            Arrow([wx, wy1, 0], [wx, wy0, 0], buff=0, color=NEGW, stroke_width=4.2,
                  tip_length=0.18, max_tip_length_to_length_ratio=0.3),
        )
        work_down.add(MathTex("L < 0", font_size=28, color=NEGW).next_to(work_down[0], LEFT, buff=0.10))

        traced_ab = always_redraw(lambda: build_curve(axes, 0.0, min(progress.get_value(), 1.0), HOT).set_z_index(4))
        traced_bc = always_redraw(lambda: build_curve(axes, 1.0, min(progress.get_value(), 2.0), ADIA).set_z_index(4))
        traced_cd = always_redraw(lambda: build_curve(axes, 2.0, min(progress.get_value(), 3.0), COLD).set_z_index(4))
        traced_da = always_redraw(lambda: build_curve(axes, 3.0, min(progress.get_value(), 4.0), ADIA).set_z_index(4))

        def make_comet():
            _, _, v, p, _, hm, _ = get_kin()
            col = HOT if hm == "hot" else (COLD if hm == "cold" else ADIA)
            return Dot(axes.c2p(v, p), radius=0.055, color=col, stroke_color=WHITE, stroke_width=1.0).set_z_index(6)

        comet = always_redraw(make_comet)

        def make_caption(n: int, title_str: str, math_str: str, color: str, math_size: int = 25):
            head = VGroup(
                Tex(rf"Fase {n}", font_size=23, color=MUT),
                Tex(title_str, font_size=28, color=color),
            ).arrange(RIGHT, buff=0.15, aligned_edge=DOWN)
            formula = MathTex(math_str, font_size=math_size, color=FG, tex_to_color_map=PHASE_COLOR_MAP)
            return VGroup(head, formula).arrange(DOWN, buff=0.10).move_to([3.15, -2.92, 0])

        self.play(Create(axes), FadeIn(grid, x_name, y_name), run_time=1.05)
        self.play(Create(iso_hot), Create(iso_cold), FadeIn(t2_tag, t1_tag), run_time=0.95)
        self.play(
            FadeIn(dot_A, scale=0.6), FadeIn(lbl_A, proj_A),
            FadeIn(cyl_static, gas_rect, particles, diathermal_plate, mechanism),
            FadeIn(bars_static, live_bars),
            FadeIn(comet, work_up, res_hot, chev_in),
            run_time=1.05,
        )
        self.add(traced_ab, traced_bc, traced_cd, traced_da)

        # Fase 1: Espansione isoterma AB
        cap1 = make_caption(1, "Espansione isoterma (AB)", r"\Delta U_{AB}=0 \;\implies\; L_{AB}=Q_2", HOT, 27)
        self.play(FadeIn(cap1, shift=UP * 0.12), run_time=0.55)
        self.play(progress.animate.set_value(1.0), run_time=3.1, rate_func=smooth)
        self.play(FadeIn(dot_B, scale=0.6), FadeIn(lbl_B, proj_B), run_time=0.45)
        self.wait(0.65)

        # Fase 2: Espansione adiabatica BC (piastra sfuma insieme all'ingresso del guscio)
        cap2 = make_caption(2, "Espansione adiabatica (BC)", r"Q=0 \;\implies\; L_{BC}=-\Delta U_{BC}=n c_V (T_2-T_1)", ADIA, 24)
        self.play(
            plate_val.animate.set_value(0.0),
            FadeOut(res_hot), FadeIn(res_insul),
            FadeOut(chev_in), FadeIn(adiab_jacket),
            FadeOut(cap1, shift=DOWN * 0.1), FadeIn(cap2, shift=UP * 0.1),
            run_time=0.7,
        )
        self.play(progress.animate.set_value(2.0), run_time=3.0, rate_func=smooth)
        self.play(FadeIn(dot_C, scale=0.6), FadeIn(lbl_C, proj_C), run_time=0.45)
        self.wait(0.65)

        # Fase 3: Compressione isoterma CD
        cap3 = make_caption(3, "Compressione isoterma (CD)", r"\Delta U_{CD}=0 \;\implies\; L_{CD}=Q_1<0", COLD, 27)
        self.play(
            plate_val.animate.set_value(-1.0),
            FadeOut(res_insul), FadeIn(res_cold),
            FadeOut(adiab_jacket), FadeIn(chev_out),
            FadeOut(work_up, shift=DOWN * 0.1), FadeIn(work_down, shift=UP * 0.1),
            FadeOut(cap2, shift=DOWN * 0.1), FadeIn(cap3, shift=UP * 0.1),
            run_time=0.75,
        )
        self.play(progress.animate.set_value(3.0), run_time=3.1, rate_func=smooth)
        self.play(FadeIn(dot_D, scale=0.6), FadeIn(lbl_D, proj_D), run_time=0.45)
        self.wait(0.65)

        # Fase 4: Compressione adiabatica DA
        cap4 = make_caption(4, "Compressione adiabatica (DA)", r"Q=0 \;\implies\; L_{DA}=-\Delta U_{DA}=n c_V (T_1-T_2)", ADIA, 24)
        self.play(
            plate_val.animate.set_value(0.0),
            FadeOut(res_cold), FadeIn(res_insul),
            FadeOut(chev_out), FadeIn(adiab_jacket),
            FadeOut(cap3, shift=DOWN * 0.1), FadeIn(cap4, shift=UP * 0.1),
            run_time=0.7,
        )
        self.play(progress.animate.set_value(4.0), run_time=3.0, rate_func=smooth)
        self.wait(0.55)

        chev_in.clear_updaters()
        chev_out.clear_updaters()
        seg_ab = build_curve(axes, 0.0, 1.0, HOT).set_z_index(4)
        seg_bc = build_curve(axes, 1.0, 2.0, ADIA).set_z_index(4)
        seg_cd = build_curve(axes, 2.0, 3.0, COLD).set_z_index(4)
        seg_da = build_curve(axes, 3.0, 4.0, ADIA).set_z_index(4)
        self.remove(traced_ab, traced_bc, traced_cd, traced_da)
        self.add(seg_ab, seg_bc, seg_cd, seg_da)

        # ======================================================================
        # Ponte meccanico: bilancio areale ABC - CDA = L con vertici accoppiati
        # ======================================================================
        ts_top = np.linspace(0.0, 2.0, 80)
        ts_bot = np.linspace(2.0, 4.0, 80)
        top_pts = [axes.c2p(*carnot_state(ti)[:2]) for ti in ts_top]
        bot_pts = [axes.c2p(*carnot_state(ti)[:2]) for ti in ts_bot]
        axis_pts = [axes.c2p(carnot_state(ti)[0], 0.0) for ti in ts_bot]

        area_exp = Polygon(
            *top_pts, *axis_pts,
            fill_color=WORK, fill_opacity=0.22, stroke_width=0,
        ).set_z_index(1)
        area_comp = Polygon(
            *bot_pts, *reversed(axis_pts),
            fill_color=lerp_hex(BG, NEGW, 0.28), fill_opacity=0.92, stroke_width=0,
        ).set_z_index(2)
        work_area = Polygon(
            *top_pts, *bot_pts,
            fill_color=WORK, fill_opacity=0.22, stroke_width=0,
        ).set_z_index(1)

        area_lbl = MathTex("L", font_size=34, color=WORK).move_to(axes.c2p(1.96, 0.66)).set_z_index(5)
        area_note = MathTex(r"L", r"\;=\;\text{area racchiusa}", font_size=26)
        area_note[0].set_color(WORK)
        area_note[1].set_color("#b9c2d4")
        area_note.move_to([-4.05, -3.20, 0])

        cap_exp = VGroup(
            Tex("Espansione (ABC)", font_size=28, color=WORK),
            Tex("Il gas spinge il pistone e carica il volano", font_size=22, color=FG),
            MathTex(r"L_{\text{esp}} > 0", font_size=28, color=WORK),
        ).arrange(DOWN, buff=0.08).move_to([3.15, -2.90, 0])

        cap_comp = VGroup(
            Tex("Compressione (CDA)", font_size=28, color=NEGW),
            Tex("Il volano spinge giù il pistone tramite la biella", font_size=22, color=FG),
            MathTex(r"L_{\text{comp}} < 0", font_size=28, color=NEGW),
        ).arrange(DOWN, buff=0.08).move_to([3.15, -2.90, 0])

        cap_net = VGroup(
            Tex("Saldo netto positivo", font_size=28, color=WORK),
            MathTex(r"L = L_{\text{esp}} + L_{\text{comp}} > 0", font_size=28, color=FG),
        ).arrange(DOWN, buff=0.10).move_to([3.15, -2.90, 0])

        self.play(
            FadeOut(work_down, res_insul, adiab_jacket, cap4),
            Indicate(seg_ab, color=WHITE, scale_factor=1.02),
            Indicate(seg_bc, color=WHITE, scale_factor=1.02),
            FadeIn(area_exp, cap_exp),
            run_time=0.95,
        )
        self.wait(1.3)

        self.play(
            Indicate(seg_cd, color=WHITE, scale_factor=1.02),
            Indicate(seg_da, color=WHITE, scale_factor=1.02),
            FadeIn(area_comp),
            FadeOut(cap_exp, shift=DOWN * 0.08),
            FadeIn(cap_comp, shift=UP * 0.08),
            run_time=0.95,
        )
        self.wait(1.5)

        def make_dir_arrow(t_mid: float, color: str, half_len: float = 0.14) -> Arrow:
            eps = 0.02
            p1 = axes.c2p(*carnot_state(t_mid - eps)[:2])
            p2 = axes.c2p(*carnot_state(t_mid + eps)[:2])
            d = (p2 - p1) / np.linalg.norm(p2 - p1)
            c = axes.c2p(*carnot_state(t_mid)[:2])
            return Arrow(c - d * half_len, c + d * half_len, buff=0, color=color,
                         stroke_width=2.4, tip_length=0.11, max_tip_length_to_length_ratio=0.6).set_z_index(5)

        dir_arrows = VGroup(
            make_dir_arrow(0.5, HOT), make_dir_arrow(1.5, ADIA),
            make_dir_arrow(2.5, COLD), make_dir_arrow(3.5, ADIA),
        )

        self.play(
            FadeOut(area_comp, shift=DOWN * 0.15, rate_func=early_fade),
            ReplacementTransform(area_exp, work_area),
            FadeIn(area_lbl, area_note),
            FadeOut(cap_comp, shift=DOWN * 0.08),
            FadeIn(cap_net, shift=UP * 0.08),
            run_time=1.05,
        )
        self.play(LaggedStart(*[GrowArrow(a) for a in dir_arrows], lag_ratio=0.12), run_time=0.8)
        self.wait(1.2)

        # ======================================================================
        # ATTO 1b — Ciclo continuo con manovella a velocità angolare costante
        # ======================================================================
        fast_cap = Tex(r"Ciclo continuo (manovella a $\omega$ costante)", font_size=25, color=MUT)
        fast_cap.move_to([3.15, -2.92, 0])

        def make_fast_reservoir():
            _, _, _, _, _, hm, _ = get_kin()
            if hm == "hot":
                return res_hot.copy()
            if hm == "cold":
                return res_cold.copy()
            return res_insul.copy()

        def make_fast_exchange():
            _, _, _, _, _, hm, q = get_kin()
            if hm == "ins":
                return make_adiabatic_jacket(y_gap_bot, y_gap_top, x_q_tag, opacity=1.0)
            if q < 0.05:
                return VGroup()
            entering = (hm == "hot")
            col = HOT if entering else COLD
            tag = MathTex("Q_2" if entering else "Q_1", font_size=32, color=col).set_opacity(q).move_to([x_q_tag, y_mid, 0])
            return VGroup(
                make_vertical_chevrons(CYL_X, y_gap_bot, y_gap_top, entering, col, q, clock_t.get_value()),
                tag,
            )

        def make_fast_work():
            u_mod = fast_u.get_value() % 1.0
            if u_mod <= 0.5:
                a = float(np.sin(np.pi * (u_mod / 0.5)) ** 0.4)
                return work_up.copy().set_opacity(a)
            a = float(np.sin(np.pi * ((u_mod - 0.5) / 0.5)) ** 0.4)
            return work_down.copy().set_opacity(a)

        fast_res_mob = always_redraw(make_fast_reservoir)
        fast_exch_mob = always_redraw(make_fast_exchange)
        fast_work_mob = always_redraw(make_fast_work)

        drive["fast"] = True
        fast_u.set_value(0.0)
        self.add(fast_res_mob, fast_exch_mob, fast_work_mob)
        self.play(FadeOut(cap_net, shift=DOWN * 0.08), FadeIn(fast_cap, shift=UP * 0.08), run_time=0.45)
        self.play(fast_u.animate.set_value(1.0), run_time=2.2, rate_func=linear)
        self.play(fast_u.animate.set_value(4.0), run_time=4.0, rate_func=linear)
        self.wait(0.35)

        for m in (diathermal_plate, gas_rect, mechanism, live_bars, comet,
                  fast_res_mob, fast_exch_mob, fast_work_mob):
            m.clear_updaters()
        particles.clear_updaters()
        clock_t.clear_updaters()

        if not self._atto(2):
            return

        # ======================================================================
        # ATTO 2 — Derivazione algebrica del rendimento η_C
        # ======================================================================
        graph_items = [
            axes, grid, x_name, y_name, iso_hot, iso_cold, t2_tag, t1_tag,
            dot_A, lbl_A, dot_B, lbl_B, dot_C, lbl_C, dot_D, lbl_D,
            proj_A, proj_B, proj_C, proj_D,
            work_area, area_lbl, area_note,
            seg_ab, seg_bc, seg_cd, seg_da, *dir_arrows,
        ]
        self.remove(*graph_items)
        graph_group = VGroup(*graph_items)
        self.add(graph_group)

        header = self.swap_header(header, r"Il rendimento del ciclo di Carnot", font_size=44)
        self.play(
            FadeOut(cyl_static, gas_rect, particles, diathermal_plate, mechanism,
                    bars_static, live_bars, comet,
                    fast_res_mob, fast_exch_mob, fast_work_mob, fast_cap),
            graph_group.animate.scale(0.70).move_to([-4.55, 0.15, 0]),
            run_time=1.05,
        )

        EQ_POS = np.array([2.25, 1.55, 0.0])
        NOTE_POS = np.array([2.25, -1.25, 0.0])

        # Passo 1: Definizione di rendimento
        eq1, K1 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("ob", "{"),
            ("L", "L"), ("bar", r"\over"), ("Q2", "Q_2"), ("cb", "}"),
        ], font_size=54)
        eq1.move_to(EQ_POS)
        self.play(Write(eq1), run_time=0.9)
        self.wait(0.6)

        # Passo 2: L -> L_AB + L_BC + L_CD + L_DA (senza sovrapposizioni)
        eq2, K2 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("ob", "{"),
            ("L_AB", "L_{AB}"), ("p1", "+"), ("L_BC", "L_{BC}"), ("p2", "+"),
            ("L_CD", "L_{CD}"), ("p3", "+"), ("L_DA", "L_{DA}"),
            ("bar", r"\over"), ("Q2", "Q_2"), ("cb", "}"),
        ], font_size=42)
        eq2.move_to(EQ_POS)

        self.play(
            Indicate(work_area, color=WORK, scale_factor=1.02),
            Indicate(eq1[K1["L"]], color=WORK, scale_factor=1.25),
            run_time=0.75,
        )
        self.morph(
            eq1, K1, eq2, K2,
            moves=[("eta", "eta"), ("eq", "eq"), ("ob", "ob"), ("bar", "bar"), ("Q2", "Q2"), ("cb", "cb")],
            expand=[("L", ["L_AB", "p1", "L_BC", "p2", "L_CD", "p3", "L_DA"])],
            run_time=1.35,
        )
        self.wait(0.65)

        # Passo 3: Compensazione delle adiabatiche (cannocchiale centrato a passaggi completi)
        na_hdr = Tex("Le due adiabatiche si compensano ($Q = 0$)", font_size=24, color=MUT)
        na_hdr.move_to(NOTE_POS + UP * 1.35)

        ROW1_POS = NOTE_POS + UP * 0.65
        ROW2_POS = NOTE_POS + DOWN * 0.05
        ROW3_POS = NOTE_POS + DOWN * 0.75

        na1a, NA1A = build_eq([("L", "L_{BC}")], font_size=28)
        na2a, NA2A = build_eq([("L", "L_{DA}")], font_size=28)
        na1a.move_to(ROW1_POS)
        na2a.move_to(ROW2_POS)

        self.play(
            Indicate(seg_bc, color=WHITE, scale_factor=1.03),
            Indicate(seg_da, color=WHITE, scale_factor=1.03),
            FadeIn(na_hdr, na1a, na2a, shift=UP * 0.12),
            run_time=0.95,
        )
        self.wait(0.45)

        na1b, NA1B = build_eq([("L", "L_{BC}"), ("eq1", "="), ("m1", "-"), ("dU", r"\Delta U_{BC}")], font_size=28)
        na2b, NA2B = build_eq([("L", "L_{DA}"), ("eq1", "="), ("m1", "-"), ("dU", r"\Delta U_{DA}")], font_size=28)
        na1b.move_to(ROW1_POS)
        na2b.move_to(ROW2_POS)

        self.telescope(na1a, NA1A, na1b, NA1B, moves=[("L", "L")], fade_in=["eq1", "m1", "dU"], run_time=0.8)
        self.telescope(na2a, NA2A, na2b, NA2B, moves=[("L", "L")], fade_in=["eq1", "m1", "dU"], run_time=0.8)
        self.wait(0.35)

        na1c, NA1C = build_eq([
            ("L", "L_{BC}"), ("eq1", "="), ("m1", "-"), ("dU", r"\Delta U_{BC}"),
            ("eq2", "="), ("m2", "-"), ("ncv", r"n c_V"), ("dT", r"\Delta T_{BC}"),
        ], font_size=27)
        na2c, NA2C = build_eq([
            ("L", "L_{DA}"), ("eq1", "="), ("m1", "-"), ("dU", r"\Delta U_{DA}"),
            ("eq2", "="), ("m2", "-"), ("ncv", r"n c_V"), ("dT", r"\Delta T_{DA}"),
        ], font_size=27)
        na1c.move_to(ROW1_POS)
        na2c.move_to(ROW2_POS)

        self.telescope(
            na1b, NA1B, na1c, NA1C,
            moves=[(k, k) for k in ("L", "eq1", "m1", "dU")],
            fade_in=["eq2", "m2", "ncv", "dT"],
            run_time=0.85,
        )
        self.telescope(
            na2b, NA2B, na2c, NA2C,
            moves=[(k, k) for k in ("L", "eq1", "m1", "dU")],
            fade_in=["eq2", "m2", "ncv", "dT"],
            run_time=0.85,
        )
        self.wait(0.45)

        na1d, NA1D = build_eq([
            ("L", "L_{BC}"), ("eq1", "="), ("m1", "-"), ("dU", r"\Delta U_{BC}"),
            ("eq2", "="), ("m2", "-"), ("ncv", r"n c_V"), ("lp", "("),
            ("T1", "T_1"), ("minus", "-"), ("T2", "T_2"), ("rp", ")"),
        ], font_size=27)
        na2d, NA2D = build_eq([
            ("L", "L_{DA}"), ("eq1", "="), ("m1", "-"), ("dU", r"\Delta U_{DA}"),
            ("eq2", "="), ("m2", "-"), ("ncv", r"n c_V"), ("lp", "("),
            ("T2", "T_2"), ("minus", "-"), ("T1", "T_1"), ("rp", ")"),
        ], font_size=27)
        na1d.move_to(ROW1_POS)
        na2d.move_to(ROW2_POS)

        self.morph(
            na1c, NA1C, na1d, NA1D,
            moves=[(k, k) for k in ("L", "eq1", "m1", "dU", "eq2", "m2", "ncv")],
            expand=[("dT", ["lp", "T1", "minus", "T2", "rp"])],
            run_time=1.0,
        )
        self.morph(
            na2c, NA2C, na2d, NA2D,
            moves=[(k, k) for k in ("L", "eq1", "m1", "dU", "eq2", "m2", "ncv")],
            expand=[("dT", ["lp", "T2", "minus", "T1", "rp"])],
            run_time=1.0,
        )
        self.wait(0.5)

        na1e, NA1E = build_eq([
            ("L", "L_{BC}"), ("eq1", "="), ("m1", "-"), ("dU", r"\Delta U_{BC}"),
            ("eq2", "="), ("m2", "-"), ("ncv", r"n c_V"),
            ("lb", "["), ("m_in", "-"), ("lp", "("), ("T2", "T_2"), ("minus", "-"), ("T1", "T_1"), ("rp", ")"), ("rb", "]"),
        ], font_size=26)
        na1e.move_to(ROW1_POS)

        self.morph(
            na1d, NA1D, na1e, NA1E,
            moves=[(k, k) for k in ("L", "eq1", "m1", "dU", "eq2", "m2", "ncv", "lp", "minus", "rp")],
            fade_in=["lb", "m_in", "rb"],
            extra=[
                ReplacementTransform(na1d[NA1D["T1"]], na1e[NA1E["T1"]], path_arc=PI / 2),
                ReplacementTransform(na1d[NA1D["T2"]], na1e[NA1E["T2"]], path_arc=-PI / 2),
            ],
            reserved_old=["T1", "T2"],
            reserved_new=["T1", "T2"],
            run_time=1.05,
        )
        self.wait(0.45)

        na1f, NA1F = build_eq([
            ("L", "L_{BC}"), ("eq1", "="), ("m1", "-"), ("dU", r"\Delta U_{BC}"),
            ("eq2", "="), ("ncv", r"n c_V"), ("lp", "("), ("T2", "T_2"), ("minus", "-"), ("T1", "T_1"), ("rp", ")"),
        ], font_size=27)
        na1f.move_to(ROW1_POS)

        self.morph(
            na1e, NA1E, na1f, NA1F,
            moves=[(k, k) for k in ("L", "eq1", "m1", "dU", "eq2", "ncv", "lp", "T2", "minus", "T1", "rp")],
            fade_out=["m2", "lb", "m_in", "rb"],
            early_fade_out=True,
            run_time=0.95,
        )
        self.wait(0.55)

        na3a, NA3A = build_eq([("L", "L_{DA}")], font_size=28)
        na3a.move_to(ROW3_POS)
        self.play(TransformFromCopy(na2d[NA2D["L"]], na3a[NA3A["L"]]), run_time=0.65)

        na3b, NA3B = build_eq([
            ("L", "L_{DA}"), ("eq", "="), ("m", "-"),
            ("ncv", r"n c_V"), ("lp", "("), ("T2", "T_2"), ("minus", "-"), ("T1", "T_1"), ("rp", ")"),
        ], font_size=27)
        na3b.move_to(ROW3_POS)
        self.telescope(
            na3a, NA3A, na3b, NA3B,
            moves=[("L", "L")],
            fade_in=["eq"],
            extra=[
                TransformFromCopy(na2d[NA2D[k]], na3b[NA3B[k]])
                for k in ("ncv", "lp", "T2", "minus", "T1", "rp")
            ] + [TransformFromCopy(na2d[NA2D["m2"]], na3b[NA3B["m"]])],
            reserved_new=["m", "ncv", "lp", "T2", "minus", "T1", "rp"],
            run_time=0.95,
        )
        self.wait(0.45)

        na3c, NA3C = build_eq([
            ("L", "L_{DA}"), ("eq", "="), ("m", "-"), ("Lbc", "L_{BC}"),
        ], font_size=28)
        na3c.move_to(ROW3_POS)

        self.play(
            Indicate(VGroup(*[na1f[NA1F[k]] for k in ("ncv", "lp", "T2", "minus", "T1", "rp")]), color=ADIA),
            Indicate(na1f[NA1F["L"]], color=ADIA),
            run_time=0.8,
        )
        self.morph(
            na3b, NA3B, na3c, NA3C,
            moves=[("L", "L"), ("eq", "eq"), ("m", "m")],
            collapse=[(["ncv", "lp", "T2", "minus", "T1", "rp"], "Lbc")],
            run_time=1.0,
        )
        self.wait(0.7)

        slash_bc = make_slash(eq2[K2["L_BC"]])
        slash_da = make_slash(eq2[K2["L_DA"]])
        self.play(
            Create(slash_bc), Create(slash_da),
            eq2[K2["L_BC"]].animate.set_opacity(0.5),
            eq2[K2["L_DA"]].animate.set_opacity(0.5),
            run_time=0.4,
        )
        self.wait(0.35)

        eq3, K3 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("ob", "{"),
            ("L_AB", "L_{AB}"), ("p1", "+"), ("L_CD", "L_{CD}"),
            ("bar", r"\over"), ("Q2", "Q_2"), ("cb", "}"),
        ], font_size=48)
        eq3.move_to(EQ_POS)

        self.play(FadeOut(na_hdr, na1f, na2d, na3c, shift=DOWN * 0.12), run_time=0.35)
        self.morph(
            eq2, K2, eq3, K3,
            moves=[("eta", "eta"), ("eq", "eq"), ("ob", "ob"), ("L_AB", "L_AB"),
                   ("p1", "p1"), ("L_CD", "L_CD"), ("bar", "bar"), ("Q2", "Q2"), ("cb", "cb")],
            fade_out=["p2", "L_BC", "p3", "L_DA"],
            slash_fade=[(slash_bc, None), (slash_da, None)],
            early_fade_out=True,
            run_time=1.05,
        )
        self.wait(0.6)

        # Passo 4: Isoterme a cannocchiale e sostituzione in eq4
        ni_hdr = Tex("Dalle due isoterme", font_size=24, color=MUT).move_to(NOTE_POS + UP * 1.25)
        NI_ROW1 = NOTE_POS + UP * 0.45
        NI_ROW2 = NOTE_POS + DOWN * 0.50

        ni1a, NI1A = build_eq([("Lab", "L_{AB}")], font_size=29)
        ni2a, NI2A = build_eq([("Lcd", "L_{CD}")], font_size=29)
        ni1a.move_to(NI_ROW1)
        ni2a.move_to(NI_ROW2)

        self.play(
            Indicate(seg_ab, color=WHITE, scale_factor=1.03),
            Indicate(seg_cd, color=WHITE, scale_factor=1.03),
            FadeIn(ni_hdr, ni1a, ni2a, shift=UP * 0.12),
            run_time=0.85,
        )
        self.wait(0.35)

        ni1b, NI1B = build_eq([("Lab", "L_{AB}"), ("eq1", "="), ("Q2", "Q_2")], font_size=29)
        ni2b, NI2B = build_eq([("Lcd", "L_{CD}"), ("eq1", "="), ("Q1", "Q_1")], font_size=29)
        ni1b.move_to(NI_ROW1)
        ni2b.move_to(NI_ROW2)
        self.telescope(ni1a, NI1A, ni1b, NI1B, moves=[("Lab", "Lab")], fade_in=["eq1", "Q2"], run_time=0.75)
        self.telescope(ni2a, NI2A, ni2b, NI2B, moves=[("Lcd", "Lcd")], fade_in=["eq1", "Q1"], run_time=0.75)
        self.wait(0.3)

        ni1c, NI1C = build_eq([
            ("Lab", "L_{AB}"), ("eq1", "="), ("Q2", "Q_2"), ("eq2", "="),
            ("n", "n"), ("R", "R"), ("T2", "T_2"), *ln_spec("lh", "VB", "V_B", "VA", "V_A"),
        ], font_size=28)
        ni2c, NI2C = build_eq([
            ("Lcd", "L_{CD}"), ("eq1", "="), ("Q1", "Q_1"), ("eq2", "="),
            ("n", "n"), ("R", "R"), ("T1", "T_1"), *ln_spec("lc", "VD", "V_D", "VC", "V_C"),
        ], font_size=28)
        ni1c.move_to(NI_ROW1)
        ni2c.move_to(NI_ROW2)
        self.telescope(
            ni1b, NI1B, ni1c, NI1C,
            moves=[("Lab", "Lab"), ("eq1", "eq1"), ("Q2", "Q2")],
            fade_in=["eq2", "n", "R", "T2", "lh_ln", "lh_lp", "VB", "lh_bar", "VA", "lh_rp"],
            run_time=0.85,
        )
        self.telescope(
            ni2b, NI2B, ni2c, NI2C,
            moves=[("Lcd", "Lcd"), ("eq1", "eq1"), ("Q1", "Q1")],
            fade_in=["eq2", "n", "R", "T1", "lc_ln", "lc_lp", "VD", "lc_bar", "VC", "lc_rp"],
            run_time=0.85,
        )
        self.wait(0.75)

        eq4, K4 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("ob", "{"),
            ("n1", "n"), ("R1", "R"), ("T2a", "T_2"), *ln_spec("lh1", "VB1", "V_B", "VA1", "V_A"),
            ("p1", "+"),
            ("n2", "n"), ("R2", "R"), ("T1a", "T_1"), *ln_spec("lc1", "VD1", "V_D", "VC1", "V_C"),
            ("bar", r"\over"),
            ("n3", "n"), ("R3", "R"), ("T2b", "T_2"), *ln_spec("lh2", "VB2", "V_B", "VA2", "V_A"),
            ("cb", "}"),
        ], font_size=39)
        eq4.move_to(EQ_POS)

        self.morph(
            eq3, K3, eq4, K4,
            moves=[("eta", "eta"), ("eq", "eq"), ("ob", "ob"), ("p1", "p1"), ("bar", "bar"), ("cb", "cb")],
            expand=[
                ("L_AB", ["n1", "R1", "T2a", "lh1_ln", "lh1_lp", "lh1_ob", "VB1", "lh1_bar", "VA1", "lh1_cb", "lh1_rp"]),
                ("L_CD", ["n2", "R2", "T1a", "lc1_ln", "lc1_lp", "lc1_ob", "VD1", "lc1_bar", "VC1", "lc1_cb", "lc1_rp"]),
                ("Q2",   ["n3", "R3", "T2b", "lh2_ln", "lh2_lp", "lh2_ob", "VB2", "lh2_bar", "VA2", "lh2_cb", "lh2_rp"]),
            ],
            run_time=1.45,
        )
        self.play(FadeOut(ni_hdr, ni1c, ni2c), run_time=0.4)
        self.wait(0.55)

        # Passo 5: Spezziamo la frazione in due termini
        eq4b, K4b = build_eq([
            ("eta", r"\eta_C"), ("eq", "="),
            ("ob1", "{"),
            ("nA1", "n"), ("RA1", "R"), ("T2A", "T_2"), *ln_spec("lhA1", "VBA1", "V_B", "VAA1", "V_A"),
            ("bar1", r"\over"),
            ("nA2", "n"), ("RA2", "R"), ("T2A2", "T_2"), *ln_spec("lhA2", "VBA2", "V_B", "VAA2", "V_A"),
            ("cb1", "}"),
            ("p", "+"),
            ("ob2", "{"),
            ("nB1", "n"), ("RB1", "R"), ("T1B", "T_1"), *ln_spec("lcB1", "VDB1", "V_D", "VCB1", "V_C"),
            ("bar2", r"\over"),
            ("nB2", "n"), ("RB2", "R"), ("T2B2", "T_2"), *ln_spec("lhB2", "VBB2", "V_B", "VAB2", "V_A"),
            ("cb2", "}"),
        ], font_size=37)
        eq4b.move_to(EQ_POS)

        self.morph(
            eq4, K4, eq4b, K4b,
            moves=[
                ("eta", "eta"), ("eq", "eq"), ("ob", "ob1"), ("bar", "bar1"), ("cb", "cb1"), ("p1", "p"),
                ("n1", "nA1"), ("R1", "RA1"), ("T2a", "T2A"), *ln_moves("lh1", "VB1", "VA1", "lhA1", "VBA1", "VAA1"),
                ("n2", "nB1"), ("R2", "RB1"), ("T1a", "T1B"), *ln_moves("lc1", "VD1", "VC1", "lcB1", "VDB1", "VCB1"),
                ("n3", "nA2"), ("R3", "RA2"), ("T2b", "T2A2"), *ln_moves("lh2", "VB2", "VA2", "lhA2", "VBA2", "VAA2"),
            ],
            copy_old=[
                ("bar", "bar2"), ("n3", "nB2"), ("R3", "RB2"), ("T2b", "T2B2"),
                *ln_moves("lh2", "VB2", "VA2", "lhB2", "VBB2", "VAB2"),
            ],
            run_time=1.4,
        )
        self.wait(0.55)

        # Passo 6: La prima frazione collassa direttamente in 1 (senza sbarra), nR si sbarra
        slash_nr1 = make_slash(VGroup(eq4b[K4b["nB1"]], eq4b[K4b["RB1"]]), pad=0.03)
        slash_nr2 = make_slash(VGroup(eq4b[K4b["nB2"]], eq4b[K4b["RB2"]]), pad=0.03)

        self.play(
            Create(slash_nr1), Create(slash_nr2),
            VGroup(eq4b[K4b["nB1"]], eq4b[K4b["RB1"]], eq4b[K4b["nB2"]], eq4b[K4b["RB2"]]).animate.set_opacity(0.5),
            run_time=0.45,
        )
        self.wait(0.4)

        eq5, K5 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("one", "1"), ("plus", "+"),
            ("ob", "{"), ("T1", "T_1"), *ln_spec("lnc", "VD_top", "V_D", "VC_top", "V_C"),
            ("bar", r"\over"),
            ("T2", "T_2"), *ln_spec("lnh", "VB_bot", "V_B", "VA_bot", "V_A"), ("cb", "}"),
        ], font_size=45)
        eq5.move_to(EQ_POS)

        self.morph(
            eq4b, K4b, eq5, K5,
            moves=[
                ("eta", "eta"), ("eq", "eq"), ("p", "plus"), ("ob2", "ob"), ("cb2", "cb"),
                ("T1B", "T1"), *ln_moves("lcB1", "VDB1", "VCB1", "lnc", "VD_top", "VC_top"),
                ("bar2", "bar"), ("T2B2", "T2"), *ln_moves("lhB2", "VBB2", "VAB2", "lnh", "VB_bot", "VA_bot"),
            ],
            collapse=[(
                ["nA1", "RA1", "T2A", "lhA1_ln", "lhA1_lp", "VBA1", "lhA1_bar", "VAA1", "lhA1_rp",
                 "bar1", "nA2", "RA2", "T2A2", "lhA2_ln", "lhA2_lp", "VBA2", "lhA2_bar", "VAA2", "lhA2_rp"],
                "one",
            )],
            fade_out=["nB1", "RB1", "nB2", "RB2"],
            slash_fade=[(slash_nr1, None), (slash_nr2, None)],
            early_fade_out=True,
            run_time=1.3,
        )
        self.wait(0.65)

        # Passo 7: Dalle adiabatiche + passaggio del logaritmo reciproco con promemoria in basso
        nl_hdr = Tex(r"Dalle adiabatiche ($T V^{\gamma-1} = \text{cost.}$)", font_size=24, color=MUT)
        nl_hdr.move_to(NOTE_POS + UP * 1.15)
        NL_POS = NOTE_POS + UP * 0.05
        HINT_POS = NOTE_POS + DOWN * 1.15

        nl_da, NL_DA = build_eq([
            ("T1", "T_1"), ("VD", r"V_D^{\gamma-1}"), ("eq", "="), ("T2", "T_2"), ("VA", r"V_A^{\gamma-1}"),
        ], font_size=29)
        nl_da.move_to(NOTE_POS + UP * 0.40)

        nl_bc, NL_BC = build_eq([
            ("T1", "T_1"), ("VC", r"V_C^{\gamma-1}"), ("eq", "="), ("T2", "T_2"), ("VB", r"V_B^{\gamma-1}"),
        ], font_size=29)
        nl_bc.move_to(NOTE_POS + DOWN * 0.25)

        self.play(
            Indicate(seg_bc, color=WHITE, scale_factor=1.03),
            Indicate(seg_da, color=WHITE, scale_factor=1.03),
            FadeIn(nl_hdr, nl_da, nl_bc, shift=UP * 0.12),
            run_time=0.9,
        )
        self.wait(0.65)

        nl2, NL2 = build_eq([
            ("ob1", "{"), ("T1a", "T_1"), ("VD", r"V_D^{\gamma-1}"), ("bar1", r"\over"),
            ("T1b", "T_1"), ("VC", r"V_C^{\gamma-1}"), ("cb1", "}"),
            ("eq", "="),
            ("ob2", "{"), ("T2a", "T_2"), ("VA", r"V_A^{\gamma-1}"), ("bar2", r"\over"),
            ("T2b", "T_2"), ("VB", r"V_B^{\gamma-1}"), ("cb2", "}"),
        ], font_size=28)
        nl2.move_to(NL_POS)

        self.remove(nl_da, nl_bc)
        self.add(*nl_da, *nl_bc)
        self.play(
            ReplacementTransform(nl_da[NL_DA["T1"]], nl2[NL2["T1a"]]),
            ReplacementTransform(nl_da[NL_DA["VD"]], nl2[NL2["VD"]]),
            ReplacementTransform(nl_da[NL_DA["eq"]], nl2[NL2["eq"]]),
            ReplacementTransform(nl_da[NL_DA["T2"]], nl2[NL2["T2a"]]),
            ReplacementTransform(nl_da[NL_DA["VA"]], nl2[NL2["VA"]]),
            ReplacementTransform(nl_bc[NL_BC["T1"]], nl2[NL2["T1b"]]),
            ReplacementTransform(nl_bc[NL_BC["VC"]], nl2[NL2["VC"]]),
            FadeOut(nl_bc[NL_BC["eq"]], scale=0.6, rate_func=early_fade),
            ReplacementTransform(nl_bc[NL_BC["T2"]], nl2[NL2["T2b"]]),
            ReplacementTransform(nl_bc[NL_BC["VB"]], nl2[NL2["VB"]]),
            FadeIn(nl2[NL2["bar1"]], nl2[NL2["bar2"]], rate_func=late_emerge),
            run_time=1.05,
        )
        self.remove(*nl_da, *nl_bc, *nl2)
        self.add(nl2)
        self.wait(0.45)

        sl_t1a = make_slash(nl2[NL2["T1a"]], pad=0.025, stroke_width=2.4)
        sl_t1b = make_slash(nl2[NL2["T1b"]], pad=0.025, stroke_width=2.4)
        sl_t2a = make_slash(nl2[NL2["T2a"]], pad=0.025, stroke_width=2.4)
        sl_t2b = make_slash(nl2[NL2["T2b"]], pad=0.025, stroke_width=2.4)
        self.play(
            Create(sl_t1a), Create(sl_t1b), Create(sl_t2a), Create(sl_t2b),
            VGroup(nl2[NL2["T1a"]], nl2[NL2["T1b"]], nl2[NL2["T2a"]], nl2[NL2["T2b"]]).animate.set_opacity(0.5),
            run_time=0.4,
        )
        self.wait(0.3)

        nl3, NL3 = build_eq([
            ("ob1", "{"), ("VD", r"V_D^{\gamma-1}"), ("bar1", r"\over"), ("VC", r"V_C^{\gamma-1}"), ("cb1", "}"),
            ("eq", "="),
            ("ob2", "{"), ("VA", r"V_A^{\gamma-1}"), ("bar2", r"\over"), ("VB", r"V_B^{\gamma-1}"), ("cb2", "}"),
        ], font_size=30)
        nl3.move_to(NL_POS)

        self.morph(
            nl2, NL2, nl3, NL3,
            moves=[("VD", "VD"), ("bar1", "bar1"), ("VC", "VC"), ("eq", "eq"),
                   ("VA", "VA"), ("bar2", "bar2"), ("VB", "VB")],
            fade_out=["T1a", "T1b", "T2a", "T2b"],
            slash_fade=[(sl_t1a, None), (sl_t1b, None), (sl_t2a, None), (sl_t2b, None)],
            early_fade_out=True,
            run_time=0.95,
        )
        self.wait(0.35)

        nl4, NL4 = build_eq([
            ("ob1", "{"), ("VD", "V_D"), ("bar1", r"\over"), ("VC", "V_C"), ("cb1", "}"),
            ("eq", "="),
            ("ob2", "{"), ("VA", "V_A"), ("bar2", r"\over"), ("VB", "V_B"), ("cb2", "}"),
        ], font_size=32)
        nl4.move_to(NL_POS)

        self.morph(
            nl3, NL3, nl4, NL4,
            moves=[("VD", "VD"), ("bar1", "bar1"), ("VC", "VC"), ("eq", "eq"),
                   ("VA", "VA"), ("bar2", "bar2"), ("VB", "VB")],
            run_time=0.85,
        )
        self.wait(0.4)

        nl5, NL5 = build_eq([
            *ln_spec("l1", "VD", "V_D", "VC", "V_C"),
            ("eq", "="),
            *ln_spec("l2", "VA", "V_A", "VB", "V_B"),
        ], font_size=31)
        nl5.move_to(NL_POS)

        self.morph(
            nl4, NL4, nl5, NL5,
            moves=[("VD", "VD"), ("bar1", "l1_bar"), ("VC", "VC"), ("eq", "eq"),
                   ("VA", "VA"), ("bar2", "l2_bar"), ("VB", "VB")],
            fade_in=["l1_ln", "l1_lp", "l1_rp", "l2_ln", "l2_lp", "l2_rp"],
            run_time=0.9,
        )
        self.wait(0.45)

        # In eq5 -> eq5b: le V restano ferme, D e C si dissolvono, e solo A e B salgono a destra
        eq5b, K5b = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("one", "1"), ("plus", "+"),
            ("ob", "{"), ("T1", "T_1"), *ln_spec("lna", "VA_top", "V_A", "VB_top", "V_B"),
            ("bar", r"\over"),
            ("T2", "T_2"), *ln_spec("lnh", "VB_bot", "V_B", "VA_bot", "V_A"), ("cb", "}"),
        ], font_size=45)
        eq5b.move_to(EQ_POS)

        vd_v, vd_sub = split_vx(eq5[K5["VD_top"]])
        vc_v, vc_sub = split_vx(eq5[K5["VC_top"]])
        va_top_v, va_top_sub = split_vx(eq5b[K5b["VA_top"]])
        vb_top_v, vb_top_sub = split_vx(eq5b[K5b["VB_top"]])
        _, va_bot_sub = split_vx(eq5[K5["VA_bot"]])
        _, vb_bot_sub = split_vx(eq5[K5["VB_bot"]])

        self.add(vd_v, vd_sub, vc_v, vc_sub)
        self.morph(
            eq5, K5, eq5b, K5b,
            moves=[
                ("eta", "eta"), ("eq", "eq"), ("one", "one"), ("plus", "plus"),
                ("ob", "ob"), ("T1", "T1"),
                ("lnc_ln", "lna_ln"), ("lnc_lp", "lna_lp"), ("lnc_bar", "lna_bar"), ("lnc_rp", "lna_rp"),
                ("bar", "bar"), ("T2", "T2"),
                *ln_moves("lnh", "VB_bot", "VA_bot", "lnh", "VB_bot", "VA_bot"),
                ("cb", "cb"),
            ],
            extra=[
                ReplacementTransform(vd_v, va_top_v),
                FadeOut(vd_sub, scale=0.45, rate_func=early_fade),
                ReplacementTransform(vc_v, vb_top_v),
                FadeOut(vc_sub, scale=0.45, rate_func=early_fade),
                TransformFromCopy(va_bot_sub, va_top_sub, path_arc=-0.52 * PI, rate_func=late_move),
                TransformFromCopy(vb_bot_sub, vb_top_sub, path_arc=-0.38 * PI, rate_func=late_move),
            ],
            reserved_old=["VD_top", "VC_top"],
            reserved_new=["VA_top", "VB_top"],
            cleanup_extra=[vd_v, vd_sub, vc_v, vc_sub, va_top_v, va_top_sub, vb_top_v, vb_top_sub],
            run_time=1.45,
        )
        self.wait(0.55)

        hint1 = MathTex(
            r"\text{Reciproco:}\quad \frac{a}{b} = \left(\frac{b}{a}\right)^{-1}",
            font_size=26, color=MUT,
        ).move_to(HINT_POS)
        self.play(FadeIn(hint1, shift=UP * 0.1), run_time=0.5)
        self.wait(0.3)

        nl5b, NL5B = build_eq([
            *ln_spec("l1", "VD", "V_D", "VC", "V_C"),
            ("eq", "="),
            ("ln", r"\ln"),
            ("lb", r"\left["),
            ("lp", r"\left("),
            ("ob", "{"), ("VB", "V_B"), ("bar", r"\over"), ("VA", "V_A"), ("cb", "}"),
            ("rp_inv", r"\right)^{-1}"),
            ("rb", r"\right]"),
        ], font_size=30)
        nl5b.move_to(NL_POS)

        nva_v, nva_sub = split_vx(nl5[NL5["VA"]])
        nvb_v, nvb_sub = split_vx(nl5[NL5["VB"]])
        nva_v2, nva_sub2 = split_vx(nl5b[NL5B["VA"]])
        nvb_v2, nvb_sub2 = split_vx(nl5b[NL5B["VB"]])

        rp_inv_mob = nl5b[NL5B["rp_inv"]]
        rp_paren = rp_inv_mob[0] if len(rp_inv_mob) == 3 else VGroup(*rp_inv_mob[:-2])
        exp_minus = rp_inv_mob[-2]
        exp_one = rp_inv_mob[-1]
        l2_rp_mob = nl5[NL5["l2_rp"]]

        self.add(nva_v, nva_sub, nvb_v, nvb_sub, l2_rp_mob)
        self.morph(
            nl5, NL5, nl5b, NL5B,
            moves=[
                *ln_moves("l1", "VD", "VC", "l1", "VD", "VC"),
                ("eq", "eq"), ("l2_ln", "ln"), ("l2_lp", "lp"), ("l2_bar", "bar"),
            ],
            fade_in=["lb", "rb"],
            extra=[
                ReplacementTransform(nva_v, nvb_v2),
                ReplacementTransform(nvb_v, nva_v2),
                ReplacementTransform(nva_sub, nva_sub2, path_arc=0.32 * PI),
                ReplacementTransform(nvb_sub, nvb_sub2, path_arc=-0.56 * PI),
                ReplacementTransform(l2_rp_mob, rp_paren),
                FadeIn(exp_minus, scale=0.85, rate_func=late_emerge),
                FadeIn(exp_one, scale=0.85, rate_func=late_emerge),
            ],
            reserved_old=["VA", "VB", "l2_rp"],
            reserved_new=["VA", "VB", "rp_inv"],
            cleanup_extra=[nva_v, nva_sub, nvb_v, nvb_sub, nva_v2, nva_sub2, nvb_v2, nvb_sub2,
                           l2_rp_mob, rp_paren, exp_minus, exp_one],
            run_time=1.3,
        )
        self.wait(0.55)

        hint2 = MathTex(
            r"\text{Proprietà dei logaritmi:}\quad \ln(x^{k}) = k\,\ln(x)",
            font_size=26, color=MUT,
        ).move_to(HINT_POS)
        self.play(FadeOut(hint1, shift=UP * 0.08), FadeIn(hint2, shift=DOWN * 0.08), run_time=0.55)
        self.wait(0.25)

        nl6, NL6 = build_eq([
            *ln_spec("l1", "VD", "V_D", "VC", "V_C"),
            ("eq", "="), ("minus", "-"),
            *ln_spec("l2", "VB", "V_B", "VA", "V_A"),
        ], font_size=31)
        nl6.move_to(NL_POS)

        rp_inv_mob2 = nl5b[NL5B["rp_inv"]]
        rp_paren2 = rp_inv_mob2[0] if len(rp_inv_mob2) == 3 else VGroup(*rp_inv_mob2[:-2])
        exp_minus2 = rp_inv_mob2[-2]
        exp_one2 = rp_inv_mob2[-1]

        self.add(rp_paren2, exp_minus2, exp_one2)
        self.morph(
            nl5b, NL5B, nl6, NL6,
            moves=[
                *ln_moves("l1", "VD", "VC", "l1", "VD", "VC"),
                ("eq", "eq"), ("ln", "l2_ln"), ("lp", "l2_lp"),
                ("VB", "VB"), ("bar", "l2_bar"), ("VA", "VA"),
            ],
            fade_out=["lb", "rb"],
            extra=[
                ReplacementTransform(rp_paren2, nl6[NL6["l2_rp"]], rate_func=late_move),
                FadeOut(exp_one2, scale=0.55, rate_func=early_fade),
                ReplacementTransform(exp_minus2, nl6[NL6["minus"]], path_arc=-0.55 * PI, rate_func=late_move),
            ],
            reserved_old=["rp_inv"],
            reserved_new=["l2_rp", "minus"],
            cleanup_extra=[rp_paren2, exp_minus2, exp_one2],
            early_fade_out=True,
            run_time=1.3,
        )
        self.wait(0.5)

        eq6, K6 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("one", "1"), ("minus", "-"),
            ("ob", "{"), ("T1", "T_1"), *ln_spec("lnt", "VB_top", "V_B", "VA_top", "V_A"),
            ("bar", r"\over"),
            ("T2", "T_2"), *ln_spec("lnh", "VB_bot", "V_B", "VA_bot", "V_A"), ("cb", "}"),
        ], font_size=45)
        eq6.move_to(EQ_POS)

        va_t0, va_t1 = split_vx(eq5b[K5b["VA_top"]])
        vb_t0, vb_t1 = split_vx(eq5b[K5b["VB_top"]])
        vb_n0, vb_n1 = split_vx(eq6[K6["VB_top"]])
        va_n0, va_n1 = split_vx(eq6[K6["VA_top"]])

        self.add(va_t0, va_t1, vb_t0, vb_t1)
        self.morph(
            eq5b, K5b, eq6, K6,
            moves=[
                ("eta", "eta"), ("eq", "eq"), ("one", "one"),
                ("plus", "minus"),
                ("ob", "ob"), ("T1", "T1"),
                ("lna_ln", "lnt_ln"), ("lna_lp", "lnt_lp"), ("lna_bar", "lnt_bar"), ("lna_rp", "lnt_rp"),
                ("bar", "bar"), ("T2", "T2"),
                *ln_moves("lnh", "VB_bot", "VA_bot", "lnh", "VB_bot", "VA_bot"),
                ("cb", "cb"),
            ],
            extra=[
                ReplacementTransform(va_t0, vb_n0),
                ReplacementTransform(vb_t0, va_n0),
                ReplacementTransform(va_t1, va_n1, path_arc=0.40 * PI),
                ReplacementTransform(vb_t1, vb_n1, path_arc=-0.52 * PI),
            ],
            reserved_old=["VA_top", "VB_top"],
            reserved_new=["VA_top", "VB_top"],
            cleanup_extra=[va_t0, va_t1, vb_t0, vb_t1, vb_n0, vb_n1, va_n0, va_n1],
            run_time=1.3,
        )
        self.play(FadeOut(nl_hdr, nl6, hint2, shift=DOWN * 0.12), run_time=0.4)
        self.wait(0.5)

        # Passo 8: Semplificazione dei logaritmi con sbarramento uniforme
        log_num_grp = VGroup(*[eq6[K6[k]] for k in ("lnt_ln", "lnt_lp", "VB_top", "lnt_bar", "VA_top", "lnt_rp")])
        log_den_grp = VGroup(*[eq6[K6[k]] for k in ("lnh_ln", "lnh_lp", "VB_bot", "lnh_bar", "VA_bot", "lnh_rp")])
        slash_ln1 = make_slash(log_num_grp, pad=0.03)
        slash_ln2 = make_slash(log_den_grp, pad=0.03)

        self.play(
            Create(slash_ln1), Create(slash_ln2),
            log_num_grp.animate.set_opacity(0.5),
            log_den_grp.animate.set_opacity(0.5),
            run_time=0.4,
        )
        self.wait(0.35)

        eq7, K7 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("one", "1"), ("minus", "-"),
            ("ob", "{"), ("T1", "T_1"), ("bar", r"\over"), ("T2", "T_2"), ("cb", "}"),
        ], font_size=52)
        eq7.move_to(EQ_POS)

        self.morph(
            eq6, K6, eq7, K7,
            moves=[("eta", "eta"), ("eq", "eq"), ("one", "one"), ("minus", "minus"),
                   ("ob", "ob"), ("T1", "T1"), ("bar", "bar"), ("T2", "T2"), ("cb", "cb")],
            fade_out=["lnt_ln", "lnt_lp", "VB_top", "lnt_bar", "VA_top", "lnt_rp",
                      "lnh_ln", "lnh_lp", "VB_bot", "lnh_bar", "VA_bot", "lnh_rp"],
            slash_fade=[(slash_ln1, None), (slash_ln2, None)],
            early_fade_out=True,
            run_time=1.15,
        )
        self.wait(0.65)

        # Passo 9: Forma equivalente (T2 - T1)/T2 -> Delta T / T2 a dimensione uniforme
        eq7b, K7b = build_eq([
            ("eta", r"\eta_C"), ("eqA", "="), ("one", "1"), ("minusA", "-"),
            ("obA", "{"), ("T1A", "T_1"), ("barA", r"\over"), ("T2A", "T_2"), ("cbA", "}"),
            ("eq2", "="), ("obB", "{"),
            ("T2B", "T_2"), ("minusB", "-"), ("T1B", "T_1"),
            ("barB", r"\over"), ("T2C", "T_2"), ("cbB", "}"),
        ], font_size=46)
        eq7b.move_to(EQ_POS)

        self.morph(
            eq7, K7, eq7b, K7b,
            moves=[("eta", "eta"), ("eq", "eqA"), ("one", "one"), ("minus", "minusA"),
                   ("ob", "obA"), ("T1", "T1A"), ("bar", "barA"), ("T2", "T2A"), ("cb", "cbA")],
            copy_old=[("T2", "T2B"), ("minus", "minusB"), ("T1", "T1B"), ("bar", "barB"), ("T2", "T2C")],
            fade_in=["eq2"],
            run_time=1.3,
        )
        self.wait(0.6)

        eq8, K8 = build_eq([
            ("eta", r"\eta_C"), ("eqA", "="), ("one", "1"), ("minusA", "-"),
            ("obA", "{"), ("T1A", "T_1"), ("barA", r"\over"), ("T2A", "T_2"), ("cbA", "}"),
            ("eq2", "="), ("obB", "{"),
            ("dT", r"\Delta T"), ("barB", r"\over"), ("T2B", "T_2"), ("cbB", "}"),
        ], font_size=46)
        eq8.move_to(EQ_POS)

        self.morph(
            eq7b, K7b, eq8, K8,
            moves=[("eta", "eta"), ("eqA", "eqA"), ("one", "one"), ("minusA", "minusA"),
                   ("obA", "obA"), ("T1A", "T1A"), ("barA", "barA"), ("T2A", "T2A"),
                   ("cbA", "cbA"), ("eq2", "eq2"), ("obB", "obB"), ("barB", "barB"),
                   ("T2C", "T2B"), ("cbB", "cbB")],
            collapse=[(["T2B", "minusB", "T1B"], "dT")],
            run_time=1.15,
        )
        self.wait(0.45)

        # Riquadro finale 1: bianco e spigoloso
        box_eta = SurroundingRectangle(
            eq8, color=WHITE, buff=0.22, corner_radius=0.0, stroke_width=2.8
        )
        self.play(Create(box_eta), run_time=0.7)
        self.wait(1.3)

        if not self._atto(3):
            return

        # ======================================================================
        # ATTO 3 — Primo principio sul ciclo e rapporto tra i calori
        # ======================================================================
        self.remove(eq8, box_eta)
        eta_summary = VGroup(eq8, box_eta)
        self.add(eta_summary)

        header = self.swap_header(header, r"Il rapporto tra i calori", font_size=44)
        self.play(
            eta_summary.animate.scale(0.62).move_to([-4.55, -2.55, 0]),
            graph_group.animate.scale(0.65 / 0.70).move_to([-4.55, 0.42, 0]),
            run_time=1.15,
        )

        # Sotto-dimostrazione a cannocchiale del primo principio su un ciclo
        np_hdr = Tex("Primo principio della termodinamica", font_size=24, color=MUT).move_to(NOTE_POS + UP * 1.15)
        NP_POS = NOTE_POS + UP * 0.40

        np1, NP1 = build_eq([("dU", r"\Delta U")], font_size=33)
        np1.move_to(NP_POS)
        self.play(FadeIn(np_hdr, np1, shift=UP * 0.12), run_time=0.7)
        self.wait(0.35)

        np2, NP2 = build_eq([
            ("dU", r"\Delta U"), ("eq", "="), ("Q2", "Q_2"), ("p", "+"), ("Q1", "Q_1"), ("m", "-"), ("L", "L"),
        ], font_size=33)
        np2.move_to(NP_POS)
        self.telescope(np1, NP1, np2, NP2, moves=[("dU", "dU")], fade_in=["eq", "Q2", "p", "Q1", "m", "L"], run_time=0.9)
        self.wait(0.45)

        cyc_tag = Tex(r"In un ciclo: $\Delta U = 0$", font_size=24, color=ADIA).move_to(NOTE_POS + DOWN * 0.35)
        self.play(FadeIn(cyc_tag, shift=UP * 0.1), run_time=0.5)
        np3, NP3 = build_eq([
            ("z", "0"), ("eq", "="), ("Q2", "Q_2"), ("p", "+"), ("Q1", "Q_1"), ("m", "-"), ("L", "L"),
        ], font_size=33)
        np3.move_to(NP_POS)
        self.morph(
            np2, NP2, np3, NP3,
            moves=[("eq", "eq"), ("Q2", "Q2"), ("p", "p"), ("Q1", "Q1"), ("m", "m"), ("L", "L")],
            collapse=[(["dU"], "z")],
            run_time=0.85,
        )
        self.wait(0.35)

        np4, NP4 = build_eq([
            ("L", "L"), ("eq", "="), ("Q2", "Q_2"), ("p", "+"), ("Q1", "Q_1"), ("cond", r"\quad (Q_1 < 0)"),
        ], font_size=32)
        np4[NP4["cond"]].set_color(MUT)
        np4.move_to(NP_POS)
        self.morph(
            np3, NP3, np4, NP4,
            moves=[("eq", "eq"), ("Q2", "Q2"), ("p", "p"), ("Q1", "Q1")],
            fade_out=["z", "m"],
            fade_in=["cond"],
            extra=[ReplacementTransform(np3[NP3["L"]], np4[NP4["L"]], path_arc=0.55 * PI)],
            reserved_old=["L"],
            reserved_new=["L"],
            early_fade_out=True,
            run_time=1.05,
        )
        self.play(FadeOut(cyc_tag), run_time=0.35)
        self.wait(0.45)

        # Equazione principale in Atto 3: partenza da eta_C = L / Q_2
        h0, H0 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("ob", "{"),
            ("L", "L"), ("bar", r"\over"), ("Q2", "Q_2"), ("cb", "}"),
        ], font_size=54)
        h0.move_to(EQ_POS)
        self.play(Write(h0), run_time=0.8)
        self.wait(0.35)

        h0b, H0B = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("ob", "{"),
            ("Q2_n", "Q_2"), ("p", "+"), ("Q1_n", "Q_1"),
            ("bar", r"\over"), ("Q2_d", "Q_2"), ("cb", "}"),
        ], font_size=48)
        h0b.move_to(EQ_POS)
        self.morph(
            h0, H0, h0b, H0B,
            moves=[("eta", "eta"), ("eq", "eq"), ("ob", "ob"), ("bar", "bar"), ("Q2", "Q2_d"), ("cb", "cb")],
            expand=[("L", ["Q2_n", "p", "Q1_n"])],
            run_time=1.2,
        )
        self.wait(0.45)

        h0c, H0C = build_eq([
            ("eta", r"\eta_C"), ("eq", "="),
            ("ob1", "{"), ("Q2a", "Q_2"), ("bar1", r"\over"), ("Q2b", "Q_2"), ("cb1", "}"),
            ("p", "+"),
            ("ob2", "{"), ("Q1", "Q_1"), ("bar2", r"\over"), ("Q2c", "Q_2"), ("cb2", "}"),
        ], font_size=48)
        h0c.move_to(EQ_POS)
        self.morph(
            h0b, H0B, h0c, H0C,
            moves=[("eta", "eta"), ("eq", "eq"), ("ob", "ob1"), ("Q2_n", "Q2a"),
                   ("bar", "bar1"), ("Q2_d", "Q2b"), ("cb", "cb1"), ("p", "p"), ("Q1_n", "Q1")],
            copy_old=[("bar", "bar2"), ("Q2_d", "Q2c")],
            run_time=1.15,
        )
        self.wait(0.4)

        # Q2 / Q2 collassa direttamente in 1 senza sbarramento
        h1, H1 = build_eq([
            ("eta", r"\eta_C"), ("eq", "="), ("one", "1"), ("plus", "+"),
            ("ob", "{"), ("Q1", "Q_1"), ("bar", r"\over"), ("Q2", "Q_2"), ("cb", "}"),
        ], font_size=54)
        h1.move_to(EQ_POS)
        self.morph(
            h0c, H0C, h1, H1,
            moves=[("eta", "eta"), ("eq", "eq"), ("p", "plus"), ("ob2", "ob"),
                   ("Q1", "Q1"), ("bar2", "bar"), ("Q2c", "Q2"), ("cb2", "cb")],
            collapse=[(["Q2a", "bar1", "Q2b"], "one")],
            early_fade_out=True,
            run_time=1.1,
        )
        self.play(FadeOut(np_hdr, np4, shift=DOWN * 0.12), run_time=0.4)
        self.wait(0.45)

        # Sostituzione di eta_C con 1 - T_1/T_2 dal riquadro riepilogativo
        h2, H2 = build_eq([
            ("one1", "1"), ("minus", "-"), ("ob1", "{"), ("T1", "T_1"),
            ("bar1", r"\over"), ("T2", "T_2"), ("cb1", "}"),
            ("eq", "="), ("one2", "1"), ("plus", "+"), ("ob2", "{"),
            ("Q1", "Q_1"), ("bar2", r"\over"), ("Q2", "Q_2"), ("cb2", "}"),
        ], font_size=44)
        h2.move_to(EQ_POS)

        from_summary = [
            TransformFromCopy(eq8[K8["one"]], h2[H2["one1"]], rate_func=late_move),
            TransformFromCopy(eq8[K8["minusA"]], h2[H2["minus"]], rate_func=late_move),
            TransformFromCopy(eq8[K8["T1A"]], h2[H2["T1"]], rate_func=late_move),
            TransformFromCopy(eq8[K8["barA"]], h2[H2["bar1"]], rate_func=late_move),
            TransformFromCopy(eq8[K8["T2A"]], h2[H2["T2"]], rate_func=late_move),
        ]
        self.morph(
            h1, H1, h2, H2,
            moves=[("eq", "eq"), ("one", "one2"), ("plus", "plus"), ("ob", "ob2"),
                   ("Q1", "Q1"), ("bar", "bar2"), ("Q2", "Q2"), ("cb", "cb2")],
            fade_out=["eta"],
            extra=from_summary,
            reserved_new=["one1", "minus", "T1", "bar1", "T2"],
            early_fade_out=True,
            run_time=1.45,
        )
        self.wait(0.65)

        # Semplificazione degli 1 dai due lati dell'equazione
        slash_one1 = make_slash(h2[H2["one1"]], pad=0.035)
        slash_one2 = make_slash(h2[H2["one2"]], pad=0.035)
        self.play(
            Create(slash_one1), Create(slash_one2),
            h2[H2["one1"]].animate.set_opacity(0.5),
            h2[H2["one2"]].animate.set_opacity(0.5),
            run_time=0.4,
        )
        self.wait(0.35)

        h3, H3 = build_eq([
            ("minus", "-"), ("ob1", "{"), ("T1", "T_1"), ("bar1", r"\over"),
            ("T2", "T_2"), ("cb1", "}"), ("eq", "="),
            ("ob2", "{"), ("Q1", "Q_1"), ("bar2", r"\over"), ("Q2", "Q_2"), ("cb2", "}"),
        ], font_size=52)
        h3.move_to(EQ_POS)

        self.morph(
            h2, H2, h3, H3,
            moves=[("minus", "minus"), ("ob1", "ob1"), ("T1", "T1"), ("bar1", "bar1"),
                   ("T2", "T2"), ("cb1", "cb1"), ("eq", "eq"), ("ob2", "ob2"),
                   ("Q1", "Q1"), ("bar2", "bar2"), ("Q2", "Q2"), ("cb2", "cb2")],
            fade_out=["one1", "one2", "plus"],
            slash_fade=[(slash_one1, None), (slash_one2, None)],
            early_fade_out=True,
            run_time=1.2,
        )
        self.wait(0.65)

        # Scambio dei due membri per ottenere Q_1/Q_2 = -T_1/T_2
        h4, H4 = build_eq([
            ("ob1", "{"), ("Q1", "Q_1"), ("bar1", r"\over"), ("Q2", "Q_2"), ("cb1", "}"),
            ("eq", "="),
            ("minus", "-"), ("ob2", "{"), ("T1", "T_1"), ("bar2", r"\over"),
            ("T2", "T_2"), ("cb2", "}"),
        ], font_size=54)
        h4.move_to(EQ_POS)

        self.morph(
            h3, H3, h4, H4,
            moves=[("minus", "minus"), ("ob1", "ob2"), ("T1", "T1"), ("bar1", "bar2"),
                   ("T2", "T2"), ("cb1", "cb2"), ("eq", "eq"), ("ob2", "ob1"),
                   ("Q1", "Q1"), ("bar2", "bar1"), ("Q2", "Q2"), ("cb2", "cb1")],
            run_time=1.55,
            arc=PI / 2,
        )
        self.wait(0.4)

        # Riquadro finale 2: bianco e spigoloso
        box_q = SurroundingRectangle(
            h4, color=WHITE, buff=0.24, corner_radius=0.0, stroke_width=2.8
        )
        self.play(Create(box_q), run_time=0.7)
        self.wait(0.95)

        # Messaggio conclusivo
        takeaway = VGroup(
            Tex(r"Il rendimento di un ciclo di Carnot", font_size=28, color=FG),
            Tex(r"dipende solo dalle temperature delle sorgenti.", font_size=28, color=MUT),
        ).arrange(DOWN, buff=0.14).move_to(NOTE_POS + UP * 0.35)
        self.play(FadeIn(takeaway, shift=UP * 0.14), run_time=0.9)
        self.wait(2.2)
        self.play(FadeOut(*self.mobjects), run_time=1.1)


class Scena1Intro(CicloDiCarnot):
    ATTI = (0,)


class Scena2Ciclo(CicloDiCarnot):
    ATTI = (1,)


class Scena3Rendimento(CicloDiCarnot):
    ATTI = (2,)


class Scena4Calori(CicloDiCarnot):
    ATTI = (3,)
