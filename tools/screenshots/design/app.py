"""
ui-memo.com の /categories/streamlit/design（Streamlit の見た目を変える方法）に載せる画像の撮影用アプリ。

同じ画面を、見た目の変え方の段階ごとに描く。?stage=<1〜5> で切り替える。

  1 既定      … 何も設定しない
  2 テーマ    … .streamlit/config.toml の [theme]
  3 引数      … 2 ＋ 部品の引数（border・horizontal・badge）
  4 CSS       … 3 ＋ st.html で CSS を読み込み、.st-key-<key> を狙う
  5 コンポーネント … 2 ＋ st.components.v2 で自作の部品

1 は plain/ から、2〜5 は themed/ から起動する（そのフォルダの .streamlit/config.toml が読まれる）:

    cd tools/screenshots/design/plain  && streamlit run ../app.py --server.port 8611 --server.headless true
    cd tools/screenshots/design/themed && streamlit run ../app.py --server.port 8612 --server.headless true

撮るのは shoot.py（このフォルダ）。
"""
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="design", layout="centered", initial_sidebar_state="collapsed")

# 撮影用の枠（どの段階でも同じ）。見本の画面の見た目には関わらない
st.html(
    """<style>
  header[data-testid="stHeader"] { display: none; }
  .block-container { max-width: 680px !important; padding: 32px 20px 120px !important; }
  .st-key-shot { width: 600px !important; padding: 14px !important; box-sizing: border-box; }
</style>"""
)

stage = int(st.query_params.get("stage", "1"))
CHART = pd.DataFrame(
    {"今年": [120, 132, 128, 141, 150, 168], "去年": [110, 118, 121, 125, 131, 140]},
    index=["6月", "7月", "8月", "9月", "10月", "11月"],
)
KPIS = [("sales", "売上", "168万円", "+12%"), ("orders", "注文", "1,240件", "+8%"), ("rate", "返品率", "2.1%", "-0.4%")]


def plain_screen():
    """1・2 の画面：部品を素直に並べただけ"""
    st.subheader("売上ダッシュボード")
    st.caption("2026年11月・全店舗")
    st.selectbox("店舗", ["全店舗", "渋谷店", "横浜店"])
    cols = st.columns(3)
    for col, (_, label, value, delta) in zip(cols, KPIS):
        col.metric(label, value, delta, delta_color="inverse" if label == "返品率" else "normal")
    c1, c2, _ = st.columns([1.2, 1, 2])
    c1.button("CSV で書き出す", type="primary")
    c2.button("更新")
    st.info("11月の売上は、前の月より 12% 増えました。")
    st.bar_chart(CHART, height=180, stack=False, sort=False)


def args_screen(css: bool):
    """3・4 の画面：部品の引数で並べ方と枠を決める。4 では key を付けたところに CSS を当てる"""
    with st.container(key="hero"):
        with st.container(horizontal=True, vertical_alignment="center", gap="small"):
            st.subheader("売上ダッシュボード", anchor=False, width="content")
            st.badge("速報", color="orange")
        st.caption("2026年11月・全店舗")
    st.selectbox("店舗", ["全店舗", "渋谷店", "横浜店"])
    with st.container(horizontal=True, gap="small"):
        for key, label, value, delta in KPIS:
            with st.container(border=not css, key=f"kpi-{key}"):
                st.metric(label, value, delta, delta_color="inverse" if label == "返品率" else "normal")
    with st.container(horizontal=True, gap="small"):
        st.button("CSV で書き出す", type="primary", icon=":material/download:")
        st.button("更新", icon=":material/refresh:")
    st.info("11月の売上は、前の月より 12% 増えました。", icon=":material/trending_up:")
    with st.container(border=True):
        st.bar_chart(CHART, height=180, stack=False, sort=False)


KPI_HTML = """<div class="row"></div>"""
KPI_CSS = """
.row { display: flex; gap: 0.5rem; }
.card { flex: 1; padding: 0.75rem 1rem; border-radius: 0.75rem;
        background: var(--st-secondary-background-color); color: var(--st-text-color); }
.label { font-size: 0.8rem; opacity: 0.75; }
.value { font-size: 1.6rem; font-weight: 700; }
.bar { height: 6px; border-radius: 3px; background: var(--st-border-color); margin-top: 0.5rem; }
.bar > span { display: block; height: 100%; border-radius: 3px; background: var(--st-primary-color); }
"""
KPI_JS = """
export default function ({ data, parentElement }) {
  const row = parentElement.querySelector(".row");
  row.innerHTML = "";
  for (const k of data) {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `<div class="label"></div><div class="value"></div><div class="bar"><span></span></div>`;
    card.querySelector(".label").textContent = `${k.label}（目標の ${k.progress}%）`;
    card.querySelector(".value").textContent = k.value;
    card.querySelector(".bar > span").style.width = `${Math.min(k.progress, 100)}%`;
    row.appendChild(card);
  }
}
"""


def component_screen():
    """5 の画面：目標までの進み具合を出すカードを、自作の部品で描く"""
    kpi_cards = st.components.v2.component("design.kpi_cards", html=KPI_HTML, css=KPI_CSS, js=KPI_JS)
    st.subheader("売上ダッシュボード")
    st.caption("2026年11月・全店舗")
    kpi_cards(
        data=[
            {"label": "売上", "value": "168万円", "progress": 84},
            {"label": "注文", "value": "1,240件", "progress": 62},
            {"label": "会員登録", "value": "312人", "progress": 104},
        ]
    )


with st.container(key="shot"):
    if stage in (1, 2):
        plain_screen()
    elif stage in (3, 4):
        if stage == 4:
            st.html(Path(__file__).with_name("style.css"))
        args_screen(css=stage == 4)
    else:
        component_screen()
