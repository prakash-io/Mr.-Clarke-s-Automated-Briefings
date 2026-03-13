import os
import logging
from pathlib import Path
from typing import Optional
from src.visual_assets.images import ImageGenerator
from src.visual_assets.charts import ChartGenerator
from src.config.settings import PROCESSED_DATA_DIR

logger = logging.getLogger(__name__)

class VisualAssetFetcher:
    """
    Unified manager for fetching images, icons, and generating diagrams.
    Implements caching and multi-source fallbacks.
    """
    
    @staticmethod
    def fetch_image(prompt: str, filename_prefix: str) -> Optional[str]:
        """Fetches a high-quality stock photo."""
        # Future: Add Unsplash/Pexels integration here if keys provided in env
        logger.info(f"Fetching stock photo for: {prompt}")
        return ImageGenerator.fetch_real_photo(prompt, filename_prefix)

    @staticmethod
    def fetch_icon(prompt: str, filename_prefix: str) -> Optional[str]:
        """Fetches a minimalistic icon symbol."""
        # Refine prompt for icons
        icon_prompt = f"{prompt} minimal line icon symbol material design transparent fallback"
        logger.info(f"Fetching icon for: {prompt}")
        return ImageGenerator.fetch_real_photo(icon_prompt, f"icon_{filename_prefix}")

    @staticmethod
    def generate_diagram(prompt: str, filename_prefix: str) -> Optional[str]:
        """
        Generates a conceptual diagram based on a prompt.
        Uses DiagramGenerator for local flowchart/network rendering.
        """
        from src.visual_assets.diagrams import DiagramGenerator
        logger.info(f"Generating diagram for: {prompt}")
        return DiagramGenerator.generate_flow_diagram(prompt, f"dg_{filename_prefix}")

    @staticmethod
    def get_chart(data, filename_prefix: str) -> Optional[str]:
        """Interface to the existing ChartGenerator."""
        if not data:
            return None
            
        ctype = data.chart_type
        title = data.chart_title
        labels = data.labels
        values = data.values
        
        try:
            if ctype == 'pie': return ChartGenerator.generate_pie_chart(title, labels, values, filename_prefix)
            elif ctype == 'line': return ChartGenerator.generate_line_chart(title, labels, values, filename_prefix)
            elif ctype == 'horizontal_bar': return ChartGenerator.generate_horizontal_bar_chart(title, labels, values, filename_prefix)
            else: return ChartGenerator.generate_bar_chart(title, labels, values, filename_prefix)
        except Exception as e:
            logger.error(f"Chart generation failed: {e}")
            return None
