import logging
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx
from pathlib import Path
from src.config.settings import PROCESSED_DATA_DIR

logger = logging.getLogger(__name__)

DARK_BG = '#0d1b2a'
ACCENT_COLOR = '#1b998b'
TEXT_COLOR = '#ffffff'

class DiagramGenerator:
    """
    Generates simple conceptual diagrams (flowcharts, networks) using NetworkX and Matplotlib.
    Ensures a consistent dark theme matching the PPTX aesthetic.
    """

    @staticmethod
    def generate_flow_diagram(prompt: str, filename: str) -> str:
        """
        Generates a generic flow diagram based on a prompt.
        For now, creates a sample 4-node 'Process' chain as a visual representation.
        """
        output_path = PROCESSED_DATA_DIR / f"{filename}.png"
        
        # In a more advanced version, we'd parse the prompt with LLM for nodes.
        # Here we generate a professional placeholder diagram.
        G = nx.DiGraph()
        nodes = ["Input", "Processing", "Analysis", "Output"]
        for i in range(len(nodes)-1):
            G.add_edge(nodes[i], nodes[i+1])

        fig, ax = plt.subplots(figsize=(8, 4))
        fig.patch.set_facecolor(DARK_BG)
        ax.set_facecolor(DARK_BG)
        
        pos = nx.spring_layout(G)
        nx.draw(G, pos, with_labels=True, node_color=ACCENT_COLOR, 
                edge_color=ACCENT_COLOR, node_size=3000, 
                font_size=12, font_color=TEXT_COLOR, font_weight='bold',
                arrowsize=20, ax=ax)
        
        ax.set_title(f"Logic: {prompt[:30]}...", color=TEXT_COLOR, pad=20)
        
        plt.tight_layout()
        fig.savefig(str(output_path), dpi=150, facecolor=DARK_BG)
        plt.close(fig)
        
        logger.info(f"Diagram saved: {output_path}")
        return str(output_path)

if __name__ == "__main__":
    DiagramGenerator.generate_flow_diagram("Machine Learning Pipeline", "test_diagram")
    print("Diagram Generator ready.")
