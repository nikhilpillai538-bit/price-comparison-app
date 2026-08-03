import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import serpapi

# ----------------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Smart Price Comparison Tool",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# CUSTOM CSS
# ----------------------------------------------------------------------------
st.markdown("""
<style>
    /* Page background */
    .stApp {
        background: linear-gradient(180deg, #f7f9fc 0%, #eef1f8 100%);
    }

    /* Header */
    .app-header {
        display: flex;
        align-items: center;
        gap: 18px;
        padding: 18px 28px;
        border-radius: 16px;
        background: #0f172a;
        color: white;
        margin-bottom: 22px;
        box-shadow: 0 8px 24px rgba(15,23,42,0.25);
    }
    .app-header h1 {
        margin: 0;
        font-size: 26px;
        font-weight: 700;
    }
    .app-header p {
        margin: 2px 0 0 0;
        font-size: 14px;
        opacity: 0.9;
    }

    /* Product card */
    .product-card {
        display: flex;
        flex-direction: column;
        border-radius: 14px;
        padding: 14px;
        background: white;
        box-shadow: 0 2px 10px rgba(20,20,43,0.06);
        border: 1px solid #ececf5;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        margin-bottom: 10px;
    }
    .product-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(20,20,43,0.12);
    }
    .best-deal-card {
        border: 2px solid #22c55e;
        box-shadow: 0 4px 18px rgba(34,197,94,0.25);
    }

    /* Fixed-height image so every card lines up regardless of source image size */
    .product-image-wrap {
        width: 100%;
        height: 170px;
        border-radius: 10px;
        background: #f9fafb;
        display: flex;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        margin-bottom: 10px;
    }
    .product-image-wrap img {
        max-width: 100%;
        max-height: 100%;
        object-fit: contain;
    }

    /* Fixed-height rows so badges/titles/prices/meta all end at the same point */
    .badge-row {
        height: 26px;
        overflow: hidden;
        margin-bottom: 6px;
    }
    .badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.3px;
    }
    .badge-best {
        background: #dcfce7;
        color: #15803d;
    }
    .badge-store {
        background: #e5e7eb;
        color: #1f2937;
    }
    .product-title {
        font-size: 14px;
        font-weight: 600;
        color: #1f2937;
        height: 38px;
        line-height: 1.3;
        overflow: hidden;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
    }
    .price-tag {
        font-size: 22px;
        font-weight: 800;
        color: #111827;
        margin: 6px 0 2px 0;
        height: 28px;
    }
    .meta-row {
        font-size: 12px;
        color: #6b7280;
        margin-top: 4px;
        height: 18px;
        overflow: hidden;
        margin-bottom: 4px;
    }

    /* Buttons */
    div.stButton > button, .stDownloadButton button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        border: none !important;
    }
    div.stButton > button[kind="primary"], .stLinkButton a {
        background: #0f172a !important;
        color: white !important;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #111827;
    }
    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] textarea {
        background: #ffffff !important;
        color: #111827 !important;
        border: 1px solid #d1d5db !important;
    }
    section[data-testid="stSidebar"] [data-baseweb="input"],
    section[data-testid="stSidebar"] [data-testid="stNumberInput"] > div {
        background: #ffffff !important;
        border-radius: 8px;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: white;
        border-radius: 12px;
        padding: 12px 16px;
        border: 1px solid #ececf5;
        box-shadow: 0 2px 8px rgba(20,20,43,0.05);
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: #e5e7eb;
        border-radius: 10px;
        padding: 6px;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #374151 !important;
        font-weight: 600;
        border-radius: 8px !important;
        padding: 8px 16px !important;
    }
    .stTabs [data-baseweb="tab"] p {
        color: #374151 !important;
    }
    .stTabs [aria-selected="true"] {
        background: #ffffff !important;
        color: #0f172a !important;
    }
    .stTabs [aria-selected="true"] p {
        color: #0f172a !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: transparent !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------------------
def parse_price(raw_price):
    """Safely parse a SerpApi price string like '₹1,299' into a float."""
    if not raw_price:
        return None
    try:
        cleaned = "".join(ch for ch in raw_price if ch.isdigit() or ch in ".,")
        cleaned = cleaned.replace(",", "")
        return float(cleaned) if cleaned else None
    except (ValueError, TypeError):
        return None


@st.cache_data(show_spinner=False, ttl=600)
def compare(prd_name):
    client = serpapi.Client(api_key="5fa80b7761e7ef25cd99abf2c039b009887e7ddd677dbd6723826a91f09f8bd7")
    results = client.search({
        "engine": "google_shopping",
        "q": prd_name,
        "location": "India",
        "gl": "in",
    })
    return results.get("shopping_results", [])


def render_product_card(item, is_best=False):
    title = item.get("title", "Unknown product")
    price_str = item.get("price", "N/A")
    store = item.get("source") or item.get("store_name") or "Unknown store"
    delivery = item.get("delivery", "—")
    availability = item.get("availability", "—")
    thumbnail = item.get("thumbnail")
    link = item.get("product_link", "#")

    card_class = "product-card best-deal-card" if is_best else "product-card"

    badges = f'<span class="badge badge-store">{store}</span>'
    if is_best:
        badges += ' <span class="badge badge-best">🏆 Best Deal</span>'

    image_html = (
        f'<div class="product-image-wrap"><img src="{thumbnail}" /></div>'
        if thumbnail else
        '<div class="product-image-wrap">No image</div>'
    )

    with st.container():
        st.markdown(
            f"""
            <div class="{card_class}">
                {image_html}
                <div class="badge-row">{badges}</div>
                <div class="product-title">{title}</div>
                <div class="price-tag">{price_str}</div>
                <div class="meta-row">🚚 {delivery} &nbsp;|&nbsp; 📦 {availability}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.link_button("🛍️ Buy Now", link, use_container_width=True)

        with st.expander("More details"):
            st.write(f"**Product ID:** {item.get('product_id', '—')}")
            st.write(f"**Product Type:** {item.get('product_type', '—')}")


# ----------------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------------
st.markdown("""
<div class="app-header">
    <div style="font-size:38px;">🛒</div>
    <div>
        <h1>Smart Price Comparison Tool</h1>
        <p>Compare prices across stores instantly and find the best deal</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# SIDEBAR — SEARCH FORM
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("##Search")
    with st.form("search_form"):
        prd_name = st.text_input("Product name", placeholder="e.g. iPhone 15")
        number = st.number_input(
            "Number of options to compare",
            min_value=1,
            max_value=20,
            value=6,
            step=1,
            help="Use the +/- buttons to adjust",
        )
        submitted = st.form_submit_button("Compare Prices", type="primary", use_container_width=True)

    st.markdown("---")
    st.caption("Data powered by Google Shopping via SerpApi.")

# ----------------------------------------------------------------------------
# MAIN LOGIC
# ----------------------------------------------------------------------------
if submitted:
    clean_name = (prd_name or "").strip()

    if not clean_name:
        st.warning("Please enter a product name in the sidebar.")
        st.stop()

    with st.spinner("Fetching the best prices for you..."):
        shopping_results = compare(clean_name.replace(" ", ""))

    if not shopping_results:
        st.error("No results found. Try a different product name.")
        st.stop()

    # Build a clean list with parsed prices, skipping unparseable entries
    items = []
    for entry in shopping_results[: min(number, len(shopping_results))]:
        price_val = parse_price(entry.get("price"))
        if price_val is not None:
            items.append({**entry, "_price": price_val})

    if not items:
        st.error("Couldn't parse pricing information for this product.")
        st.stop()

    prices = [it["_price"] for it in items]
    best_item = min(items, key=lambda it: it["_price"])

    # ---- Summary metrics ----
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Options found", len(items))
    m2.metric("Lowest price", f"₹{min(prices):,.0f}")
    m3.metric("Highest price", f"₹{max(prices):,.0f}")
    m4.metric("Average price", f"₹{sum(prices)/len(prices):,.0f}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ---- Sidebar cheapest summary ----
    with st.sidebar:
        st.markdown("## 🏆 Cheapest Option")
        if best_item.get("thumbnail"):
            st.image(best_item["thumbnail"], use_container_width=True)
        st.markdown(f"**{best_item.get('title', '')[:60]}**")
        st.markdown(f"### ₹{best_item['_price']:,.0f}")
        st.link_button("Go to store", best_item.get("product_link", "#"), use_container_width=True)

    # ---- Tabs: Grid view / Charts ----
    tab_grid, tab_charts = st.tabs(["🗂️ Product Grid", "📊 Comparison Charts"])

    with tab_grid:
        cols_per_row = 3
        for row_start in range(0, len(items), cols_per_row):
            row_items = items[row_start: row_start + cols_per_row]
            cols = st.columns(cols_per_row)
            for col, item in zip(cols, row_items):
                with col:
                    render_product_card(item, is_best=(item is best_item))

    with tab_charts:
        df = pd.DataFrame({
            "Product": [it.get("source") or it.get("store_name") or "Store" for it in items],
            "Price": prices,
        })

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Bar Comparison**")
            st.bar_chart(df, x="Product", y="Price")
        with c2:
            st.markdown("**Area Trend**")
            st.area_chart(df, x="Product", y="Price")

        st.markdown("**Price Line**")
        st.line_chart(df, x="Product", y="Price")

        st.markdown("**Price Share**")
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.pie(df["Price"], labels=df["Product"], autopct="%1.1f%%", startangle=90)
        ax.axis("equal")
        st.pyplot(fig)

else:
    st.info("👈 Enter a product name in the sidebar and click **Compare Prices** to get started.")
    st.image("price compare .jpeg", width=280)




   
