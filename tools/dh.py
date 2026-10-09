#!/usr/bin/env python3
"""dh - luu bai hoc de xem lai offline. Mot bai = mot thu muc, dung hai file.

    dh save [url]      Mo trinh duyet, ban luot, dong cua so -> tu luu thanh 1 bai
    dh list            Liet ke cac bai da luu
    dh open <so|ten>   Xem lai y het ban that (slide chay duoc)
    dh read <so|ten>   Mo ban doc nhanh (mot file, anh nhung san)

    dh session-export <file.json>   Xuat phien dang nhap ra file de dua may khac
    dh session-import <file.json>   Nap phien dang nhap tu file vao may nay

    dh install         Tao lai lenh `dh` tro dung ve ban cai nay
"""
import sys, json, base64, re, html, shutil, pathlib, urllib.parse, collections
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
LESSONS = ROOT / "lessons"
PROFILE = ROOT / "browser-profile"
LESSONS.mkdir(parents=True, exist_ok=True)

DROP_H = {"content-encoding", "content-length", "transfer-encoding",
          "content-security-policy", "content-security-policy-report-only",
          "cross-origin-opener-policy", "cross-origin-embedder-policy",
          "strict-transport-security", "x-frame-options", "report-to", "nel"}
TRACK = re.compile(r"(google-analytics|googletagmanager|doubleclick|facebook\.net|hotjar"
                   r"|sentry\.io|clarity\.ms|segment\.io|posthog|cookiebot|adservice)", re.I)
EXT_CT = {".css": "text/css", ".js": "text/javascript", ".mjs": "text/javascript",
          ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png",
          ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
          ".webp": "image/webp", ".ico": "image/x-icon", ".woff2": "font/woff2",
          ".woff": "font/woff", ".ttf": "font/ttf", ".html": "text/html"}


def ct_from_url(u):
    p = urllib.parse.urlparse(u).path.lower()
    return next((c for e, c in EXT_CT.items() if p.endswith(e)), None)


def load_har(path):
    """Doc HAR -> {url: (status, headers, body)}.

    Mot URL thuong duoc ghi nhieu lan va cac ban KHONG giong nhau: co ban thieu
    content-type. Chromium tu choi ap dung stylesheet khong khai bao text/css,
    nen phai cham diem va chon ban day du nhat, dong thoi suy kieu tu duoi file.
    """
    har = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    best, docs = {}, []
    for e in har["log"]["entries"]:
        u, r = e["request"]["url"], e.get("response", {})
        c = r.get("content", {}) or {}
        if c.get("text") is None or not r.get("status"):
            continue
        body = (base64.b64decode(c["text"]) if c.get("encoding") == "base64"
                else c["text"].encode("utf-8", "replace"))
        hdr = {h["name"].lower(): h["value"] for h in r.get("headers", [])
               if h["name"].lower() not in DROP_H}
        hdr["access-control-allow-origin"] = "*"
        if not hdr.get("content-type"):
            g = ct_from_url(u)
            if g:
                hdr["content-type"] = g
        score = (r["status"] == 200, bool(hdr.get("content-type")), len(body))
        if u not in best or score > best[u][0]:
            best[u] = (score, r["status"], hdr, body)
        if r["status"] == 200 and "text/html" in (c.get("mimeType") or "") and u not in docs:
            docs.append(u)
    return {u: v[1:] for u, v in best.items()}, docs


def prune_har(src, dst, keep=None):
    """Giu lai dung nhung gi bai nay thuc su dung: bo tracker, ban ghi trung lap,
    va moi thu khong duoc yeu cau khi phat lai chinh bai do."""
    har = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
    seen, out = set(), []
    for e in har["log"]["entries"]:
        u = e["request"]["url"]
        if TRACK.search(u) or u in seen or (keep is not None and u not in keep):
            continue
        c = e.get("response", {}).get("content", {}) or {}
        if c.get("text") is None:
            continue
        seen.add(u)
        out.append(e)
    har["log"]["entries"] = out
    pathlib.Path(dst).write_text(json.dumps(har), encoding="utf-8")
    return len(out)


def router(REC, used=None):
    def h(route):
        u = route.request.url
        rec = REC.get(u)
        if rec:
            if used is not None:
                used.add(u)
            route.fulfill(status=rec[0], headers=rec[1], body=rec[2])
        else:
            route.abort()
    return h


