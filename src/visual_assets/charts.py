import logging
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend (required for server)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from pathlib import Path
from typing import List, Optional
from src.config.settings import PROCESSED_DATA_DIR

logger = logging.getLogger(__name__)

# ─── Dark Theme Configuration ─────────────────────────────────────────
CHART_COLORS = [
    '#1b998b', '#e94d6b', '#0f83f4', '#f79d1e',
    '#a855f7', '#22c55e', '#ef4444', '#06b6d4',
]

DARK_BG = '#0d1b2a'
DARK_FACE = '#111d2e'
GRID_COLOR = '#1e3048'
TEXT_COLOR = '#c8d6e5'
TITLE_COLOR = '#ffffff'


class ChartGenerator:
    """
    Generates professional dark-themed charts using matplotlib.
    All charts are saved as PNG images to be embedded in PPTX slides.
    """

    @staticmethod
    def _apply_dark_style(fig, ax, title: str):
        """Applies consistent dark theme styling to any chart."""
        fig.patch.set_facecolor(DARK_BG)
        ax.set_facecolor(DARK_FACE)

        ax.set_title(title, color=TITLE_COLOR, fontsize=16, fontweight='bold', pad=15)
        ax.tick_params(colors=TEXT_COLOR, labelsize=10)
        ax.spines['bottom'].set_color(GRID_COLOR)
        ax.spines['left'].set_color(GRID_COLOR)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.yaxis.label.set_color(TEXT_COLOR)
        ax.xaxis.label.set_color(TEXT_COLOR)
        ax.grid(axis='y', color=GRID_COLOR, linestyle='--', alpha=0.5)

    @staticmethod
    def generate_bar_chart(title: str, labels: List[str], values: List[float], filename: str) -> str:
        """Generates a dark-themed bar chart with gradient-like colored bars."""
        output_path = PROCESSED_DATA_DIR / f"{filename}.png"

        fig, ax = plt.subplots(figsize=(8, 5))
        colors = [CHART_COLORS[i % len(CHART_COLORS)] for i in range(len(labels))]

        bars = ax.bar(labels, values, color=colors, width=0.6, edgecolor='none', zorder=3)

        # Add value labels on top of bars
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(values) * 0.02,
                    f'{val:g}', ha='center', va='bottom', color=TEXT_COLOR, fontsize=11, fontweight='bold')

        ChartGenerator._apply_dark_style(fig, ax, title)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=10)

        plt.tight_layout()
        fig.savefig(str(output_path), dpi=150, bbox_inches='tight', facecolor=DARK_BG)
        plt.close(fig)

        logger.info(f"Bar chart saved: {output_path}")
        return str(output_path)

    @staticmethod
    def generate_pie_chart(title: str, labels: List[str], values: List[float], filename: str) -> str:
        """Generates a dark-themed pie/donut chart."""
        output_path = PROCESSED_DATA_DIR / f"{filename}.png"

        fig, ax = plt.subplots(figsize=(7, 7))
        fig.patch.set_facecolor(DARK_BG)

        colors = [CHART_COLORS[i % len(CHART_COLORS)] for i in range(len(labels))]

        wedges, texts, autotexts = ax.pie(
            values, labels=labels, colors=colors,
            autopct='%1.1f%%', startangle=90,
            wedgeprops=dict(width=0.5, edgecolor=DARK_BG, linewidth=2),  # Donut style
            pctdistance=0.75,
            textprops={'color': TEXT_COLOR, 'fontsize': 11}
        )

        for autotext in autotexts:
            autotext.set_color(TITLE_COLOR)
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)

        ax.set_title(title, color=TITLE_COLOR, fontsize=16, fontweight='bold', pad=20)

        plt.tight_layout()
        fig.savefig(str(output_path), dpi=150, bbox_inches='tight', facecolor=DARK_BG)
        plt.close(fig)

        logger.info(f"Pie chart saved: {output_path}")
        return str(output_path)

    @staticmethod
    def generate_line_chart(title: str, labels: List[str], values: List[float], filename: str) -> str:
        """Generates a dark-themed line chart with area fill."""
        output_path = PROCESSED_DATA_DIR / f"{filename}.png"

        fig, ax = plt.subplots(figsize=(8, 5))

        x = range(len(labels))
        ax.plot(x, values, color=CHART_COLORS[0], linewidth=2.5, marker='o',
                markerfacecolor=CHART_COLORS[1], markeredgecolor=CHART_COLORS[0],
                markersize=8, zorder=3)

        # Area fill under the line
        ax.fill_between(x, values, alpha=0.15, color=CHART_COLORS[0])

        # Value labels at each point
        for i, val in enumerate(values):
            ax.text(i, val + max(values) * 0.03, f'{val:g}',
                    ha='center', color=TEXT_COLOR, fontsize=10, fontweight='bold')

        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=30, ha='right')

        ChartGenerator._apply_dark_style(fig, ax, title)

        plt.tight_layout()
        fig.savefig(str(output_path), dpi=150, bbox_inches='tight', facecolor=DARK_BG)
        plt.close(fig)

        logger.info(f"Line chart saved: {output_path}")
        return str(output_path)

    @staticmethod
    def generate_horizontal_bar_chart(title: str, labels: List[str], values: List[float], filename: str) -> str:
        """Generates a dark-themed horizontal bar chart — great for comparisons."""
        output_path = PROCESSED_DATA_DIR / f"{filename}.png"

        fig, ax = plt.subplots(figsize=(8, 5))
        colors = [CHART_COLORS[i % len(CHART_COLORS)] for i in range(len(labels))]

        y_pos = range(len(labels))
        bars = ax.barh(y_pos, values, color=colors, height=0.5, edgecolor='none', zorder=3)

        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels)

        # Value labels
        for bar, val in zip(bars, values):
            ax.text(bar.get_width() + max(values) * 0.02, bar.get_y() + bar.get_height() / 2,
                    f'{val:g}', ha='left', va='center', color=TEXT_COLOR, fontsize=11, fontweight='bold')

        ChartGenerator._apply_dark_style(fig, ax, title)
        ax.grid(axis='x', color=GRID_COLOR, linestyle='--', alpha=0.5)
        ax.grid(axis='y', visible=False)

        plt.tight_layout()
        fig.savefig(str(output_path), dpi=150, bbox_inches='tight', facecolor=DARK_BG)
        plt.close(fig)

        logger.info(f"Horizontal bar chart saved: {output_path}")
        return str(output_path)


if __name__ == "__main__":
    # Quick test
    ChartGenerator.generate_bar_chart(
        "Revenue by Quarter", ["Q1", "Q2", "Q3", "Q4"], [1.2, 2.5, 3.8, 4.2], "test_bar"
    )
    ChartGenerator.generate_pie_chart(
        "Market Share", ["Product A", "Product B", "Product C"], [45, 30, 25], "test_pie"
    )
    print("Chart Generator module ready.")
