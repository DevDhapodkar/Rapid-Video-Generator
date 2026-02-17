import os
import sys
import logging
from dotenv import load_dotenv

# Add parent directory to sys.path to import modules from src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import Config
from src.content.unified_generator import UnifiedContentGenerator
from src.video.scene_based_orchestrator import SceneBasedVideoOrchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("prototype")

def run_prototype():
    """
    Runs a simplified video generation cycle.
    """
    logger.info("Starting YouTube Automation Prototype...")
    
    # 1. Setup Environment
    load_dotenv()
    Config.validate()
    
    # Ensure prototype output directory exists
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 2. Define Topic and Niche
    topic = "3 Mind-Blowing Facts About Space"
    niche = "Space Exploration"
    
    logger.info(f"Target Niche: {niche}")
    logger.info(f"Target Topic: {topic}")
    
    # 3. Content Generation
    logger.info("Generating content (Script, Title, Scenes)...")
    unified_gen = UnifiedContentGenerator()
    content_data = unified_gen.generate_content_from_topic(topic, niche=niche)
    
    if not content_data:
        logger.error("Content generation failed.")
        return

    script = content_data.get("script")
    title = content_data.get("title")
    scenes = content_data.get("scenes")
    
    logger.info(f"Generated Title: {title}")
    logger.info("Content generated successfully.")
    
    # 4. Video Assembly
    logger.info("Assembling video...")
    orchestrator = SceneBasedVideoOrchestrator()
    output_path = os.path.join(output_dir, "prototype_video.mp4")
    
    final_video = orchestrator.create_video(
        script=script,
        output_path=output_path,
        target_duration=30, # Shorter duration for prototype speed
        niche=niche,
        pre_generated_scenes=scenes,
        orientation="portrait" # Standard for shorts
    )
    
    if final_video and os.path.exists(final_video):
        logger.info(f"✓ Prototype video created successfully: {final_video}")
    else:
        logger.error("✗ Video assembly failed.")

if __name__ == "__main__":
    try:
        run_prototype()
    except Exception as e:
        logger.error(f"Prototype failed: {e}", exc_info=True)