EXTRACT = r"""async () => {
  // Go vo cac the boc (site hay boc anh trong <button> de phong to) roi bo chrome
  ['script','style','noscript','iframe','input'].forEach(t =>
    document.querySelectorAll(t).forEach(e => e.remove()));
  ['button','form','svg','label'].forEach(t =>
    document.querySelectorAll(t).forEach(e => {
      if (e.querySelector('img')) while (e.firstChild) e.parentNode.insertBefore(e.firstChild, e);
      e.remove(); }));
  ['nav','header','footer','aside'].forEach(t =>
    document.querySelectorAll(t).forEach(e => e.remove()));

  const scope = document.querySelectorAll('.slide').length
              ? [...document.querySelectorAll('.slide')] : [document.body];
  const SEL = 'h1,h2,h3,h4,h5,h6,p,ul,ol,pre,img,table,blockquote,figure';
  const seen = new Set(); const parts = [];
  for (const root of scope) {
    const blocks = [];
    root.querySelectorAll(SEL).forEach(e => {
      if (blocks.some(b => b.contains(e))) return;
      const t = (e.textContent || '').trim();
      if (!t && e.tagName !== 'IMG' && !e.querySelector('img')) return;
      blocks.push(e);
    });
    for (const e of blocks) {
      const hasImg = e.tagName === 'IMG' || e.querySelector('img');
      const key = e.tagName + '|' + (e.textContent || '').trim().slice(0, 120);
      if (!hasImg && seen.has(key)) continue;   // khoi co anh thuong khong co chu
      seen.add(key);                            // -> cung khoa -> se bi loai oan
      parts.push(e.outerHTML);
    }
  }
  let out = parts.join('\n');

  // Nhung anh thanh data: URI de doc.html tu chay mot minh
  const srcs = [...new Set([...out.matchAll(/src="([^"]+)"/g)].map(m => m[1]))]
                 .filter(s => !s.startsWith('data:'));
  for (const s of srcs) {
    try {
      const r = await fetch(s); if (!r.ok) continue;
      const blob = await r.blob();
      if (blob.size > 3_000_000) continue;
      const d = await new Promise(res => { const f = new FileReader();
        f.onload = () => res(f.result); f.readAsDataURL(blob); });
      out = out.split('src="' + s + '"').join('src="' + d + '"');
    } catch (_) {}
  }
  return {html: out, title: document.title || ''};
}"""

CSS = """<style>:root{color-scheme:light dark}
body{font:17px/1.75 -apple-system,Segoe UI,system-ui,sans-serif;max-width:820px;margin:0 auto;
padding:28px 22px 80px;background:#fff;color:#1f2933}
h1{font-size:29px;margin:32px 0 14px;line-height:1.3}
h2{font-size:23px;margin:32px 0 12px;padding-bottom:7px;border-bottom:1px solid #e4e8ed}
h3{font-size:19px;margin:24px 0 10px}
p{margin:14px 0}li{margin:6px 0}
img{max-width:100%;height:auto;display:block;margin:20px auto;border:1px solid #e4e8ed;border-radius:6px}
pre{background:#f6f8fa;border:1px solid #e4e8ed;border-radius:6px;padding:14px 16px;overflow-x:auto;
font:13.5px/1.6 ui-monospace,Menlo,monospace}
code{background:#f0f3f6;padding:2px 5px;border-radius:4px;font:13.5px ui-monospace,Menlo,monospace}
pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%;margin:18px 0;font-size:15px}
th,td{border:1px solid #e4e8ed;padding:8px 11px;text-align:left}th{background:#f6f8fa}
blockquote{margin:18px 0;padding:6px 18px;border-left:4px solid #c9d3de;color:#5b6773}
a{color:#2563eb}
@media(prefers-color-scheme:dark){body{background:#0f1419;color:#d7dde4}
h2{border-color:#232b33}img{border-color:#232b33}pre{background:#161b22;border-color:#232b33}
code{background:#1c232b}th,td{border-color:#232b33}th{background:#161b22}
blockquote{border-color:#2f3a45;color:#9aa6b2}a{color:#7dd3fc}}</style>"""

STRIP = re.compile(r'\s(?:class|style|id|width|height|loading|decoding|srcset|sizes'
                   r'|data-[\w-]+|aria-[\w-]+|role|tabindex)="[^"]*"', re.I)


