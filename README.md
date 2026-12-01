# Prompt-to-Video

**AI-powered local video generation studio that transforms a text prompt into a polished narrated video.**

Prompt-to-Video is a full-stack application designed to turn simple educational or documentary ideas into ready-to-export videos. Users provide a text prompt, select a visual production mode, configure the output, and generate an MP4 video with AI-generated scripting, narration, motion graphics, captions, transitions, and cinematic visual effects.

The application is designed to run locally, using **Ollama** for local language-model generation and **FFmpeg**, **Pillow**, and **Edge TTS** for video production.

> **Prompt → Script → Narration → Visual Scenes → Motion Graphics → MP4**

---

## ✨ Features

### AI-Powered Video Generation

- Convert natural-language prompts into structured video scripts.
- Generate scene-based educational and documentary content.
- Local LLM support through Ollama.
- Automatic fallback content when the local model is unavailable.

### 🎬 Two Production Modes

#### Animated Educational

Designed for:

- Educational lessons
- Technology explanations
- Scientific concepts
- Tutorials
- Academic content
- Explainer videos

Features include animated visual elements, highlighted text, diagrams, captions, and smooth motion.

#### Cinematic Documentary

Designed for:

- Documentary storytelling
- YouTube educational content
- Historical topics
- Science and technology documentaries
- Professional presentations

Features include cinematic compositions, camera movement, zoom effects, dramatic visual styling, documentary captions, and professional title treatments.

---

## 🎙️ AI Narration

The application automatically generates narration for the produced video.

Supported capabilities include:

- AI-generated narration
- Scene-based narration
- Automatic audio generation
- Narration integrated directly into the final MP4
- Local processing without requiring a commercial video-generation API

Narration is generated using **Edge TTS**.

---

## 🎨 Visual Production

Prompt-to-Video automatically creates visual scenes from the generated script.

The visual pipeline uses:

- Pillow-generated graphics
- Typography
- Gradients
- Shapes
- Visual highlights
- Motion effects
- Camera zoom and pan
- Scene transitions
- Cinematic composition

No manual image upload is required.

---

## 🎞️ Video Rendering

The application uses FFmpeg to assemble the final video.

Supported output options include:

| Setting | Options |
|---|---|
| Resolution | 720p / 1080p |
| Landscape | 16:9 |
| Vertical | 9:16 |
| Captions | Enabled / Disabled |
| Background Music | Enabled / Disabled |
| Music Volume | Adjustable |
| Format | MP4 |

The 16:9 format is suitable for standard YouTube videos, while 9:16 is intended for vertical content such as YouTube Shorts and other mobile-first platforms.

---

## 🖥️ Application Interface

The application provides a premium dark desktop interface with:

- Prompt workspace
- Example prompts
- Production-mode selection
- Visual style selection
- Duration controls
- Aspect-ratio selection
- Resolution selection
- Caption controls
- Background-music controls
- Video preview
- Generation progress
- Download controls
- Generated-video library

---

## 🏗️ Architecture

```text
┌───────────────────────────────┐
│         React Frontend        │
│        Vite + Lucide          │
└───────────────┬───────────────┘
                │
                │ HTTP API
                ▼
┌───────────────────────────────┐
│        FastAPI Backend        │
│          Python 3.14          │
└───────────────┬───────────────┘
                │
        ┌───────┼────────┐
        │       │        │
        ▼       ▼        ▼
     Ollama   Edge TTS  Pillow
        │       │        │
        └───────┼────────┘
                ▼
             FFmpeg
                │
                ▼
           MP4 Video
```

---

## 🛠️ Technology Stack

### Frontend

- React
- Vite
- JavaScript
- Lucide React
- CSS
- Responsive dark UI

### Backend

- Python
- FastAPI
- Pydantic
- HTTPX
- Edge TTS
- Pillow

### AI

- Ollama
- Llama 3.1 8B

### Media Processing

- FFmpeg
- Pillow
- Edge TTS

---

## 📁 Project Structure

```text
Prompt-to-Video/
│
├── backend/
│   └── app/
│       ├── main.py
│       └── video_engine.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── ...
│   ├── package.json
│   └── vite.config.js
│
├── generated_assets/
│
├── generated_videos/
│
├── .gitignore
│
└── README.md
```

Generated videos and temporary assets are intentionally excluded from version control.

---

# 🚀 Getting Started

## Prerequisites

Before running the application, install:

- Python 3.11+
- Node.js
- npm
- FFmpeg
- Ollama
- Git

A local Ollama model is required for AI script generation.

---

## 1. Clone the Repository

```bash
git clone https://github.com/julaskky/Prompt-to-Video.git
cd Prompt-to-Video
```

---

## 2. Create and Activate a Python Environment

Windows:

```bat
python -m venv .venv
.venv\Scripts\activate
```

Install the backend dependencies:

```bat
pip install -r backend/requirements.txt
```

---

## 3. Install Frontend Dependencies

```bat
cd frontend
npm install
cd ..
```

---

## 4. Install Ollama

Install Ollama and make sure the Ollama service is running.

Pull the recommended model:

```bash
ollama pull llama3.1:8b
```

Verify that the model is available:

```bash
ollama list
```

The application communicates with Ollama locally.

