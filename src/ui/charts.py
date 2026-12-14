from src.ui.theme import (
    BACKGROUND,
    CARD,
    BORDER,
    HIGHLIGHT,
    ORANGE,
    PRIMARY_TEXT,
)


def style_chart(fig, height=330, margin_left=18):
    """Apply the shared dark Plotly styling."""

    fig.update_layout(
        height=height,
        template="plotly_dark",
        autosize=True,
        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,
        font=dict(
            color=PRIMARY_TEXT,
            family="Arial",
        ),
        title_font=dict(
            color=PRIMARY_TEXT,
            size=14,
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
        ),
        margin=dict(l=margin_left, r=18, t=48, b=28),
        hoverlabel=dict(
            bgcolor=CARD,
            font_color=PRIMARY_TEXT,
        ),
    )

    fig.update_xaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER,
        showline=True,
        linecolor=BORDER,
        title_font=dict(size=11),
        tickfont=dict(size=11),
    )

    fig.update_yaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER,
        showline=True,
        linecolor=BORDER,
        title_font=dict(size=11),
        tickfont=dict(size=10),
        tickformat=",.0f",
    )

    return fig
