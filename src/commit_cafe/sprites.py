"""Parametric SVG sprite builders. Every public function returns a <g> string.

Sprites draw around a local origin (ground-contact point, x-centered) and are
positioned by the renderer via translate. All animation is SMIL.
"""

import html
import math

from commit_cafe.choreography import Chase
from commit_cafe.palette import Coat

EAR_INNER = "#e39c9c"
NOSE = "#df858b"
BLUSH = "#eb9696"
LINE = "#241e19"


def g(content: str, transform: str = "") -> str:
    attr = f' transform="{transform}"' if transform else ""
    return f"<g{attr}>{content}</g>"


def swish(cx: float, cy: float, dur: float, amp: float, phase: float) -> str:
    """Rotate-about-point tail swish with eased keyframes."""
    return (
        f'<animateTransform attributeName="transform" type="rotate" '
        f'values="0 {cx} {cy};{amp} {cx} {cy};0 {cx} {cy};{-amp * 0.6} {cx} {cy};0 {cx} {cy}" '
        f'keyTimes="0;0.3;0.55;0.8;1" calcMode="spline" '
        f'keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" '
        f'dur="{dur}s" begin="{-phase * dur:.4f}s" repeatCount="indefinite"/>'
    )


def breathe(content: str, cx: float, cy: float, dur: float, amp: float, phase: float) -> str:
    """Wrap content so it scales gently about (cx, cy)."""
    anim = (
        f'<animateTransform attributeName="transform" type="scale" '
        f'values="1 1;1 {1 + amp};1 1" keyTimes="0;0.5;1" calcMode="spline" '
        f'keySplines="0.4 0 0.6 1;0.4 0 0.6 1" '
        f'dur="{dur}s" begin="{-phase * dur:.4f}s" repeatCount="indefinite"/>'
    )
    return (
        f'<g transform="translate({cx} {cy})"><g>{anim}'
        f'<g transform="translate({-cx} {-cy})">{content}</g></g></g>'
    )


def _blink(open_eyes: str, closed_eyes: str, dur: float, phase: float) -> str:
    begin = f"{-phase * dur:.4f}s"
    show_open = (
        f'<animate attributeName="opacity" values="1;1;0;0;1" '
        f'keyTimes="0;0.92;0.93;0.97;0.98" dur="{dur}s" begin="{begin}" '
        f'repeatCount="indefinite"/>'
    )
    show_closed = (
        f'<animate attributeName="opacity" values="0;0;1;1;0" '
        f'keyTimes="0;0.92;0.93;0.97;0.98" dur="{dur}s" begin="{begin}" '
        f'repeatCount="indefinite"/>'
    )
    return f'<g opacity="1">{show_open}{open_eyes}</g><g opacity="0">{show_closed}{closed_eyes}</g>'


def _ear(x: float, y: float, s: float, color: str, tilt: float, flick_phase: float = -1) -> str:
    flick = ""
    if flick_phase >= 0:
        flick = (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="0 {x} {y};0 {x} {y};-9 {x} {y};0 {x} {y};0 {x} {y}" '
            f'keyTimes="0;0.55;0.6;0.65;1" dur="9s" begin="{-flick_phase * 9:.4f}s" '
            f'repeatCount="indefinite"/>'
        )
    tip_x = x + s * tilt
    tip_y = y - s * 1.28
    inner_tip_x = x + s * 0.5 * (1 + tilt * 0.6)
    inner_tip_y = y - s * 0.78
    return g(
        f"{flick}"
        f'<path d="M{x} {y} Q{x + s * tilt * 0.35} {y - s * 0.9} {tip_x:.1f} {tip_y:.1f} '
        f'Q{x + s * (0.65 + tilt * 0.35):.1f} {y - s * 0.85} {x + s} {y} Z" fill="{color}"/>'
        f'<path d="M{x + s * 0.25:.1f} {y - s * 0.08:.1f} Q{inner_tip_x:.1f} {inner_tip_y:.1f} '
        f'{x + s * 0.75:.1f} {y - s * 0.08:.1f} Z" fill="{EAR_INNER}" opacity="0.88"/>'
    )


def _eyes_open(cx: float, cy: float, gap: float, r: float, coat: Coat, glow: str) -> str:
    iris_r = r + 1.15
    pupil_r = max(1.6, r * 0.82)
    shine_r = max(0.85, r * 0.34)
    parts = []
    for sign in (-1, 1):
        ex = cx + sign * gap
        parts.append(
            f'<circle cx="{ex}" cy="{cy}" r="{iris_r + 1.4:.2f}" fill="{coat.eye}" '
            f'opacity="{glow}"/>'
            f'<circle cx="{ex}" cy="{cy}" r="{iris_r:.2f}" fill="{coat.eye}"/>'
            f'<circle cx="{ex}" cy="{cy}" r="{pupil_r:.2f}" fill="{LINE}"/>'
            f'<circle cx="{ex - r * 0.35:.2f}" cy="{cy - r * 0.35:.2f}" '
            f'r="{shine_r:.2f}" fill="#ffffff" opacity="0.92"/>'
        )
    return "".join(parts)


def _eyes_closed(cx: float, cy: float, gap: float, r: float) -> str:
    return (
        f'<path d="M{cx - gap - r} {cy} Q{cx - gap} {cy + r * 1.4} {cx - gap + r} {cy}" '
        f'stroke="{LINE}" stroke-width="2" fill="none" stroke-linecap="round"/>'
        f'<path d="M{cx + gap - r} {cy} Q{cx + gap} {cy + r * 1.4} {cx + gap + r} {cy}" '
        f'stroke="{LINE}" stroke-width="2" fill="none" stroke-linecap="round"/>'
    )


def _nose_and_mouth(cx: float, cy: float, scale: float = 1.0) -> str:
    nw = 2.4 * scale
    nh = 2.0 * scale
    mw = 3.2 * scale
    mh = 2.6 * scale
    return (
        f'<ellipse cx="{cx - 9.5 * scale:.1f}" cy="{cy + 1.2 * scale:.1f}" '
        f'rx="{3.2 * scale:.1f}" ry="{1.8 * scale:.1f}" fill="{BLUSH}" opacity="0.28"/>'
        f'<ellipse cx="{cx + 9.5 * scale:.1f}" cy="{cy + 1.2 * scale:.1f}" '
        f'rx="{3.2 * scale:.1f}" ry="{1.8 * scale:.1f}" fill="{BLUSH}" opacity="0.28"/>'
        f'<path d="M{cx - nw:.1f} {cy - nh * 0.4:.1f} L{cx + nw:.1f} {cy - nh * 0.4:.1f} '
        f'L{cx:.1f} {cy + nh:.1f} Z" fill="{NOSE}"/>'
        f'<path d="M{cx - mw:.1f} {cy + nh + 1.2 * scale:.1f} '
        f"Q{cx - mw * 0.45:.1f} {cy + nh + mh:.1f} {cx:.1f} {cy + nh + 0.4 * scale:.1f} "
        f'Q{cx + mw * 0.45:.1f} {cy + nh + mh:.1f} {cx + mw:.1f} {cy + nh + 1.2 * scale:.1f}" '
        f'stroke="{LINE}" stroke-width="{1.3 * scale:.2f}" stroke-opacity="0.7" '
        f'fill="none" stroke-linecap="round"/>'
    )


