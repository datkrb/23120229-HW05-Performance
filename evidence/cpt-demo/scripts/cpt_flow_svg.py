"""HW05 P07 — vẽ flow chart CPT thành SVG (cùng nội dung khối Mermaid trong design/continuous-perf-testing.md),
vì máy không có mermaid-cli/Graphviz và không cài gói mới. PNG: node _tools/HW05/render_png.mjs <out_dir> <html_dir>.
Dùng: python -I -X utf8 _tools/HW05/cpt_flow_svg.py <html_dir>
"""
import sys
from html import escape
from pathlib import Path

W, H = 1180, 1300
BOX_W, BOX_H = 330, 58
# id: (cx, cy, kind, text)   kind: box | dec | end | warn
N = {
    "poll": (330, 50, "box", "Poll read-only 15 phút: git ls-remote\nmain + refs/pull/* (repo SUT không có quyền ghi)"),
    "new": (330, 145, "dec", "SHA mới?"),
    "diff": (330, 245, "box", "git fetch vào clone riêng của runner\ngit diff --name-only baseline_sha..sha"),
    "cls": (330, 340, "box", "Phân loại tệp: runtime closure (require từ\nserver.js) + package*.json + cấu hình chạy"),
    "touch": (330, 440, "dec", "Chạm nhóm RUN?"),
    "level": (330, 540, "box", "Chọn mức: L1 smoke mỗi thay đổi; deps/DB → thêm L3\n(L2 nightly, L4 soak trước release theo lịch)"),
    "env": (330, 635, "box", "Môi trường: AC, máy rảnh, reset_sut.ps1\n(restart + seed DB, kiểm 5 SP), pool user setUp"),
    "run": (330, 725, "box", "Chạy JMeter non-GUI + monitor backend/JVM/máy\n→ .jtl + dashboard (artifact)"),
    "valid": (330, 820, "dec", "Run hợp lệ?"),
    "gate": (330, 920, "box", "p95_regression.py theo label, cùng pha,\nbaseline = trung vị 3 run đã chấp nhận\n> 20% VÀ > 10 ms, ≥ 200 mẫu/label"),
    "reg": (330, 1025, "dec", "REGRESSION?"),
    "ok": (330, 1130, "end", "OK: lưu artifact; run vào cửa sổ baseline\n(không bao giờ tự nhận run REGRESSION)"),
    "skip": (800, 440, "end", "SKIP: ghi decisions.jsonl\n(sha, tệp, nhóm, lý do)"),
    "inv": (800, 820, "warn", "INVALID (lỗi JMeter, CPU máy > 85%,\nthiếu mẫu): chạy lại 1 lần, rồi báo hạ tầng"),
    "rerun": (800, 1025, "box", "Xác nhận: reset + chạy lại L1"),
    "still": (800, 1130, "dec", "Vẫn REGRESSION\ncùng label?"),
    "flaky": (1060, 1230, "end", "Ghi flaky\n(đếm nhiễu)"),
    "alert": (640, 1230, "warn", "Báo: issue ở repo của mình + artifact;\nbaseline giữ nguyên, người duyệt quyết"),
}
E = [("poll", "new", ""), ("new", "diff", "có"), ("diff", "cls", ""), ("cls", "touch", ""), ("touch", "level", "có"),
     ("touch", "skip", "không"), ("level", "env", ""), ("env", "run", ""), ("run", "valid", ""), ("valid", "gate", "có"),
     ("valid", "inv", "không"), ("gate", "reg", ""), ("reg", "ok", "không"), ("reg", "rerun", "có"), ("rerun", "still", ""),
     ("still", "alert", "có"), ("still", "flaky", "không")]
FILL = {"box": "#eef3fb", "dec": "#fff6db", "end": "#e8f5ea", "warn": "#fdecea"}
STROKE = {"box": "#3d6fb6", "dec": "#b98a00", "end": "#2e7d32", "warn": "#c62828"}