Default Ollama endpoint:

```text
http://127.0.0.1:11434
```

---

## 5. Verify FFmpeg

Make sure FFmpeg is available from the command line:

```bash
ffmpeg -version
```

If the command is not recognized, install FFmpeg and add its `bin` directory to the system PATH.

---

# ▶️ Running the Application

The application consists of a FastAPI backend and a Vite frontend.

## Start the Backend

From the project root:

```bat
python -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8001
```

The backend will be available at:

```text
http://127.0.0.1:8001
```

Health endpoint:

```text
http://127.0.0.1:8001/health
```

---

## Start the Frontend

Open a second terminal:

```bat
cd frontend
npm run dev -- --port 5174
```

Open the application:

```text
http://127.0.0.1:5174
```

---

# 🎥 Creating a Video

The typical workflow is:

```text
1. Enter a prompt
        ↓
2. Select production mode
        ↓
3. Select visual style
        ↓
4. Configure duration
        ↓
5. Select aspect ratio
        ↓
6. Select resolution
        ↓
7. Configure captions/music
        ↓
8. Generate
        ↓
9. AI script generation
        ↓
10. Narration generation
        ↓
11. Visual scene generation
        ↓
12. FFmpeg rendering
        ↓
13. Final MP4
```

Example prompt:

```text
Create a professional educational documentary explaining
how artificial intelligence is transforming healthcare.
Cover medical image analysis, early disease detection,
clinical decision support, and the future of personalized
medicine.
```

---

# 🔌 API

The backend exposes a simple REST API.

### Health Check

```http
GET /health
```

### Generate Video

```http
POST /api/generate
```

Example request:

```json
{
  "prompt": "Explain how artificial intelligence is transforming healthcare.",
  "duration": 30,
  "aspect_ratio": "16:9",
  "style": "Cinematic",
  "visual_mode": "Cinematic Documentary",
  "quality": "720p",
  "captions": true,
  "background_music": false,
  "music_volume": 20
}
```

### Check Generation Job

```http
GET /api/jobs/{job_id}
```

### List Generated Videos

```http
GET /api/videos
```

---

# 🔐 Privacy

Prompt-to-Video is designed around local processing.

The core AI generation workflow can run locally using Ollama, allowing users to keep their prompts and generated content on their own machine.

No commercial AI video-generation API is required for the core workflow.

---

# ⚡ Performance

The application is designed to run on consumer hardware.

Because video rendering involves AI inference, text-to-speech generation, image processing, and FFmpeg encoding, generation time depends on:

- CPU performance
- GPU availability
- Ollama model performance
- Video duration
- Output resolution
- Number of scenes
- FFmpeg encoding settings

For faster development and testing, **720p** is recommended.

For final publishing, **1080p** provides higher-quality output.

---

# 🎯 Use Cases

Prompt-to-Video can be used to create:

- Educational YouTube videos
- Science explainers
- Technology documentaries
- Programming tutorials
- Academic presentations
- AI/ML explainers
- Research communication videos
- Short-form educational content
- Training materials
- Concept demonstrations
- Documentary-style presentations

---

# 🧪 Development

Frontend production build:

```bash
cd frontend
npm run build
```

Frontend development server:

```bash
npm run dev -- --port 5174
```

Backend development server:

```bash
python -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8001
```

---

# 🗺️ Roadmap

Future development may include:

- [ ] Scene-by-scene preview and editing
- [ ] Regenerate individual scenes
- [ ] Advanced subtitle synchronization
- [ ] More sophisticated crossfade transitions
- [ ] Custom voice selection
- [ ] Additional narration languages
- [ ] Automatic video thumbnails
- [ ] YouTube title generation
- [ ] YouTube description generation
- [ ] Automatic tags and keywords
- [ ] Direct YouTube publishing
- [ ] More visual themes
- [ ] Custom branding
- [ ] Project persistence
- [ ] Video templates
- [ ] Advanced timeline editing

---

# ⚠️ Current Scope

Prompt-to-Video currently focuses on **programmatically generated motion-graphics and cinematic educational videos**.

It does not attempt to generate photorealistic AI video footage comparable to dedicated text-to-video diffusion or commercial generative-video systems.

Instead, the application combines:

```text
LLM-generated storytelling
        +
AI narration
        +
Programmatic visual composition
        +
Motion graphics
        +
Camera effects
        +
FFmpeg rendering
```

This approach keeps the application lightweight, local, reproducible, and suitable for consumer hardware.

---

# 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

To contribute:

```bash
git clone https://github.com/julaskky/Prompt-to-Video.git
cd Prompt-to-Video
```

Create a feature branch:

```bash
git checkout -b feature/your-feature
```

Make your changes, test them, and submit a pull request.

---

# 📄 License

This project is intended for educational, research, and development purposes.

Add an appropriate open-source license before distributing the project publicly if you intend to accept external contributions or permit reuse.

---

# 👨‍💻 Author

**Julius Olaniyan**

GitHub:  
https://github.com/julaskky

Project:  
https://github.com/julaskky/Prompt-to-Video

---

## ⭐ Support

If you find this project useful, consider giving the repository a ⭐ on GitHub.

---

**Prompt-to-Video — Turn ideas into videos.**
