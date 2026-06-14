from __future__ import annotations

import gzip
import os
import struct
try:
    import winreg
except ImportError:
    winreg = None

from .models import AreaResult, CollectableReport

DEAD_ISLAND_APPID = "383150"

MAPS = [
    ("Ilha Resort (Act 1)",  1,  25),
    ("Estacionamento",      26,  30),
    ("Cidade (Act 2)",      31,  45),
    ("Esgotos",             46,  48),
    ("Prefeitura",          49,  52),
    ("Mercado",             53,  54),
    ("Delegacia",           55,  57),
    ("Predio Comercial",    58,  60),
    ("Montanhas (Act 3a)",  61,  73),
    ("Lab/Rio (Act 3b)",    74,  85),
    ("Prisao (Act 4)",      86, 100),
]


def find_steam_path() -> str | None:
    if winreg is None:
        return None
    locations = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam",            "InstallPath"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
        (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Valve\Steam",            "SteamPath"),
    ]
    for hive, subkey, value in locations:
        try:
            with winreg.OpenKey(hive, subkey) as key:
                path, _ = winreg.QueryValueEx(key, value)
                if os.path.isdir(path):
                    return path
        except OSError:
            continue
    return None


def find_save_path(steam_path: str) -> str | None:
    userdata = os.path.join(steam_path, "userdata")
    if not os.path.isdir(userdata):
        return None
    for user_id in os.listdir(userdata):
        candidate = os.path.join(
            userdata, user_id, DEAD_ISLAND_APPID,
            "remote", "out", "save", "save_0.sav"
        )
        if os.path.exists(candidate):
            return candidate
    return None


def load_save(path: str) -> bytes:
    with open(path, "rb") as f:
        data = f.read()
    return gzip.decompress(data)


def _find_table(data: bytes) -> int | None:
    marker = b"\x09\x00\x00\x00"
    candidates = []
    i = 0x1000
    while i < min(0x2000, len(data) - 4):
        if data[i:i+4] == marker:
            candidates.append(i)
        i += 1

    for pos in candidates:
        table_start = pos + 4
        ok = True
        for j in range(5):
            v = struct.unpack_from("<I", data, table_start + j * 4)[0]
            if v > 10000:
                ok = False
                break
        if ok:
            return table_start
    return None


def _read_table(data: bytes, table_start: int) -> list[int]:
    collected = []
    off = table_start
    while off + 4 <= len(data):
        b0, b1 = data[off], data[off + 1]
        if 0x61 <= b0 <= 0x7A and 0x61 <= b1 <= 0x7A:
            break
        val = struct.unpack_from("<I", data, off)[0]
        if val == 0:
            break
        collected.append(val)
        off += 4
    return collected


def parse_save(data: bytes) -> CollectableReport:
    table_start = _find_table(data)
    if table_start is None:
        raise ValueError("Tabela de coletáveis não encontrada no save.")

    all_ids = _read_table(data, table_start)

    collected = sorted(v - 21 for v in all_ids if 22 <= v <= 121)
    collected_set = set(collected)
    missing = [n for n in range(1, 101) if n not in collected_set]

    areas = []
    for name, lo, hi in MAPS:
        area_collected = [n for n in collected if lo <= n <= hi]
        area_missing   = [n for n in missing   if lo <= n <= hi]
        areas.append(AreaResult(
            name=name,
            total=hi - lo + 1,
            collected=area_collected,
            missing=area_missing,
        ))

    return CollectableReport(collected=collected, missing=missing, areas=areas)