def size(k, t):
    lines = t.split("\n")
    w = max(150, max(len(x) for x in lines) * 6.6 + 30) if k != "dec" else 170
    return w, (BOX_H if k != "dec" else 70) + max(0, len(lines) - 2) * 16


def anchor(a, b):
    (x1, y1, k1, t1), (x2, y2, k2, t2) = N[a], N[b]
    w1, h1 = size(k1, t1)
    w2, h2 = size(k2, t2)
    if abs(x1 - x2) < 5:
        return (x1, y1 + h1 / 2, x2, y2 - h2 / 2) if y2 > y1 else (x1, y1 - h1 / 2, x2, y2 + h2 / 2)
    if abs(y1 - y2) < 5:
        return (x1 + w1 / 2, y1, x2 - w2 / 2, y2) if x2 > x1 else (x1 - w1 / 2, y1, x2 + w2 / 2, y2)
    return (x1, y1 + h1 / 2, x2, y2 - h2 / 2)


def node_svg(k, cx, cy, t):
    w, h = size(k, t)
    s = []
    if k == "dec":
        s.append(f'<polygon points="{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}" fill="{FILL[k]}" stroke="{STROKE[k]}" stroke-width="1.6"/>')
    else:
        r = 22 if k == "end" else 6
        s.append(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{r}" fill="{FILL[k]}" stroke="{STROKE[k]}" stroke-width="1.6"/>')
    lines = t.split("\n")
    y0 = cy - (len(lines) - 1) * 8
    for i, ln in enumerate(lines):
        s.append(f'<text x="{cx}" y="{y0 + i * 16 + 4}" text-anchor="middle" font-size="12.5">{escape(ln)}</text>')
    return "".join(s)


def main(html_dir):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Segoe UI, Arial, sans-serif">',
             '<defs><marker id="a" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#555"/></marker></defs>',
             f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    for a, b, lab in E:
        x1, y1, x2, y2 = anchor(a, b)
        if abs(x1 - x2) > 5 and abs(y1 - y2) > 5:  # gấp khúc: đi dọc rồi ngang
            d = f"M{x1},{y1} L{x1},{(y1 + y2) / 2} L{x2},{(y1 + y2) / 2} L{x2},{y2}"
        else:
            d = f"M{x1},{y1} L{x2},{y2}"
        parts.append(f'<path d="{d}" fill="none" stroke="#555" stroke-width="1.4" marker-end="url(#a)"/>')
        if lab:
            parts.append(f'<text x="{(x1 + x2) / 2 + 8}" y="{(y1 + y2) / 2 - 5}" font-size="12" fill="#333" font-style="italic">{lab}</text>')
    # vòng quay lại poll
    parts.append('<path d="M 245,145 L 70,145 L 70,50 L 155,50" fill="none" stroke="#999" stroke-dasharray="4 3" stroke-width="1.2" marker-end="url(#a)"/>')
    parts.append('<text x="78" y="138" font-size="12" fill="#555" font-style="italic">không → chờ</text>')
    for cx, cy, k, t in N.values():
        parts.append(node_svg(k, cx, cy, t))
    parts.append('<text x="20" y="1290" font-size="11" fill="#777">HW05 23120229 — mô hình CPT cho eshop-sut (design/continuous-perf-testing.md). L1 = Load plan, 100 VU, think 1–3 s, ramp 30 s + giữ 180 s.</text>')
    parts.append("</svg>")
    d = Path(html_dir)
    d.mkdir(parents=True, exist_ok=True)
    (d / "cpt-flow.html").write_text('<!doctype html><meta charset="utf-8"><body style="margin:0"><div id="card" style="display:inline-block">'
                                     + "".join(parts) + "</div></body>", encoding="utf-8")
    (d / "cpt-flow.svg").write_text("".join(parts), encoding="utf-8")
    print("wrote", d / "cpt-flow.html")


if __name__ == "__main__":
    main(sys.argv[1])