def _whiskers(x: float, y: float, direction: int) -> str:
    lines = "".join(
        f'<path d="M{x} {y + i * 2} Q{x + 8 * direction} {y + i * 3 - 1} '
        f'{x + 16 * direction} {y + i * 5 - 2}" '
        f'stroke="{LINE}" stroke-opacity="0.38" stroke-width="1.1" '
        f'fill="none" stroke-linecap="round"/>'
        for i in (-1, 0, 1)
    )
    return lines


def _head_markings(coat: Coat, cx: float, cy: float, r: float) -> str:
    if coat.pattern in ("tabby", "ginger"):
        return (
            f'<path d="M{cx - 4.5:.1f} {cy - r * 0.72:.1f} v4.5 '
            f"M{cx:.1f} {cy - r * 0.82:.1f} v5.5 "
            f'M{cx + 4.5:.1f} {cy - r * 0.72:.1f} v4.5" '
            f'stroke="{coat.shade}" stroke-width="2" stroke-linecap="round" opacity="0.65"/>'
        )
    if coat.pattern == "calico":
        return (
            f'<ellipse cx="{cx - r * 0.42:.1f}" cy="{cy - r * 0.36:.1f}" '
            f'rx="{r * 0.34:.1f}" ry="{r * 0.28:.1f}" fill="#e8944a" opacity="0.9"/>'
        )
    return ""


def _pattern_overlay(coat: Coat, body_cx: float, body_cy: float, rx: float, ry: float) -> str:
    if coat.pattern in ("tabby", "ginger"):
        opacity = "0.85" if coat.pattern == "tabby" else "0.42"
        return "".join(
            f'<path d="M{body_cx + dx:.1f} {body_cy - ry * 0.78:.1f} '
            f"Q{body_cx + dx + 4:.1f} {body_cy:.1f} "
            f'{body_cx + dx:.1f} {body_cy + ry * 0.5:.1f}" stroke="{coat.shade}" '
            f'stroke-width="3.8" fill="none" stroke-linecap="round" opacity="{opacity}"/>'
            for dx in (-rx * 0.42, 0, rx * 0.42)
        )
    if coat.pattern == "calico":
        return (
            f'<ellipse cx="{body_cx - rx * 0.38:.1f}" cy="{body_cy - ry * 0.25:.1f}" '
            f'rx="{rx * 0.35:.1f}" ry="{ry * 0.38:.1f}" fill="#e8944a"/>'
            f'<ellipse cx="{body_cx + rx * 0.42:.1f}" cy="{body_cy + ry * 0.12:.1f}" '
            f'rx="{rx * 0.3:.1f}" ry="{ry * 0.34:.1f}" fill="#5e4b40"/>'
        )
    if coat.pattern in ("tuxedo", "socks"):
        return (
            f'<ellipse cx="{body_cx - rx * 0.38:.1f}" cy="{body_cy + ry * 0.85:.1f}" '
            f'rx="7.5" ry="4.5" fill="{coat.chest}"/>'
            f'<ellipse cx="{body_cx + rx * 0.38:.1f}" cy="{body_cy + ry * 0.85:.1f}" '
            f'rx="7.5" ry="4.5" fill="{coat.chest}"/>'
        )
    return ""


def _paws(coat: Coat) -> str:
    paw_fill = coat.chest if coat.pattern in ("tuxedo", "socks") else coat.body
    return (
        f'<ellipse cx="-11" cy="-2.5" rx="9" ry="5.5" fill="{paw_fill}" '
        f'stroke="{coat.shade}" stroke-width="1"/>'
        f'<path d="M-14 -1 v-3 M-10 -0.5 v-3" stroke="{coat.shade}" stroke-width="1" '
        f'stroke-linecap="round" opacity="0.65"/>'
        f'<ellipse cx="11" cy="-2.5" rx="9" ry="5.5" fill="{paw_fill}" '
        f'stroke="{coat.shade}" stroke-width="1"/>'
        f'<path d="M10 -0.5 v-3 M14 -1 v-3" stroke="{coat.shade}" stroke-width="1" '
        f'stroke-linecap="round" opacity="0.65"/>'
    )


def cat_sit(coat: Coat, phase: float, eye_glow_opacity: str) -> str:
    body = (
        f'<path d="M22 -7 Q52 -11 45 -45" stroke="{coat.shade}" stroke-width="10" '
        f'fill="none" stroke-linecap="round">{swish(22, -7, 6, 12, phase)}</path>'
        f'<path d="M22 -7 Q51 -12 45 -45" stroke="{coat.body}" stroke-width="7.5" '
        f'fill="none" stroke-linecap="round">{swish(22, -7, 6, 12, phase)}</path>'
        f'<ellipse cx="0" cy="-28" rx="27" ry="30" fill="{coat.body}"/>'
        f'<path d="M-24 -18 A27 30 0 0 0 24 -18 A27 22 0 0 1 -24 -18 Z" '
        f'fill="{coat.shade}" opacity="0.22"/>'
        f'<ellipse cx="0" cy="-16" rx="14" ry="13" fill="{coat.chest}"/>'
        f"{_pattern_overlay(coat, 0, -28, 27, 30)}"
        f"{_paws(coat)}"
    )
    sit_blink = _blink(
        _eyes_open(0, -64, 8, 2.5, coat, eye_glow_opacity), _eyes_closed(0, -64, 8, 2.5), 5.2, phase
    )
    head = (
        f'<ellipse cx="0" cy="-62" rx="20" ry="18.5" fill="{coat.body}"/>'
        f"{_ear(-18, -73, 13, coat.body, 0.32, flick_phase=phase)}"
        f"{_ear(5, -73, 13, coat.body, 0.68)}"
        f"{_head_markings(coat, 0, -62, 18.5)}"
        f"{sit_blink}"
        f"{_nose_and_mouth(0, -57.5, 1.0)}"
        f"{_whiskers(-13, -58, -1)}{_whiskers(13, -58, 1)}"
    )
    return g(body + head)