def slugify(url, title):
    p = urllib.parse.urlparse(url)
    base = (re.sub(r"[^\w\s-]", "", title).strip() or p.path.strip("/").replace("/", "-"))
    base = re.sub(r"[-\s]+", "-", base).strip("-").lower()[:60]
    return f"{base or 'bai'}-{p.path.strip('/').split('/')[-1]}"


def build_doc(har_path, url, out_html):
    """Chay lai ung dung tu HAR, di het cac slide, rut noi dung ra 1 file.

    Tra ve ca tap URL thuc su duoc dung, de cat bot HAR cho gon.
    """
    from playwright.sync_api import sync_playwright
    REC, _ = load_har(har_path)
    used = set()
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        ctx = b.new_context(viewport={"width": 1440, "height": 1000})
        ctx.route("**/*", router(REC, used))
        page = ctx.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_timeout(3500)
        # Di het slide de ung dung dung day du noi dung vao DOM
        last, still = -1, 0
        for _ in range(80):
            page.keyboard.press("ArrowRight")
            page.wait_for_timeout(350)
            n = page.evaluate("() => document.body.innerText.length")
            if n == last:
                still += 1
                if still >= 6:
                    break
            else:
                still = 0
            last = n
        r = page.evaluate(EXTRACT)
        b.close()
    title = re.sub(r"\s+", " ", r["title"]).strip() or url
    body = STRIP.sub("", r["html"])
    body = re.sub(r'<img[^>]*src="data:[^"]{0,8000}"[^>]*>', "", body)  # icon giao dien
    pathlib.Path(out_html).write_text(
        f'<!doctype html><meta charset="utf-8"><title>{html.escape(title)}</title>{CSS}'
        f'<h1>{html.escape(title)}</h1>\n{body}', encoding="utf-8")
    return title, len(re.sub(r"<[^>]+>", " ", body).split()), used


def write_index():
    rows = []
    for d in sorted(LESSONS.iterdir()):
        doc = d / "doc.html"
        if not doc.exists():
            continue
        t = re.search(r"<title>(.*?)</title>", doc.read_text(encoding="utf-8")[:2000], re.S)
        mb = sum(f.stat().st_size for f in d.iterdir()) / 1e6
        rows.append(f'<li><a href="{d.name}/doc.html">{html.escape(t.group(1) if t else d.name)}</a>'
                    f'<span>{d.name} &middot; {mb:.1f} MB</span></li>')
    (LESSONS / "index.html").write_text(
        f'<!doctype html><meta charset="utf-8"><title>Bai da luu</title>{CSS}'
        '<style>ul{list-style:none;padding:0}li{padding:13px 0;border-bottom:1px solid #e4e8ed}'
        'a{font-weight:600;text-decoration:none}span{display:block;color:#6b7684;font-size:13px;margin-top:3px}'
        '</style><h1>Bai da luu</h1><ul>' + "\n".join(rows) + "</ul>", encoding="utf-8")


