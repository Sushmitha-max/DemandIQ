import streamlit as st


def show_page_header(title, subtitle):
    st.markdown(
        f"""
        <div class="main-header">
            <div class="main-title">{title}</div>
            <div class="main-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_metric(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_insight_card(content):
    st.markdown(
        f'<div class="insight-card">{content}</div>',
        unsafe_allow_html=True,
    )


def show_section_heading(title):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True,
    )


def show_empty_message():
    st.warning(
        "No forecast records match the selected filters. "
        "Change the filters to view the dashboard."
    )


def make_download(data, filename, label="Download CSV"):
    csv_data = data.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=label,
        data=csv_data,
        file_name=filename,
        mime="text/csv",
    )


def show_footer():
    st.markdown("---")
    st.markdown(
        """
        <div style="
            text-align:center;
            color:#AAB2BF;
            font-size:12px;
            padding:10px;
        ">
            DemandIQ | Sales Intelligence & Demand Forecasting Platform
            <br>
            Built with Python, MySQL, Pandas, Scikit-learn, Streamlit and Plotly
        </div>
        """,
        unsafe_allow_html=True,
    )
