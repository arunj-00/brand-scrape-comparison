# Brand Scrape Result Comparison Viewer

Compares GPT-5 vs Gemini 3.1 Pro Preview brand website research output side by side.

## Setup

```bash
pip install streamlit
```

## Run

```bash
streamlit run app.py
```

## Adding brands

1. Drop new `{slug}-openai.md` and `{slug}-gemini.md` files into `research-output/`
2. Add the slug to `BRAND_NAMES` and `BRAND_URLS` in `app.py`
