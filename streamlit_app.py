from __future__ import annotations

from io import BytesIO
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.analytics import profile
from app.tool_registry import route_question

st.set_page_config(
    page_title="SheetMind AI | Spreadsheet Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root { --sm-ink:#172033; --sm-muted:#667085; --sm-line:#e7eaf0; --sm-accent:#5b6cf9; }
.block-container {padding-top:1.5rem; padding-bottom:3rem; max-width:1500px;}
[data-testid="stSidebar"] {border-right:1px solid var(--sm-line);}
.hero {padding:1.35rem 1.5rem; border:1px solid var(--sm-line); border-radius:18px;
 background:linear-gradient(120deg,#f7f8ff 0%,#ffffff 70%); margin-bottom:1.1rem;}
.hero h1 {font-size:2rem; letter-spacing:-.04em; margin:0 0 .3rem 0; color:var(--sm-ink);}
.hero p {color:var(--sm-muted); margin:0; font-size:.98rem;}
.metric-card {border:1px solid var(--sm-line); border-radius:14px; padding:1rem 1.1rem; background:white;}
.metric-label {font-size:.78rem; color:var(--sm-muted); text-transform:uppercase; letter-spacing:.06em;}
.metric-value {font-size:1.7rem; font-weight:700; color:var(--sm-ink); margin-top:.25rem;}
.section-title {font-size:1.15rem; font-weight:650; color:var(--sm-ink); margin:.4rem 0 .75rem 0;}
.stButton>button, .stDownloadButton>button {border-radius:10px; font-weight:600;}
div[data-testid="stDataFrame"] {border:1px solid var(--sm-line); border-radius:12px; overflow:hidden;}
</style>
""", unsafe_allow_html=True)

for key, default in {
    "df_original": None, "df_working": None, "source_name": None,
    "active_sheet": None, "history": [], "chat": [],
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def load_uploaded(uploaded, sheet_name=None):
    raw = uploaded.getvalue()
    suffix = Path(uploaded.name).suffix.lower()
    if suffix == ".csv":
        try:
            frame = pd.read_csv(BytesIO(raw))
        except UnicodeDecodeError:
            frame = pd.read_csv(BytesIO(raw), encoding="latin-1")
        sheets = ["Data"]
    elif suffix in {".xlsx", ".xlsm", ".xls"}:
        book = pd.ExcelFile(BytesIO(raw))
        sheets = book.sheet_names
        chosen = sheet_name if sheet_name in sheets else sheets[0]
        frame = pd.read_excel(BytesIO(raw), sheet_name=chosen)
    else:
        raise ValueError("Supported formats are CSV, XLSX, XLSM and XLS.")
    return frame, sheets


def push_history():
    st.session_state.history.append(st.session_state.df_working.copy(deep=True))
    st.session_state.history = st.session_state.history[-20:]


def excel_bytes(frame: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        frame.to_excel(writer, index=False, sheet_name="Analysis")
    return output.getvalue()


with st.sidebar:
    st.markdown("## 📊 SheetMind AI")
    st.caption("Spreadsheet intelligence workspace")
    uploaded = st.file_uploader(
        "Upload a spreadsheet",
        type=["csv", "xlsx", "xlsm", "xls"],
        help="Files are processed in this app session.",
    )
    if uploaded is not None:
        signature = f"{uploaded.name}:{uploaded.size}"
        if st.session_state.get("upload_signature") != signature:
            try:
                df, sheets = load_uploaded(uploaded)
                st.session_state.df_original = df.copy(deep=True)
                st.session_state.df_working = df.copy(deep=True)
                st.session_state.source_name = uploaded.name
                st.session_state.sheets = sheets
                st.session_state.active_sheet = sheets[0]
                st.session_state.history = []
                st.session_state.chat = []
                st.session_state.upload_signature = signature
                st.success("Spreadsheet loaded")
            except Exception as exc:
                st.error(f"Unable to read file: {exc}")

    if st.session_state.df_working is not None:
        st.divider()
        if (
            uploaded is not None
            and Path(uploaded.name).suffix.lower() in {".xlsx", ".xlsm", ".xls"}
            and len(st.session_state.get("sheets", [])) > 1
        ):
            selected_sheet = st.selectbox(
                "Workbook sheet",
                st.session_state.sheets,
                index=st.session_state.sheets.index(st.session_state.active_sheet),
            )
            if selected_sheet != st.session_state.active_sheet:
                try:
                    next_df, _ = load_uploaded(uploaded, selected_sheet)
                    st.session_state.df_original = next_df.copy(deep=True)
                    st.session_state.df_working = next_df.copy(deep=True)
                    st.session_state.active_sheet = selected_sheet
                    st.session_state.history = []
                    st.session_state.chat = []
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not open worksheet: {exc}")
        st.markdown("**Workspace**")
        page = st.radio(
            "Navigate",
            ["Overview", "Explore data", "Clean & transform", "AI analyst", "Export"],
            label_visibility="collapsed",
        )
        st.caption(f"Active file: {st.session_state.source_name}")
        if st.button("Reset to original", use_container_width=True):
            st.session_state.df_working = st.session_state.df_original.copy(deep=True)
            st.session_state.history = []
            st.rerun()
    else:
        page = "Overview"
        st.info("Upload a CSV or Excel workbook to begin.")
    st.divider()
    st.caption("Local-first analysis · Deterministic calculations · Optional AI-ready workflow")

st.markdown("""
<div class="hero">
  <h1>Make better decisions from your data.</h1>
  <p>Explore spreadsheets, diagnose data quality, clean datasets and ask questions in plain language.</p>
</div>
""", unsafe_allow_html=True)

if st.session_state.df_working is None:
    st.markdown("### Start with a dataset")
    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("**What you can do in SheetMind AI**")
        st.markdown(
            "- Inspect CSV and Excel files\n"
            "- Review missing values and duplicates\n"
            "- Explore numeric summaries and correlations\n"
            "- Filter, sort and clean data\n"
            "- Ask questions using the built-in analysis assistant\n"
            "- Export your cleaned data"
        )
    with right:
        st.info(
            "**Supported formats**\n\nCSV · XLSX · XLSM · XLS\n\n"
            "For best results, use a table with one header row and consistent column types."
        )
    st.stop()

df = st.session_state.df_working
if page == "Overview":
    st.markdown('<div class="section-title">Dataset overview</div>', unsafe_allow_html=True)
    p = profile(df)
    metrics = [
        ("Rows", f"{p['rows']:,}"),
        ("Columns", f"{p['columns']:,}"),
        ("Duplicate rows", f"{p['duplicate_rows']:,}"),
        ("Missing cells", f"{sum(p['missing'].values()):,}"),
    ]
    cols = st.columns(4)
    for col, (label, value) in zip(cols, metrics):
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div></div>',
                unsafe_allow_html=True,
            )
    st.write("")
    a, b = st.columns([1.15, 1])
    with a:
        st.markdown("**Data preview**")
        st.dataframe(df.head(15), use_container_width=True, height=420)
    with b:
        st.markdown("**Column quality**")
        quality = pd.DataFrame({
            "Column": list(p["missing"].keys()),
            "Type": [str(x) for x in df.dtypes],
            "Missing": list(p["missing"].values()),
            "Missing %": [
                round(v / max(len(df), 1) * 100, 2)
                for v in p["missing"].values()
            ],
        })
        st.dataframe(quality, use_container_width=True, hide_index=True, height=420)
    with st.expander("Numeric descriptive statistics"):
        st.dataframe(df.describe(include="number").T, use_container_width=True)

elif page == "Explore data":
    st.markdown('<div class="section-title">Explore your dataset</div>', unsafe_allow_html=True)
    all_columns = list(df.columns)
    chosen = st.multiselect("Choose columns", all_columns, default=all_columns)
    view = df[chosen] if chosen else df.iloc[:, 0:0]
    search = st.text_input(
        "Filter rows (text match across selected columns)",
        placeholder="Type a value to search",
    )
    if search and chosen:
        mask = view.astype(str).apply(
            lambda col: col.str.contains(search, case=False, na=False)
        ).any(axis=1)
        view = view.loc[mask]
    st.caption(f"Showing {len(view):,} of {len(df):,} rows")
    st.dataframe(view, use_container_width=True, height=520)
    numeric = list(df.select_dtypes(include="number").columns)
    if numeric:
        st.markdown("**Quick distribution**")
        chart_col = st.selectbox("Numeric column", numeric)
        st.bar_chart(df[chart_col].dropna().value_counts().sort_index().head(50))

elif page == "Clean & transform":
    st.markdown('<div class="section-title">Clean & transform</div>', unsafe_allow_html=True)
    st.caption("Each action creates a reversible snapshot. The original upload remains unchanged in this session.")
    tab1, tab2, tab3 = st.tabs(["Missing values", "Duplicates", "Sort & filter"])
    with tab1:
        missing_cols = [c for c in df.columns if df[c].isna().any()]
        if not missing_cols:
            st.success("No missing values found.")
        else:
            st.dataframe(
                pd.DataFrame({
                    "Column": missing_cols,
                    "Missing": [int(df[c].isna().sum()) for c in missing_cols],
                }),
                hide_index=True,
                use_container_width=True,
            )
            target = st.selectbox("Column to clean", missing_cols)
            strategy = st.selectbox(
                "Replacement",
                [
                    "Drop rows with missing values",
                    "Fill with mean (numeric)",
                    "Fill with median (numeric)",
                    "Fill with mode",
                    "Fill with a value",
                ],
            )
            fill_value = st.text_input(
                "Replacement value",
                disabled=strategy != "Fill with a value",
            )
            if st.button("Apply missing-value action"):
                try:
                    push_history()
                    if strategy == "Drop rows with missing values":
                        st.session_state.df_working = df.dropna(subset=[target]).copy()
                    elif strategy == "Fill with mean (numeric)":
                        if not pd.api.types.is_numeric_dtype(df[target]):
                            raise ValueError("Mean requires a numeric column.")
                        st.session_state.df_working = df.copy()
                        st.session_state.df_working[target] = df[target].fillna(df[target].mean())
                    elif strategy == "Fill with median (numeric)":
                        if not pd.api.types.is_numeric_dtype(df[target]):
                            raise ValueError("Median requires a numeric column.")
                        st.session_state.df_working = df.copy()
                        st.session_state.df_working[target] = df[target].fillna(df[target].median())
                    elif strategy == "Fill with mode":
                        modes = df[target].mode(dropna=True)
                        if modes.empty:
                            raise ValueError("No non-missing mode is available.")
                        st.session_state.df_working = df.copy()
                        st.session_state.df_working[target] = df[target].fillna(modes.iloc[0])
                    else:
                        st.session_state.df_working = df.copy()
                        st.session_state.df_working[target] = df[target].fillna(fill_value)
                    st.success("Transformation applied.")
                    st.rerun()
                except Exception as exc:
                    if st.session_state.history:
                        st.session_state.history.pop()
                    st.error(str(exc))
    with tab2:
        duplicate_count = int(df.duplicated().sum())
        st.metric("Duplicate rows", duplicate_count)
        if st.button("Remove duplicate rows", disabled=duplicate_count == 0):
            push_history()
            st.session_state.df_working = df.drop_duplicates().copy()
            st.success("Duplicates removed.")
            st.rerun()
    with tab3:
        sort_col = st.selectbox("Sort by", all_columns)
        ascending = st.toggle("Ascending", value=True)
        filter_col = st.selectbox("Filter column", all_columns, key="filter_col")
        unique_values = df[filter_col].dropna().astype(str).unique().tolist()
        if len(unique_values) <= 200:
            selected_values = st.multiselect("Keep values", unique_values, default=unique_values)
            filter_enabled = st.checkbox("Apply value filter")
            contains = ""
        else:
            contains = st.text_input("Keep rows where value contains")
            filter_enabled = bool(contains)
            selected_values = []
        if st.button("Apply sort and filter"):
            push_history()
            result = df.sort_values(sort_col, ascending=ascending, na_position="last")
            if filter_enabled:
                if len(unique_values) <= 200:
                    result = result[result[filter_col].astype(str).isin(selected_values)]
                else:
                    result = result[
                        result[filter_col].astype(str).str.contains(
                            contains, case=False, na=False
                        )
                    ]
            st.session_state.df_working = result.copy()
            st.success("View updated.")
            st.rerun()
    undo_col, spacer = st.columns([1, 4])
    with undo_col:
        if st.button("↶ Undo last action", disabled=not st.session_state.history):
            st.session_state.df_working = st.session_state.history.pop()
            st.rerun()

elif page == "AI analyst":
    st.markdown('<div class="section-title">Ask your data</div>', unsafe_allow_html=True)
    st.caption("Answers are calculated from the active dataset. Unsupported requests are identified rather than guessed.")
    examples = [
        "Show missing values",
        "How many duplicate rows are there?",
        "Give me descriptive statistics",
        "What is the average?",
        "Show correlations",
    ]
    with st.expander("Example questions"):
        st.write(" · ".join(examples))
    for item in st.session_state.chat:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
            if item.get("result") is not None:
                st.json(item["result"])
    question = st.chat_input("Ask a question about this dataset…")
    if question:
        st.session_state.chat.append({"role": "user", "content": question})
        result = route_question(df, question)
        response = result.get("answer", "Analysis completed.")
        st.session_state.chat.append({
            "role": "assistant",
            "content": response,
            "result": result.get("result"),
        })
        st.rerun()

elif page == "Export":
    st.markdown('<div class="section-title">Export your dataset</div>', unsafe_allow_html=True)
    st.write(f"Current dataset: **{len(df):,} rows × {len(df.columns):,} columns**")
    csv_data = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download CSV",
        csv_data,
        file_name="sheetmind_cleaned.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.download_button(
        "Download Excel workbook",
        excel_bytes(df),
        file_name="sheetmind_cleaned.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
    st.info(
        "Exports contain the current working table. Original workbook formatting, "
        "formulas and multiple-sheet structure are not preserved in this deployment build."
    )

st.divider()
st.caption("SheetMind AI · Streamlit deployment build · Do not upload confidential or regulated data to a public demo.")
