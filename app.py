import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from groq import Groq
import os
from dotenv import load_dotenv
load_dotenv()

st.set_page_config(
    page_title="FinScope · Análisis de Acciones",
    page_icon="💹",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background-color: #0B0F1A; }

[data-testid="stSidebar"] { background: #0F1624; border-right: 1px solid #1E2A3A; }
[data-testid="stSidebar"] * { color: #CBD5E1 !important; }
[data-testid="stSidebar"] .stTextInput input {
    background: #1A2235 !important; border: 1px solid #2A3A50 !important;
    color: #F1F5F9 !important; border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important; font-size: 13px !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] {
    background: #1A2235 !important; border: 1px solid #2A3A50 !important;
    color: #F1F5F9 !important; border-radius: 8px !important;
}

/* Botón Analizar (sidebar) */
[data-testid="stSidebar"] .stButton > button {
    background: linear-gradient(135deg, #10B981, #059669) !important;
    color: #fff !important; border: none !important; border-radius: 10px !important;
    font-weight: 600 !important; font-size: 14px !important; padding: 0.6rem 1rem !important;
}

/* Botón IA — clase específica */
.btn-ia button {
    background: linear-gradient(135deg, #6366F1, #4F46E5) !important;
    color: #fff !important; border: none !important; border-radius: 10px !important;
    font-weight: 600 !important; font-size: 14px !important; padding: 0.65rem 1.5rem !important;
}

/* Botón proyección — clase específica */
.btn-proy button {
    background: #0F1624 !important;
    color: #10B981 !important;
    border: 1px solid #10B98150 !important;
    border-radius: 10px !important;
    font-weight: 600 !important; font-size: 13px !important;
    padding: 0.5rem 1.2rem !important;
    margin: 0.5rem 0 !important;
}
.btn-proy button:hover { background: #10B98115 !important; }

[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: #0F1624; border-bottom: 1px solid #1E2A3A; gap: 4px; padding: 0 4px;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    color: #64748B !important; font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important; font-weight: 500 !important; letter-spacing: 0.06em !important;
    border-radius: 6px 6px 0 0 !important; padding: 10px 20px !important;
    background: transparent !important; border: none !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
    color: #10B981 !important; border-bottom: 2px solid #10B981 !important;
    background: #0B0F1A !important;
}

[data-testid="stMetric"] {
    background: #0F1624; border: 1px solid #1E2A3A; border-radius: 12px; padding: 1rem 1.25rem !important;
}
[data-testid="stMetricLabel"] {
    color: #64748B !important; font-size: 11px !important; font-weight: 500 !important;
    text-transform: uppercase !important; letter-spacing: 0.08em !important;
}
[data-testid="stMetricValue"] {
    color: #F1F5F9 !important; font-size: 22px !important; font-weight: 700 !important;
    font-family: 'JetBrains Mono', monospace !important;
}
[data-testid="stMetricDelta"] { font-family: 'JetBrains Mono', monospace !important; font-size: 12px !important; }

.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 { color: #F1F5F9 !important; }
.stMarkdown p, .stMarkdown li { color: #94A3B8 !important; }

[data-testid="stExpander"] {
    background: #0F1624 !important; border: 1px solid #1E2A3A !important; border-radius: 10px !important;
}
hr { border-color: #1E2A3A !important; margin: 1.5rem 0 !important; }
[data-testid="stAlert"] { border-radius: 10px !important; border: 1px solid #1E2A3A !important; }
.stCaption, [data-testid="stCaptionContainer"] { color: #475569 !important; font-size: 11px !important; }

/* Dataframe */
[data-testid="stDataFrame"] { border: 1px solid #1E2A3A !important; border-radius: 10px !important; }

.finscope-header {
    background: linear-gradient(135deg, #0F1E35 0%, #0B1221 100%);
    border: 1px solid #1E2A3A; border-radius: 14px; padding: 1.5rem 2rem;
    margin-bottom: 1.5rem; display: flex; align-items: center; gap: 1rem;
}
.finscope-title { font-size: 1.6rem; font-weight: 700; color: #F1F5F9; margin: 0; letter-spacing: -0.02em; }
.finscope-sub { font-size: 12px; color: #475569; margin: 2px 0 0; letter-spacing: 0.05em; text-transform: uppercase; }

.company-card {
    background: #0F1624; border: 1px solid #1E2A3A; border-radius: 14px;
    padding: 1.25rem 1.5rem; margin-bottom: 1.25rem;
    display: flex; align-items: center; justify-content: space-between;
}
.company-name { font-size: 1.3rem; font-weight: 700; color: #F1F5F9; margin: 0 0 4px; }
.company-meta { font-size: 12px; color: #475569; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.04em; }
.badge {
    background: #10B98120; color: #10B981; border: 1px solid #10B98140;
    border-radius: 6px; padding: 4px 12px; font-size: 11px; font-weight: 600;
    font-family: 'JetBrains Mono', monospace; letter-spacing: 0.06em;
}

.section-title {
    font-size: 11px; font-weight: 600; color: #475569; text-transform: uppercase;
    letter-spacing: 0.1em; margin: 1.5rem 0 0.75rem; padding-bottom: 0.5rem;
    border-bottom: 1px solid #1E2A3A;
}

.proy-box {
    background: #0F1624; border: 1px solid #10B98130;
    border-left: 3px solid #10B981; border-radius: 12px;
    padding: 1.25rem 1.5rem; margin: 0.75rem 0 1rem;
}

.ia-box {
    background: #0F1624; border: 1px solid #6366F130;
    border-left: 3px solid #6366F1; border-radius: 12px;
    padding: 1.5rem; margin-top: 1rem; color: #CBD5E1 !important;
    line-height: 1.75; font-size: 14px;
}
</style>
""", unsafe_allow_html=True)

# ── Matplotlib ────────────────────────────────────────────────────────────────
BG_DARK    = "#0B0F1A"
BG_CARD    = "#0F1624"
BG_PANEL   = "#111927"
GREEN      = "#10B981"
RED        = "#F43F5E"
INDIGO     = "#6366F1"
GOLD       = "#F59E0B"
MUTED      = "#1E2A3A"
TEXT_MUTED = "#475569"
TEXT_MAIN  = "#CBD5E1"

plt.rcParams.update({
    "figure.facecolor": BG_DARK, "axes.facecolor": BG_CARD,
    "axes.edgecolor": MUTED, "axes.labelcolor": TEXT_MUTED,
    "axes.titlecolor": TEXT_MAIN, "axes.titlesize": 11, "axes.labelsize": 9,
    "axes.titlepad": 10, "xtick.color": TEXT_MUTED, "ytick.color": TEXT_MUTED,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "grid.color": MUTED,
    "grid.linewidth": 0.5, "legend.facecolor": BG_PANEL, "legend.edgecolor": MUTED,
    "legend.labelcolor": TEXT_MAIN, "legend.fontsize": 8, "text.color": TEXT_MAIN,
})

# ── Helpers ───────────────────────────────────────────────────────────────────
def fmt_number(n):
    if n is None or (isinstance(n, float) and np.isnan(n)):
        return "N/A"
    for suffix, threshold in [("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)]:
        if abs(n) >= threshold:
            return f"{n / threshold:.2f} {suffix}"
    return f"{n:.2f}"

def fmt_pct(n):
    if n is None or (isinstance(n, float) and np.isnan(n)):
        return "N/A"
    return f"{n * 100:.2f}%"

def fmt_val(n, decimals=2):
    if n is None or (isinstance(n, float) and np.isnan(n)):
        return "N/A"
    return f"{n:.{decimals}f}"

# ── Datos ─────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_ticker_data(ticker: str, period: str):
    t = yf.Ticker(ticker)
    info = t.info
    if not info or (info.get("regularMarketPrice") is None and info.get("currentPrice") is None):
        raise ValueError(f"No se encontraron datos para '{ticker}'.")
    hist = t.history(period=period)
    if hist.empty:
        raise ValueError(f"Sin historial de precios para '{ticker}'.")
    return info, hist

def compute_sma(series, window):
    return series.rolling(window=window).mean()

# ── Proyección ────────────────────────────────────────────────────────────────
def calcular_proyeccion(info, hist):
    price      = info.get("currentPrice") or info.get("regularMarketPrice")
    close      = hist["Close"]
    returns    = close.pct_change().dropna()
    ret_diario = returns.mean()
    volatilidad = returns.std()

    resultados = []
    for dias, label in [(30, "30 días"), (90, "90 días"), (365, "365 días")]:
        base      = price * (1 + ret_diario) ** dias
        pesimista = price * (1 + ret_diario - volatilidad) ** dias
        optimista = price * (1 + ret_diario + volatilidad) ** dias
        ganancia  = ((base / price) - 1) * 100
        color_g   = "🟢" if ganancia >= 0 else "🔴"
        resultados.append({
            "Horizonte":     label,
            "🐻 Pesimista":  f"${pesimista:.2f}",
            "📊 Base":       f"${base:.2f}",
            "🚀 Optimista":  f"${optimista:.2f}",
            "Ganancia base": f"{color_g} {ganancia:+.1f}%",
        })
    return pd.DataFrame(resultados)

# ── Gráficos ──────────────────────────────────────────────────────────────────
def make_charts(hist: pd.DataFrame, ticker: str):
    close   = hist["Close"]
    volume  = hist["Volume"]
    returns = close.pct_change().dropna() * 100
    sma20   = compute_sma(close, 20)
    sma50   = compute_sma(close, 50)

    fig = plt.figure(figsize=(14, 9), facecolor=BG_DARK)
    gs  = gridspec.GridSpec(2, 2, figure=fig, hspace=0.5, wspace=0.35)
    axes = [fig.add_subplot(gs[r, c]) for r in range(2) for c in range(2)]
    ax1, ax2, ax3, ax4 = axes

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(MUTED)
        ax.spines["left"].set_color(MUTED)
        ax.grid(axis="y", linewidth=0.4, alpha=0.6)
        ax.set_facecolor(BG_CARD)

    ax1.plot(close.index, close.values, color=GREEN, linewidth=1.8, zorder=3)
    ax1.fill_between(close.index, close.values, alpha=0.08, color=GREEN)
    ax1.set_title("Precio de cierre", fontsize=10, fontweight="600", color=TEXT_MAIN)
    ax1.set_ylabel("USD", fontsize=8)
    ax1.tick_params(axis="x", rotation=20)

    bar_colors = [GREEN if r >= 0 else RED for r in close.pct_change().fillna(0)]
    ax2.bar(volume.index, volume.values, color=bar_colors, width=1.5, alpha=0.75, zorder=2)
    ax2.set_title("Volumen negociado", fontsize=10, fontweight="600", color=TEXT_MAIN)
    ax2.set_ylabel("Acciones", fontsize=8)
    ax2.tick_params(axis="x", rotation=20)

    ax3.plot(close.index, close.values, color="#334155", linewidth=1, label="Precio", alpha=0.8)
    ax3.plot(sma20.index, sma20.values, color=GREEN, linewidth=1.8, label="SMA 20")
    ax3.plot(sma50.index, sma50.values, color=GOLD,  linewidth=1.8, label="SMA 50")
    ax3.set_title("Medias móviles (SMA)", fontsize=10, fontweight="600", color=TEXT_MAIN)
    ax3.set_ylabel("USD", fontsize=8)
    ax3.tick_params(axis="x", rotation=20)
    ax3.legend(framealpha=0.6)

    mean_r = returns.mean()
    n, bins, patches = ax4.hist(returns, bins=40, alpha=0.8, edgecolor=BG_DARK, linewidth=0.3)
    for patch, left in zip(patches, bins[:-1]):
        patch.set_facecolor(GREEN if left >= 0 else RED)
    ax4.axvline(mean_r, color=INDIGO, linestyle="--", linewidth=1.6, label=f"Media {mean_r:.2f}%")
    ax4.axvline(0, color="#475569", linestyle=":", linewidth=1)
    ax4.set_title("Distribución de retornos diarios", fontsize=10, fontweight="600", color=TEXT_MAIN)
    ax4.set_xlabel("Retorno (%)", fontsize=8)
    ax4.set_ylabel("Frecuencia", fontsize=8)
    ax4.legend(framealpha=0.6)

    fig.suptitle(f"  {ticker}", fontsize=13, fontweight="700", color=TEXT_MAIN,
                 x=0.01, ha="left", y=1.01)
    return fig

# ── Métricas ──────────────────────────────────────────────────────────────────
def render_metrics(info: dict, hist: pd.DataFrame):
    price      = info.get("currentPrice") or info.get("regularMarketPrice")
    prev_close = info.get("previousClose") or info.get("regularMarketPreviousClose")
    change     = price - prev_close if price and prev_close else None
    change_pct = (change / prev_close * 100) if change and prev_close else None

    st.markdown('<p class="section-title">💰 Precio y rango</p>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Precio actual", f"${fmt_val(price)}",
              delta=f"{fmt_val(change)} ({fmt_val(change_pct)}%)" if change else None)
    c2.metric("Máx. 52 semanas", f"${fmt_val(info.get('fiftyTwoWeekHigh'))}")
    c3.metric("Mín. 52 semanas", f"${fmt_val(info.get('fiftyTwoWeekLow'))}")
    c4.metric("Volumen", fmt_number(info.get("volume") or info.get("regularMarketVolume")))

    st.markdown('<p class="section-title">📐 Valuación fundamental</p>', unsafe_allow_html=True)
    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Cap. de mercado", fmt_number(info.get("marketCap")))
    c6.metric("P/E Ratio",       fmt_val(info.get("trailingPE")))
    c7.metric("P/B Ratio",       fmt_val(info.get("priceToBook")))
    c8.metric("EPS (TTM)",       fmt_val(info.get("trailingEps")))

    c9, c10, c11, c12 = st.columns(4)
    c9.metric("Dividend Yield",  fmt_pct(info.get("dividendYield")))
    c10.metric("Beta",           fmt_val(info.get("beta")))
    c11.metric("Sector",         info.get("sector", "N/A"))
    c12.metric("Industria",      (info.get("industry") or "N/A")[:18])

    st.markdown('<p class="section-title">📊 Rendimiento del período</p>', unsafe_allow_html=True)
    close   = hist["Close"]
    returns = close.pct_change().dropna() * 100
    ret_total = (close.iloc[-1] / close.iloc[0] - 1) * 100
    c13, c14, c15, c16 = st.columns(4)
    c13.metric("Retorno total",        f"{ret_total:.2f}%",
               delta=f"{'↑' if ret_total > 0 else '↓'} en el período")
    c14.metric("Volatilidad diaria",   f"{returns.std():.2f}%")
    c15.metric("Retorno promedio/día", f"{returns.mean():.3f}%")
    c16.metric("Días en positivo",     f"{(returns > 0).sum()} / {len(returns)}")

# ── IA ────────────────────────────────────────────────────────────────────────
def build_prompt(tickers_data, period_label):
    bloques = []
    for ticker, info, hist in tickers_data:
        close      = hist["Close"]
        returns    = close.pct_change().dropna() * 100
        price      = info.get("currentPrice") or info.get("regularMarketPrice")
        prev_close = info.get("previousClose") or info.get("regularMarketPreviousClose")
        change_pct = ((price - prev_close) / prev_close * 100) if price and prev_close else None
        bloques.append(f"""
--- {info.get('longName') or ticker} ({ticker}) ---
Sector: {info.get('sector','N/A')} | Industria: {info.get('industry','N/A')}
Precio: ${fmt_val(price)} | Variación hoy: {fmt_val(change_pct)}%
Período: {period_label} | Retorno total: {(close.iloc[-1]/close.iloc[0]-1)*100:.2f}%
Volatilidad diaria: {returns.std():.2f}% | Días en positivo: {(returns>0).sum()}/{len(returns)}
Cap. mercado: {fmt_number(info.get('marketCap'))} | P/E: {fmt_val(info.get('trailingPE'))}
Beta: {fmt_val(info.get('beta'))} | Dividend Yield: {fmt_pct(info.get('dividendYield'))}
Máx 52sem: ${fmt_val(info.get('fiftyTwoWeekHigh'))} | Mín 52sem: ${fmt_val(info.get('fiftyTwoWeekLow'))}
""")

    return f"""Sos un asesor financiero simpático que explica inversiones a personas que no saben nada de finanzas.
Analizá los siguientes datos y escribí en español, tono conversacional, sin tecnicismos.

{chr(10).join(bloques)}

Para cada acción escribí:
1. 🏢 ¿Qué hace esta empresa? (1-2 oraciones muy simples)
2. 📅 ¿Cómo le fue en {period_label}? (explicá el retorno como si le hablaras a un amigo)
3. 🎢 ¿Qué tan arriesgada es? (usá el beta y la volatilidad pero en palabras simples)
4. ✅ 2-3 puntos a favor
5. ⚠️ 2-3 riesgos o puntos en contra
6. 💡 Una conclusión de una oración (sin recomendar comprar ni vender)

Si hay más de una acción, al final hacé una comparación rápida de 3-4 líneas.
Si usás un término técnico, explicalo entre paréntesis. Sé directo y amable.
"""

def analizar_con_ia(tickers_data, period_label):
    api_key = os.environ.get("GROQ_API_KEY", "")
    if not api_key:
        raise ValueError("No se encontró GROQ_API_KEY. Configurala en el archivo .env")
    client = Groq(api_key=api_key)
    stream = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": build_prompt(tickers_data, period_label)}],
        stream=True,
    )
    for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            yield text

# ── Session state ─────────────────────────────────────────────────────────────
if "tickers_data" not in st.session_state:
    st.session_state.tickers_data = []
if "period_label" not in st.session_state:
    st.session_state.period_label = ""
if "ia_texto" not in st.session_state:
    st.session_state.ia_texto = ""
if "mostrar_proyeccion" not in st.session_state:
    st.session_state.mostrar_proyeccion = {}

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:0.5rem 0 1.5rem;">
        <div style="font-size:1.4rem;font-weight:700;color:#F1F5F9;letter-spacing:-0.02em;">💹 FinScope</div>
        <div style="font-size:11px;color:#475569;text-transform:uppercase;letter-spacing:0.08em;margin-top:2px;">Análisis de Acciones</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<p style="font-size:11px;color:#64748B;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:4px;">TICKERS</p>', unsafe_allow_html=True)
    raw_input = st.text_input("Tickers", value="AAPL, MSFT, GOOGL",
                               placeholder="Ej: AAPL, TSLA, NVDA", label_visibility="collapsed")

    st.markdown('<p style="font-size:11px;color:#64748B;text-transform:uppercase;letter-spacing:0.08em;margin:12px 0 4px;">PERÍODO</p>', unsafe_allow_html=True)
    period_map   = {"1 mes":"1mo","3 meses":"3mo","6 meses":"6mo","1 año":"1y","2 años":"2y","5 años":"5y"}
    period_label = st.selectbox("Período", list(period_map.keys()), index=2, label_visibility="collapsed")
    period       = period_map[period_label]

    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("▶  Analizar", use_container_width=True, type="primary")

    st.markdown("---")
    st.markdown('<p style="font-size:10px;color:#334155;line-height:1.6;">Datos: Yahoo Finance · yfinance<br>Caché: 5 minutos<br>IA: Groq · Llama 3.3 70B</p>', unsafe_allow_html=True)

# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="finscope-header">
    <div style="font-size:2rem;">💹</div>
    <div>
        <p class="finscope-title">FinScope</p>
        <p class="finscope-sub">Análisis de acciones · Yahoo Finance + Groq AI</p>
    </div>
</div>
""", unsafe_allow_html=True)

if analyze_btn:
    tickers = [t.strip().upper() for t in raw_input.split(",") if t.strip()]
    if not tickers:
        st.warning("Por favor ingresá al menos un ticker.")
    else:
        st.session_state.tickers_data      = []
        st.session_state.ia_texto          = ""
        st.session_state.period_label      = period_label
        st.session_state.mostrar_proyeccion = {}
        for ticker in tickers:
            with st.spinner(f"Cargando {ticker}…"):
                try:
                    info, hist = load_ticker_data(ticker, period)
                    st.session_state.tickers_data.append((ticker, info, hist))
                except Exception as e:
                    st.error(f"❌ **{ticker}**: {e}")

if not st.session_state.tickers_data:
    st.markdown("""
    <div style="background:#0F1624;border:1px solid #1E2A3A;border-radius:14px;
                padding:2rem 2.5rem;text-align:center;margin-top:2rem;">
        <div style="font-size:2.5rem;margin-bottom:1rem;">📊</div>
        <p style="font-size:1.1rem;font-weight:600;color:#F1F5F9;margin:0 0 8px;">
            Ingresá tickers y presioná Analizar</p>
        <p style="font-size:13px;color:#475569;margin:0;">
            Ejemplos: AAPL · MSFT · GOOGL · TSLA · NVDA · BRK-B</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tabs = st.tabs([f"  {t}  " for t, _, _ in st.session_state.tickers_data])

for tab, (ticker, info, hist) in zip(tabs, st.session_state.tickers_data):
    with tab:
        company  = info.get("longName") or info.get("shortName") or ticker
        exchange = info.get("exchange", "")
        currency = info.get("currency", "USD")
        sector   = info.get("sector", "")

        st.markdown(f"""
        <div class="company-card">
            <div>
                <p class="company-name">{company}</p>
                <p class="company-meta">{exchange} &nbsp;·&nbsp; {currency} &nbsp;·&nbsp;
                   {sector} &nbsp;·&nbsp; {st.session_state.period_label}</p>
            </div>
            <span class="badge">{ticker}</span>
        </div>
        """, unsafe_allow_html=True)

        render_metrics(info, hist)

        # ── Botón proyección ──────────────────────────────────────────────────
        st.markdown('<div class="btn-proy">', unsafe_allow_html=True)
        proy_clicked = st.button(
            "📈 Ver proyección de ganancias",
            key=f"proy_{ticker}",
        )
        st.markdown('</div>', unsafe_allow_html=True)

        if proy_clicked:
            st.session_state.mostrar_proyeccion[ticker] = not st.session_state.mostrar_proyeccion.get(ticker, False)

        if st.session_state.mostrar_proyeccion.get(ticker, False):
            st.markdown('<p class="section-title">📈 Proyección de ganancias</p>', unsafe_allow_html=True)
            st.markdown('<div class="proy-box">', unsafe_allow_html=True)
            df_proy = calcular_proyeccion(info, hist)
            st.dataframe(df_proy, hide_index=True, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            st.caption("⚠️ Proyección estadística basada en comportamiento histórico. "
                       "No constituye asesoramiento financiero. "
                       "El rendimiento pasado no garantiza resultados futuros.")

        st.markdown('<p class="section-title">📉 Gráficos técnicos</p>', unsafe_allow_html=True)
        fig = make_charts(hist, ticker)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

        with st.expander("📄 Descripción de la empresa"):
            desc = info.get("longBusinessSummary", "Sin descripción disponible.")
            st.markdown(f'<p style="font-size:13px;color:#94A3B8;line-height:1.75;">{desc}</p>',
                        unsafe_allow_html=True)

# ── Sección IA ────────────────────────────────────────────────────────────────
st.markdown("---")
col_ia1, col_ia2 = st.columns([3, 1])
with col_ia1:
    st.markdown("""
    <p style="font-size:1rem;font-weight:600;color:#F1F5F9;margin:0;">🤖 Análisis en lenguaje simple</p>
    <p style="font-size:12px;color:#475569;margin:4px 0 0;">Explicación generada por IA para alguien que no sabe de finanzas</p>
    """, unsafe_allow_html=True)
with col_ia2:
    st.markdown('<div class="btn-ia">', unsafe_allow_html=True)
    ia_btn = st.button("✨ Explicame estas acciones", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

if ia_btn:
    st.session_state.ia_texto = ""
    placeholder = st.empty()
    with st.spinner("Analizando con IA… ⏳"):
        try:
            for chunk in analizar_con_ia(st.session_state.tickers_data, st.session_state.period_label):
                st.session_state.ia_texto += chunk
                placeholder.markdown(
                    f'<div class="ia-box">{st.session_state.ia_texto}▌</div>',
                    unsafe_allow_html=True
                )
            placeholder.markdown(
                f'<div class="ia-box">{st.session_state.ia_texto}</div>',
                unsafe_allow_html=True
            )
        except Exception as e:
            st.error(f"❌ Error al generar el análisis: {e}")
elif st.session_state.ia_texto:
    st.markdown(
        f'<div class="ia-box">{st.session_state.ia_texto}</div>',
        unsafe_allow_html=True
    )
