import logging
import random
import math
import requests
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from duckduckgo_search import DDGS
from typing import Optional, List
from src.config.settings import PROCESSED_DATA_DIR

logger = logging.getLogger(__name__)

# Color palettes matching the PPTX slide themes
PALETTES = [
    [(27, 153, 139), (15, 131, 244), (168, 85, 247)],    # Teal-Blue-Purple
    [(233, 77, 107), (247, 157, 30), (239, 68, 68)],      # Rose-Amber-Red
    [(15, 131, 244), (6, 182, 212), (34, 197, 94)],       # Blue-Cyan-Green
    [(168, 85, 247), (233, 77, 107), (247, 157, 30)],     # Purple-Rose-Amber
    [(34, 197, 94), (27, 153, 139), (6, 182, 212)],       # Green-Teal-Cyan
]


class ImageGenerator:
    """
    Generates abstract decorative images locally using Pillow
    AND fetches real stock photos using free search if requested.
    """

    @staticmethod
    def fetch_real_photo(query: str, filename: str) -> Optional[str]:
        """
        Searches for a real photo using DuckDuckGo, downloads it,
        and TRANSCODES it to JPEG to ensure compatibility with python-pptx.
        """
        import io
        if not query or not str(query).strip():
            logger.warning("No image query provided. Skipping photo search.")
            return None

        try:
            logger.info(f"Searching for real photo: {query}")
            with DDGS() as ddgs:
                results = list(ddgs.images(query, max_results=5))
                if results:
                    # Choose a random one from top results for variety
                    img_url = random.choice(results)['image']
                    output_path = PROCESSED_DATA_DIR / f"{filename}.jpg"
                    
                    response = requests.get(img_url, timeout=10)
                    if response.status_code == 200:
                        # --- TRANSCODING LAYER ---
                        # Use Pillow to open the image from memory
                        # This handles WEBP, PNG, etc. and converts to true JPEG
                        img_data = io.BytesIO(response.content)
                        with Image.open(img_data) as img:
                            # Convert to RGB (removes transparency/alpha which JPEG doesn't support)
                            rgb_img = img.convert("RGB")
                            rgb_img.save(str(output_path), "JPEG", quality=85)
                            
                        logger.info(f"Real photo transcoded to JPEG: {output_path}")
                        return str(output_path)
            
            logger.warning(f"No results found for photo query: {query}")
            return None
        except Exception as e:
            logger.error(f"Error fetching/transcoding real photo: {e}")
            return None

    @staticmethod
    def generate_abstract_background(filename: str, slide_index: int = 0,
                                      width: int = 800, height: int = 600) -> str:
        """
        Creates an abstract geometric background image with glowing circles,
        gradient overlays, and geometric patterns.
        """
        output_path = PROCESSED_DATA_DIR / f"{filename}.png"
        palette = PALETTES[slide_index % len(PALETTES)]

        # Dark base
        img = Image.new('RGB', (width, height), (13, 27, 42))
        draw = ImageDraw.Draw(img)

        # ── Gradient overlay (radial-like using concentric shapes) ──
        center_x, center_y = width // 2, height // 2
        for r in range(max(width, height), 0, -4):
            alpha = int(20 * (r / max(width, height)))
            color = tuple(min(255, c + alpha) for c in (13, 27, 42))
            draw.ellipse(
                [center_x - r, center_y - r, center_x + r, center_y + r],
                fill=color
            )

        # ── Glowing circles ──
        overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)

        random.seed(slide_index * 42)  # Deterministic per slide
        for _ in range(8):
            cx = random.randint(0, width)
            cy = random.randint(0, height)
            radius = random.randint(40, 150)
            color = palette[random.randint(0, len(palette) - 1)]
            rgba = color + (30,)  # Very transparent

            for ring in range(radius, 0, -3):
                fade = int(30 * (ring / radius))
                c = color + (fade,)
                overlay_draw.ellipse(
                    [cx - ring, cy - ring, cx + ring, cy + ring],
                    fill=c
                )

        # ── Geometric lines ──
        for _ in range(12):
            x1 = random.randint(0, width)
            y1 = random.randint(0, height)
            angle = random.uniform(0, math.pi * 2)
            length = random.randint(100, 400)
            x2 = int(x1 + length * math.cos(angle))
            y2 = int(y1 + length * math.sin(angle))
            color = palette[random.randint(0, len(palette) - 1)]
            rgba = color + (25,)
            overlay_draw.line([(x1, y1), (x2, y2)], fill=rgba, width=2)

        # ── Small dots grid pattern ──
        for x in range(0, width, 40):
            for y in range(0, height, 40):
                if random.random() > 0.7:
                    dot_color = palette[random.randint(0, len(palette) - 1)] + (40,)
                    overlay_draw.ellipse([x - 2, y - 2, x + 2, y + 2], fill=dot_color)

        # Composite
        img = img.convert('RGBA')
        img = Image.alpha_composite(img, overlay)

        # Apply slight blur for glow effect
        img = img.filter(ImageFilter.GaussianBlur(radius=2))
        img = img.convert('RGB')

        img.save(str(output_path), quality=95)
        logger.info(f"Abstract background saved: {output_path}")
        return str(output_path)

    @staticmethod
    def generate_icon_graphic(filename: str, icon_type: str = "data",
                               slide_index: int = 0, size: int = 400) -> str:
        """
        Creates a simple icon-style graphic (e.g., chart icon, lightbulb, gear).
        """
        output_path = PROCESSED_DATA_DIR / f"{filename}_icon.png"
        palette = PALETTES[slide_index % len(PALETTES)]
        primary = palette[0]

        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        cx, cy = size // 2, size // 2

        # Outer glow circle
        for r in range(size // 2, 0, -2):
            alpha = int(50 * (r / (size // 2)))
            c = primary + (alpha,)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)

        if icon_type == "chart":
            # Bar chart icon
            bar_w = size // 10
            gap = bar_w
            start_x = cx - (2 * bar_w + gap)
            heights = [0.4, 0.7, 0.55, 0.85]
            for i, h in enumerate(heights):
                x = start_x + i * (bar_w + gap)
                bar_h = int(size * 0.4 * h)
                y = cy + size // 6 - bar_h
                color = palette[i % len(palette)] + (200,)
                draw.rectangle([x, y, x + bar_w, cy + size // 6], fill=color)

        elif icon_type == "pie":
            # Simple pie chart icon
            r = size // 4
            draw.pieslice([cx - r, cy - r, cx + r, cy + r], 0, 120,
                         fill=palette[0] + (200,))
            draw.pieslice([cx - r, cy - r, cx + r, cy + r], 120, 250,
                         fill=palette[1] + (200,))
            draw.pieslice([cx - r, cy - r, cx + r, cy + r], 250, 360,
                         fill=palette[2] + (200,))

        else:
            # Generic data/node graphic
            node_r = size // 8
            positions = [(cx, cy - size // 5), (cx - size // 4, cy + size // 6),
                        (cx + size // 4, cy + size // 6)]
            for i, (nx, ny) in enumerate(positions):
                c = palette[i % len(palette)] + (180,)
                draw.ellipse([nx - node_r, ny - node_r, nx + node_r, ny + node_r], fill=c)
            # Connection lines
            for i in range(len(positions)):
                for j in range(i + 1, len(positions)):
                    draw.line([positions[i], positions[j]],
                             fill=primary + (80,), width=3)

        img.save(str(output_path))
        logger.info(f"Icon graphic saved: {output_path}")
        return str(output_path)


if __name__ == "__main__":
    ImageGenerator.generate_abstract_background("test_bg", 0)
    ImageGenerator.generate_icon_graphic("test_icon", "chart", 0)
    print("Image Generator module ready (local mode, no API keys).")
