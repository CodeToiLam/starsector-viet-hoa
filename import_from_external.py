#!/usr/bin/env python3
"""
import_from_external.py — Kiểm tra & nhập ngược kết quả dịch từ thư mục import/
vào mod Starsector VietHoa (VietHoaMoTa), tự ghép lại order:optionId:,
tự né ranh giới UTF-8 1 MiB qua assemble_rules.py, và chạy đủ 3 bộ verify.

Cách dùng:
  python import_from_external.py --dry-run
  python import_from_external.py
  python import_from_external.py --only 02_dich_moi
  python import_from_external.py --only 03_trau_chuot
  python import_from_external.py --only 01_them_dau --no-verify
"""
import argparse
import csv
import glob
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter

REPO = os.path.dirname(os.path.abspath(__file__))
CORE = r"d:\Game\Starsector\starsector-core"
MOD = r"d:\Game\Starsector\mods\VietHoaMoTa"
SCRATCH = r"C:\Users\tungPC\.gemini\antigravity\brain\ef6ac79c-6358-4059-a12e-ae716e199441\scratch"
RULES_WORK = os.path.join(SCRATCH, "rules_work")
FONTS_DIR = os.path.join(MOD, r"graphics\fonts")
JAVA_EXE = r"d:\Game\Starsector\jre\bin\java.exe"
CHUNK_1MIB = 1_048_576

OPTIONAL_ARTICLE_TOKENS = {"$aOrAn", "$AOrAn"}
OPTIONAL_PRONOUNS = {
    "$heOrShe", "$HeOrShe", "$himOrHer", "$HimOrHer", "$hisOrHer", "$HisOrHer",
    "$himOrHerself",
    "$bcb_targetHeOrShe", "$bcb_TargetHeOrShe", "$bcb_targetHimOrHer",
    "$gaFC_KBAHeOrShe", "$gaFC_KBAheOrShe", "$gaFC_KBAhisOrHer",
    "$gaOp_leaderHeOrShe", "$gaOp_leaderHisOrHer",
    "$gaTJ_HeOrShe", "$gaTJ_heOrShe", "$gaTJ_himOrHer", "$gaTJ_hisOrHer",
    "$gaVIP_VIPhisOrHer",
}
PRINTF_RE = re.compile(r"%(?:%|[-+#0]*\d*(?:\.\d+)?[sdfgxeoc])")
TOKEN_RE = re.compile(r"\$[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)*")
SIMPLE_TOKEN_RE = re.compile(r"\$[A-Za-z][A-Za-z0-9_]*")
GROUP_REF_RE = re.compile(r"\$\d+")
POSSESSIVE_SPLICE_RE = re.compile(r"\$[A-Za-z][A-Za-z0-9_]*'s\b")
POC_RE = re.compile(r"\[Thử nghiệm|\(Thử nghiệm|\(Tiếng Việt\s*-|\[Thu nghiem|\(Thu nghiem", re.IGNORECASE)


def norm_nl(s):
    return s.replace("\r\n", "\n").replace("\r", "\n")


def load_common_glyphs():
    fnts = sorted(glob.glob(os.path.join(FONTS_DIR, "*.fnt")))
    if len(fnts) != 25:
        raise RuntimeError(f"Expected 25 .fnt files in {FONTS_DIR}, found {len(fnts)}")
    sets = []
    for p in fnts:
        ids = set()
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("char id="):
                    m = re.search(r"char id=(\d+)", line)
                    if m:
                        ids.add(int(m.group(1)))
        sets.append(ids)
    return set.intersection(*sets)


def load_mod_rules_map(mod_path):
    out = {}
    if not os.path.exists(mod_path):
        return out
    with open(mod_path, "r", encoding="utf-8", errors="replace", newline="") as f:
        rd = csv.reader(f)
        next(rd, None)
        for r in rd:
            if not r or not r[0].strip() or r[0].strip().startswith("#"):
                continue
            while len(r) < 7:
                r.append("")
            out[r[0].strip()] = {"text": norm_nl(r[4]), "options": norm_nl(r[5])}
    return out


def load_rules_map(rel):
    out = {}
    with open(os.path.join(CORE, rel), "r", encoding="cp1252", errors="replace", newline="") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        for r in rd:
            if not r or not r[0].strip() or r[0].strip().startswith("#"):
                continue
            while len(r) < 7:
                r.append("")
            out[r[0].strip()] = [norm_nl(c) for c in r[:7]]
    return hdr, out


def active_option_lines(opts_str):
    """Returns list of (line_idx, prefix_including_last_colon, label)."""
    res = []
    if not opts_str:
        return res
    for i, line in enumerate(norm_nl(opts_str).split("\n")):
        ls = line.strip()
        if not ls or ls.startswith("#"):
            continue
        if ":" in line:
            prefix, label = line.rsplit(":", 1)
            res.append((i, prefix + ":", label))
        else:
            res.append((i, "", line))
    return res