def cmd_save(url=None, auto=2):
    from playwright.sync_api import sync_playwright
    tmp = LESSONS / "_dang-ghi.har"
    BANNER = """<style>body{font:600 25px system-ui;display:flex;align-items:center;
justify-content:center;height:90vh;text-align:center;background:#0f172a;color:#e2e8f0}
div{max-width:760px;line-height:1.7}b{color:#38bdf8}</style><div>
DANG GHI.<br><br>Go dia chi bai hoc vao <b>thanh dia chi ben tren</b>
va xem ngay tai day.<br><br>Xong thi <b>dong cua so nay</b>.</div>"""
    visited = []
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE), headless=False, viewport=None,
            args=["--start-maximized"], ignore_https_errors=True,
            record_har_path=str(tmp), record_har_content="embed")
        alive = {"v": True}
        ctx.on("close", lambda *_: alive.__setitem__("v", False))
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if url:
            page.goto(url, timeout=60_000)
        else:
            page.set_content(BANNER)
            auto = 0                      # khong co url thi phai tu tay luot va dong
        t0 = time.time()
        print("Dang ghi. Dong cua so khi xem xong." if not auto
              else f"Dang ghi, tu dong dong sau {auto}s...", flush=True)
        while alive["v"]:
            try:
                pages = [p for p in ctx.pages if not p.is_closed()]
                if not pages:
                    break
                pages[0].wait_for_timeout(2000)   # bom vong lap su kien Playwright
                for p in pages:
                    u = p.url
                    if u.startswith("http") and u not in visited:
                        visited.append(u)
                if auto and time.time() - t0 >= auto:
                    break
            except Exception:
                break
        try:
            ctx.close()
        except Exception:
            pass

    if not tmp.exists():
        print("Khong ghi duoc gi."); return
    REC, docs = load_har(tmp)
    dset = set(docs)
    order = [u for u in visited if u in dset]
    if not order and not docs:
        print("Khong thay trang nao."); tmp.unlink(); return
    # Bai hoc = trang HTML CUOI CUNG ban dang mo luc dong cua so. Chon theo thu tu
    # thay vi theo kich thuoc, vi trang muc luc khoa hoc co the nang hon trang bai.
    main = order[-1] if order else max(docs, key=lambda u: len(REC.get(u, (0, {}, b""))[2]))
    if len(order) > 1:
        print(f"(da ghe {len(order)} trang, lay trang cuoi)", flush=True)
    print(f"Bai: {main}", flush=True)

    slug = slugify(main, "")
    d = LESSONS / slug
    d.mkdir(exist_ok=True)
    # Luot 1: phat lai tu ban ghi day du de biet bai nay can nhung gi
    title, words, used = build_doc(tmp, main, d / "doc.html")
    n = prune_har(tmp, d / "session.har", used)
    tmp.unlink()
    (d / "url.txt").write_text(main, encoding="utf-8")
    slug2 = slugify(main, title)
    if slug2 != slug and not (LESSONS / slug2).exists():
        d = d.rename(LESSONS / slug2)
    write_index()
    mb = sum(f.stat().st_size for f in d.iterdir()) / 1e6
    print(f"\nDa luu: {d.name}\n  {title}\n  {words} tu, {n} request, {mb:.1f} MB")
    if words < 50:
        print("  Luu y: trang nay khong phai dang bai viet (quiz, bang dieu khien...)")
        print("         nen ban doc gan nhu trong. Dung `dh open` de xem dung giao dien.")
    print(f"  dh read {d.name}   /   dh open {d.name}")


def cmd_install():
    """Tao ~/.local/bin/dh tro dung ve ban cai chua chinh file nay.

    Duong dan suy ra tu vi tri cua dh.py chu khong tu thu muc dang dung, nen
    chay o dau cung cho ket qua dung. Dung $PWD thi dung sai cho la hong.
    """
    import os
    py = ROOT / "tools" / "venv" / "bin" / "python"
    if not py.exists():
        py = pathlib.Path(sys.executable)
    target = pathlib.Path.home() / ".local" / "bin" / "dh"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(f'#!/bin/sh\nexec "{py}" "{ROOT / "tools" / "dh.py"}" "$@"\n',
                      encoding="utf-8")
    target.chmod(0o755)
    print(f"Da tao: {target}")
    print(f"  python : {py}")
    print(f"  du lieu: {LESSONS}")
    if str(target.parent) not in os.environ.get("PATH", "").split(":"):
        print(f"\nCanh bao: {target.parent} chua co trong PATH. Chay:")
        print('  echo \'export PATH="$HOME/.local/bin:$PATH"\' >> ~/.bashrc && source ~/.bashrc')


