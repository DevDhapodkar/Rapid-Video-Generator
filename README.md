# 🎬 Rapid Video Generator

Rapid Video Generator is a powerful, AI-driven tool designed to automate the entire video creation process. By leveraging the power of **Google Gemini**, it transforms simple topics into fully orchestrated, high-quality videos complete with scripts, visuals, and audio.

## 🚀 Features

- **AI Content Generation**: Automatically generates viral titles, engaging scripts, and detailed scene descriptions using Google Gemini.
- **Automated Orchestration**: Seamlessly handles visual acquisition, audio generation, and video assembly.
- **Dynamic Orientation**: Supports both **Landscape** (YouTube/Vimeo) and **Portrait** (Shorts/TikTok/Reels) formats.
- **Modern Web UI**: A sleek, glassmorphic FastAPI-based dashboard to manage and track your video generation jobs in real-time.
- **Progress Tracking**: Real-time status updates and progress bars for every stage of the pipeline.

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI
- **AI/LLM**: Google Gemini (Vertex AI / Generative AI)
- **Frontend**: Tailwind CSS, Jinja2 Templates
- **Video Processing**: MoviePy / OpenCV (via orchestrator)

## 📦 Installation

1. **Clone the Repository**:
   ```bash
   git clone git@github.com:DevDhapodkar/Rapid-Video-Generator.git
   cd Rapid-Video-Generator
   ```

2. **Set up Environment Variables**:
   Create a `.env` file in the root directory and add your API keys:
   ```env
   GEMINI_API_KEY=your_api_key_here
   # Add other necessary config as per config/settings.py
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 🎮 Usage

### Launch the Web Interface
For the best experience, use the modern web dashboard:
```bash
python ui.py
```
Then navigate to `http://localhost:8000` in your browser.

### Command Line Mode
For a quick prototype run:
```bash
python prototype_main.py
```

## 📁 Project Structure

- `ui.py`: FastAPI web server and UI logic.
- `prototype_main.py`: CLI-based entry point.
- `output/`: Generated videos are stored here.
- `config/`: Configuration management.
- `src/`: Core logic for content generation and video orchestration.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
*Developed with ❤️ for creators who want to scale their content.*
