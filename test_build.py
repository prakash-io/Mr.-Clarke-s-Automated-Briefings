import os
import logging
from src.llm.slide_outline_chain import PresentationOutline, Slide, ChartData
from src.slide_generator.pptx_builder import PPTXBuilder

# Configure logging
logging.basicConfig(level=logging.INFO)

# Simulate a 8-slide user request about Climate Change with nature backgrounds
outline = PresentationOutline(
    presentation_title="Climate Crisis: A Global Overview",
    slides=[
        Slide(
            title="The Reality of Climate Change",
            bullet_points=["Rising Sea Levels", "Global Warmest Years", "Extreme Weather Events"],
            layout_type="full_image",
            visual_asset_type="none",
            background_type="photo",
            background_image_query="melting arctic glacier climate change photography",
            key_takeaway="The evidence for global warming is unequivocal and accelerating."
        ),
        Slide(
            title="Temperature Trends 1880-2024",
            bullet_points=["Rapid post-1970 increase", "1.5 degree threshold", "Regional variations"],
            layout_type="chart",
            visual_asset_type="chart",
            chart_data=ChartData(
                chart_type="line",
                chart_title="Global Temperature Anomaly",
                labels=["1900", "1930", "1960", "1990", "2020"],
                values=[0.1, -0.1, 0.2, 0.6, 1.2]
            ),
            background_type="dark_theme",
            key_takeaway="Global temperatures are reaching critical tipping points."
        ),
        Slide(
            title="Leading Contributors to Emissions",
            bullet_points=["Energy Sector: 73.2%", "Agriculture: 18.4%", "Industry: 5.2%"],
            layout_type="chart",
            visual_asset_type="chart",
            chart_data=ChartData(
                chart_type="pie",
                chart_title="Emissions by Sector",
                labels=["Energy", "Agriculture", "Industry", "Waste", "Other"],
                values=[73.2, 18.4, 5.2, 3.2, 0.0]
            ),
            background_type="gradient",
            key_takeaway="Decarbonizing the energy sector is the primary solution."
        ),
        Slide(
            title="Action vs Inaction",
            bullet_points=["Renewable Transition", "Conservation", "Carbon Capture", "Business as Usual", "Reliance on Fossil Fuels", "Industrial Expansion"],
            layout_type="comparison",
            visual_asset_type="none",
            background_type="minimal",
            key_takeaway="The gap between current policies and necessary actions is widening."
        ),
        Slide(
            title="The Path to 2050",
            bullet_points=["2025: Peak Emissions", "2030: 50% Reduction", "2040: Carbon Neutrality Target", "2050: Net Zero Achievement"],
            layout_type="timeline",
            visual_asset_type="none",
            background_type="photo",
            background_image_query="renewable energy wind turbines landscape",
            key_takeaway="A multi-phase transition is required for global sustainability."
        ),
        Slide(
            title="Global Ecosystem Impact",
            bullet_points=["Coral Reef Bleaching", "Amazon Deforestation", "Loss of Biodiversity", "Water Scarcity", "Agricultural Shift", "Human Displacement"],
            layout_type="infographic",
            visual_asset_type="none",
            background_type="photo",
            background_image_query="dying nature dry earth cracked soil",
            key_takeaway="Climate change is the greatest threat to global biodiversity."
        ),
        Slide(
            title="Sustainable Future Vision",
            bullet_points=["Clean Air and Water", "Resilient Communities", "Circular Economy"],
            layout_type="text_image",
            visual_asset_type="image",
            visual_asset_prompt="sustainable green futuristic city landscape photography",
            background_type="technology_theme",
            key_takeaway="A sustainable future is possible with immediate action."
        ),
        Slide(
            title="Conclusion: Your Role",
            bullet_points=["Advocate for Policy Change", "Reduce Personal Carbon Footprint", "Support Sustainable Business"],
            layout_type="title",
            visual_asset_type="none",
            background_type="photo",
            background_image_query="earth from space cinematic photography",
            key_takeaway="Individual and systemic changes must work in tandem."
        )
    ]
)

# Build the presentation
builder = PPTXBuilder()
try:
    path = builder.build_presentation(outline, ["[1] IPCC Report 2024.pdf", "[2] NASA Climate Data.pdf"], "climate_change_design.pptx")
    print(f"\n✅ SUCCESS: Presentation generated at {path}")
except Exception as e:
    print(f"\n❌ FAILED: {e}")
    import traceback
    traceback.print_exc()
