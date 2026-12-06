#!/usr/bin/env python3
"""Generate the ATM10 quest-description server hook from your own ATM10 server files.

The hook rewrites only `quest_desc` and `quest_subtitle` entries of the English quest
language files into vanilla translation-key components:

    {"translate": "atm10q.<entry key>[.<line index>]", "fallback": "<original English>"}

Players without the resource pack (or with it turned off) keep seeing the original
English text through `fallback`. Players with the resource pack see Japanese.

This script reads the quest text from YOUR installation, so the original quest text
does not have to be redistributed.

Usage:
    python make_server_hook.py <ATM10 server root> [--pack <resource pack zip>] [--out <dir>] [--apply]

Only lines that the resource pack translates are rewritten (the pack's key list decides),
so the generated hook always matches the pack you give it. Requires Python 3.9+.

Input (first one found):
    <root>/config/ftbquests/quests/lang/en_us/**/*.snbt          (pack as shipped)
    <root>/config/ftbquests/quests/lang/en_us/**/*.snbt_merged   (after FTB Quests Lang Splitter merged them)

Output:
    <out>/config/ftbquests/quests/lang/en_us/**/*.snbt  (default <out> = ./atm10-questdesc-hook)

With --apply the generated files are written straight into <root>/config/... instead.
FTB Quests Lang Splitter (bundled with ATM10) merges them into lang/en_us.snbt on the
next server start or `/ftbquests reload`. Back up config/ftbquests first.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

PREFIX = "atm10q."
PACK_LANG = "assets/atm10_quests/lang/en_us.json"
DEFAULT_PACK = "ATM10-8.6-QuestDesc-ja_jp-ResourcePack.zip"
LANG_REL = Path("config/ftbquests/quests/lang/en_us")
ENTRY = re.compile(r"^\t([^\s:]+): (.*)$")
COLOR = re.compile(r"&([0-9a-fk-orA-FK-OR])")
HEX_COLOR = re.compile(r"&#([0-9A-Fa-f]{6})")
# Vanilla legacy colours; JSON text with section-sign codes cannot carry &#RRGGBB.
LEGACY = {"0": 0x000000, "1": 0x0000AA, "2": 0x00AA00, "3": 0x00AAAA, "4": 0xAA0000, "5": 0xAA00AA,
          "6": 0xFFAA00, "7": 0xAAAAAA, "8": 0x555555, "9": 0x5555FF, "a": 0x55FF55, "b": 0x55FFFF,
          "c": 0xFF5555, "d": 0xFF55FF, "e": 0xFFFF55, "f": 0xFFFFFF}
# Observed hex -> legacy code choices of the published 8.6 hook (keeps output identical).
HEX_TABLE = {
    "2278F2": "9", "27AEB9": "3", "27CFF5": "b", "3127F5": "9", "3187C4": "3", "33CC3A": "a",
    "36472A": "8", "3946E3": "9", "39EDA5": "a", "3ABEC7": "3", "3CC1FA": "b", "40B36A": "3",
    "43DEC2": "b", "43E898": "a", "4467DB": "9", "4497DB": "3", "44D1DB": "b", "44DB9C": "3",
    "45BF56": "a", "467FDB": "9", "46CAF2": "b", "46DBBB": "b", "494D43": "8", "49C472": "a",
    "4C4BDE": "9", "4CBBD9": "3", "4CE688": "a", "4D7DFF": "9", "4DB85E": "a", "4FB373": "3",
    "519BC9": "3", "53E67B": "a", "53EDAA": "a", "5599ED": "9", "55EDA4": "a", "562FD6": "9",
    "56E3DF": "b", "57BFF7": "b", "5919B6": "5", "5B75D4": "9", "5C5C5C": "8", "5CD1CF": "b",
    "5D76C2": "9", "5EC7E6": "b", "5ED2E6": "b", "5EDEE0": "b", "6363DB": "9", "65C2A6": "7",
    "6784EB": "9", "696464": "8", "696E60": "8", "69C9B6": "7", "69C9C7": "7", "6AADD9": "7",
    "6ACDE6": "b", "6DC0F7": "b", "6E2D6E": "8", "6E6D6D": "8", "6EBAF5": "b", "6EDDFF": "b",
    "6F93C7": "7", "71EBB4": "b", "723CFA": "9", "74C3DB": "7", "76759E": "7", "787777": "8",
    "78ADC2": "7", "7A7A7A": "8", "7DD2E3": "b", "816DF7": "9", "827AFF": "9", "83729E": "7",
    "8762DE": "9", "8A5C1E": "8", "8B4513": "8", "8C47C9": "9", "8DF0EE": "b", "8F49C4": "9",
    "8FA4B5": "7", "8FD5E3": "b", "90F0E7": "b", "918686": "7", "919191": "7", "92CCF0": "b",
    "9332D9": "9", "944A12": "8", "94C0E3": "7", "94E3A2": "7", "954BDE": "9", "9683F7": "9",
    "986FC7": "7", "994ABA": "5", "9955ED": "9", "99F0F0": "b", "9AD5ED": "b", "9C51DB": "9",
    "9C6C35": "8", "A0DE45": "a", "A140A1": "5", "A1A1A1": "7", "A3D2F0": "b", "A57DE3": "7",
    "A5CAD9": "7", "A839ED": "9", "AAA0BA": "7", "AABBFA": "7", "AC59EB": "d", "AD3497": "5",
    "ADDBDB": "7", "ADF0EE": "f", "AF22BF": "5", "B37DE3": "7", "B4D95D": "e", "B53A3A": "c",
    "B5E7F7": "f", "B8ED55": "e", "BB95CF": "7", "BEC9A3": "7", "C09EDE": "7", "C1DB46": "e",
    "C2C78B": "7", "C2C969": "7", "C356C4": "d", "C452C4": "d", "C4C241": "6", "C4C362": "7",
    "CDCF95": "7", "CE5ADB": "d", "CECC5F": "e", "CEDB44": "e", "CFB951": "e", "D15EE6": "d",
    "D1D15E": "e", "D2CD2D": "6", "D3D955": "e", "D46C85": "c", "D49B70": "7", "D4C35D": "e",
    "D66D40": "c", "D6AC2F": "6", "D6D290": "7", "D93D3D": "c", "D9D782": "e", "DA27F5": "d",
    "DB62DE": "d", "DBA146": "6", "DBA15A": "7", "DBD25A": "e", "DBD658": "e", "DBDB63": "e",
    "DBE37F": "e", "DD91ED": "d", "DDE548": "e", "DE552C": "c", "DE9531": "6", "DEA14B": "6",
    "DEAB47": "6", "DEAB6D": "7", "DF9DE0": "7", "E1EB59": "e", "E2DF78": "e", "E37DDB": "d",
    "E3993D": "6", "E3BC19": "6", "E3CE54": "e", "E5EB71": "e", "E6AD1E": "6", "E6ED98": "e",
    "E87848": "c", "E8C843": "e", "E9A8F7": "7", "EB5266": "c", "EBA844": "6", "EBC471": "e",
    "EBE56E": "e", "ED5353": "c", "ED5585": "c", "ED8055": "c", "ED8C61": "c", "ED9553": "c",
    "EDA439": "6", "EDB2EA": "7", "EDD653": "e", "EDDF55": "e", "EDE02F": "e", "EEF768": "e",
    "EEFA3C": "e", "F069F0": "d", "F0C87D": "e", "F2A0E1": "7", "F2AAE5": "7", "F2EB2E": "e",
    "F36EF5": "d", "F5B027": "6", "F5B758": "e", "F76D6D": "c", "F783F3": "d", "F7BB57": "e",
    "F7F448": "e", "FAAD28": "6", "FEA8FF": "d", "FF69B4": "d", "FFAC3B": "6", "FFEB6E": "e",
}
# Descriptions whose Japanese translation is one paragraph spanning several English lines.
# Their leading text lines are joined into one translated line (.0). IDs only, no quest text.
MERGED_ENTRIES = {
    "quest.145C8235BCCB9BA8.quest_desc", "quest.25213DBA6E6CEDD2.quest_desc",
    "quest.2893F483C10293E6.quest_desc", "quest.454662617304E299.quest_desc",
    "quest.4821419D44F8083F.quest_desc", "quest.4C873491F6F0FFAF.quest_desc",
    "quest.4DE1158931F84F22.quest_desc", "quest.4F35D04721DFC9FF.quest_desc",
    "quest.5A1AB1AD7DEFDD9A.quest_desc", "quest.75560045ED084900.quest_desc",
    "quest.7778937DF377C1B4.quest_desc",
}


def snbt_decode(quoted: str) -> str:
    if len(quoted) < 2 or quoted[0] != '"' or quoted[-1] != '"':
        raise ValueError(f"not a quoted SNBT string: {quoted[:60]}")
    body, out, i = quoted[1:-1], [], 0
    while i < len(body):
        ch = body[i]
        if ch == "\\" and i + 1 < len(body):
            out.append(body[i + 1])
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def snbt_encode(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def nearest_legacy(hex_rgb: str) -> str:
    if hex_rgb.upper() in HEX_TABLE:
        return HEX_TABLE[hex_rgb.upper()]
    v = int(hex_rgb, 16)
    r, g, b = v >> 16, (v >> 8) & 0xFF, v & 0xFF

    def dist(c: int) -> float:  # "redmean" weighted RGB distance
        cr, cg, cb = c >> 16, (c >> 8) & 0xFF, c & 0xFF
        rm = (r + cr) / 2
        return (2 + rm / 256) * (r - cr) ** 2 + 4 * (g - cg) ** 2 + (2 + (255 - rm) / 256) * (b - cb) ** 2

    return min(LEGACY, key=lambda code: dist(LEGACY[code]))


def to_fallback(text: str) -> str:
    text = text.replace("\\&", "\x00")  # FTB Quests' escaped literal ampersand
    text = HEX_COLOR.sub(lambda m: "§" + nearest_legacy(m.group(1)), text)
    text = COLOR.sub("§\\1", text).replace("\x00", "&")
    return text.replace("\\n", "\n").replace("%", "%%")


def is_plain(el: str) -> bool:
    s = el.strip()
    return not (s == "{@pagebreak}" or s.startswith("{image:") or (s.startswith("{") and s.endswith("}")))


def merge_leading(elements: list[str]) -> list[str]:
    """Join the leading run of text/empty lines into one line, keeping trailing empties."""
    end = 0
    while end < len(elements) and is_plain(elements[end]):
        end += 1
    run = elements[:end]
    tail_empty = 0
    while run and run[-1].strip() == "":
        run.pop()
        tail_empty += 1
    return ["\\n".join(run)] + elements[end - tail_empty:]


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def load_pack_keys(pack: Path) -> set[str]:
    """Translation keys provided by the resource pack (zip or extracted en_us.json)."""
    if pack.suffix.lower() == ".zip":
        with zipfile.ZipFile(pack) as zf:
            data = json.loads(zf.read(PACK_LANG).decode("utf-8"))
    else:
        data = json.loads(pack.read_text(encoding="utf-8"))
    return {k for k in data if k.startswith(PREFIX)}


def convert_line(text: str, key: str, pack_keys: set[str]) -> str:
    """Convert one decoded description/subtitle line. Returns the decoded new line.

    Only lines that the resource pack translates are converted; everything else is left
    exactly as shipped, so the hook never changes what players without the pack see.
    """
    if key not in pack_keys:
        return text
    stripped = text.strip()
    if stripped == "" or stripped == "{@pagebreak}" or stripped.startswith("{image:"):
        return text
    if stripped.startswith("{") and stripped.endswith("}"):
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError:
            obj = None
        if isinstance(obj, dict):
            if "text" not in obj:
                return text
            fallback = obj.pop("text")
            obj["translate"] = key
            obj["fallback"] = fallback
            return dumps(obj)
    return dumps({"translate": key, "fallback": to_fallback(text)})


def convert_file(src: Path, pack_keys: set[str]) -> tuple[bytes, int]:
    # Split on "\n" only and keep any "\r", so CRLF files come out byte-for-byte CRLF.
    rows = src.read_bytes().decode("utf-8").split("\n")
    lines = [(r[:-1], "\r") if r.endswith("\r") else (r, "") for r in rows]
    out, keys, i = [], 0, 0

    def emit(text: str, cr: str) -> None:
        out.append(text + cr)

    while i < len(lines):
        line, cr = lines[i]
        m = ENTRY.match(line)
        if not m:
            emit(line, cr)
            i += 1
            continue
        key, value = m.groups()
        tkey = PREFIX + key
        if key.endswith(".quest_subtitle") and value.startswith('"'):
            old = snbt_decode(value)
            new = convert_line(old, tkey, pack_keys)
            keys += new != old
            emit(f"\t{key}: {snbt_encode(new) if new != old else value}", cr)
            i += 1
        elif key in MERGED_ENTRIES and value == "[" and f"{tkey}.0" in pack_keys:
            j = i + 1
            olds = []
            while lines[j][0] != "\t]":
                olds.append(snbt_decode(lines[j][0].lstrip("\t")))
                j += 1
            merged = merge_leading(olds)
            news = [convert_line(merged[0], f"{tkey}.0", pack_keys)] + merged[1:]
            keys += 1
            if len(news) == 1:
                emit(f"\t{key}: [{snbt_encode(news[0])}]", cr)
            else:
                emit(line, cr)
                for el in news:
                    emit(f"\t\t{snbt_encode(el)}", cr)
                emit(*lines[j])
            i = j + 1
        elif key.endswith(".quest_desc") and value == "[":
            j = i + 1
            rows_out, changed = [], 0
            while lines[j][0] != "\t]":
                el, el_cr = lines[j]
                body = el.lstrip("\t")
                indent = el[: len(el) - len(body)]
                old = snbt_decode(body)
                new = convert_line(old, f"{tkey}.{j - i - 1}", pack_keys)
                changed += new != old
                rows_out.append((indent, snbt_encode(new) if new != old else body, el_cr))
                j += 1
            keys += changed
            if changed and len(rows_out) == 1:
                emit(f"\t{key}: [{rows_out[0][1]}]", cr)  # a converted one-line list is written inline
            else:
                emit(line, cr)
                for indent, body, el_cr in rows_out:
                    emit(f"{indent}{body}", el_cr)
                emit(*lines[j])
            i = j + 1
        elif key.endswith(".quest_desc") and value.startswith('["') and value.endswith('"]'):
            old = snbt_decode(value[1:-1])
            new = convert_line(old, f"{tkey}.0", pack_keys)
            keys += new != old
            emit(f"\t{key}: [{snbt_encode(new)}]" if new != old else line, cr)
            i += 1
        else:
            emit(line, cr)
            i += 1
    return "\n".join(out).encode("utf-8"), keys


def find_sources(lang_dir: Path) -> list[tuple[Path, Path]]:
    for suffix in (".snbt", ".snbt_merged"):
        found = sorted(p for p in lang_dir.rglob("*" + suffix) if "recovery" not in p.parts)
        if suffix == ".snbt_merged" or len(found) > 10:
            if found:
                return [(p, p.relative_to(lang_dir).with_name(p.name.removesuffix("_merged"))) for p in found]
    return []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path, help="ATM10 server (or instance) root folder")
    ap.add_argument("--pack", type=Path, default=Path(__file__).with_name(DEFAULT_PACK),
                    help=f"the Japanese resource pack zip (default: {DEFAULT_PACK} next to this script)")
    ap.add_argument("--out", type=Path, default=Path("atm10-questdesc-hook"))
    ap.add_argument("--apply", action="store_true", help="write into <root>/config instead of --out")
    args = ap.parse_args()

    if not args.pack.exists():
        print(f"Resource pack not found: {args.pack} (pass it with --pack)", file=sys.stderr)
        return 1
    pack_keys = load_pack_keys(args.pack)
    lang_dir = args.root / LANG_REL
    sources = find_sources(lang_dir)
    if not sources:
        print(f"No English quest lang files found under {lang_dir}", file=sys.stderr)
        return 1
    if any(PREFIX in s.read_bytes().decode("utf-8") for s, _ in sources):
        print("These files already contain atm10q.* keys (hook already applied?). Nothing written.", file=sys.stderr)
        return 1

    dest = (args.root if args.apply else args.out) / LANG_REL
    total = 0
    for src, rel in sources:
        data, n = convert_file(src, pack_keys)
        total += n
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f"Wrote {len(sources)} files to {dest} ({total} of {len(pack_keys)} resource-pack keys).")
    if total != len(pack_keys):
        print("WARNING: not every resource-pack key was found. Is this ATM10 8.6? "
              "Untranslated lines stay English.", file=sys.stderr)
    if args.apply:
        print("Restart the server or run /ftbquests reload so FTB Quests Lang Splitter merges them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