def cat_alert(coat: Coat, phase: float, eye_glow_opacity: str) -> str:
    """Sitting upright, eyes wide, tail twitching fast — watching the yarn."""
    body = (
        f'<path d="M22 -7 Q52 -11 45 -45" stroke="{coat.shade}" stroke-width="10" '
        f'fill="none" stroke-linecap="round">{swish(22, -7, 2.4, 16, phase)}</path>'
        f'<path d="M22 -7 Q51 -12 45 -45" stroke="{coat.body}" stroke-width="7.5" '
        f'fill="none" stroke-linecap="round">{swish(22, -7, 2.4, 16, phase)}</path>'
        f'<ellipse cx="0" cy="-30" rx="25" ry="32" fill="{coat.body}"/>'
        f'<path d="M-22 -18 A25 32 0 0 0 22 -18 A25 22 0 0 1 -22 -18 Z" '
        f'fill="{coat.shade}" opacity="0.22"/>'
        f'<ellipse cx="0" cy="-17" rx="13" ry="13" fill="{coat.chest}"/>'
        f"{_pattern_overlay(coat, 0, -30, 25, 32)}"
        f"{_paws(coat)}"
    )
    head = (
        f'<ellipse cx="0" cy="-66" rx="20" ry="18.5" fill="{coat.body}"/>'
        f"{_ear(-19, -78, 14, coat.body, 0.28)}"
        f"{_ear(5, -78, 14, coat.body, 0.72)}"
        f"{_head_markings(coat, 0, -66, 18.5)}"
        f"{_eyes_open(0, -68, 8, 3.2, coat, eye_glow_opacity)}"
        f"{_nose_and_mouth(0, -60.5, 1.0)}"
        f"{_whiskers(-13, -61, -1)}{_whiskers(13, -61, 1)}"
    )
    return g(body + head)


def cat_loaf(coat: Coat, phase: float, eye_glow_opacity: str) -> str:
    body = (
        f'<path d="M28 -10 Q45 -14 43 -31" stroke="{coat.shade}" stroke-width="7" '
        f'fill="none" stroke-linecap="round">{swish(28, -10, 7, 10, phase)}</path>'
        f'<ellipse cx="0" cy="-15" rx="33" ry="16.5" fill="{coat.body}"/>'
        f'<path d="M-30 -10 A33 16 0 0 0 30 -10 A33 12 0 0 1 -30 -10 Z" '
        f'fill="{coat.shade}" opacity="0.24"/>'
        f"{_pattern_overlay(coat, 0, -15, 33, 16.5)}"
    )
    loaf_blink = _blink(
        _eyes_open(-24, -27, 7, 2.2, coat, eye_glow_opacity),
        _eyes_closed(-24, -27, 7, 2.2),
        6.4,
        phase,
    )
    head = (
        f'<ellipse cx="-24" cy="-26" rx="17" ry="15.5" fill="{coat.body}"/>'
        f"{_ear(-37, -36, 11, coat.body, 0.36, flick_phase=phase)}"
        f"{_ear(-20, -37, 11, coat.body, 0.64)}"
        f"{_head_markings(coat, -24, -26, 15.5)}"
        f"{loaf_blink}"
        f"{_nose_and_mouth(-24, -21.5, 0.88)}"
        f"{_whiskers(-35, -22, -1)}{_whiskers(-13, -22, 1)}"
    )
    return breathe(g(body + head), 0, -15, dur=4.0, amp=0.03, phase=phase)


def cat_sleep(coat: Coat, phase: float, eye_glow_opacity: str) -> str:
    del eye_glow_opacity  # sleeping cats keep their eyes shut
    body = (
        f'<ellipse cx="0" cy="-14" rx="36" ry="17" fill="{coat.body}"/>'
        f'<path d="M-32 -8 A36 16 0 0 0 32 -8 A36 12 0 0 1 -32 -8 Z" '
        f'fill="{coat.shade}" opacity="0.22"/>'
        f"{_pattern_overlay(coat, 0, -14, 36, 17)}"
        f'<path d="M30 -6 Q10 5 -22 -4" stroke="{coat.shade}" stroke-width="7.5" '
        f'fill="none" stroke-linecap="round"/>'
        f'<ellipse cx="-26" cy="-20" rx="16" ry="14.5" fill="{coat.body}"/>'
        f"{_ear(-38, -29, 10, coat.body, 0.36)}"
        f"{_ear(-22, -30, 10, coat.body, 0.64)}"
        f"{_head_markings(coat, -26, -20, 14.5)}"
        f"{_eyes_closed(-26, -20, 5.5, 2.2)}"
        f'<circle cx="-26" cy="-16" r="1.6" fill="{NOSE}"/>'
    )
    zs = "".join(
        f'<text x="-20" y="-44" font-family="Georgia, serif" font-style="italic" '
        f'font-size="{13 + i * 4}" fill="{LINE}" opacity="0">'
        f'<animate attributeName="opacity" values="0;0.75;0" keyTimes="0;0.3;1" dur="4s" '
        f'begin="{i * 1.3 - phase * 4:.4f}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;6 -26" '
        f'dur="4s" begin="{i * 1.3 - phase * 4:.4f}s" repeatCount="indefinite"/>z</text>'
        for i in range(3)
    )
    return g(breathe(body, 0, -14, dur=4.4, amp=0.05, phase=phase) + zs)


def name_sign(text: str, board: str, trim: str, text_color: str) -> str:
    width = 10.5 * len(text) + 26
    return g(
        f'<rect x="{-width / 2:.1f}" y="0" width="{width:.1f}" height="36" fill="{board}" '
        f'rx="9" stroke="{trim}" stroke-width="2" filter="url(#small-shadow)"/>'
        f'<path d="M{-width / 2 + 10:.1f} 6 H{width / 2 - 10:.1f}" stroke="#fff" '
        f'stroke-width="1" opacity="0.18"/>'
        f'<text x="0" y="24" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" '
        f'font-size="18" font-weight="600" fill="{text_color}">{html.escape(text)}</text>'
    )


def cat_shadow(palette: dict[str, str], width: float = 34) -> str:
    """Soft contact shadow drawn beneath a stationary cat."""
    return (
        f'<ellipse cx="0" cy="-1" rx="{width}" ry="6" fill="{palette["shadow"]}" '
        f'opacity="{palette["shadow_opacity"]}"/>'
    )


DOG_BODY = "#c49464"
DOG_SHADE = "#9b6d41"


