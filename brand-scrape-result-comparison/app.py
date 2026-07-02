import html
import os
import streamlit as st

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

RESEARCH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "research-output")

BRAND_NAMES = {
    "yuvabestudios-com":  "Yuvabe Studios",
    "bevolve-ai":         "Bevolve AI",
    "matrimandir-org":    "Matrimandir",
    "prakritisattva-com": "Prakriti Sattva",
    "buglerock-asia":     "BugleRock Capital",
}

BRAND_URLS = {
    "yuvabestudios-com":  "yuvabestudios.com",
    "bevolve-ai":         "bevolve.ai",
    "matrimandir-org":    "matrimandir.org",
    "prakritisattva-com": "prakritisattva.com",
    "buglerock-asia":     "buglerock.asia",
}

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def parse_file(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        content = f.read()

    meta = {
        "elapsed": "—", "input_tokens": "—", "output_tokens": "—",
        "total_tokens": "—", "cost_usd": "—", "cost_inr": "—", "model": "—",
    }

    field_map = {
        "time taken":    "elapsed",
        "input tokens":  "input_tokens",
        "output tokens": "output_tokens",
        "total tokens":  "total_tokens",
        "cost (usd)":    "cost_usd",
        "cost (inr)":    "cost_inr",
        "model":         "model",
    }
    for line in content.splitlines():
        if line.startswith("|"):
            parts = [p.strip() for p in line.strip("|").split("|")]
            if len(parts) >= 2:
                key_raw = parts[0].lower()
                val = parts[1].strip("`").strip()
                for pattern, meta_key in field_map.items():
                    if pattern in key_raw:
                        meta[meta_key] = val
                        break

    sep_idx = content.find("\n---\n")
    if sep_idx != -1:
        body = content[sep_idx + 5:].strip()
    else:
        lines = content.splitlines()
        body = "\n".join(lines[1:]).strip()

    return {"meta": meta, "body": body}


@st.cache_data(ttl=300)
def load_brands() -> list:
    if not os.path.isdir(RESEARCH_DIR):
        return []
    brands = []
    for fname in os.listdir(RESEARCH_DIR):
        if not fname.endswith("-openai.md"):
            continue
        slug = fname[: -len("-openai.md")]

        openai_path = os.path.join(RESEARCH_DIR, f"{slug}-openai.md")
        gemini_path = os.path.join(RESEARCH_DIR, f"{slug}-gemini.md")

        brands.append({
            "slug": slug,
            "name": BRAND_NAMES.get(slug, slug.replace("-", " ").title()),
            "url":  BRAND_URLS.get(slug, slug),
            "openai": parse_file(openai_path) if os.path.exists(openai_path) else None,
            "gemini": parse_file(gemini_path) if os.path.exists(gemini_path) else None,
        })

    order = list(BRAND_NAMES.keys())
    brands.sort(key=lambda b: order.index(b["slug"]) if b["slug"] in order else 999)
    return brands


# ---------------------------------------------------------------------------
# Page config + CSS
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Brand Research Comparison",
    page_icon="🔍",
    layout="wide",
)