def rebuild_options(vanilla_opts, new_labels):
    if not vanilla_opts:
        return ""
    lines = norm_nl(vanilla_opts).split("\n")
    active = active_option_lines(vanilla_opts)
    if len(active) != len(new_labels):
        raise ValueError(f"Option label count mismatch: vanilla={len(active)} imported={len(new_labels)}")
    for (line_idx, prefix, _), lbl in zip(active, new_labels):
        lines[line_idx] = prefix + lbl
    return "\n".join(lines)


def count_or_lines(s):
    return sum(1 for l in norm_nl(s).split("\n") if l.strip() == "OR")


def check_text_nfc_glyphs(label, s, common_glyphs, errors):
    if unicodedata.normalize("NFC", s) != s:
        errors.append(f"{label}: NON-NFC Unicode (phải chuẩn NFC)")
        return
    if POC_RE.search(s):
        errors.append(f"{label}: sót thẻ thử nghiệm PoC")
        return
    for ch in s:
        if ch in ("\n", "\r", "\t"):
            continue
        o = ord(ch)
        if o not in common_glyphs:
            errors.append(f"{label}: ký tự U+{o:04X} ({ch!r}) không có trong bảng glyph chung 25 font")
            return


def check_printf_and_tokens(label, src, dst, errors, regex_mode=False):
    if regex_mode:
        if sorted(GROUP_REF_RE.findall(src)) != sorted(GROUP_REF_RE.findall(dst)):
            errors.append(f"{label}: lệch nhóm regex $1..$N: src={src!r} dst={dst!r}")
        return
    sp = [x for x in PRINTF_RE.findall(src) if x != "%%"]
    dp = [x for x in PRINTF_RE.findall(dst) if x != "%%"]
    if sp != dp:
        errors.append(f"{label}: lệch printf %: src={sp} dst={dp}")
    sl = sum(1 for x in PRINTF_RE.findall(src) if x == "%%")
    dl = sum(1 for x in PRINTF_RE.findall(dst) if x == "%%")
    if sl != dl:
        errors.append(f"{label}: lệch %%: src={sl} dst={dl}")
    st = sorted(SIMPLE_TOKEN_RE.findall(src))
    dt = sorted(SIMPLE_TOKEN_RE.findall(dst))
    if st != dt:
        errors.append(f"{label}: lệch $token: src={st} dst={dt}")


def serialize_csv_row(row):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerow(row)
    return buf.getvalue().encode("utf-8")


