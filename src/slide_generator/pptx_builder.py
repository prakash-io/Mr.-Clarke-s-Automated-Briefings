import os
import logging
import random
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from src.llm.slide_outline_chain import PresentationOutline
from src.animations.pptx_animations import PPTXAnimator
from src.visual_assets.visual_asset_fetcher import VisualAssetFetcher
from src.config.settings import PROCESSED_DATA_DIR

logger = logging.getLogger(__name__)

# --- Designer Styles ---
STYLES = {
    "dark_theme": {"bg": RGBColor(13, 27, 42), "text": RGBColor(255, 255, 255), "accent": RGBColor(27, 153, 139)},
    "minimal": {"bg": RGBColor(255, 255, 255), "text": RGBColor(0, 0, 0), "accent": RGBColor(100, 100, 100)},
    "gradient": {"bg": RGBColor(27, 18, 51), "text": RGBColor(255, 255, 255), "accent": RGBColor(168, 85, 247)},
    "technology_theme": {"bg": RGBColor(10, 20, 40), "text": RGBColor(200, 230, 255), "accent": RGBColor(0, 210, 255)},
}

class PPTXBuilder:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)
        self.last_layout = None
        self.layout_count = 0

    def build_presentation(self, outline: PresentationOutline, references: list, output_filename: str) -> str:
        self._add_title_slide(outline.presentation_title)
        
        total_slides = len(outline.slides)
        for i, slide_data in enumerate(outline.slides):
            self._add_intelligent_slide(slide_data, i, total_slides)
            
        self._add_references_slide(references, total_slides)
        self._add_thank_you_slide()
        
        output_path = PROCESSED_DATA_DIR / output_filename
        self.prs.save(str(output_path))
        return str(output_path)

    def _add_intelligent_slide(self, slide_data, slide_index: int, total_slides: int):
        """Creates a slide with intelligent layout and animations."""
        slide_layout = self.prs.slide_layouts[6] # Blank
        slide = self.prs.slides.add_slide(slide_layout)
        
        # 1. Background Logic
        if slide_data.layout_type == "image_background" and slide_data.background_image_query:
            # Try to set photo background, will fallback to abstract if fetch fails
            self._set_photo_background(slide, slide_data.background_image_query, slide_index)
        else:
            # Default styled background
            self._set_styled_background(slide, "dark_theme")

        # 2. Sequential Dispatch
        layout = slide_data.layout_type
        if layout == "title": self._build_title_layout(slide, slide_data)
        elif layout == "image_background": self._build_image_bg_content(slide, slide_data)
        elif layout == "chart": self._build_chart_slide(slide, slide_data, slide_index)
        elif layout == "comparison": self._build_comparison(slide, slide_data)
        elif layout == "timeline": self._build_timeline(slide, slide_data)
        elif layout == "infographic": self._build_infographic(slide, slide_data, slide_index)
        else: self._build_content_layout(slide, slide_data, slide_index)

        # 3. Footer Takeaway
        self._add_takeaway_footer(slide, slide_data.key_takeaway)
        
        # 4. Global Transition
        PPTXAnimator.apply_slide_transition(slide, random.choice(["fade", "zoom", "push"]))

    def _set_photo_background(self, slide, query: str, idx: int):
        """Sets a full-slide image background with local abstract fallback."""
        photo_path = VisualAssetFetcher.fetch_image(query, f"bg_{idx}")
        
        # Fallback to abstract if photo fetch failed
        if not photo_path or not Path(photo_path).exists():
            from src.visual_assets.images import ImageGenerator
            photo_path = ImageGenerator.generate_abstract_background(f"fall_{idx}_{random.randint(0,999)}", idx)
            logger.info(f"Photo fetch failed for '{query}'. Using abstract fallback.")

        if photo_path and Path(photo_path).exists():
            slide.shapes.add_picture(photo_path, 0, 0, width=self.prs.slide_width, height=self.prs.slide_height)
            # Add semi-transparent dark overlay for readability
            overlay = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height)
            overlay.fill.solid()
            overlay.fill.fore_color.rgb = RGBColor(0, 0, 0)
            self._set_alpha(overlay, 65) # Slightly darker for better contrast
            overlay.line.fill.background()

    def _set_styled_background(self, slide, style_name: str):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = STYLES.get(style_name, STYLES["dark_theme"])["bg"]

    def _set_alpha(self, shape, alpha_percent: int):
        """Sets transparency via XML in a way compatible with all python-pptx versions."""
        alpha = int(alpha_percent * 1000)
        # Access the underlying XML element (Sp)
        sp = shape._element
        # Find the srgbClr element within the solidFill using a namespace-agnostic approach
        srgb_clrs = sp.xpath('.//*[local-name()="srgbClr"]')
        
        if srgb_clrs:
            # Create the alpha element using the correct DrawingML tag name
            # DrawingML tags 'a:...' can be created by including the prefix in the tag name for OxmlElement
            alpha_elem = OxmlElement('a:alpha')
            alpha_elem.set('val', str(alpha))
            # Append it to the first matching color element
            srgb_clrs[0].append(alpha_elem)

    def _build_content_layout(self, slide, data, idx):
        """Dynamic text + visual layout."""
        style = STYLES["dark_theme"]
        accent = style["accent"]

        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(8.0), Inches(1.0))
        p = title_box.text_frame.paragraphs[0]
        p.text = data.title
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = accent
        PPTXAnimator.add_entrance_animation(slide, title_box.shape_id, data.animation_style)

        y = 1.8
        for pt in data.bullet_points:
            box = slide.shapes.add_textbox(Inches(1.0), Inches(y), Inches(7.0), Inches(0.8))
            p = box.text_frame.paragraphs[0]
            p.text = f"• {pt}"
            p.font.size = Pt(22)
            p.font.color.rgb = style["text"]
            y += 0.9
            PPTXAnimator.add_entrance_animation(slide, box.shape_id, data.animation_style)

        # Asset Placement
        visual_path = None
        if data.visual_asset_type == "image": 
            visual_path = VisualAssetFetcher.fetch_image(data.visual_asset_prompt, f"v_{idx}")
        elif data.visual_asset_type == "icon": 
            visual_path = VisualAssetFetcher.fetch_icon(data.visual_asset_prompt, f"i_{idx}")
        elif data.visual_asset_type == "diagram": 
            visual_path = VisualAssetFetcher.generate_diagram(data.visual_asset_prompt, f"d_{idx}")

        # Final local fallback for icons if search fails
        if not visual_path and data.visual_asset_type in ["image", "icon"]:
            from src.visual_assets.images import ImageGenerator
            visual_path = ImageGenerator.generate_icon_graphic(f"fall_icon_{idx}", "data", idx)

        if visual_path and Path(visual_path).exists():
            pic = slide.shapes.add_picture(visual_path, Inches(8.5), Inches(1.8), width=Inches(4.2), height=Inches(4.2))
            PPTXAnimator.add_entrance_animation(slide, pic.shape_id, data.animation_style)

    def _build_image_bg_content(self, slide, data):
        """Content for full-background slides."""
        # Lowered position to prevent overlap with common title placements
        box = slide.shapes.add_textbox(Inches(1.0), Inches(2.8), Inches(11.33), Inches(1.8))
        tf = box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = data.title
        p.font.size = Pt(54)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = PP_ALIGN.CENTER
        PPTXAnimator.add_entrance_animation(slide, box.shape_id, data.animation_style)

        y = 4.8
        for pt in data.bullet_points[:2]:
            b_box = slide.shapes.add_textbox(Inches(2.0), Inches(y), Inches(9.33), Inches(0.8))
            tfb = b_box.text_frame
            tfb.word_wrap = True
            p = tfb.paragraphs[0]
            p.text = pt
            p.font.size = Pt(28)
            p.font.color.rgb = RGBColor(230, 230, 230)
            p.alignment = PP_ALIGN.CENTER
            y += 0.9
            PPTXAnimator.add_entrance_animation(slide, b_box.shape_id, data.animation_style)

    def _build_chart_slide(self, slide, data, idx):
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(1.0))
        p = title_box.text_frame.paragraphs[0]
        p.text = data.title
        p.font.size = Pt(36)
        p.font.color.rgb = STYLES["dark_theme"]["accent"]
        p.alignment = PP_ALIGN.CENTER
        
        path = VisualAssetFetcher.get_chart(data.chart_data, f"ch_{idx}")
        if path:
            pic = slide.shapes.add_picture(path, Inches(2.5), Inches(1.8), width=Inches(8.3), height=Inches(4.8))
            PPTXAnimator.add_entrance_animation(slide, pic.shape_id, data.animation_style)

    def _build_title_layout(self, slide, data):
        box = slide.shapes.add_textbox(Inches(1.0), Inches(3.0), Inches(11.33), Inches(1.5))
        p = box.text_frame.paragraphs[0]
        p.text = data.title
        p.font.size = Pt(64)
        p.font.bold = True
        p.font.color.rgb = STYLES["dark_theme"]["accent"]
        p.alignment = PP_ALIGN.CENTER
        PPTXAnimator.add_entrance_animation(slide, box.shape_id, data.animation_style)

    def _build_comparison(self, slide, data):
        """Side-by-side comparison layout."""
        accent = STYLES["dark_theme"]["accent"]
        text_color = STYLES["dark_theme"]["text"]
        
        # Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.8))
        p = title_box.text_frame.paragraphs[0]
        p.text = data.title
        p.font.size = Pt(36)
        p.font.color.rgb = accent
        p.alignment = PP_ALIGN.CENTER
        PPTXAnimator.add_entrance_animation(slide, title_box.shape_id, data.animation_style)

        # Split bullets into two columns
        bullets = data.bullet_points
        mid = (len(bullets) + 1) // 2
        left_bullets = bullets[:mid]
        right_bullets = bullets[mid:]

        # Left Column
        ly = 1.8
        for pt in left_bullets:
            box = slide.shapes.add_textbox(Inches(1.0), Inches(ly), Inches(5.0), Inches(0.8))
            p = box.text_frame.paragraphs[0]
            p.text = f"• {pt}"
            p.font.size = Pt(20)
            p.font.color.rgb = text_color
            ly += 0.8
            PPTXAnimator.add_entrance_animation(slide, box.shape_id, data.animation_style)

        # Right Column
        ry = 1.8
        for pt in right_bullets:
            box = slide.shapes.add_textbox(Inches(7.33), Inches(ry), Inches(5.0), Inches(0.8))
            p = box.text_frame.paragraphs[0]
            p.text = f"• {pt}"
            p.font.size = Pt(20)
            p.font.color.rgb = text_color
            ry += 0.8
            PPTXAnimator.add_entrance_animation(slide, box.shape_id, data.animation_style)

    def _build_timeline(self, slide, data):
        """Linear process/timeline layout."""
        accent = STYLES["dark_theme"]["accent"]
        
        # Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.8))
        p = title_box.text_frame.paragraphs[0]
        p.text = data.title
        p.font.size = Pt(36)
        p.font.color.rgb = accent
        p.alignment = PP_ALIGN.CENTER
        PPTXAnimator.add_entrance_animation(slide, title_box.shape_id, data.animation_style)

        # Draw a horizontal line for the timeline
        line_y = Inches(4.0)
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0), line_y, Inches(11.33), Inches(0.05))
        shape.fill.solid()
        shape.fill.fore_color.rgb = accent
        shape.line.fill.background()

        # Place bullets as nodes along the line
        num_steps = len(data.bullet_points)
        if num_steps > 0:
            step_width = 11.33 / num_steps
            for i, pt in enumerate(data.bullet_points):
                x = 1.0 + (i * step_width) + (step_width / 4)
                # Node Circle
                circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), line_y - Inches(0.2), Inches(0.4), Inches(0.4))
                circle.fill.solid()
                circle.fill.fore_color.rgb = accent
                PPTXAnimator.add_entrance_animation(slide, circle.shape_id, data.animation_style)

                # Text Box above/below line
                ty = 2.5 if i % 2 == 0 else 4.5
                text_box = slide.shapes.add_textbox(Inches(x - 1.0), Inches(ty), Inches(2.5), Inches(1.2))
                tf = text_box.text_frame
                tf.word_wrap = True
                p = tf.paragraphs[0]
                p.text = pt
                p.font.size = Pt(16)
                p.font.color.rgb = RGBColor(255, 255, 255)
                p.alignment = PP_ALIGN.CENTER
                PPTXAnimator.add_entrance_animation(slide, text_box.shape_id, data.animation_style)

    def _build_infographic(self, slide, data, idx):
        """Symbol-rich grid layout."""
        accent = STYLES["dark_theme"]["accent"]
        
        # Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.8))
        p = title_box.text_frame.paragraphs[0]
        p.text = data.title
        p.font.size = Pt(36)
        p.font.color.rgb = accent
        p.alignment = PP_ALIGN.CENTER
        PPTXAnimator.add_entrance_animation(slide, title_box.shape_id, data.animation_style)

        # 3-column grid of icons + labels
        cols = 3
        bullets = data.bullet_points[:6] # Limit to 6 for clean grid
        for i, pt in enumerate(bullets):
            row = i // cols
            col = i % cols
            x = 1.5 + col * 3.5
            y = 1.8 + row * 2.5

            # Fetch Icon
            icon_path = VisualAssetFetcher.fetch_icon(pt, f"info_{idx}_{i}")
            if not icon_path:
                from src.visual_assets.images import ImageGenerator
                icon_path = ImageGenerator.generate_icon_graphic(f"info_fall_{idx}_{i}", "data", idx)

            if icon_path and Path(icon_path).exists():
                icon_img = slide.shapes.add_picture(icon_path, Inches(x + 1.0), Inches(y), width=Inches(1.2), height=Inches(1.2))
                PPTXAnimator.add_entrance_animation(slide, icon_img.shape_id, data.animation_style)

            # Label Box
            label_box = slide.shapes.add_textbox(Inches(x), Inches(y + 1.3), Inches(3.2), Inches(0.8))
            tf = label_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = pt
            p.font.size = Pt(18)
            p.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = PP_ALIGN.CENTER
            PPTXAnimator.add_entrance_animation(slide, label_box.shape_id, data.animation_style)

    def _add_takeaway_footer(self, slide, text: str):
        box = slide.shapes.add_textbox(Inches(1.0), Inches(6.8), Inches(11.33), Inches(0.5))
        p = box.text_frame.paragraphs[0]
        p.text = f"Key Insight: {text}"
        p.font.size = Pt(16)
        p.font.color.rgb = STYLES["dark_theme"]["accent"]
        p.alignment = PP_ALIGN.CENTER

    def _add_title_slide(self, title: str):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._set_styled_background(slide, "dark_theme")
        box = slide.shapes.add_textbox(Inches(1.0), Inches(3.0), Inches(11.33), Inches(1.5))
        p = box.text_frame.paragraphs[0]
        p.text = title
        p.font.size = Pt(54)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = PP_ALIGN.CENTER

    def _add_references_slide(self, refs, total):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._set_styled_background(slide, "dark_theme")
        t = slide.shapes.add_textbox(Inches(1.0), Inches(0.5), Inches(5.0), Inches(1.0)).text_frame.paragraphs[0]
        t.text = "References"
        t.font.size = Pt(36)
        t.font.color.rgb = STYLES["dark_theme"]["accent"]
        y = 1.5
        for r in refs[:8]:
            rp = slide.shapes.add_textbox(Inches(1.0), Inches(y), Inches(10.0), Inches(0.5)).text_frame.paragraphs[0]
            rp.text = f"• {r}"
            rp.font.size = Pt(14)
            rp.font.color.rgb = RGBColor(180, 180, 180)
            y += 0.5

    def _add_thank_you_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._set_styled_background(slide, "dark_theme")
        p = slide.shapes.add_textbox(Inches(1.0), Inches(3.0), Inches(11.33), Inches(1.5)).text_frame.paragraphs[0]
        p.text = "Thank You!"
        p.font.size = Pt(64)
        p.alignment = PP_ALIGN.CENTER