st.markdown("""
<style>
/* ── Layout ── */
.block-container { max-width: 1200px; padding-top: 2rem; padding-bottom: 3rem; }

/* ── Brand cards ── */
.brand-card {
    border: 1px solid #e2e5ea;
    border-radius: 12px;
    padding: 1.25rem 1.5rem 1rem;
    margin-bottom: 0.75rem;
    background: #ffffff;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    transition: box-shadow 0.18s, transform 0.18s;
    cursor: default;
}
.brand-card:hover {
    box-shadow: 0 6px 20px rgba(0,0,0,0.10);
    transform: translateY(-2px);
}
.brand-card .brand-name {
    font-size: 1rem;
    font-weight: 700;
    color: #111827;
    display: block;
    margin-bottom: 0.2rem;
}
.brand-card .brand-url {
    font-size: 0.8rem;
    color: #6b7280;
    letter-spacing: 0.01em;
}

/* ── Provider column headers ── */
.provider-header {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    border-radius: 8px;
    padding: 0.7rem 1rem;
    font-weight: 700;
    font-size: 0.95rem;
    margin-bottom: 0.75rem;
    color: #ffffff;
}
.openai-header { background: #10a37f; }
.gemini-header { background: #4285f4; }

/* ── Comparison panel (light tinted bg) ── */
.comparison-panel {
    background: #ffffff;
    border: 1px solid #e2e5ea;
    border-radius: 10px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
}
.comparison-panel h4 {
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #6b7280;
    margin: 0 0 0.5rem;
}

/* ── Verdict ── */
.verdict-box {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 4px solid #f59e0b;
    border-radius: 8px;
    padding: 1rem 1.4rem;
    margin-top: 1.25rem;
    color: #1a1a2e;
    font-size: 0.95rem;
    line-height: 1.6;
}

/* ── Metadata strip on detail page ── */
.meta-pill {
    display: inline-block;
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    padding: 0.15rem 0.55rem;
    font-size: 0.78rem;
    color: #374151;
    font-family: monospace;
    margin-right: 0.3rem;
}
.meta-row {
    background: #ffffff;
    border: 1px solid #e2e5ea;
    border-radius: 10px;
    padding: 0.9rem 1.2rem;
    font-size: 0.85rem;
    color: #374151;
    line-height: 2;
}
.meta-label {
    font-weight: 600;
    color: #111827;
    font-size: 0.9rem;
}

/* ── Adv/dis list spacing ── */
.adv-block ul { margin-top: 0.25rem; padding-left: 1.2rem; }
.adv-block li { margin-bottom: 0.2rem; font-size: 0.9rem; line-height: 1.5; }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Homepage
# ---------------------------------------------------------------------------

def render_homepage(brands: list) -> None:
    st.markdown("## Brand Research Viewer")
    st.markdown(
        "<p style='color:#6b7280;font-size:0.95rem;margin-top:-0.5rem;margin-bottom:1.5rem'>"
        "GPT-5 vs Gemini 3.1 Pro Preview — how do they compare on real brand websites?</p>",
        unsafe_allow_html=True,
    )

    # ── Model comparison ──────────────────────────────────────────────────
    st.markdown("### Model Comparison")
    col_oai, col_gem = st.columns(2, gap="medium")

    with col_oai:
        st.markdown(
            '<div class="provider-header openai-header">GPT-5 &nbsp;·&nbsp; <span style="opacity:.8;font-weight:400">gpt-5</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown("**✅ Advantages**")
        st.markdown("""
- Crawls 10–14 pages per brand (vs 5–7 for Gemini)
- Rich verbatim quotes pulled directly from the site
- Every claim has an inline source citation
- Thorough compliance — catches SEBI reg numbers, tax clauses
- Picks up specific details: dates, pricing tiers, CIN numbers
""")
        st.markdown("**❌ Disadvantages**")
        st.markdown("""
- Slow — 112–129s average per brand
- Very high token usage — 60k–88k input tokens per brand
- Higher cost — ~$0.06–0.08 per brand (~₹5–7)
""")

    with col_gem:
        st.markdown(
            '<div class="provider-header gemini-header">Gemini &nbsp;·&nbsp; <span style="opacity:.8;font-weight:400">gemini-3.1-pro-preview</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown("**✅ Advantages**")
        st.markdown("""
- 3–4× faster — 36–37s average per brand
- ~70% cheaper per brand (~$0.018–0.020 / ₹1.5–1.7)
- Clean narrative prose — easier to read and share
- Better structural formatting — clear bold headers
- Low token usage — 700–1,600 input tokens per brand
""")
        st.markdown("**❌ Disadvantages**")
        st.markdown("""
- Crawls fewer pages — misses sub-pages
- Paraphrases more than quoting verbatim
- Social links sometimes listed without actual URLs
- Compliance section thinner — misses specific regulatory identifiers
""")

    st.markdown("<div style='margin-top:2.5rem'></div>", unsafe_allow_html=True)

    # ── Brand grid ────────────────────────────────────────────────────────
    st.markdown("### Brands")
    cols = st.columns(3, gap="medium")
    for i, brand in enumerate(brands):
        with cols[i % 3]:
            st.markdown(f"""
<div class="brand-card">
  <span class="brand-name">{html.escape(brand['name'])}</span>
  <span class="brand-url">{html.escape(brand['url'])}</span>
</div>
""", unsafe_allow_html=True)
            if st.button("View Comparison →", key=f"brand_{brand['slug']}", use_container_width=True):
                st.session_state.selected_brand = brand["slug"]
                st.rerun()


# ---------------------------------------------------------------------------
# Brand detail view
# ---------------------------------------------------------------------------

def render_brand_detail(brand: dict) -> None:
    if st.button("← Back", type="secondary"):
        del st.session_state.selected_brand
        st.rerun()

    st.markdown(f"## {html.escape(brand['name'])}", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:#6b7280;font-size:0.9rem;margin-top:-0.4rem;margin-bottom:1.5rem'>"
        f"{html.escape(brand['url'])}</p>",
        unsafe_allow_html=True,
    )

    # ── Metadata row ──────────────────────────────────────────────────────
    def fmt_meta(provider_data, label: str, color: str, fallback_model: str) -> str:
        if provider_data is None:
            return (
                f'<div class="meta-row">'
                f'<span class="meta-label" style="color:{color}">{html.escape(label)}</span>'
                f' — file not found</div>'
            )
        m = provider_data["meta"]
        model_str = m["model"] if m["model"] != "—" else fallback_model
        return (
            f'<div class="meta-row">'
            f'<span class="meta-label" style="color:{color}">{html.escape(label)}</span>'
            f' &nbsp;<span class="meta-pill">{html.escape(model_str)}</span><br>'
            f'<span style="color:#9ca3af;font-size:0.78rem">TIME</span> {html.escape(m["elapsed"])}'
            f' &nbsp;&nbsp;<span style="color:#9ca3af;font-size:0.78rem">TOKENS</span> '
            f'{html.escape(m["input_tokens"])} in / {html.escape(m["output_tokens"])} out'
            f' &nbsp;&nbsp;<span style="color:#9ca3af;font-size:0.78rem">COST</span> '
            f'{html.escape(m["cost_usd"])} / {html.escape(m["cost_inr"])}'
            f'</div>'
        )

    meta_col_oai, meta_col_gem = st.columns(2, gap="medium")
    with meta_col_oai:
        st.markdown(fmt_meta(brand["openai"], "GPT-5", "#10a37f", "gpt-5"), unsafe_allow_html=True)
    with meta_col_gem:
        st.markdown(fmt_meta(brand["gemini"], "Gemini", "#4285f4", "gemini-3.1-pro-preview"), unsafe_allow_html=True)

    st.markdown("<div style='margin-top:1.5rem'></div>", unsafe_allow_html=True)

    # ── Side-by-side content ──────────────────────────────────────────────
    content_col_oai, content_col_gem = st.columns(2, gap="medium")

    with content_col_oai:
        st.markdown(
            '<div class="provider-header openai-header">GPT-5 Research</div>',
            unsafe_allow_html=True,
        )
        if brand["openai"]:
            st.markdown(brand["openai"]["body"])
        else:
            st.warning("OpenAI file not found.")

    with content_col_gem:
        st.markdown(
            '<div class="provider-header gemini-header">Gemini Research</div>',
            unsafe_allow_html=True,
        )
        if brand["gemini"]:
            st.markdown(brand["gemini"]["body"])
        else:
            st.warning("Gemini file not found.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    brands = load_brands()

    if not brands:
        st.warning("⚠️ No research files found. Make sure `research-output/` exists and contains `{slug}-openai.md` files.")
        return

    if "selected_brand" in st.session_state:
        slug = st.session_state.selected_brand
        brand = next((b for b in brands if b["slug"] == slug), None)
        if brand:
            render_brand_detail(brand)
        else:
            st.error(f"Brand '{slug}' not found.")
            del st.session_state.selected_brand
            st.rerun()
    else:
        render_homepage(brands)


main()