def dog_at_door(pr_number: int | None, more_count: int, palette: dict[str, str]) -> str:
    """Door with glass pane; a bouncing dog appears when a PR is open.

    Origin: door bottom-center on the floor line.
    """
    door = (
        f'<rect x="-68" y="-314" width="136" height="314" rx="3" fill="{palette["window_frame"]}"/>'
        f'<rect x="-62" y="-308" width="124" height="308" fill="{palette["door"]}"/>'
        f'<rect x="-54" y="-300" width="108" height="292" fill="{palette["shelf"]}"/>'
        f'<rect x="-47" y="-288" width="94" height="130" rx="2" fill="{palette["door_glass"]}"/>'
        # Lower molded door panel + brass handle with specular highlight
        f'<rect x="-44" y="-138" width="88" height="112" rx="3" fill="none" '
        f'stroke="{palette["counter_panel"]}" stroke-width="4" opacity="0.75"/>'
        f'<rect x="-36" y="-130" width="72" height="96" rx="2" fill="none" '
        f'stroke="{palette["shelf_top"]}" stroke-width="1.5" opacity="0.35"/>'
        f'<circle cx="43" cy="-120" r="7" fill="#c99d42" stroke="{palette["window_frame"]}" '
        f'stroke-width="1.5"/>'
        f'<circle cx="41" cy="-122" r="2" fill="#fff3cf" opacity="0.75"/>'
    )
    glass_sheen = (
        '<path d="M-47 -256 L-12 -288 H12 L-47 -232 Z M-47 -214 L32 -288 H42 L-47 -204 Z" '
        'fill="#ffffff" opacity="0.16"/>'
    )
    if pr_number is None:
        sign_text = "deliveries welcome"
        dog = ""
        extra = ""
    else:
        sign_text = f"PR #{pr_number} · let me in?"
        bounce = (
            '<animateTransform attributeName="transform" type="translate" '
            'values="0 0;0 -14;0 0" keyTimes="0;0.5;1" calcMode="spline" '
            'keySplines="0.3 0 0.4 1;0.6 0 0.7 1" dur="0.9s" repeatCount="indefinite"/>'
        )
        wag = (
            '<animateTransform attributeName="transform" type="rotate" '
            'values="-22 18 -178;22 18 -178;-22 18 -178" dur="0.45s" repeatCount="indefinite"/>'
        )
        dog = (
            f"<g>{bounce}"
            f'<path d="M18 -178 L36 -194" stroke="{DOG_SHADE}" stroke-width="6.5" '
            f'stroke-linecap="round">{wag}</path>'
            # Collar & tag peeking at glass sill
            f'<path d="M-16 -173 Q0 -166 16 -173" stroke="#2d8fb0" stroke-width="5" '
            f'fill="none" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-167" r="3.5" fill="#f0b94a"/>'
            # Head & floppy shaded ears
            f'<ellipse cx="-24" cy="-197" rx="10" ry="20" fill="{DOG_SHADE}" '
            f'transform="rotate(20 -24 -197)"/>'
            f'<ellipse cx="24" cy="-197" rx="10" ry="20" fill="{DOG_SHADE}" '
            f'transform="rotate(-20 24 -197)"/>'
            f'<circle cx="0" cy="-198" r="25" fill="{DOG_BODY}"/>'
            # Eyebrow spots
            f'<circle cx="-9" cy="-211" r="2.2" fill="#f0dec0" opacity="0.8"/>'
            f'<circle cx="9" cy="-211" r="2.2" fill="#f0dec0" opacity="0.8"/>'
            # Muzzle, glossy eyes, nose & happy tongue
            f'<ellipse cx="0" cy="-187" rx="14" ry="10.5" fill="#f0dec0"/>'
            f'<ellipse cx="0" cy="-192" rx="4.8" ry="3.6" fill="{LINE}"/>'
            f'<circle cx="-1.3" cy="-193.2" r="1.1" fill="#ffffff" opacity="0.65"/>'
            f'<circle cx="-9" cy="-203" r="3.1" fill="{LINE}"/>'
            f'<circle cx="-10" cy="-204.2" r="1.1" fill="#ffffff"/>'
            f'<circle cx="9" cy="-203" r="3.1" fill="{LINE}"/>'
            f'<circle cx="8" cy="-204.2" r="1.1" fill="#ffffff"/>'
            f'<rect x="-3.5" y="-184" width="7" height="10" rx="3.5" fill="{NOSE}"/>'
            f'<path d="M0 -184 V-178" stroke="#b85c62" stroke-width="1" opacity="0.5"/>'
            f"</g>"
            f'<ellipse cx="-23" cy="-166" rx="8.5" ry="6.5" fill="{DOG_SHADE}"/>'
            f'<ellipse cx="23" cy="-166" rx="8.5" ry="6.5" fill="{DOG_SHADE}"/>'
        )
        extra = (
            f'<g transform="translate(0 -260)">'
            f'<rect x="-82" y="0" width="164" height="28" rx="14" '
            f'fill="{palette["chalk_board"]}" stroke="{palette["rug_trim"]}" stroke-width="2" '
            f'filter="url(#small-shadow)"/>'
            f'<text x="0" y="20" text-anchor="middle" '
            f'font-family="Arial, Helvetica, sans-serif" font-size="15" font-weight="700" '
            f'fill="{palette["chalk_text"]}">+{more_count} waiting</text>'
            f"</g>"
            if more_count > 0
            else ""
        )
    hang = (
        f'<path d="M-25 -306 V-320 M25 -306 V-320" stroke="{palette["sign_trim"]}" '
        f'stroke-width="2"/>'
    )
    sign = g(
        name_sign(sign_text, palette["sign_board"], palette["sign_trim"], palette["sign_text"]),
        transform="translate(0 -306)",
    )
    return g(door + dog + glass_sheen + hang + sign + extra)


