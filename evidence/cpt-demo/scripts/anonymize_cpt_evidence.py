"""HW05 P08 — ẩn danh đường dẫn tệp của PR công khai trong evidence/cpt-demo/ (tên thư mục/tệp chứa tên riêng của sinh viên khác).
Giữ nguyên đường dẫn liên quan SUT (backend/**, frontend-*/**, deploy/**, tệp gốc cấu hình); tệp khác → '<dir>/…/*.<ext>' với <dir> chỉ giữ
khi là tên chung trong ALLOW, nếu không thì 'thư-mục-khác'. Quyết định gating không đổi (các tệp này đều SKIP / không khớp).
Bản thô giữ ngoài repo: _tools/HW05/work/p07-cpt-demo/upstream-prs.json.
Dùng: python -I -X utf8 _tools/HW05/anonymize_cpt_evidence.py HW05/evidence/cpt-demo
"""
import json
import os
import re
import sys
from pathlib import Path

KEEP = re.compile(r"^(backend/|frontend-(web|admin|mobile)/|deploy/|compose\.yaml$|Dockerfile$|run_servers\.sh$|start\.ps1$|\.env[^/]*$|"
                  r"package(-lock)?\.json$|README\.md$|api_specification\.md$|setup_guide\.md$|\.gitignore$|\.dockerignore$|"
                  r"EShop_[A-Za-z0-9_]+\.json$|playwright\.config\.ts$|tsconfig\.json$)")
ALLOW = {".github", "tests", "docs", "Plan", "Proposal", "Weekly_Reports", "Materials", "contract_testing", "demo", "alert", "evidence"}
# Token tên riêng (mỗi dòng một token) đọc từ tệp CỤC BỘ ngoài repo, để mã nộp không chứa tên người khác (P09).
# Mặc định _tools/HW05/work/p09-history/name-tokens.txt; đổi bằng biến môi trường HW05_NAME_TOKENS. Thiếu tệp → không lọc thêm.
_TOK = Path(os.environ.get("HW05_NAME_TOKENS", "D:/KI7/testing/_tools/HW05/work/p09-history/name-tokens.txt"))
_NAMES = [t.strip() for t in _TOK.read_text(encoding="utf-8").splitlines() if t.strip()] if _TOK.exists() else []
NAMEISH = re.compile("|".join(map(re.escape, _NAMES)), re.I) if _NAMES else re.compile(r"(?!x)x")


def anon(p):
    if KEEP.match(p) and not NAMEISH.search(p.split("/")[-1] if p.startswith("backend/") else ""):
        return p
    top = p.split("/")[0] if "/" in p else ""
    ext = Path(p).suffix or "(không đuôi)"
    return f"{top if top in ALLOW else 'thư-mục-khác'}/…/*{ext}" if top else f"tệp-gốc-khác*{ext}"


def walk(o):
    if isinstance(o, dict):
        return {k: (anon(v) if k == "filename" and isinstance(v, str) else walk(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [anon(x) if isinstance(x, str) and "/" in x and not x.startswith(("HW05", "_tools", "http")) else walk(x) for x in o]
    return o


if __name__ == "__main__":
    d = Path(sys.argv[1])
    for name in ("upstream-prs.json", "results.json"):
        p = d / name
        data = walk(json.loads(p.read_text(encoding="utf-8")))
        if name == "upstream-prs.json":
            data["source"] += "; đường dẫn ngoài SUT đã ẩn danh bởi anonymize_cpt_evidence.py (P08)"
        p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(name, "đã ẩn danh; kiểm còn tên bằng _tools/HW05/p09_scan_names.py")
