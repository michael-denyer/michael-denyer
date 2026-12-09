"""Cat coat assignment and day/night scene palettes."""

import hashlib

from pydantic import BaseModel


class Coat(BaseModel, frozen=True):
    pattern: str
    body: str
    shade: str
    chest: str
    eye: str


_COATS = [
    Coat(pattern="ginger", body="#e8944a", shade="#c26e2d", chest="#f9e3c6", eye="#3f8245"),
    Coat(pattern="tuxedo", body="#363945", shade="#22242d", chest="#f4efe4", eye="#d6a844"),
    Coat(pattern="solid", body="#8d93a8", shade="#6d7388", chest="#d0d4e0", eye="#4682a8"),
    Coat(pattern="tabby", body="#bf9163", shade="#94683e", chest="#efe0c6", eye="#3f8245"),
    Coat(pattern="calico", body="#f5efe3", shade="#d9cfbc", chest="#fbf8f0", eye="#d6a844"),
    Coat(pattern="socks", body="#5e4b40", shade="#44352c", chest="#efe0c6", eye="#4682a8"),
]
_EYES = ["#3f8245", "#d6a844", "#4682a8", "#9464ad"]


def _digest(name: str, salt: bytes = b"") -> int:
    return int.from_bytes(
        hashlib.sha1(name.encode() + salt, usedforsecurity=False).digest()[:4], "big"
    )


def coat_for(name: str) -> Coat:
    base = _COATS[_digest(name) % len(_COATS)]
    return base.model_copy(update={"eye": _EYES[_digest(name, b"eye") % len(_EYES)]})


def coats_for(names: list[str]) -> list[Coat]:
    """Assign distinct deterministic coats across one visible cafe scene."""
    used_indices: set[int] = set()
    coats: list[Coat] = []
    for name in names:
        preferred = _digest(name) % len(_COATS)
        index = preferred
        for offset in range(len(_COATS)):
            candidate = (preferred + offset) % len(_COATS)
            if candidate not in used_indices:
                index = candidate
                break
        used_indices.add(index)
        base = _COATS[index]
        coats.append(base.model_copy(update={"eye": _EYES[_digest(name, b"eye") % len(_EYES)]}))
    return coats


DAY = {
    "wall": "#f6e5c6",
    "wall_low": "#e4c496",
    "wainscot": "#cf9e65",
    "wainscot_trim": "#96673b",
    "floor": "#8d5533",
    "plank": "#65361d",
    "window_frame": "#4f301c",
    "sky_top": "#5ca3d4",
    "sky_bottom": "#c9ecf8",
    "city": "#476a86",
    "city_far": "#688ca7",
    "city_window": "#f7d774",
    "shelf": "#714328",
    "shelf_top": "#8c5736",
    "shelf_bracket": "#492b1a",
    "sign_board": "#6b3f26",
    "sign_trim": "#e2aa43",
    "sign_text": "#fff6de",
    "chalk_board": "#143542",
    "chalk_text": "#fff3d4",
    "counter": "#5c3622",
    "counter_top": "#875130",
    "counter_panel": "#3f2416",
    "door": "#714328",
    "door_glass": "#bfe0f4",
    "rug": "#15556e",
    "rug_trim": "#f0b94a",
    "rug_pattern": "#0d3a4d",
    "shadow": "#2b170d",
    "shadow_opacity": "0.2",
    "bowl": "#d64d4d",
    "bowl_inner": "#9e2a36",
    "kibble": "#dda14e",
    "lamp_shade": "#d4504a",
    "lamp_glow_opacity": "0",
    "bulb_halo_opacity": "0.14",
    "beam_opacity": "0.24",
    "stars_opacity": "0",
    "moon_opacity": "0",
    "cloud_opacity": "0.92",
    "eye_glow_opacity": "0",
    "firefly_opacity": "0",
    "text": "#3d2417",
    "room_dim_opacity": "0",
}

NIGHT = {
    **DAY,
    "wall": "#8e755a",
    "wall_low": "#6e553e",
    "wainscot": "#624730",
    "wainscot_trim": "#412d1d",
    "floor": "#4c2b1a",
    "plank": "#311a0f",
    "window_frame": "#2f1e14",
    "shelf": "#52311d",
    "shelf_top": "#6b4128",
    "shelf_bracket": "#331e12",
    "sign_board": "#4a2c1b",
    "sign_trim": "#dfa742",
    "sign_text": "#fff1d1",
    "chalk_board": "#0e2834",
    "chalk_text": "#fff1d1",
    "counter": "#422518",
    "counter_top": "#683c24",
    "counter_panel": "#2b1810",
    "door": "#4c2d1c",
    "door_glass": "#1c2d4d",
    "rug": "#0f4257",
    "rug_trim": "#e7ad42",
    "rug_pattern": "#082938",
    "shadow_opacity": "0.36",
    "sky_top": "#101a33",
    "sky_bottom": "#26395e",
    "city": "#141f38",
    "city_far": "#1f2e4f",
    "city_window": "#ffdf99",
    "lamp_shade": "#b8433e",
    "lamp_glow_opacity": "0.85",
    "bulb_halo_opacity": "0.6",
    "beam_opacity": "0",
    "stars_opacity": "1",
    "moon_opacity": "1",
    "cloud_opacity": "0",
    "eye_glow_opacity": "0.6",
    "firefly_opacity": "1",
    "text": "#fff0d1",
    "room_dim_opacity": "0.1",
}
