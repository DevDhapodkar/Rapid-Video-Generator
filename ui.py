import os
import sys
import logging
import threading
import uuid
from fastapi import FastAPI, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

# Add parent directory to sys.path to import modules from src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import Config
from src.content.unified_generator import UnifiedContentGenerator
from src.video.scene_based_orchestrator import SceneBasedVideoOrchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("prototype_ui")

load_dotenv()

app = FastAPI()

# TODO: Remove this debug print before production
print("DEBUG: Application starting in prototype mode...")

# Setup directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# In-memory storage for progress
jobs = {}

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>YouTube Agent Prototype UI</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        .glass {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        body {
            background: radial-gradient(circle at top left, #1a1a2e, #16213e);
            color: white;
            min-height: 100vh;
        }
    </style>
</head>
<body class="p-8 flex flex-col items-center">
    <div class="max-w-2xl w-full glass p-8 rounded-2xl shadow-2xl">
        <h1 class="text-4xl font-bold mb-6 text-center bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500">
            Rapid Video Generator
        </h1>
        
        <form action="/generate" method="post" class="space-y-4">
            <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Video Topic</label>
                <input type="text" name="topic" required placeholder="e.g. The history of the Roman Empire in 60 seconds"
                    class="w-full p-4 rounded-xl bg-gray-800 border border-gray-700 focus:ring-2 focus:ring-blue-500 outline-none transition-all">
            </div>
            
            <button type="submit" class="w-full py-4 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl font-bold text-lg hover:scale-[1.02] active:scale-95 transition-all shadow-lg hover:shadow-blue-500/50">
                Generate Landscape Video (Max 2m)
            </button>
        </form>

        <div id="status-container" class="mt-12 space-y-6">
            {% for job_id, job in jobs.items() %}
            <div class="p-6 bg-gray-900/50 rounded-xl border border-gray-800">
                <div class="flex justify-between items-center mb-4">
                    <span class="font-medium text-blue-400">Topic: {{ job.topic }}</span>
                    <span class="px-3 py-1 bg-blue-900/30 text-blue-400 rounded-full text-xs border border-blue-500/30 uppercase tracking-wider">
                        {{ job.status }}
                    </span>
                </div>
                
                <div class="w-full bg-gray-800 rounded-full h-2.5 mb-4 overflow-hidden">
                    <div class="bg-blue-500 h-full transition-all duration-1000" style="width: {{ job.progress }}%"></div>
                </div>

                {% if job.status == 'completed' %}
                <a href="/download/{{ job_id }}" class="inline-block text-center w-full py-2 bg-green-600 hover:bg-green-700 rounded-lg font-medium transition-colors">
                    Download Video
                </a>
                {% endif %}
                
                {% if job.status == 'failed' %}
                <p class="text-red-400 text-sm mt-2">Error: {{ job.error }}</p>
                {% endif %}
            </div>
            {% endfor %}
        </div>
    </div>

    <script>
        // Simple auto-refresh to check status
        if (document.querySelectorAll('.px-3').length > 0) {
            const hasActiveJobs = Array.from(document.querySelectorAll('.px-3')).some(el => el.innerText.toLowerCase() === 'processing');
            if (hasActiveJobs) {
                setTimeout(() => window.location.reload(), 3000);
            }
        }
    </script>
</body>
</html>
"""

# Manual rendering logic for the prototype UI
def render_index():
    rows = ""
    for job_id, job in sorted(jobs.items(), key=lambda x: x[1].get('timestamp', 0), reverse=True):
        status_color = "blue" if job['status'] == 'processing' else "green" if job['status'] == 'completed' else "red"
        download_btn = f'<a href="/download/{job_id}" class="inline-block text-center w-full py-2 bg-green-600 hover:bg-green-700 rounded-lg font-medium transition-colors">Download Video</a>' if job['status'] == 'completed' else ""
        error_msg = f'<p class="text-red-400 text-sm mt-2">Error: {job["error"]}</p>' if job['status'] == 'failed' else ""
        
        rows += f"""
        <div class="p-6 bg-gray-900/50 rounded-xl border border-gray-800">
            <div class="flex justify-between items-center mb-4">
                <span class="font-medium text-blue-400">Topic: {job['topic']}</span>
                <span class="px-3 py-1 bg-{status_color}-900/30 text-{status_color}-400 rounded-full text-xs border border-{status_color}-500/30 uppercase tracking-wider">
                    {job['status']}
                </span>
            </div>
            <div class="w-full bg-gray-800 rounded-full h-2.5 mb-4 overflow-hidden">
                <div class="bg-blue-500 h-full transition-all duration-1000" style="width: {job['progress']}%"></div>
            </div>
            {download_btn}
            {error_msg}
        </div>
        """
    
    # Use a simpler and more reliable replacement method
    import re
    # Pattern to match everything inside the status-container
    pattern = r'(<div id="status-container" class="mt-12 space-y-6">)(.*?)(</div>\n    </div>)'
    replacement = f'\\1{rows}\\3'
    
    # Replace the container content and also strip any lingering global tags if present
    rendered = re.sub(pattern, replacement, HTML_CONTENT, flags=re.DOTALL)
    rendered = rendered.replace('{% for job_id, job in jobs.items() %}', '').replace('{% endfor %}', '')
    rendered = rendered.replace('{% if job.status == \'completed\' %}', '').replace('{% endif %}', '')
    rendered = rendered.replace('{% if job.status == \'failed\' %}', '')
    
    return rendered

@app.get("/", response_class=HTMLResponse)
async def index():
    return render_index()

def video_generation_task(job_id: str, topic: str):
    import time
    from datetime import datetime
    
    jobs[job_id]['timestamp'] = time.time()
    
    try:
        # Step 1: Content Generation
        jobs[job_id]['status'] = 'processing'
        jobs[job_id]['progress'] = 10
        
        unified_gen = UnifiedContentGenerator()
        content_data = unified_gen.generate_content_from_topic(topic, niche="General", duration_type="long", duration_minutes=2)
        
        if not content_data:
            raise Exception("AI failed to generate content.")
            
        jobs[job_id]['progress'] = 30
        
        # Step 2: Orchestration
        orchestrator = SceneBasedVideoOrchestrator()
        output_path = os.path.join(OUTPUT_DIR, f"{job_id}.mp4")
        
        final_video = orchestrator.create_video(
            script=content_data.get("script"),
            output_path=output_path,
            target_duration=120, # 2 mins limit
            niche="General",
            pre_generated_scenes=content_data.get("scenes"),
            orientation="landscape" 
        )
        
        if final_video and os.path.exists(final_video):
            jobs[job_id]['status'] = 'completed'
            jobs[job_id]['progress'] = 100
            jobs[job_id]['output_path'] = output_path
        else:
            raise Exception("Video assembly failed.")
            
    except Exception as e:
        logger.error(f"Job {job_id} failed: {e}")
        jobs[job_id]['status'] = 'failed'
        jobs[job_id]['error'] = str(e)

@app.post("/generate")
async def generate(background_tasks: BackgroundTasks, topic: str = Form(...)):
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        'topic': topic,
        'status': 'processing',
        'progress': 5,
        'error': None
    }
    background_tasks.add_task(video_generation_task, job_id, topic)
    return HTMLResponse(content='<script>window.location.href = "/";</script>')

@app.get("/download/{job_id}")
async def download(job_id: str):
    if job_id in jobs and jobs[job_id]['status'] == 'completed':
        path = jobs[job_id]['output_path']
        return FileResponse(path, filename=f"video_{job_id}.mp4")
    return {"error": "File not found"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
