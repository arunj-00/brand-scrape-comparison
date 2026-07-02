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
.block-container { max-width: 1200px; padding-top: 2rem; }

.brand-card {
    border: 1px solid #e0e0e0;
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.5rem;
    background: #fff;
    transition: box-shadow 0.15s;
}
.brand-card:hover { box-shadow: 0 4px 16px rgba(0,0,0,0.08); }

.openai-header {
    border-top: 4px solid #10a37f;
    border-radius: 6px 6px 0 0;
    padding: 0.6rem 1rem;
    background: #f0faf6;
    font-weight: 700;
    margin-bottom: 0.5rem;
}
.gemini-header {
    border-top: 4px solid #4285f4;
    border-radius: 6px 6px 0 0;
    padding: 0.6rem 1rem;
    background: #f0f4ff;
    font-weight: 700;
    margin-bottom: 0.5rem;
}

.verdict-box {
    background: #fffbea;
    border-left: 4px solid #f59e0b;
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.4rem;
    margin-top: 1rem;
}

.meta-box {
    background: #f8f9fa;
    border-radius: 8px;
    padding: 0.8rem 1.2rem;
    font-size: 0.85rem;
    color: #444;
    line-height: 1.8;
}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Homepage
# ---------------------------------------------------------------------------

def render_homepage(brands: list) -> None:
    st.title("🔍 Brand Research Viewer")
    st.caption("GPT-5 vs Gemini 3.1 Pro Preview — how do they compare on real brand websites?")
    st.divider()

    st.subheader("Model Comparison")

    col_oai, col_gem = st.columns(2)

    with col_oai:
        st.markdown('<div class="openai-header">GPT-5 &nbsp;·&nbsp; gpt-5</div>', unsafe_allow_html=True)
        st.markdown("""
**✅ Advantages**
- Crawls 10–14 pages per brand (vs 5–7 for Gemini)
- Rich verbatim quotes pulled directly from the site
- Every claim has an inline source citation `([domain](url))`
- Thorough compliance section — catches SEBI reg numbers, tax clauses, footer disclaimers
- Picks up specific operational details: dates, pricing tiers, CIN numbers

**❌ Disadvantages**
- Slow — 112–129s average per brand
- Very high token usage — 60k–88k input tokens per brand
- Higher cost — ~$0.06–0.08 per brand (~₹5–7)
""")

    with col_gem:
        st.markdown('<div class="gemini-header">Gemini &nbsp;·&nbsp; gemini-3.1-pro-preview</div>', unsafe_allow_html=True)
        st.markdown("""
**✅ Advantages**
- 3–4× faster — 36–37s average per brand
- ~70% cheaper per brand (~$0.018–0.020 / ₹1.5–1.7)
- Clean narrative prose — easier to read and share
- Better structural formatting — clear bold headers and bullet hierarchies
- Low token usage — 700–1,600 input tokens per brand

**❌ Disadvantages**
- Crawls fewer pages — misses sub-pages (e.g. BugleRock PMS portfolio detail)
- Paraphrases more than quoting verbatim
- Social links sometimes listed without actual URLs
- Compliance section thinner — misses specific regulatory identifiers
""")

    st.markdown("""
<div class="verdict-box">
<strong>Verdict:</strong> Use <strong>GPT-5</strong> when you need forensic-level detail and compliance accuracy
— e.g. feeding into the CreativeOS KB where missing a blocked word causes a brand violation.
Use <strong>Gemini</strong> when you need a fast, clean, readable brief — a first-pass overview
or something to share with a client or stakeholder.
</div>
""", unsafe_allow_html=True)

    st.divider()

    st.subheader("Brands")

    cols = st.columns(3)
    for i, brand in enumerate(brands):
        with cols[i % 3]:
            st.markdown(f"""
<div class="brand-card">
  <strong>{brand['name']}</strong><br>
  <span style="color:#888;font-size:0.85rem">{brand['url']}</span>
</div>
""", unsafe_allow_html=True)
            if st.button("View Comparison →", key=f"brand_{brand['slug']}"):
                st.session_state.selected_brand = brand["slug"]
                st.rerun()


# ---------------------------------------------------------------------------
# Brand detail view
# ---------------------------------------------------------------------------

def render_brand_detail(brand: dict) -> None:
    if st.button("← Back to Home"):
        del st.session_state.selected_brand
        st.rerun()

    st.title(f"{brand['name']} — {brand['url']}")
    st.divider()

    meta_col_oai, meta_col_gem = st.columns(2)

    def fmt_meta(provider_data, label: str, fallback_model: str) -> str:
        if provider_data is None:
            return f"<strong>{html.escape(label)}</strong> — file not found"
        m = provider_data["meta"]
        model_str = m["model"] if m["model"] != "—" else fallback_model
        return (
            f"<strong>{html.escape(label)}</strong> &nbsp;·&nbsp; <code>{html.escape(model_str)}</code><br>"
            f"⏱ {html.escape(m['elapsed'])} &nbsp;·&nbsp; "
            f"🔢 {html.escape(m['input_tokens'])} in / {html.escape(m['output_tokens'])} out &nbsp;·&nbsp; "
            f"💰 {html.escape(m['cost_usd'])} / {html.escape(m['cost_inr'])}"
        )

    with meta_col_oai:
        st.markdown(
            f'<div class="meta-box">{fmt_meta(brand["openai"], "GPT-5", "gpt-5")}</div>',
            unsafe_allow_html=True,
        )

    with meta_col_gem:
        st.markdown(
            f'<div class="meta-box">{fmt_meta(brand["gemini"], "Gemini", "gemini-3.1-pro-preview")}</div>',
            unsafe_allow_html=True,
        )

    st.divider()

    content_col_oai, content_col_gem = st.columns(2)

    with content_col_oai:
        st.markdown('<div class="openai-header">GPT-5 Research</div>', unsafe_allow_html=True)
        if brand["openai"]:
            st.markdown(brand["openai"]["body"])
        else:
            st.warning("OpenAI file not found.")

    with content_col_gem:
        st.markdown('<div class="gemini-header">Gemini Research</div>', unsafe_allow_html=True)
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
