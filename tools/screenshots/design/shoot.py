"""
design/app.py の5つの段階を撮る。先に app.py の冒頭の手順で 2 つのサーバーを起動しておく。

    python tools/screenshots/design/shoot.py      # → tools/screenshots/out/design/*.png

画像は幅 1200px（600px の枠を 2 倍で撮る）。ui-memo の public/images/streamlit/design/ と対応する。
"""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

STAGES = {1: "default", 2: "theme", 3: "args", 4: "css", 5: "component"}
READY_JS = """() => !document.querySelector('[data-testid="stStatusWidgetRunningIcon"]')
              && document.querySelector('.st-key-shot')"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plain", default="http://localhost:8611")
    ap.add_argument("--themed", default="http://localhost:8612")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "out" / "design"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 760, "height": 1200}, device_scale_factor=2)
        for n, name in STAGES.items():
            base = args.plain if n == 1 else args.themed
            page.goto(f"{base}/?stage={n}", wait_until="load", timeout=120000)
            page.wait_for_function(READY_JS, timeout=60000)
            page.wait_for_timeout(2500)  # チャートとフォントが描き終わるまで
            page.mouse.move(0, 0)
            page.locator(".st-key-shot").screenshot(path=str(out / f"{n}-{name}.png"))
        browser.close()
    print(f"{len(STAGES)} 枚を {out} に保存")


if __name__ == "__main__":
    main()
