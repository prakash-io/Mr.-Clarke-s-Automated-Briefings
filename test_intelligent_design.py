import os
import logging
from src.llm.slide_outline_chain import PresentationOutline, Slide, ChartData
from src.slide_generator.pptx_builder import PPTXBuilder

# Configure logging
logging.basicConfig(level=logging.INFO)

# Simulate a complex user request: 
# "10 slides about the Future of AI with futuristic backgrounds, graphs, and icons"
outline = PresentationOutline(
    presentation_title="Intelligence Beyond: AI in 2030",
    slides=[
        Slide(
            title="The Dawn of Artificial General Intelligence",
            bullet_points=["Beyond narrow task-based AI", "The singularity horizon", "Cognitive leap"],
            layout_type="image_background",
            visual_asset_type="none",
            background_image_query="futuristic supercomputer glowing neural core",
            animation_style="zoom",
            key_takeaway="We are nearing the threshold of human-level cognitive automation."
        ),
        Slide(
            title="AI Market Dynamics",
            bullet_points=["Projected $2T valuation", "Compound Annual Growth of 38%", "Investment sectors"],
            layout_type="chart",
            visual_asset_type="chart",
            chart_data=ChartData(
                chart_type="line",
                chart_title="AI Economy Growth (2024-2030)",
                labels=["2024", "2026", "2028", "2030"],
                values=[500, 850, 1400, 2100]
            ),
            animation_style="fade",
            key_takeaway="The AI market is on track to become a foundational pillar of the global economy."
        ),
        Slide(
            title="Core Components of AGI",
            bullet_points=["Large Language Models", "Reinforcement Learning", "Neural Hardware Acceleration"],
            layout_type="infographic",
            visual_asset_type="icon",
            visual_asset_prompt="circuit brain artificial intelligence symbol",
            animation_style="slide",
            key_takeaway="A convergence of compute power and algorithmic innovation drives AGI."
        ),
        Slide(
            title="Training Pipeline Logistics",
            bullet_points=["Raw Data Harvest", "Sanitization & Labeling", "Distributed Cluster Training", "RLHF Fine-tuning"],
            layout_type="timeline",
            visual_asset_type="diagram",
            visual_asset_prompt="Machine Learning Training Pipeline",
            animation_style="appear",
            key_takeaway="Modern AI training is a massive-scale industrial process."
        ),
        Slide(
            title="Human vs Machine Intelligence",
            bullet_points=["Intuition & Empathy", "Creative Problem Solving", "Contextual Nuance", "Logical Speed", "Pattern Recognition", "Zero Fatigue"],
            layout_type="comparison",
            visual_asset_type="none",
            animation_style="fade",
            key_takeaway="Synergy, not replacement, is the future of human-AI interaction."
        ),
        Slide(
            title="Decentralized Intelligence",
            bullet_points=["Edge computing nodes", "Privacy-first local models", "Mesh networks"],
            layout_type="text_image",
            visual_asset_type="image",
            visual_asset_prompt="distributed network glowing nodes matrix tech",
            animation_style="slide",
            key_takeaway="Processing is shifting from massive clouds to the network edge."
        ),
        Slide(
            title="Ethics and Alignment",
            bullet_points=["The Control Problem", "Algorithmic Bias Mitigation", "Global Governance Frameworks"],
            layout_type="image_background",
            visual_asset_type="none",
            background_image_query="scales of justice digital glowing holographic",
            animation_style="zoom",
            key_takeaway="Alignment with human values is the greatest technical challenge of our time."
        ),
        Slide(
            title="Energy Infrastructure Requirements",
            bullet_points=["Nuclear fusion for compute", "Greening the data center", "Eficiency breakthroughs"],
            layout_type="chart",
            visual_asset_type="chart",
            chart_data=ChartData(
                chart_type="pie",
                chart_title="AI Energy Source Mix 2030",
                labels=["Nuclear", "Solar/Wind", "Hydro", "Grid"],
                values=[40, 35, 15, 10]
            ),
            animation_style="fade",
            key_takeaway="Future intelligence requires sustainable, high-density energy sources."
        ),
        Slide(
            title="The Future Workspace",
            bullet_points=["AI Copilots for every role", "The 4-day work week potential", "Continuous re-skilling"],
            layout_type="text_image",
            visual_asset_type="icon",
            visual_asset_prompt="modern digital office workspace icon",
            animation_style="appear",
            key_takeaway="Labor will be redefined as AI handles routine cognitive tasks."
        ),
        Slide(
            title="Closing Vision: 2050",
            bullet_points=["Solar System Scale Compute", "Trans-humanist Integration", "Post-Scarcity Economy"],
            layout_type="title",
            visual_asset_type="none",
            animation_style="zoom",
            key_takeaway="We are at the beginning of a profound cosmic transformation."
        )
    ]
)

# Build the presentation using the Intelligent Designer
builder = PPTXBuilder()
try:
    path = builder.build_presentation(outline, ["[1] AI Foundations.pdf", "[2] IEEE Future Studies.pdf"], "intelligent_designer_test.pptx")
    print(f"\n✅ SUCCESS: Intelligent Presentation generated at {path}")
except Exception as e:
    print(f"\n❌ FAILED: {e}")
    import traceback
    traceback.print_exc()