def find_split_boundary(cur, chunk_bytes):
    end = cur + len(chunk_bytes)
    b = ((cur // CHUNK_1MIB) + 1) * CHUNK_1MIB
    while b < end:
        if 0x80 <= chunk_bytes[b - cur] <= 0xBF:
            return b
        b += CHUNK_1MIB
    return None


def write_rules_csv_aligned(core_rel, mod_path, merged_map):
    header, vmap = load_rules_map(core_rel)
    out_rows = [header]
    with open(os.path.join(CORE, core_rel), "r", encoding="cp1252", errors="replace", newline="") as f:
        rd = csv.reader(f)
        next(rd)
        for r in rd:
            if not r or not r[0].strip() or r[0].strip().startswith("#"):
                continue
            rid = r[0].strip()
            if rid not in merged_map:
                continue
            row = list(r)
            while len(row) < 7:
                row.append("")
            for c in (1, 2, 3, 6):
                row[c] = norm_nl(row[c])
            row[4] = unicodedata.normalize("NFC", norm_nl(merged_map[rid]["text"]))
            row[5] = unicodedata.normalize("NFC", norm_nl(merged_map[rid]["options"]))
            out_rows.append(row[:7])

    os.makedirs(os.path.dirname(mod_path), exist_ok=True)
    out_bytes = bytearray()
    align_idx = 0
    for row in out_rows:
        rb = serialize_csv_row(row)
        cur = len(out_bytes)
        bad_b = find_split_boundary(cur, rb)
        if bad_b is not None:
            placed = False
            for pad in range(0, 64):
                cb = serialize_csv_row([f"#utf8_1mib_align_{align_idx}_{'x' * pad}", "", "", "", "", "", ""])
                if find_split_boundary(cur, cb + rb) is None:
                    out_bytes.extend(cb)
                    print(f"  [1MiB align] Chèn comment #{align_idx} (pad={pad}) trước '{row[0]}' tại ~{bad_b:,}")
                    align_idx += 1
                    placed = True
                    break
            if not placed:
                raise RuntimeError(f"Không căn chỉnh được ranh giới 1 MiB trước '{row[0]}'")
        out_bytes.extend(rb)

    # Self-check BOM & 1 MiB boundaries
    if bytes(out_bytes[:3]) == b"\xef\xbb\xbf":
        raise RuntimeError(f"Phát hiện BOM bất thường trong {mod_path}")
    for pos in range(CHUNK_1MIB, len(out_bytes), CHUNK_1MIB):
        if 0x80 <= out_bytes[pos] <= 0xBF:
            raise RuntimeError(f"Byte tiếp nối UTF-8 tại ranh giới 1 MiB {pos:,} trong {mod_path}")

    with open(mod_path, "wb") as f:
        f.write(out_bytes)
    print(f"  Wrote {mod_path}: {len(out_rows)-1} rules, {len(out_bytes):,} bytes, align_rows={align_idx}")


def set_nested_json(root, path_str, value):
    # Support "tips[1]" or "a.b.c"
    m = re.fullmatch(r"([^\[]+)\[(\d+)\]", path_str)
    if m:
        key, idx = m.group(1), int(m.group(2))
        root[key][idx] = value
        return
    parts = path_str.split(".")
    cur = root
    for p in parts[:-1]:
        cur = cur[p]
    cur[parts[-1]] = value


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="Chỉ kiểm tra, không ghi vào mod chính")
    ap.add_argument("--only", choices=("all", "01_them_dau", "02_dich_moi", "03_trau_chuot"), default="all")
    ap.add_argument("--no-verify", action="store_true", help="Bỏ qua 3 bộ verify sau khi ghi")
    args = ap.parse_args()

    common_glyphs = load_common_glyphs()
    index = json.load(open(os.path.join(REPO, "INDEX.json"), "r", encoding="utf-8"))
    by_import = {e["import"]: e for e in index["files"]}

    # Discover all .json files inside import/
    imp_root = os.path.join(REPO, "import")
    found_files = []
    for root, _, files in os.walk(imp_root):
        for fn in sorted(files):
            if not fn.endswith(".json"):
                continue
            rel = os.path.relpath(os.path.join(root, fn), REPO).replace("\\", "/")
            if args.only != "all" and not rel.startswith(f"import/{args.only}/"):
                continue
            found_files.append(rel)

    if not found_files:
        print("Không tìm thấy file .json nào trong import/ (phù hợp bộ lọc --only). Không có gì để nhập.")
        return

    print(f"Tìm thấy {len(found_files)} file JSON trong import/ (mode={'DRY-RUN' if args.dry_run else 'APPLY'}).")

    _, vmap_rules = load_rules_map(r"data\campaign\rules.csv")
    _, vmap_ask = load_rules_map(r"data\campaign\rules\askoniaCrisis2.csv")

    errors = []
    warnings = []

    ui_exact_updates = {}
    ui_pat_updates = {}
    jv_exact_updates = {}
    jv_pat_updates = {}
    json_updates = {}       # rel -> [(path_str, val)]
    codex_updates = {}      # fn -> [(line_idx, is_title, val)]
    csv_updates = {}        # rel -> [(row_id, col, val)]
    csv_unique_updates = {} # (rel, tuple_cols) -> {en_str: vi_str}
    skin_prefix_updates = {}# en_str -> vi_str
    mission_updates = []    # [(mid, field, val)]
    json_label_updates = {} # (rel, tuple_fields) -> {en_str: vi_str}
    desc_updates = []       # [(rtype, rid, col, val)]
    reports_updates = []    # [(row_idx_1based, col, val)]
    rules_updates = {}      # rid -> {"text": ..., "options": ...}
    askonia_updates = {}    # rid -> {"text": ..., "options": ...}
    faction_updates = {}    # fn -> {(line_no, kind, key): new_val}

    for imp_rel in found_files:
        if imp_rel not in by_import:
            errors.append(f"File không có trong INDEX.json: {imp_rel}")
            continue
        meta_entry = by_import[imp_rel]
        exp_path = os.path.join(REPO, meta_entry["export"].replace("/", os.sep))
        imp_path = os.path.join(REPO, imp_rel.replace("/", os.sep))

        raw = open(imp_path, "rb").read()
        if raw[:3] == b"\xef\xbb\xbf":
            errors.append(f"{imp_rel}: phát hiện UTF-8 BOM!")
            continue
        try:
            imp_data = json.loads(raw.decode("utf-8"))
        except Exception as e:
            errors.append(f"{imp_rel}: JSON không hợp lệ: {e}")
            continue
        if not isinstance(imp_data, dict):
            errors.append(f"{imp_rel}: gốc JSON phải là object/dict")
            continue

        exp_data = json.load(open(exp_path, "r", encoding="utf-8"))
        exp_items = exp_data["items"]
        exp_keys = set(exp_items.keys())
        imp_keys = set(imp_data.keys())
        missing = sorted(exp_keys - imp_keys)
        extra = sorted(imp_keys - exp_keys)
        if missing:
            errors.append(f"{imp_rel}: THIẾU {len(missing)} key: {missing[:10]}")
        if extra:
            errors.append(f"{imp_rel}: THỪA {len(extra)} key lạ: {extra[:10]}")

        src = meta_entry["source"]
        is_rules = src in ("data/campaign/rules.csv", "data/campaign/rules/askoniaCrisis2.csv")

        for k in sorted(exp_keys & imp_keys):
            ei = exp_items[k]
            iv = imp_data[k]
            loc = f"{imp_rel}:{k}"

            if is_rules:
                vmap = vmap_rules if src == "data/campaign/rules.csv" else vmap_ask
                vr = vmap[k]
                vtext, vopts = vr[4], vr[5]
                v_active = active_option_lines(vopts)
                if isinstance(iv, str):
                    if v_active:
                        errors.append(f"{loc}: rule có {len(v_active)} lựa chọn nhưng output chỉ là string (cần {{\"t\": ..., \"o\": [...]}})")
                        continue
                    t_new = norm_nl(iv)
                    o_labels = []
                elif isinstance(iv, dict):
                    t_new = norm_nl(iv.get("t", ""))
                    o_labels = iv.get("o", [])
                    if not isinstance(t_new, str) or not isinstance(o_labels, list):
                        errors.append(f"{loc}: trường 't' phải là string và 'o' phải là list")
                        continue
                else:
                    errors.append(f"{loc}: giá trị rule phải là string hoặc object {{\"t\", \"o\"}}")
                    continue

                check_text_nfc_glyphs(loc + ".t", t_new, common_glyphs, errors)
                if len(o_labels) != len(v_active):
                    errors.append(f"{loc}: số nhãn lựa chọn lệch (vanilla={len(v_active)}, import={len(o_labels)})")
                    continue
                for oi, lbl in enumerate(o_labels):
                    if not isinstance(lbl, str):
                        errors.append(f"{loc}.o[{oi}]: phải là string")
                        continue
                    if ":" in lbl:
                        errors.append(f"{loc}.o[{oi}]: CẤM chứa dấu ':' trong nhãn lựa chọn: {lbl!r}")
                        continue
                    check_text_nfc_glyphs(f"{loc}.o[{oi}]", lbl, common_glyphs, errors)

                try:
                    o_rebuilt = rebuild_options(vopts, o_labels) if v_active else vopts
                except ValueError as e:
                    errors.append(f"{loc}: {e}")
                    continue

                # Check $token
                for lbl_part, vs, ms in (("t", vtext, t_new), ("o", vopts, o_rebuilt)):
                    vc = Counter(t for t in TOKEN_RE.findall(vs) if t not in OPTIONAL_ARTICLE_TOKENS)
                    mc = Counter(t for t in TOKEN_RE.findall(ms) if t not in OPTIONAL_ARTICLE_TOKENS)
                    ex_tok = mc - vc
                    mi_tok = {tk: cnt for tk, cnt in (vc - mc).items() if tk not in OPTIONAL_PRONOUNS}
                    if ex_tok:
                        errors.append(f"{loc}.{lbl_part}: THỪA $token {dict(ex_tok)}")
                    if mi_tok:
                        errors.append(f"{loc}.{lbl_part}: THIẾU $token {mi_tok}")

                if count_or_lines(vtext) != count_or_lines(t_new):
                    errors.append(f"{loc}.t: lệch số dòng OR (vanilla={count_or_lines(vtext)}, import={count_or_lines(t_new)})")

                if t_new.strip():
                    for hl in ei.get("highlights", []):
                        if hl and hl not in t_new:
                            warnings.append(f"{loc}.t: highlight {hl!r} không khớp nguyên văn")
                for m in POSSESSIVE_SPLICE_RE.findall(t_new + "\n" + o_rebuilt):
                    warnings.append(f"{loc}: còn ghép sở hữu tiếng Anh {m!r}")

                t_nfc = unicodedata.normalize("NFC", t_new)
                o_nfc = unicodedata.normalize("NFC", o_rebuilt)
                if src == "data/campaign/rules.csv":
                    rules_updates[k] = {"text": t_nfc, "options": o_nfc}
                else:
                    askonia_updates[k] = {"text": t_nfc, "options": o_nfc}

            else:
                if not isinstance(iv, str):
                    errors.append(f"{loc}: giá trị phải là string")
                    continue
                val = unicodedata.normalize("NFC", norm_nl(iv))
                check_text_nfc_glyphs(loc, val, common_glyphs, errors)

                if src == "ui_vi.json:exact":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    ui_exact_updates[ei["en"]] = val
                elif src == "ui_vi.json:patterns":
                    check_printf_and_tokens(loc, ei.get("vi_old", ei.get("vi")), val, errors, regex_mode=True)
                    ui_pat_updates[ei["en"]] = val
                elif src == "java_text_vi.json:exact":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    jv_exact_updates[ei["en"]] = val
                elif src == "java_text_vi.json:patterns":
                    check_printf_and_tokens(loc, ei.get("vi_old", ei.get("vi")), val, errors, regex_mode=True)
                    jv_pat_updates[ei["en"]] = val
                elif src == "data/codex/*.txt":
                    en_rels = sorted(re.findall(r"\{\{rel:([^|}]+)", ei["en"]))
                    vi_rels = sorted(re.findall(r"\{\{rel:([^|}]+)", val))
                    if en_rels != vi_rels:
                        errors.append(f"{loc}: lệch thẻ {{{{rel:...}}}}: en={en_rels} vi={vi_rels}")
                    parts = k.split("::")
                    fn = parts[0]
                    li = int(parts[1][1:])
                    is_title = len(parts) == 3 and parts[2] == "title"
                    codex_updates.setdefault(fn, []).append((li, is_title, val))
                elif src == "data/strings/descriptions.csv":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    if ei["en"].count("{{") != val.count("{{") or ei["en"].count("}}") != val.count("}}"):
                        warnings.append(f"{loc}: lệch số cặp highlight '{{{{...}}}}' so với bản gốc")
                    rtype, rid, col = k.split("::")
                    desc_updates.append((rtype, rid, col, val))
                elif src == "data/campaign/reports.csv":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    _, rtag, col = k.split("::")
                    reports_updates.append((int(rtag[1:]), col, val))
                elif src == "data/weapons/weapon_data.csv:unique":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    csv_unique_updates.setdefault(
                        ("data/weapons/weapon_data.csv", ("primaryRoleStr", "speedStr", "trackingStr", "accuracyStr", "customPrimary", "customAncillary")),
                        {},
                    )[ei["en"]] = val
                elif src == "data/hulls/wing_data.csv:role_desc":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    csv_unique_updates.setdefault(("data/hulls/wing_data.csv", ("role desc",)), {})[ei["en"]] = val
                elif src == "data/hulls/ship_data.csv:unique":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    csv_unique_updates.setdefault(("data/hulls/ship_data.csv", ("designation", "logistics n/a reason")), {})[ei["en"]] = val
                elif src == "data/hulls/skins/*.skin:descriptionPrefix":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    skin_prefix_updates[ei["en"]] = val
                elif src == "data/missions/*:text":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    _, mid, field = k.split("::")
                    mission_updates.append((mid, field, val))
                elif src == "data/config/planets.json:name":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    json_label_updates.setdefault(("data/config/planets.json", ("name",)), {})[ei["en"]] = val
                elif src == "data/campaign/channels.json:labels":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    json_label_updates.setdefault(("data/campaign/channels.json", ("name", "type", "shortType")), {})[ei["en"]] = val
                elif src == "data/config/custom_entities.json:labels":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    json_label_updates.setdefault(("data/config/custom_entities.json", ("defaultName", "shortName", "nameInText")), {})[ei["en"]] = val
                elif src.endswith(".csv"):
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    _, rid, col = k.split("::")
                    csv_updates.setdefault(src, []).append((rid, col, val))
                elif src.endswith(".json"):
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    json_updates.setdefault(src, []).append((k, val))
                elif src == "data/world/factions/*":
                    check_printf_and_tokens(loc, ei["en"], val, errors)
                    parts = k.split("::")
                    if len(parts) != 5 or parts[0] != "factions" or not parts[2].startswith("L") or parts[3] not in ("name", "val"):
                        errors.append(f"{loc}: key faction không hợp lệ (cần factions::<file>::L<line>::name|val::<key>)")
                        continue
                    fn = parts[1]
                    li = int(parts[2][1:])
                    kind = parts[3]
                    fkey = parts[4]
                    per_file = faction_updates.setdefault(fn, {})
                    if (li, kind, fkey) in per_file:
                        errors.append(f"{loc}: trùng cập nhật faction {fn}:L{li}:{kind}:{fkey}")
                        continue
                    per_file[(li, kind, fkey)] = val
                else:
                    errors.append(f"{loc}: nguồn chưa được hỗ trợ: {src}")

    print(f"\nKết quả kiểm tra: {len(errors)} ERRORS, {len(warnings)} WARNINGS")
    for w in warnings[:20]:
        print("  WARN:", w)
    if errors:
        for e in errors[:40]:
            print("  ERROR:", e)
        print("\nDỪNG: sửa hết ERROR trước khi ghi vào mod chính.")
        raise SystemExit(1)

    if args.dry_run:
        print(
            f"[DRY-RUN OK] Sẵn sàng nhập: ui_exact={len(ui_exact_updates)}, ui_pat={len(ui_pat_updates)}, "
            f"java_exact={len(jv_exact_updates)}, java_pat={len(jv_pat_updates)}, "
            f"json_files={len(json_updates)}, codex_files={len(codex_updates)}, "
            f"csv_files={len(csv_updates)}, csv_unique_files={len(csv_unique_updates)}, "
            f"skin_prefixes={len(skin_prefix_updates)}, mission_fields={len(mission_updates)}, "
            f"json_label_files={len(json_label_updates)}, reports_fields={len(reports_updates)}, "
            f"faction_files={len(faction_updates)}, faction_fields={sum(len(v) for v in faction_updates.values())}, "
            f"desc_fields={len(desc_updates)}, rules.csv={len(rules_updates)}, askoniaCrisis2.csv={len(askonia_updates)}."
        )
        return

    # === APPLY UPDATES ===
    def patch_dict_json(rel, ex_upd, pat_upd):
        if not ex_upd and not pat_upd:
            return
        p = os.path.join(MOD, rel.replace("/", os.sep))
        d = json.load(open(p, "r", encoding="utf-8"))
        for ek, ev in ex_upd.items():
            d["exact"][ek] = ev
        for item in d.get("patterns", []):
            if item["regex"] in pat_upd:
                item["replacement"] = pat_upd[item["regex"]]
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print(f"  Updated {rel} (exact={len(ex_upd)}, pat={len(pat_upd)})")

    patch_dict_json("data/strings/ui_vi.json", ui_exact_updates, ui_pat_updates)
    patch_dict_json("data/strings/java_text_vi.json", jv_exact_updates, jv_pat_updates)

    for rel, pairs in json_updates.items():
        p = os.path.join(MOD, rel.replace("/", os.sep))
        d = json.load(open(p, "r", encoding="utf-8"))
        for path_str, val in pairs:
            set_nested_json(d, path_str, val)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print(f"  Updated {rel} ({len(pairs)} keys)")

    for fn, items in codex_updates.items():
        p = os.path.join(MOD, "data", "codex", fn)
        lines = open(p, "r", encoding="utf-8").read().splitlines()
        for li, is_title, val in items:
            if is_title:
                head, _ = lines[li - 1].split("|", 1)
                lines[li - 1] = f"{head}|{val}"
            else:
                lines[li - 1] = val
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        print(f"  Updated data/codex/{fn} ({len(items)} lines)")

    for rel, items in csv_updates.items():
        p = os.path.join(MOD, rel.replace("/", os.sep))
        core_p = os.path.join(CORE, rel.replace("/", os.sep))
        src_p = p if os.path.exists(p) else core_p
        enc_src = "utf-8" if os.path.exists(p) else "cp1252"
        rows = list(csv.reader(open(src_p, "r", encoding=enc_src, errors="replace", newline="")))
        core_rows = list(csv.reader(open(core_p, "r", encoding="cp1252", errors="replace", newline="")))
        hdr = rows[0]
        i_id = hdr.index("id")
        idx_by_id = {
            cr[i_id].strip(): ri
            for ri, cr in enumerate(core_rows[1:], 1)
            if cr and len(cr) > i_id and cr[i_id].strip() and not cr[0].strip().startswith("#")
        }
        for rid, col, val in items:
            ri = idx_by_id[rid]
            ci = hdr.index(col)
            while len(rows[ri]) <= ci:
                rows[ri].append("")
            rows[ri][ci] = val
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        print(f"  Updated {rel} ({len(items)} fields)")

    if reports_updates:
        rel = "data/campaign/reports.csv"
        p = os.path.join(MOD, rel.replace("/", os.sep))
        core_p = os.path.join(CORE, rel.replace("/", os.sep))
        src_p = p if os.path.exists(p) else core_p
        enc_src = "utf-8" if os.path.exists(p) else "cp1252"
        rows = list(csv.reader(open(src_p, "r", encoding=enc_src, errors="replace", newline="")))
        hdr = rows[0]
        for ri, col, val in reports_updates:
            ci = hdr.index(col)
            while len(rows[ri]) <= ci:
                rows[ri].append("")
            rows[ri][ci] = val
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        print(f"  Updated {rel} ({len(reports_updates)} fields)")

    if desc_updates:
        p = os.path.join(MOD, r"data\strings\descriptions.csv")
        rows = list(csv.reader(open(p, "r", encoding="utf-8", newline="")))
        hdr = rows[0]
        idx_by_pair = {
            (r[1].strip(), r[0].strip()): ri
            for ri, r in enumerate(rows[1:], 1)
            if len(r) >= 2 and r[0].strip()
        }
        for rtype, rid, col, val in desc_updates:
            ri = idx_by_pair[(rtype, rid)]
            ci = hdr.index(col)
            while len(rows[ri]) <= ci:
                rows[ri].append("")
            rows[ri][ci] = val
        with open(p, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        print(f"  Updated data/strings/descriptions.csv ({len(desc_updates)} fields)")

    for (rel, cols), mapping in csv_unique_updates.items():
        p = os.path.join(MOD, rel.replace("/", os.sep))
        core_p = os.path.join(CORE, rel.replace("/", os.sep))
        rows = list(csv.reader(open(core_p, "r", encoding="cp1252", errors="replace", newline="")))
        hdr = rows[0]
        col_idxs = [hdr.index(c) for c in cols if c in hdr]
        replaced = 0
        for ri in range(1, len(rows)):
            if not rows[ri] or rows[ri][0].strip().startswith("#"):
                continue
            for ci in col_idxs:
                if ci < len(rows[ri]):
                    key_s = norm_nl(rows[ri][ci]).strip()
                    if key_s in mapping:
                        rows[ri][ci] = mapping[key_s]
                        replaced += 1
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        print(f"  Updated {rel} ({replaced} cells from {len(mapping)} unique strings)")

    def replace_json_field_values(raw_text, fields, mapping):
        field_pat = "|".join(re.escape(f) for f in fields)
        pat = re.compile(rf'("(?:{field_pat})"\s*:\s*")((?:[^"\\]|\\.)*)(")')
        count = 0
        def _sub(m):
            nonlocal count
            try:
                cur = norm_nl(json.loads('"' + m.group(2) + '"'))
            except Exception:
                return m.group(0)
            if cur.strip() in mapping:
                count += 1
                enc_val = json.dumps(mapping[cur.strip()], ensure_ascii=False)[1:-1]
                return m.group(1) + enc_val + m.group(3)
            return m.group(0)
        return pat.sub(_sub, raw_text), count

    if skin_prefix_updates:
        core_skins = os.path.join(CORE, r"data\hulls\skins")
        mod_skins = os.path.join(MOD, r"data\hulls\skins")
        os.makedirs(mod_skins, exist_ok=True)
        touched = 0
        for fn in sorted(os.listdir(core_skins)):
            if not fn.endswith(".skin"):
                continue
            txt = norm_nl(open(os.path.join(core_skins, fn), "r", encoding="cp1252", errors="replace").read())
            new_txt, cnt = replace_json_field_values(txt, ("descriptionPrefix",), skin_prefix_updates)
            if cnt:
                with open(os.path.join(mod_skins, fn), "w", encoding="utf-8", newline="\n") as f:
                    f.write(new_txt)
                touched += 1
        print(f"  Updated data/hulls/skins/*.skin ({touched} files)")

    if mission_updates:
        by_mid = {}
        for mid, field, val in mission_updates:
            by_mid.setdefault(mid, {})[field] = val
        for mid, fields in sorted(by_mid.items()):
            core_md = os.path.join(CORE, "data", "missions", mid)
            mod_md = os.path.join(MOD, "data", "missions", mid)
            os.makedirs(mod_md, exist_ok=True)
            if "text" in fields:
                with open(os.path.join(mod_md, "mission_text.txt"), "w", encoding="utf-8", newline="\n") as f:
                    f.write(fields["text"] + "\n")
            if "title" in fields:
                d_txt = norm_nl(open(os.path.join(core_md, "descriptor.json"), "r", encoding="cp1252", errors="replace").read())
                enc_val = json.dumps(fields["title"], ensure_ascii=False)[1:-1]
                d_txt_new = re.sub(r'((?:"title"|\btitle)\s*:\s*")((?:[^"\\]|\\.)*)(")', lambda m: m.group(1) + enc_val + m.group(3), d_txt, count=1)
                with open(os.path.join(mod_md, "descriptor.json"), "w", encoding="utf-8", newline="\n") as f:
                    f.write(d_txt_new)
        print(f"  Updated data/missions/* ({len(by_mid)} missions)")

    for (rel, fields), mapping in json_label_updates.items():
        core_p = os.path.join(CORE, rel.replace("/", os.sep))
        mod_p = os.path.join(MOD, rel.replace("/", os.sep))
        txt = norm_nl(open(core_p, "r", encoding="cp1252", errors="replace").read())
        new_txt, cnt = replace_json_field_values(txt, fields, mapping)
        os.makedirs(os.path.dirname(mod_p), exist_ok=True)
        with open(mod_p, "w", encoding="utf-8", newline="\n") as f:
            f.write(new_txt)
        print(f"  Updated {rel} ({cnt} label replacements)")

    if faction_updates:
        n_fields = 0
        for fn, upd in sorted(faction_updates.items()):
            core_p = os.path.join(CORE, "data", "world", "factions", fn)
            mod_p = os.path.join(MOD, "data", "world", "factions", fn)
            core_txt = norm_nl(open(core_p, "r", encoding="cp1252", errors="replace").read())
            src_p = mod_p if os.path.exists(mod_p) else core_p
            enc_src = "utf-8" if os.path.exists(mod_p) else "cp1252"
            lines = norm_nl(open(src_p, "r", encoding=enc_src, errors="replace").read()).split("\n")
            core_lines = core_txt.split("\n")
            if len(lines) != len(core_lines):
                raise RuntimeError(f"Số dòng lệch ở file faction {fn}: mod={len(lines)} core={len(core_lines)}")
            for (li, kind, fkey), val in sorted(upd.items()):
                line = lines[li - 1]
                enc_val = json.dumps(val, ensure_ascii=False)[1:-1]
                if kind == "name":
                    pat = re.compile(r'("' + re.escape(fkey) + r'"\s*:\s*\{\s*"?name"?\s*:\s*")((?:[^"\\]|\\.)*)(")')
                else:
                    pat = re.compile(r'("' + re.escape(fkey) + r'"\s*:\s*")((?:[^"\\]|\\.)*)(")')
                new_line, cnt = pat.subn(lambda m: m.group(1) + enc_val + m.group(3), line)
                if cnt != 1:
                    raise RuntimeError(f"Không tìm thấy đúng 1 mục {fn}:L{li}:{kind}:{fkey} (thấy {cnt})")
                lines[li - 1] = new_line
                n_fields += 1
            os.makedirs(os.path.dirname(mod_p), exist_ok=True)
            with open(mod_p, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines))
        print(f"  Updated data/world/factions/* ({len(faction_updates)} files, {n_fields} fields)")

    if rules_updates:
        # Seed from current mod rules.csv so untouched rules (e.g. v3.4.0) are never reverted!
        rules_mod_path = os.path.join(MOD, r"data\campaign\rules.csv")
        ext_dir = os.path.join(RULES_WORK, "tr_external")
        os.makedirs(ext_dir, exist_ok=True)
        ext_path = os.path.join(ext_dir, "tr_ext_rules.json")
        if os.path.exists(rules_mod_path):
            merged_rules = load_mod_rules_map(rules_mod_path)
            merged_rules.update(rules_updates)
            prev_ext = dict(merged_rules)
        else:
            prev_ext = {}
            if os.path.exists(ext_path):
                prev_ext.update(json.load(open(ext_path, "r", encoding="utf-8")))
            prev_ext.update(rules_updates)
            merged_rules = {}
            for sub in ("tr_v250", "tr_p3b", "tr_p3c"):
                dpath = os.path.join(RULES_WORK, sub)
                if os.path.isdir(dpath):
                    for fn in sorted(os.listdir(dpath)):
                        if fn.endswith(".json"):
                            merged_rules.update(json.load(open(os.path.join(dpath, fn), "r", encoding="utf-8")))
            merged_rules.update(prev_ext)
        with open(ext_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(prev_ext, f, ensure_ascii=False, indent=2)
        write_rules_csv_aligned(
            r"data\campaign\rules.csv",
            rules_mod_path,
            merged_rules,
        )

    if askonia_updates:
        # Seed from current mod askoniaCrisis2.csv so untouched rules (e.g. v3.4.0) are never reverted!
        ask_mod_path = os.path.join(MOD, r"data\campaign\rules\askoniaCrisis2.csv")
        ask_cache = os.path.join(RULES_WORK, "tr_external", "tr_ext_askonia.json")
        os.makedirs(os.path.dirname(ask_cache), exist_ok=True)
        if os.path.exists(ask_mod_path):
            merged_ask = load_mod_rules_map(ask_mod_path)
        else:
            merged_ask = {}
            if os.path.exists(ask_cache):
                merged_ask.update(json.load(open(ask_cache, "r", encoding="utf-8")))
        merged_ask.update(askonia_updates)
        with open(ask_cache, "w", encoding="utf-8", newline="\n") as f:
            json.dump(merged_ask, f, ensure_ascii=False, indent=2)
        write_rules_csv_aligned(
            r"data\campaign\rules\askoniaCrisis2.csv",
            ask_mod_path,
            merged_ask,
        )

    if args.no_verify:
        print("\nĐã nhập xong (--no-verify).")
        return

    if args.only in ("all", "02_dich_moi") and not askonia_updates and not rules_updates:
        pass
    print("\n=== CHẠY ĐỦ 3 BỘ KIỂM TRA LOCAL ===")
    cmds = [
        [sys.executable, os.path.join(SCRATCH, "verify_data.py")],
        [sys.executable, os.path.join(RULES_WORK, "verify_rules.py")],
        [
            JAVA_EXE,
            "-Dfile.encoding=UTF-8",
            "-cp",
            ";".join([
                os.path.join(CORE, "json.jar"),
                os.path.join(CORE, "starfarer.api.jar"),
                os.path.join(CORE, "log4j-1.2.9.jar"),
                os.path.join(MOD, r"jars\VietHoaMoTa.jar"),
                SCRATCH,
            ]),
            "VerifyMod",
        ],
    ]
    for cmd in cmds:
        print(">>", " ".join(cmd))
        res = subprocess.run(cmd)
        if res.returncode != 0:
            raise SystemExit(res.returncode)
    print("\nHOÀN TẤT: Nhập ngược và kiểm tra 3/3 bộ verify đều 0 ERRORS!")


if __name__ == "__main__":
    main()