def bowl(streak_days: int, palette: dict[str, str]) -> str:
    kibble_count = min(14, max(1, streak_days * 14 // 30)) if streak_days > 0 else 0
    bits = "".join(
        f'<circle cx="{-24 + (i * 13) % 50}" cy="{-10 + (i * 7) % 9}" r="3.4" '
        f'fill="{palette["kibble"]}" stroke="{palette["plank"]}" stroke-width="0.6"/>'
        for i in range(kibble_count)
    )
    unit = "day" if streak_days == 1 else "days"
    label = f"{streak_days} {unit} of kibble" if streak_days > 0 else "bowl empty — commit!"
    plaque_w = max(168, 9.5 * len(label) + 26)
    return g(
        f'<ellipse cx="0" cy="7" rx="58" ry="18" fill="{palette["shadow"]}" opacity="0.32"/>'
        f'<ellipse cx="0" cy="0" rx="54" ry="20" fill="{palette["bowl"]}"/>'
        f'<path d="M-46 5 A46 15 0 0 0 46 5" fill="none" stroke="#ffffff" '
        f'stroke-width="2" opacity="0.22" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="-7" rx="47" ry="14" fill="{palette["bowl_inner"]}"/>'
        f"{bits}"
        f'<text x="0" y="7" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" '
        f'font-size="14" font-weight="800" letter-spacing="1" '
        f'fill="{palette["sign_text"]}">STREAK</text>'
        f'<rect x="{-plaque_w / 2:.1f}" y="14" width="{plaque_w:.1f}" height="23" rx="11.5" '
        f'fill="{palette["counter_panel"]}" fill-opacity="0.86" '
        f'stroke="{palette["rug_trim"]}" stroke-width="1.2" stroke-opacity="0.6"/>'
        f'<text x="0" y="30" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" '
        f'font-size="14.5" font-weight="700" fill="{palette["sign_text"]}">{label}</text>'
    )


def chalkboard(lines: list[str], palette: dict[str, str]) -> str:
    title = (
        f'<text x="0" y="48" text-anchor="middle" font-family="Georgia, serif" '
        f'font-size="35" font-weight="700" letter-spacing="2.2" fill="{palette["chalk_text"]}">'
        f"THE COMMIT CAFÉ</text>"
    )
    rows = "".join(
        f'<text x="0" y="{86 + i * 26}" text-anchor="middle" '
        f'font-family="Arial, Helvetica, sans-serif" font-size="19" font-weight="700" '
        f'fill="{palette["chalk_text"]}">{html.escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    height = 86 + len(lines) * 26
    tray = (
        f'<rect x="-220" y="{height - 2}" width="440" height="8" rx="3" '
        f'fill="{palette["shelf"]}" stroke="{palette["shelf_bracket"]}" stroke-width="1.5"/>'
        # Little chalk sticks & eraser on the tray
        f'<rect x="-150" y="{height - 6}" width="24" height="5" rx="2" fill="#f7f3e8"/>'
        f'<rect x="-118" y="{height - 6}" width="18" height="5" rx="2" fill="#ef8a7c"/>'
        f'<rect x="112" y="{height - 9}" width="34" height="8" rx="2" fill="#8f5d38"/>'
        f'<rect x="112" y="{height - 3}" width="34" height="3" fill="#2d2d30"/>'
    )
    return g(
        f'<rect x="-244" y="-4" width="488" height="{height + 8}" rx="16" '
        f'fill="{palette["shelf_bracket"]}" filter="url(#soft-shadow)"/>'
        f'<rect x="-240" y="0" width="480" height="{height}" rx="13" '
        f'fill="url(#chalk-gradient)"/>'
        f'<rect x="-240" y="0" width="480" height="{height}" rx="12" fill="none" '
        f'stroke="{palette["rug_trim"]}" stroke-width="4.5"/>'
        f'<rect x="-231" y="9" width="462" height="{height - 18}" rx="7" fill="none" '
        f'stroke="{palette["rug_trim"]}" stroke-width="1" opacity="0.35"/>'
        f'<path d="M-196 64 H196" stroke="{palette["chalk_text"]}" stroke-width="1.8" '
        f'opacity="0.35" stroke-dasharray="2 5"/>'
        f'<circle cx="-214" cy="30" r="4.5" fill="#ef6b66"/>'
        f'<circle cx="214" cy="30" r="4.5" fill="#6fc6b5"/>' + title + rows + tray
    )


def rug(palette: dict[str, str]) -> str:
    """Woven rug that gives the chase animation a clear stage."""
    fringe = "".join(
        f'<path d="M{x} 82 v10" stroke="{palette["rug_trim"]}" stroke-width="3" '
        f'stroke-linecap="round"/>'
        for x in range(30, 573, 24)
    )
    weave = "".join(
        f'<path d="M60 {y} Q150 {y - 12} 240 {y} T420 {y} T540 {y}" '
        f'stroke="{palette["rug_pattern"]}" stroke-width="3" fill="none" opacity="0.72"/>'
        for y in (34, 54, 74)
    )
    diamonds = "".join(
        f'<path d="M{x} 46 l8 9 -8 9 -8 -9 Z" fill="{palette["rug_trim"]}" opacity="0.14"/>'
        for x in range(248, 540, 44)
    )
    return g(
        f'<ellipse cx="300" cy="78" rx="324" ry="76" fill="{palette["shadow"]}" opacity="0.22"/>'
        f'<rect x="0" y="0" width="600" height="110" rx="55" fill="url(#rug-gradient)" '
        f'filter="url(#soft-shadow)"/>'
        f'<rect x="11" y="10" width="578" height="90" rx="45" fill="none" '
        f'stroke="{palette["rug_trim"]}" stroke-width="3.5" opacity="0.9"/>'
        f'<rect x="18" y="17" width="564" height="76" rx="38" fill="none" '
        f'stroke="{palette["rug_trim"]}" stroke-width="1" opacity="0.32"/>'
        f'<path d="M300 11 V99" stroke="{palette["rug_trim"]}" stroke-width="2" '
        f'opacity="0.3" stroke-dasharray="4 8"/>'
        f"{weave}{diamonds}{fringe}"
    )


def activity_stage(palette: dict[str, str]) -> str:
    """Status badge integrated into the upper-left corner of the activity rug."""
    pulse = (
        '<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>'
    )
    return g(
        f'<rect x="24" y="14" width="194" height="34" rx="17" fill="{palette["chalk_board"]}" '
        f'stroke="{palette["rug_trim"]}" stroke-width="2" filter="url(#small-shadow)"/>'
        f'<circle cx="48" cy="31" r="8" fill="#ef6b66" opacity="0.28">{pulse}</circle>'
        f'<circle cx="48" cy="31" r="5" fill="#ef6b66"/>'
        f'<text x="133" y="37" text-anchor="middle" '
        f'font-family="Arial, Helvetica, sans-serif" font-size="16" font-weight="700" '
        f'letter-spacing="1.5" fill="{palette["chalk_text"]}">'
        f"LIVE ACTIVITY</text>"
    )


def counter_badge(palette: dict[str, str]) -> str:
    """Round coffee-cup emblem for the otherwise blank counter front."""
    cup = (
        f'<path d="M-15 -7 H13 V10 Q13 19 4 19 H-6 Q-15 19 -15 10 Z" '
        f'fill="{palette["sign_text"]}"/>'
        f'<path d="M13 -2 H19 Q27 -2 27 6 Q27 14 18 14 H13" fill="none" '
        f'stroke="{palette["sign_text"]}" stroke-width="5"/>'
        f'<path d="M-8 -14 C-14 -22 -2 -24 -7 -32 M3 -14 C-3 -22 9 -24 4 -32" '
        f'fill="none" stroke="{palette["rug_trim"]}" stroke-width="3" '
        f'stroke-linecap="round"/>'
    )
    return g(
        f'<circle cx="0" cy="0" r="44" fill="{palette["counter_panel"]}" '
        f'stroke="{palette["counter_top"]}" stroke-width="5"/>'
        f'<circle cx="0" cy="0" r="35" fill="none" stroke="{palette["rug_trim"]}" '
        f'stroke-width="2" stroke-dasharray="3 5" opacity="0.78"/>'
        f"{cup}"
    )


def espresso_machine(palette: dict[str, str]) -> str:
    """Compact retro teal & chrome café espresso machine. Origin: counter-top bottom-left."""
    return g(
        # Soft base shadow
        f'<rect x="2" y="-4" width="106" height="6" rx="2" fill="{palette["shadow"]}" '
        f'opacity="0.28"/>'
        # Drip tray & chrome grate
        '<rect x="0" y="-12" width="108" height="12" rx="3" fill="#b9c3cb"/>'
        '<rect x="8" y="-10" width="92" height="4" rx="1" fill="#4f5a64"/>'
        # Main enamel housing
        '<rect x="4" y="-66" width="100" height="54" rx="6" fill="#1d5f78"/>'
        '<rect x="4" y="-66" width="100" height="14" rx="5" fill="#2c7a96"/>'
        # Chrome top cup-warmer rail & stacked demitasse cup
        '<path d="M10 -66 V-74 H98 V-66" fill="none" stroke="#d9e1e8" stroke-width="2.5"/>'
        '<rect x="18" y="-79" width="16" height="13" rx="2" fill="#f7f1e3"/>'
        '<rect x="38" y="-79" width="16" height="13" rx="2" fill="#efe4ce"/>'
        # Grouphead & portafilter
        '<rect x="30" y="-44" width="38" height="10" rx="2" fill="#cfd8df"/>'
        '<rect x="36" y="-34" width="26" height="8" rx="2" fill="#3a4046"/>'
        '<path d="M62 -30 H88" stroke="#2a2e33" stroke-width="5" stroke-linecap="round"/>'
        # Espresso cup under spout
        '<rect x="41" y="-23" width="16" height="11" rx="2" fill="#f7f1e3"/>'
        # Pressure gauge & brass dial
        '<circle cx="84" cy="-48" r="9" fill="#f7f1e3" stroke="#d9a543" stroke-width="2"/>'
        '<path d="M84 -48 L89 -52" stroke="#c75450" stroke-width="1.8" stroke-linecap="round"/>'
        '<circle cx="84" cy="-48" r="1.5" fill="#2a2e33"/>'
        # Steam wand
        '<path d="M16 -44 Q12 -32 18 -20" stroke="#d9e1e8" stroke-width="2.5" '
        'fill="none" stroke-linecap="round"/>'
    )


def bookshelf(languages: list[tuple[str, float]], palette: dict[str, str]) -> str:
    """Book spines sized by language share. Origin: shelf-board top-left."""
    spine_colors = ["#c5524d", "#487c52", "#43779c", "#c99b3e", "#825b99"]
    total_width = 176.0
    x = 8.0
    spines = []
    for i, (lang, share) in enumerate(languages[:5]):
        w = max(22.0, total_width * share)
        h = 72 - (i % 3) * 6
        color = spine_colors[i % len(spine_colors)]
        cx = x + w / 2
        cy = -h / 2
        spines.append(
            f'<g class="spine">'
            f'<rect x="{x:.1f}" y="{-h}" width="{w:.1f}" height="{h}" fill="{color}" rx="2.5"/>'
            # 3D right-edge shade & decorative gold spine bands
            f'<rect x="{x + w - 3:.1f}" y="{-h}" width="3" height="{h}" '
            f'fill="#1c1410" opacity="0.2" rx="1"/>'
            f'<path d="M{x + 2:.1f} {-h + 8} H{x + w - 2:.1f} '
            f'M{x + 2:.1f} {-9} H{x + w - 2:.1f}" '
            f'stroke="#f6e6c4" stroke-width="1.3" opacity="0.45"/>'
            f'<text x="{cx:.1f}" y="{cy + 3.5:.1f}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="10.5" font-weight="600" fill="#fbf2de" '
            f'transform="rotate(-90 {cx:.1f} {cy:.1f})">{html.escape(lang)}</text></g>'
        )
        x += w + 4
    board = (
        f'<rect x="0" y="0" width="{x + 4:.1f}" height="4" fill="{palette["shelf_top"]}"/>'
        f'<rect x="0" y="4" width="{x + 4:.1f}" height="9" fill="{palette["shelf"]}"/>'
        f'<rect x="8" y="13" width="10" height="22" rx="1" fill="{palette["shelf_bracket"]}"/>'
        f'<rect x="{x - 14:.1f}" y="13" width="10" height="22" rx="1" '
        f'fill="{palette["shelf_bracket"]}"/>'
    )
    return g("".join(spines) + board)


def wall_clock(hour: int, minute: int, palette: dict[str, str]) -> str:
    hour_angle = (hour % 12 + minute / 60) * 30
    minute_angle = minute * 6
    hx = 13.5 * math.sin(math.radians(hour_angle))
    hy = -13.5 * math.cos(math.radians(hour_angle))
    mx = 19.5 * math.sin(math.radians(minute_angle))
    my = -19.5 * math.cos(math.radians(minute_angle))
    ticks = "".join(
        f'<path d="M{21.5 * math.sin(math.radians(i * 30)):.1f} '
        f"{-21.5 * math.cos(math.radians(i * 30)):.1f} "
        f"L{(18.2 if i % 3 == 0 else 19.8) * math.sin(math.radians(i * 30)):.1f} "
        f'{-(18.2 if i % 3 == 0 else 19.8) * math.cos(math.radians(i * 30)):.1f}" '
        f'stroke="{LINE}" stroke-width="{1.8 if i % 3 == 0 else 1.0}" '
        f'stroke-linecap="round" opacity="0.65"/>'
        for i in range(12)
    )
    return g(
        f'<circle cx="0" cy="0" r="30" fill="{palette["window_frame"]}" '
        f'filter="url(#small-shadow)"/>'
        f'<circle cx="0" cy="0" r="26.5" fill="{palette["sign_text"]}" '
        f'stroke="{palette["rug_trim"]}" stroke-width="2"/>'
        f"{ticks}"
        f'<path d="M0 0 L{hx:.1f} {hy:.1f}" stroke="{LINE}" stroke-width="3" '
        f'stroke-linecap="round"/>'
        f'<path d="M0 0 L{mx:.1f} {my:.1f}" stroke="{LINE}" stroke-width="2" '
        f'stroke-linecap="round"/>'
        f'<circle cx="0" cy="0" r="3" fill="{palette["rug_trim"]}" '
        f'stroke="{LINE}" stroke-width="1"/>'
    )


def window(palette: dict[str, str]) -> str:
    """300x280 window. Origin: top-left of frame. Day shows clouds; night shows
    stars, crescent moon, and flickering city windows."""
    sky = (
        f'<defs><linearGradient id="win-sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{palette["sky_top"]}"/>'
        f'<stop offset="1" stop-color="{palette["sky_bottom"]}"/>'
        f"</linearGradient>"
        f'<clipPath id="win-pane"><rect x="14" y="14" width="272" height="252"/></clipPath>'
        f"</defs>"
        f'<rect x="14" y="14" width="272" height="252" fill="url(#win-sky)"/>'
    )
    clouds = (
        f'<g opacity="{palette["cloud_opacity"]}">'
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="-80 0;300 0" dur="34s" repeatCount="indefinite"/>'
        f'<ellipse cx="60" cy="60" rx="34" ry="11" fill="#ffffff" opacity="0.92"/>'
        f'<ellipse cx="82" cy="52" rx="22" ry="10" fill="#ffffff" opacity="0.96"/>'
        f'<ellipse cx="44" cy="56" rx="16" ry="8" fill="#ffffff" opacity="0.88"/></g>'
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="320 0;-100 0" dur="52s" repeatCount="indefinite"/>'
        f'<ellipse cx="40" cy="108" rx="30" ry="10" fill="#f5f2ea" opacity="0.85"/>'
        f'<ellipse cx="58" cy="103" rx="18" ry="8" fill="#ffffff" opacity="0.85"/></g></g>'
    )
    stars = (
        f'<g opacity="{palette["stars_opacity"]}">'
        + "".join(
            f'<circle cx="{28 + (i * 47) % 244}" cy="{26 + (i * 31) % 104}" '
            f'r="{1.1 + (i % 3) * 0.45:.1f}" fill="#e6eeff">'
            f'<animate attributeName="opacity" values="0.25;1;0.25" '
            f'dur="{2.4 + (i % 4) * 0.9:.1f}s" begin="{-(i % 5) * 0.7:.4f}s" '
            f'repeatCount="indefinite"/></circle>'
            for i in range(18)
        )
        # Glowing crescent moon
        + f'</g><g opacity="{palette["moon_opacity"]}">'
        f'<circle cx="238" cy="60" r="34" fill="#ffe8b0" opacity="0.14"/>'
        f'<circle cx="238" cy="60" r="22" fill="#f7ebcc"/>'
        f'<circle cx="247" cy="54" r="19" fill="{palette["sky_top"]}"/>'
        f"</g>"
    )
    city = (
        f"<g>"
        # Distant skyline layer for depth
        f'<rect x="14" y="198" width="44" height="68" fill="{palette["city_far"]}"/>'
        f'<rect x="74" y="176" width="38" height="90" fill="{palette["city_far"]}"/>'
        f'<rect x="136" y="186" width="42" height="80" fill="{palette["city_far"]}"/>'
        f'<rect x="206" y="182" width="46" height="84" fill="{palette["city_far"]}"/>'
        # Foreground skyline
        f'<rect x="30" y="188" width="50" height="78" fill="{palette["city"]}"/>'
        f'<rect x="98" y="164" width="42" height="102" fill="{palette["city"]}"/>'
        f'<path d="M119 152 V164" stroke="{palette["city"]}" stroke-width="2.5"/>'
        f'<rect x="160" y="196" width="58" height="70" fill="{palette["city"]}"/>'
        f'<rect x="234" y="174" width="44" height="92" fill="{palette["city"]}"/>'
        + "".join(
            f'<rect x="{38 + (i * 49) % 222}" y="{186 + (i * 21) % 64}" width="8" height="9" '
            f'rx="1" fill="{palette["city_window"]}">'
            f'<animate attributeName="opacity" values="1;1;0.2;1" keyTimes="0;0.7;0.75;0.8" '
            f'calcMode="discrete" dur="{5 + i}s" repeatCount="indefinite"/></rect>'
            for i in range(8)
        )
        + "</g>"
    )
    sheen = (
        '<path d="M14 96 L96 14 H126 L14 126 Z M14 152 L152 14 H166 L14 166 Z" '
        'fill="#ffffff" opacity="0.1"/>'
    )
    frame = (
        f'<rect x="0" y="0" width="300" height="280" rx="4" fill="none" '
        f'stroke="{palette["window_frame"]}" stroke-width="14"/>'
        f'<rect x="145" y="14" width="10" height="252" fill="{palette["window_frame"]}"/>'
        f'<rect x="14" y="132" width="272" height="10" fill="{palette["window_frame"]}"/>'
        # Warm wooden sill beneath the window
        f'<rect x="-12" y="274" width="324" height="14" rx="4" fill="{palette["shelf_top"]}" '
        f'stroke="{palette["window_frame"]}" stroke-width="2" filter="url(#small-shadow)"/>'
    )
    clipped = f'<g clip-path="url(#win-pane)">{clouds}{stars}{city}{sheen}</g>'
    return g(sky + clipped + frame)


def plant(swing_phase: float = 0.0) -> str:
    leaf_colors = ["#3f6b3d", "#4f834c", "#5d9658", "#4f834c", "#3f6b3d"]
    leaves = "".join(
        f'<ellipse cx="{[-18, -10, 0, 10, 18][i]}" cy="{[-40, -52, -58, -52, -40][i]}" '
        f'rx="6.5" ry="16" fill="{leaf_colors[i]}" '
        f'transform="rotate({[-36, -16, 0, 16, 36][i]} {[-18, -10, 0, 10, 18][i]} '
        f'{[-40, -52, -58, -52, -40][i]})"/>'
        for i in range(5)
    )
    sway = (
        f'<animateTransform attributeName="transform" type="rotate" '
        f'values="0 0 -26;2.5 0 -26;0 0 -26;-2 0 -26;0 0 -26" dur="7s" '
        f'begin="{-swing_phase * 7:.4f}s" repeatCount="indefinite"/>'
    )
    pot = (
        '<path d="M-15 0 L15 0 L20 -26 L-20 -26 Z" fill="#b85d40"/>'
        '<rect x="-22" y="-30" width="44" height="6.5" rx="2.5" fill="#cb6b4c"/>'
        '<path d="M-17 -23.5 H17" stroke="#8c422b" stroke-width="1.4" opacity="0.5"/>'
    )
    return g(f"<g>{sway}{leaves}</g>" + pot)


def lamp(palette: dict[str, str]) -> str:
    """Pendant lamp with soft warm light cone. Origin: ceiling attachment point."""
    return g(
        f'<g opacity="{palette["lamp_glow_opacity"]}">'
        f'<path d="M-26 92 L26 92 L106 390 L-106 390 Z" fill="url(#lamp-beam)"/>'
        f'<circle cx="0" cy="108" r="76" fill="url(#lamp-halo)"/>'
        f"</g>"
        f'<path d="M0 0 V56" stroke="#473626" stroke-width="3"/>'
        f'<rect x="-6" y="50" width="12" height="9" rx="2" fill="{palette["rug_trim"]}"/>'
        f'<path d="M-28 92 Q-20 62 -12 58 H12 Q20 62 28 92 Z" '
        f'fill="{palette["lamp_shade"]}" filter="url(#small-shadow)"/>'
        f'<path d="M-28 92 H28" stroke="{palette["rug_trim"]}" stroke-width="2.5" '
        f'stroke-linecap="round"/>'
        f'<circle cx="0" cy="95" r="7.5" fill="#ffe4b5"/>'
        f'<circle cx="0" cy="95" r="4" fill="#fffaf0"/>'
    )


def steam() -> str:
    puffs = "".join(
        f'<circle cx="{i * 3 - 3}" cy="0" r="{4 + i}" fill="#f5f2ea" opacity="0">'
        f'<animate attributeName="opacity" values="0;0.5;0" dur="3.2s" begin="{i * 1.05:.4f}s" '
        f'repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 0;{4 - i * 4} -34" dur="3.2s" begin="{i * 1.05:.4f}s" '
        f'repeatCount="indefinite"/></circle>'
        for i in range(3)
    )
    return g(puffs)


def dust_motes(palette: dict[str, str]) -> str:
    """Floating dust in the window sunbeam (day only via beam_opacity)."""
    motes = "".join(
        f'<circle cx="{(i * 37) % 180}" cy="{(i * 53) % 240}" r="1.7" fill="#fffaf0">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 0;{8 - (i % 3) * 6} {18 + (i % 4) * 8};0 0" dur="{9 + i}s" '
        f'repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.2;0.85;0.2" dur="{7 + i}s" '
        f'repeatCount="indefinite"/></circle>'
        for i in range(8)
    )
    beam = (
        f'<path d="M0 0 L105 0 L285 480 L95 480 Z" fill="url(#sunbeam-grad)" '
        f'opacity="{palette["beam_opacity"]}"/>'
    )
    return g(beam + f'<g opacity="{palette["beam_opacity"]}">{motes}</g>')


def fireflies(palette: dict[str, str]) -> str:
    flies = "".join(
        f"<g>"
        f'<circle cx="{30 + i * 60}" cy="{20 + i * 30}" r="7" fill="#ffe9a0" opacity="0.25"/>'
        f'<circle cx="{30 + i * 60}" cy="{20 + i * 30}" r="2.4" fill="#fff4c4"/>'
        f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;0.15;0.4;1" '
        f'dur="{3.4 + i * 1.3:.1f}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 0;{14 - i * 10} {-12 + i * 8};0 0" dur="{8 + i * 2}s" '
        f'repeatCount="indefinite"/></g>'
        for i in range(2)
    )
    return g(f'<g opacity="{palette["firefly_opacity"]}">{flies}</g>')


def yarn_ball(commit_hash: str, chase: Chase, palette: dict[str, str]) -> str:
    """Ball carrying commit metadata, moving along the chase path.

    The path is absolute, so this group is NOT translated by the renderer.
    """
    motion = (
        f'<animateMotion dur="{chase.dur_s}s" repeatCount="indefinite" path="{chase.ball_path}"/>'
    )
    roll = (
        f'<animateTransform attributeName="transform" type="rotate" additive="sum" '
        f'values="0;720;0" keyTimes="0;0.5;1" dur="{chase.dur_s}s" repeatCount="indefinite"/>'
    )
    squash = (
        f'<animateTransform attributeName="transform" type="scale" additive="sum" '
        f'values="1 1;1 1;0.82 1.14;1 1;1 1;0.82 1.14;1 1" '
        f'keyTimes="0;0.485;0.5;0.515;0.985;0.997;1" dur="{chase.dur_s}s" '
        f'repeatCount="indefinite"/>'
    )
    strands = "".join(
        f'<path d="M -10 {3 - i * 5} A 10 10 0 0 1 10 {-3 + i * 4}" stroke="#d4537e" '
        f'stroke-width="2" fill="none"/>'
        for i in range(3)
    )
    ball = (
        f'<g data-commit="{html.escape(commit_hash)}">{motion}'
        f"<g>{roll}{squash}"
        f'<circle cx="0" cy="0" r="13" fill="#ed93b1" stroke="#c84c76" stroke-width="1.2"/>'
        f"{strands}</g>"
        f"</g>"
    )
    return ball


def octocat_portrait(palette: dict[str, str]) -> str:
    """Small framed octocat silhouette. Origin: frame top-left."""
    return g(
        f'<rect x="0" y="0" width="64" height="74" rx="4" fill="{palette["shelf"]}" '
        f'stroke="{palette["rug_trim"]}" stroke-width="1.5" filter="url(#small-shadow)"/>'
        f'<rect x="6" y="6" width="52" height="62" rx="2" fill="{palette["sign_text"]}"/>'
        f'<g fill="{LINE}">'
        f'<circle cx="32" cy="30" r="13"/>'
        f'<ellipse cx="22" cy="21" rx="5" ry="6"/>'
        f'<ellipse cx="42" cy="21" rx="5" ry="6"/>'
        f'<path d="M16 44 Q14 54 20 56 M24 46 Q23 56 28 58 M32 46 V58'
        f' M40 46 Q41 56 36 58 M48 44 Q50 54 44 56"'
        f' stroke="{LINE}" stroke-width="4" fill="none" stroke-linecap="round"/>'
        f"</g>"
        f'<circle cx="27" cy="29" r="3" fill="{palette["sign_text"]}"/>'
        f'<circle cx="37" cy="29" r="3" fill="{palette["sign_text"]}"/>'
    )


def cat_chase(coat: Coat, chase: Chase, eye_glow_opacity: str, scale: float = 1.0) -> str:
    """Running kitten that follows the chase path and flips at the turn.

    Built as two opposite-facing bodies whose opacity swaps discretely at the
    path's turn keyTimes. Absolute path: renderer must not translate this.
    """

    def running_body(direction: int) -> str:
        stride = (
            '<animateTransform attributeName="transform" type="rotate" '
            'values="-6 0 -16;6 0 -16;-6 0 -16" dur="0.4s" repeatCount="indefinite"/>'
        )
        return g(
            f"<g>{stride}"
            f'<ellipse cx="0" cy="0" rx="31" ry="5" fill="{LINE}" opacity="0.2"/>'
            f'<path d="M{-22 * direction} -16 Q{-38 * direction} -22 {-34 * direction} -40" '
            f'stroke="{coat.body}" stroke-width="7.5" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-16" rx="26" ry="15" fill="{coat.body}"/>'
            f"{_pattern_overlay(coat, 0, -16, 26, 15)}"
            f'<ellipse cx="{-8 * direction}" cy="-2" rx="5" ry="8" fill="{coat.shade}"/>'
            f'<ellipse cx="{14 * direction}" cy="-2" rx="5" ry="8" fill="{coat.shade}"/>'
            f'<circle cx="{26 * direction}" cy="-22" r="14" fill="{coat.body}"/>'
            f"{_ear(15 * direction - (10 if direction < 0 else 0), -32, 10, coat.body, 0.4)}"
            f"{_ear(29 * direction - (10 if direction < 0 else 0), -33, 10, coat.body, 0.6)}"
            f'<circle cx="{30 * direction}" cy="-23" r="3.8" fill="{coat.eye}" '
            f'opacity="{eye_glow_opacity}"/>'
            f'<circle cx="{30 * direction}" cy="-23" r="2.6" fill="{coat.eye}"/>'
            f'<circle cx="{30 * direction}" cy="-23" r="1.8" fill="{LINE}"/>'
            f'<circle cx="{29.2 * direction}" cy="-23.8" r="0.8" fill="#ffffff"/>'
            f'<circle cx="{36 * direction}" cy="-18" r="1.9" fill="{NOSE}"/>'
            f"</g>"
        )

    flip_right = (
        f'<animate attributeName="opacity" values="1;1;0;0" '
        f'keyTimes="{chase.flip_key_times}" calcMode="discrete" dur="{chase.dur_s}s" '
        f'begin="{chase.kitten_begin_s:.4f}s" repeatCount="indefinite"/>'
    )
    flip_left = (
        f'<animate attributeName="opacity" values="0;0;1;1" '
        f'keyTimes="{chase.flip_key_times}" calcMode="discrete" dur="{chase.dur_s}s" '
        f'begin="{chase.kitten_begin_s:.4f}s" repeatCount="indefinite"/>'
    )
    motion = (
        f'<animateMotion dur="{chase.dur_s}s" begin="{chase.kitten_begin_s:.4f}s" '
        f'repeatCount="indefinite" path="{chase.kitten_path}"/>'
    )
    return (
        f"<g>{motion}"
        f'<g opacity="1">{flip_right}{g(running_body(1), transform=f"scale({scale:.3f})")}</g>'
        f'<g opacity="0">{flip_left}{g(running_body(-1), transform=f"scale({scale:.3f})")}</g>'
        f"</g>"
    )
