from typing import List, Optional, Literal
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from langchain_core.output_parsers import PydanticOutputParser
from src.llm.prompts import get_slide_generation_prompt
from src.config.settings import LLM_MODEL, GEMINI_API_KEY

# --- PYDANTIC SCHEMAS FOR STRUCTURED OUTPUT ---

class ChartData(BaseModel):
    chart_type: Literal['bar', 'pie', 'line', 'horizontal_bar'] = Field(description="Type of chart.")
    chart_title: str = Field(description="Title for the chart.")
    labels: List[str] = Field(description="List of labels/categories for the chart.")
    values: List[float] = Field(description="List of numeric values corresponding to each label.")

class Slide(BaseModel):
    title: str = Field(description="The title of the slide.")
    bullet_points: List[str] = Field(description="Concise bullet points for the slide.")
    layout_type: Literal[
        "title", "text_image", "image_background", 
        "chart", "comparison", "timeline", "infographic"
    ] = Field(description="The layout style chosen for this slide.")
    visual_asset_type: Literal["image", "chart", "icon", "diagram", "none"] = Field(
        description="Type of visual to include on the slide surface."
    )
    visual_asset_prompt: Optional[str] = Field(
        default=None,
        description="Search query for image/icon or description for chart/diagram."
    )
    background_image_query: Optional[str] = Field(
        default=None,
        description="Search query for a background image if layout_type is 'image_background'."
    )
    chart_data: Optional[ChartData] = Field(
        default=None,
        description="Structured chart data if visual_asset_type is 'chart'."
    )
    animation_style: Literal["fade", "appear", "slide", "zoom"] = Field(
        description="The entry animation style for elements on this slide."
    )
    key_takeaway: str = Field(description="A single sentence highlighting the core message.")

class PresentationOutline(BaseModel):
    presentation_title: str = Field(description="The overall title for the presentation deck.")
    slides: List[Slide] = Field(description="A list of slide objects. The length MUST strictly follow the user request if provided.")

# --- GENERATION CHAIN ---

class SlideOutlineGenerator:
    def __init__(self):
        # Prioritize GEMINI_API_KEY from settings (which pulls from .env or OS)
        if GEMINI_API_KEY:
            print(f"✨ API Key found. Initializing Gemini Flash (Latest) for Intelligent Design...")
            from langchain_google_genai import ChatGoogleGenerativeAI
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-flash-latest",
                google_api_key=GEMINI_API_KEY,
                temperature=0.3
            )
        else:
            print(f"🏠 No API key found. Initializing Local Llama with model: {LLM_MODEL}")
            self.llm = ChatOllama(
                model="llama3",
                temperature=0.3,
                format="json"
            )

        self.prompt = get_slide_generation_prompt()
        self.parser = PydanticOutputParser(pydantic_object=PresentationOutline)

        # LangChain LCEL Pipeline with structured output selection
        self.chain = self.prompt | self.llm.with_structured_output(PresentationOutline)

    def generate_outline(self, query: str, context: str) -> PresentationOutline:
        """
        Executes the LLM chain to generate a structured presentation.
        """
        print(f"Generating intelligent design for: '{query}'...")
        response = self.chain.invoke({
            "query": query,
            "context": context
        })
        return response

if __name__ == "__main__":
    generator = SlideOutlineGenerator()
    print("Intelligent slide outline generator module ready.")
