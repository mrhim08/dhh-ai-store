#!/usr/bin/env python3
"""Đóng gói packs/<id>/ thành dist/<id>-<version>.zip và cập nhật index.json.

Chỉ dùng stdlib. Zip tái lập được: thứ tự tệp cố định, mtime cố định, quyền cố định,
không thư mục bọc (javis-pack.yaml nằm ở gốc zip).
Dùng: python3 tools/build.py
"""
import datetime
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
ID_RE = re.compile(r"^dhh\.[a-z0-9][a-z0-9._-]{0,59}$")

# Siêu dữ liệu trong index. Manifest là yaml đầy đủ nên không đọc lại bằng stdlib:
# điền tay ở đây, rồi kiểm id và version khớp manifest.
PACKS = {
    "dhh.tu-hoc": {
        "version": "1.0.0",
        "kind": "skill",
        "tier": "data",
        "category": "ai",
        "name": {"vi": "Tự học: phản biện 5 vòng trước khi ghi bài",
                 "en": "Self-learning: 5-round self-critique before saving a lesson"},
        "description": {
            "vi": "Dặn cộng sự tự phản biện 5 vòng (bằng chứng, phản ví dụ, xung đột luật, nguồn độc, hậu quả) trước khi ghi JAVIS_LESSON.",
            "en": "Makes the assistant critique itself in 5 rounds (evidence, counterexample, rule conflict, poisoned source, cost of being wrong) before writing a JAVIS_LESSON."},
    },
    "dhh.soat-rui-ro": {
        "version": "1.0.0",
        "kind": "skill",
        "tier": "data",
        "category": "ai",
        "name": {"vi": "Soát rủi ro cho việc không phải mã",
                 "en": "Risk review for non-code work"},
        "description": {
            "vi": "Dặn vai kiểm 09 soát việc không phải mã theo tình huống khai thác cụ thể: tài sản, đường đi dữ liệu, bằng chứng, mức.",
            "en": "Makes the 09 reviewer assess non-code work by concrete exploitation scenarios: assets, data flow, evidence, severity."},
    },
}


def build_zip(pack_dir: Path, out: Path) -> None:
    files = sorted(p for p in pack_dir.rglob("*") if p.is_file())
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in files:
            zi = zipfile.ZipInfo(p.relative_to(pack_dir).as_posix(), FIXED_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 3
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, p.read_bytes(), compresslevel=9)


def main() -> int:
    index_path = ROOT / "index.json"
    old = {}
    if index_path.is_file():
        old = {p["id"]: p for p in json.loads(index_path.read_text("utf-8")).get("packs", [])}
    packs = []
    for pid, meta in PACKS.items():
        if not ID_RE.match(pid):
            sys.exit(f"id phải bắt đầu bằng 'dhh.': {pid}")
        pack_dir = ROOT / "packs" / pid
        manifest = (pack_dir / "javis-pack.yaml").read_text("utf-8")
        if not re.search(rf"^id: {re.escape(pid)}$", manifest, re.M) or \
           not re.search(rf"^version: {re.escape(meta['version'])}$", manifest, re.M):
            sys.exit(f"manifest của {pid} không khớp id/version trong build.py")
        rel = f"dist/{pid}-{meta['version']}.zip"
        out = ROOT / rel
        build_zip(pack_dir, out)
        data = out.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        prev = old.get(pid, {})
        # Giữ ngày cũ nếu nội dung không đổi, để index.json cũng tái lập được.
        if prev.get("download", {}).get("sha256") == sha and prev.get("updated"):
            updated = prev["updated"]
        else:
            updated = datetime.date.today().isoformat()
        packs.append({
            "id": pid,
            "name": meta["name"],
            "description": meta["description"],
            "version": meta["version"],
            "kind": meta["kind"],
            "tier": meta["tier"],
            "category": meta["category"],
            "author": {"name": "DHH"},
            "updated": updated,
            "download": {"url": rel, "sha256": sha, "size": len(data)},
        })
        print(f"{pid} {meta['version']} sha256={sha} size={len(data)}")
    index = {"format": "javis-pack-index", "format_version": 1,
             "store": {"name": "DHH Store", "url": "https://github.com/mrhim08/dhh-ai-store"},
             "packs": packs}
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", "utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
