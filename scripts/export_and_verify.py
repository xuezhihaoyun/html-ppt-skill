#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""export_and_verify.py — 第 3 层质量门禁 v2：
单次 Chrome CDP 全页 DOM 几何/对比度/破图审计 + 精确 16:9 PDF 同步导出 + PyMuPDF 核验 + 全景拼图 overview.jpg。

用法：
  python3 scripts/export_and_verify.py <deck.html> [--pdf out.pdf] [--render 1,mid,last] [--overview] [--out-dir /tmp/html_ppt_verify]

检查项：
1. 静态检查：禁止本机绝对路径（/Users/、C:\\）、禁止外部 CDN CSS/JS/图片依赖、统计 HTML .slide 数量。
2. 单次 Chrome CDP 会话（100% 全页覆盖，零 VLM Token）：
   - 自动检测每一页的垂直/水平溢出（scrollHeight/scrollWidth）、元素越出 1600×900 舞台边界、WCAG 低对比度（<3.0）、破损图片；
   - 同一次会话内调用 Page.printToPDF 导出精确 16.667×9.375 in (16:9) PDF（比独立冷启动快 2×+）；
   - 若 CDP 端口启动受限，自动平滑回退到 --headless=new --print-to-pdf。
3. PDF 核验（PyMuPDF / fitz）：核对 PDF 页数 == HTML 页数、0 空白页、按需渲染抽样 PNG 与全景总览拼图 overview.jpg。
"""
import argparse
import base64
import json
import os
import re
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

CHROME_MAC = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def static_check(html_path: Path) -> tuple[int, list[str]]:
    text = html_path.read_text(encoding="utf-8")
    issues = []

    slide_count = len(re.findall(r'<section\b[^>]*\bclass="[^"]*\bslide\b', text))
    iframe_count = len(re.findall(r'<iframe\b[^>]*\bclass="[^"]*\bframe\b', text))
    expected_pages = slide_count or iframe_count
    if expected_pages == 0:
        issues.append("未检测到 .slide 或 iframe.frame 页面容器")

    for pat, msg in [
        (r'''(?:src|href)=["'](?:/Users/|/home/|file://|[A-Za-z]:\\)''', "存在本机绝对路径引用"),
        (r'''<link\b[^>]*href=["'](?:https?:)?//''', "存在外部 CSS/字体 <link> 依赖"),
        (r'''<script\b[^>]*src=["'](?:https?:)?//''', "存在外部 JS <script> 依赖"),
        (r'''<img\b[^>]*src=["'](?!data:)(?:[^"']+\.(?:png|jpe?g|svg|gif|webp))["']''', "存在未内嵌 Base64 的图片路径"),
    ]:
        if re.search(pat, text, re.I):
            issues.append(msg)

    return expected_pages, issues


# ── Minimal zero-dependency RFC 6455 WebSocket client for Chrome CDP ──
def _recv_exact(sock: socket.socket, n: int) -> bytes:
    out = bytearray()
    while len(out) < n:
        chunk = sock.recv(n - len(out))
        if not chunk:
            raise EOFError("CDP WebSocket closed")
        out.extend(chunk)
    return bytes(out)


class _CDPClient:
    def __init__(self, ws_url: str):
        m = re.match(r"ws://([^:/]+):(\d+)(/.*)", ws_url)
        if not m:
            raise ValueError(f"Invalid CDP ws_url: {ws_url}")
        host, port, path = m.group(1), int(m.group(2)), m.group(3)
        self.sock = socket.create_connection((host, port), timeout=20)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((
            f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        ).encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self.seq = 0

    def _send(self, text: str) -> None:
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        self.sock.sendall(header + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def _recv(self) -> str:
        while True:
            b1, b2 = _recv_exact(self.sock, 2)
            op, masked, n = b1 & 0x0F, b2 & 0x80, b2 & 0x7F
            if n == 126:
                n = struct.unpack("!H", _recv_exact(self.sock, 2))[0]
            elif n == 127:
                n = struct.unpack("!Q", _recv_exact(self.sock, 8))[0]
            mk = _recv_exact(self.sock, 4) if masked else b""
            payload = _recv_exact(self.sock, n)
            if masked:
                payload = bytes(b ^ mk[i % 4] for i, b in enumerate(payload))
            if op == 0x1:
                return payload.decode("utf-8")
            if op == 0x8:
                raise EOFError("CDP closed")

    def call(self, method: str, params: dict = None) -> dict:
        self.seq += 1
        cid = self.seq
        self._send(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self._recv())
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})

    def close(self) -> None:
        try:
            self.sock.close()
        except Exception:
            pass


CDP_AUDIT_JS = r"""(() => {
  function parseRgb(s){
    const m = (s || '').match(/[\d.]+/g);
    if (!m || m.length < 3) return null;
    const a = m.length >= 4 ? Number(m[3]) : 1;
    if (a === 0) return null;
    return [Number(m[0]), Number(m[1]), Number(m[2])];
  }
  function lum(rgb){
    const a = rgb.map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2];
  }
  function contrast(c1, c2){
    const l1 = lum(c1), l2 = lum(c2);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }
  const slides = [...document.querySelectorAll('.slide')];
  if (!slides.length) return [];
  // Temporarily reveal all slides & beats in static print-like geometry for 100% coverage
  document.body.classList.add('static');
  const prevStyles = slides.map(s => [s.style.position, s.style.opacity, s.style.display, s.style.transform]);
  slides.forEach(s => { s.style.position = 'relative'; s.style.opacity = '1'; s.style.display = 'block'; s.style.transform = 'none'; });

  const findings = [];
  slides.forEach((sl, idx) => {
    const pno = idx + 1;
    const sr = sl.getBoundingClientRect();
    sl.querySelectorAll('.card,.panel,.shot,.evidence-item,.fact-node,.result-node,.decision-node,.legal-entity,.quote-box,.compare-side,.stat-box,.tl-item,.kv-item,.icon-item').forEach(el => {
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      if (el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 8) {
        findings.push({page: pno, type: 'OVERFLOW_Y', px: el.scrollHeight - el.clientHeight, text: el.textContent.trim().slice(0, 28)});
      }
      if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 8) {
        findings.push({page: pno, type: 'OVERFLOW_X', px: el.scrollWidth - el.clientWidth, text: el.textContent.trim().slice(0, 28)});
      }
      const r = el.getBoundingClientRect();
      if (r.bottom > sr.bottom + 6 || r.right > sr.right + 6) {
        findings.push({page: pno, type: 'OUT_OF_BOUNDS', overflow_px: Math.round(Math.max(r.bottom - sr.bottom, r.right - sr.right)), text: el.textContent.trim().slice(0, 28)});
      }
      if (el.textContent.trim()) {
        const fg = parseRgb(cs.color), bg = parseRgb(cs.backgroundColor);
        if (fg && bg) {
          const cr = contrast(fg, bg);
          if (cr < 3.0) {
            findings.push({page: pno, type: 'LOW_CONTRAST', ratio: Number(cr.toFixed(2)), text: el.textContent.trim().slice(0, 28)});
          }
        }
      }
    });
    sl.querySelectorAll('img').forEach(im => {
      if (!im.complete || im.naturalWidth === 0) {
        findings.push({page: pno, type: 'BROKEN_IMAGE', src: (im.getAttribute('src') || '').slice(0, 40)});
      }
    });
  });

  slides.forEach((s, idx) => {
    const [pos, op, disp, tr] = prevStyles[idx];
    s.style.position = pos; s.style.opacity = op; s.style.display = disp; s.style.transform = tr;
  });
  return findings;
})()"""


def export_pdf_cli_fallback(html_path: Path, pdf_path: Path) -> None:
    chrome = Path(CHROME_MAC)
    if not chrome.exists():
        raise FileNotFoundError(f"未找到 Chrome：{CHROME_MAC}")
    file_url = "file://" + quote(str(html_path.resolve()))
    cmd = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path.resolve()}",
        file_url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"Chrome 导出 PDF 失败：{res.stderr[:400]}")


def cdp_audit_and_export(html_path: Path, pdf_path: Path, run_audit: bool = True) -> list[str]:
    """Single-pass Chrome CDP: 100% DOM geometry/contrast/image audit + exact 16:9 PDF export."""
    chrome = Path(CHROME_MAC)
    if not chrome.exists():
        raise FileNotFoundError(f"未找到 Chrome：{CHROME_MAC}")

    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()

    issues = []
    with tempfile.TemporaryDirectory(prefix="htmlppt_cdp_") as prof:
        proc = subprocess.Popen(
            [
                str(chrome),
                "--headless=new",
                "--disable-gpu",
                f"--remote-debugging-port={port}",
                f"--user-data-dir={prof}",
                "--no-first-run",
                "--no-default-browser-check",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            ws_url = None
            for _ in range(60):
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1) as resp:
                        for tab in json.loads(resp.read().decode()):
                            if tab.get("type") == "page" and tab.get("webSocketDebuggerUrl"):
                                ws_url = tab["webSocketDebuggerUrl"]
                                break
                    if ws_url:
                        break
                except Exception:
                    time.sleep(0.05)
            if not ws_url:
                raise RuntimeError("CDP debugging endpoint unavailable")

            cdp = _CDPClient(ws_url)
            try:
                cdp.call("Page.enable")
                cdp.call("Emulation.setDeviceMetricsOverride", {
                    "width": 1600, "height": 900, "deviceScaleFactor": 1, "mobile": False
                })
                file_url = "file://" + quote(str(html_path.resolve())) + "?static=1"
                cdp.call("Page.navigate", {"url": file_url})
                for _ in range(60):
                    st = cdp.call("Runtime.evaluate", {"expression": "document.readyState", "returnByValue": True})
                    if st.get("result", {}).get("value") == "complete":
                        break
                    time.sleep(0.03)

                if run_audit:
                    res = cdp.call("Runtime.evaluate", {"expression": CDP_AUDIT_JS, "returnByValue": True})
                    findings = res.get("result", {}).get("value") or []
                    print(f"CDP 全页几何审计：发现 {len(findings)} 处布局/对比度/图片异常")
                    for f in findings:
                        issues.append(f"第 {f.get('page')} 页 [{f.get('type')}]: {json.dumps(f, ensure_ascii=False)}")

                pdf_res = cdp.call("Page.printToPDF", {
                    "paperWidth": 16.667,
                    "paperHeight": 9.375,
                    "marginTop": 0, "marginBottom": 0, "marginLeft": 0, "marginRight": 0,
                    "printBackground": True,
                    "preferCSSPageSize": True,
                })
                pdf_path.write_bytes(base64.b64decode(pdf_res["data"]))
            finally:
                cdp.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
    return issues


def stitch_overview(doc, out_jpg: Path, cols: int = 3) -> None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("WARN: 未安装 Pillow，跳过全景总览拼图 overview.jpg 生成")
        return
    imgs = []
    for idx in range(len(doc)):
        pix = doc[idx].get_pixmap(dpi=60)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples).resize((560, 315), Image.LANCZOS)
        dr = ImageDraw.Draw(im)
        dr.rectangle([8, 8, 54, 32], fill=(20, 34, 59))
        dr.text((15, 13), f"P{idx + 1}", fill=(255, 255, 255))
        imgs.append(im)
    if not imgs:
        return
    c = min(cols, len(imgs))
    rows = (len(imgs) + c - 1) // c
    pad = 14
    canvas = Image.new("RGB", (c * 560 + (c + 1) * pad, rows * 315 + (rows + 1) * pad), (226, 232, 240))
    for idx, im in enumerate(imgs):
        r, col = divmod(idx, c)
        canvas.paste(im, (pad + col * (560 + pad), pad + r * (315 + pad)))
    canvas.save(out_jpg, format="JPEG", quality=86)
    print(f"  已生成全景总览拼图：{out_jpg}")


def verify_pdf(pdf_path: Path, expected_pages: int, render_spec: str, out_dir: Path, make_overview: bool) -> list[str]:
    issues = []
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print("WARN: 未安装 PyMuPDF (fitz)，跳过 PDF 页数/空白页核验与 PNG 渲染")
        return issues

    doc = fitz.open(str(pdf_path))
    actual = len(doc)
    print(f"PDF 核验：{pdf_path.name} 共 {actual} 页（HTML 预期 {expected_pages} 页）")
    if expected_pages and actual != expected_pages:
        issues.append(f"页数不一致：HTML={expected_pages}，PDF={actual}（请检查是否存在溢出分页）")

    blank_pages = []
    for idx in range(actual):
        page = doc[idx]
        if not page.get_text().strip() and not page.get_images() and len(page.get_drawings()) < 2:
            blank_pages.append(idx + 1)
    if blank_pages:
        issues.append(f"检测到疑似空白页：{blank_pages}")

    if render_spec or make_overview:
        out_dir.mkdir(parents=True, exist_ok=True)

    if make_overview:
        stitch_overview(doc, out_dir / "overview.jpg")

    if render_spec:
        pages_to_render = []
        for token in render_spec.split(","):
            t = token.strip().lower()
            if not t:
                continue
            if t == "last":
                pages_to_render.append(actual)
            elif t == "mid":
                pages_to_render.append(max(1, actual // 2))
            elif t.isdigit():
                pno = int(t)
                if 1 <= pno <= actual:
                    pages_to_render.append(pno)
        for pno in sorted(set(pages_to_render)):
            out_png = out_dir / f"p{pno:02d}.png"
            doc[pno - 1].get_pixmap(dpi=130).save(str(out_png))
            print(f"  已渲染目检图：{out_png}")

    doc.close()
    return issues


def main() -> int:
    ap = argparse.ArgumentParser(description="HTML PPT 第 3 层门禁 v2：单次 CDP 全页审计 + 16:9 PDF 导出 + 全景拼图")
    ap.add_argument("html", help="单文件 HTML 路径")
    ap.add_argument("--pdf", help="输出 PDF 路径（默认与 HTML 同名 .pdf）")
    ap.add_argument("--render", default="1,mid,last", help="渲染目检页码，逗号分隔，支持 mid/last，空串跳过")
    ap.add_argument("--overview", action="store_true", help="生成全部页面的离线全景拼图 overview.jpg")
    ap.add_argument("--out-dir", default="/tmp/html_ppt_verify", help="目检 PNG / overview.jpg 输出目录")
    ap.add_argument("--no-pdf", action="store_true", help="仅做静态检查，不导出 PDF")
    ap.add_argument("--no-cdp-audit", action="store_true", help="跳过 CDP DOM 几何审计，仅导出 PDF")
    args = ap.parse_args()

    html_path = Path(args.html).resolve()
    if not html_path.is_file():
        print(f"ERROR: 找不到文件 {html_path}")
        return 1

    expected_pages, issues = static_check(html_path)
    print(f"静态检查：检测到 {expected_pages} 页")

    if not args.no_pdf:
        pdf_path = Path(args.pdf).resolve() if args.pdf else html_path.with_suffix(".pdf")
        try:
            issues.extend(cdp_audit_and_export(html_path, pdf_path, run_audit=not args.no_cdp_audit))
        except Exception as exc:
            print(f"WARN: CDP 模式回退至标准 CLI 打印（原因：{exc}）")
            export_pdf_cli_fallback(html_path, pdf_path)
        issues.extend(verify_pdf(pdf_path, expected_pages, args.render, Path(args.out_dir), args.overview))

    if issues:
        print("\n❌ 质量门禁未通过：")
        for x in issues:
            print(f"  - {x}")
        return 1

    print("\n✅ 第 3 层质量门禁全部通过（0 错误）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
