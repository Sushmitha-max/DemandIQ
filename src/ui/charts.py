from src.ui.theme import (
    BACKGROUND,
    CARD,
    BORDER,
    ORANGE,
    PRIMARY_TEXT,
)


def style_chart(fig, height=330):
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
            color=ORANGE,
            size=18,
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
        ),
        margin=dict(l=18, r=18, t=48, b=28),
        hoverlabel=dict(
            bgcolor=CARD,
            font_color=PRIMARY_TEXT,
        ),
    )

    fig.update_xaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER,
    )

    fig.update_yaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER,
    )

    return fig