def cmd_session_export(out):
    """Xuat cookie + localStorage ra JSON.

    Khong chep ca thu muc profile: Chromium ma hoa cookie bang khoa lay tu
    keyring cua may do, chep sang may khac se giai ma khong ra. JSON thi
    la van ban thuan, chay duoc o moi may.
    """
    from playwright.sync_api import sync_playwright
    # storage_state() chi thay localStorage cua origin da duoc mo trong phien nay.
    # Nhieu trang giu token dang nhap o localStorage chu khong chi trong cookie,
    # nen phai mo qua tung origin truoc. Dung trang gia lap de khong can mang.
    origins = set()
    for u in LESSONS.glob("*/url.txt"):
        p = urllib.parse.urlparse(u.read_text(encoding="utf-8").strip())
        if p.scheme and p.netloc:
            origins.add(f"{p.scheme}://{p.netloc}")
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(str(PROFILE), headless=True)
        if origins:
            ctx.route("**/*", lambda r: r.fulfill(status=200, content_type="text/html", body="<html></html>"))
            page = ctx.new_page()
            for o in sorted(origins):
                try:
                    page.goto(o, timeout=15_000)
                except Exception:
                    pass
        state = ctx.storage_state()
        ctx.close()
    pathlib.Path(out).write_text(json.dumps(state, indent=1), encoding="utf-8")
    n_ls = sum(len(o.get("localStorage", [])) for o in state.get("origins", []))
    kb = pathlib.Path(out).stat().st_size / 1024
    print(f"Da xuat: {out}\n  {len(state.get('cookies', []))} cookie, "
          f"{n_ls} muc localStorage, {kb:.0f} KB")
    print("  File nay tuong duong mat khau - gui rieng, dung dua len repo.")


def cmd_session_import(src):
    from playwright.sync_api import sync_playwright
    state = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
    origins = state.get("origins", [])
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(str(PROFILE), headless=True)
        ctx.add_cookies(state.get("cookies", []))
        if origins:
            # Nap localStorage phai dung tren dung origin do. Tra ve mot trang
            # rong gia lap de khong can mang.
            ctx.route("**/*", lambda r: r.fulfill(status=200, content_type="text/html", body="<html></html>"))
            page = ctx.new_page()
            for o in origins:
                try:
                    page.goto(o["origin"], timeout=15_000)
                    page.evaluate("""items => items.forEach(i =>
                        localStorage.setItem(i.name, i.value))""", o.get("localStorage", []))
                except Exception:
                    pass
        ctx.close()
    n_ls = sum(len(o.get("localStorage", [])) for o in origins)
    print(f"Da nap: {len(state.get('cookies', []))} cookie, {n_ls} muc localStorage.")
    print("Thu ngay: dh save <dia-chi-bai-hoc>")


def pick(arg):
    p = pathlib.Path(arg)
    if not (p / "session.har").exists():
        p = pathlib.Path(arg.lstrip("/\\"))   # cho phép gõ /lessons/... như đường dẫn tương đối
    return p if (p / "session.har").exists() else None


def cmd_list():
    ds = [p for p in sorted(LESSONS.iterdir()) if (p / "session.har").exists()]
    if not ds:
        print("Chua luu bai nao. Chay: dh save"); return
    for i, p in enumerate(ds):
        mb = sum(f.stat().st_size for f in p.iterdir()) / 1e6
        t = re.search(r"<title>(.*?)</title>", (p / "doc.html").read_text(encoding="utf-8")[:2000], re.S)
        print(f"  [{i}] {p.name:<44} {mb:>5.1f} MB  {t.group(1) if t else ''}")


def cmd_open(arg):
    from playwright.sync_api import sync_playwright
    d = pick(arg)
    if not d:
        print("Khong tim thay bai do."); return
    url = (d / "url.txt").read_text().strip()
    REC, _ = load_har(d / "session.har")
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=False, args=["--start-maximized"])
        ctx = b.new_context(viewport=None)
        ctx.route("**/*", router(REC))
        page = ctx.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=60_000)
        print("Mui ten phai de chuyen slide. Dong cua so de thoat.")
        try:
            while ctx.pages and not ctx.pages[0].is_closed():
                ctx.pages[0].wait_for_timeout(2000)
        except Exception:
            pass


def cmd_read(arg):
    import subprocess
    d = pick(arg)
    if not d:
        print("Khong tim thay bai do."); return
    subprocess.run(["xdg-open", str(d / "doc.html")])


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "help"):
        print(__doc__)
    elif a[0] == "save":
        cmd_save(a[1] if len(a) > 1 else None)
    elif a[0] == "list":
        cmd_list()
    elif a[0] == "open":
        cmd_open(a[1]) if len(a) > 1 else cmd_list()
    elif a[0] == "install":
        cmd_install()
    elif a[0] == "session-export":
        cmd_session_export(a[1] if len(a) > 1 else "session.json")
    elif a[0] == "session-import":
        cmd_session_import(a[1]) if len(a) > 1 else print("Thieu ten file.")
    elif a[0] == "read":
        cmd_read(a[1]) if len(a) > 1 else cmd_list()
    else:
        print(__doc__)
