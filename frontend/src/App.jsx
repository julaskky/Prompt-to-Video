
import { useEffect, useRef, useState } from "react";
import {
  Aperture,
  ArrowDownToLine,
  Check,
  ChevronDown,
  Clapperboard,
  Film,
  History,
  LoaderCircle,
  MonitorPlay,
  Play,
  Plus,
  Sparkles,
  WandSparkles,
  X,
  Zap,
  Music2,
  Subtitles,
  Maximize2,
  Video,
} from "lucide-react";

const API = "";
const MEDIA_URL = "http://127.0.0.1:8001";

const examples = [
  "How artificial intelligence is transforming healthcare",
  "The mysteries of black holes explained",
  "How the human brain learns new things",
];

const styles = [
  { value: "Cinematic", label: "Cinematic", description: "Dramatic storytelling" },
  { value: "Educational", label: "Educational", description: "Clear and informative" },
  { value: "Documentary", label: "Documentary", description: "Thoughtful and factual" },
  { value: "Animated", label: "Animated", description: "Bold visual storytelling" },
  { value: "Minimal", label: "Minimal", description: "Clean and modern" },
];

function App() {
  const [prompt, setPrompt] = useState("");
  const [duration, setDuration] = useState(30);
  const [aspectRatio, setAspectRatio] = useState("16:9");
  const [style, setStyle] = useState("Cinematic");

  const [visualMode, setVisualMode] = useState("Cinematic Documentary");
  const [quality, setQuality] = useState("1080p");
  const [captions, setCaptions] = useState(true);
  const [backgroundMusic, setBackgroundMusic] = useState(false);
  const [musicVolume, setMusicVolume] = useState(15);

  const [job, setJob] = useState(null);
  const [videos, setVideos] = useState([]);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("create");
  const [showAllStyles, setShowAllStyles] = useState(false);

  const pollRef = useRef(null);

  const refreshVideos = async () => {
    try {
      const response = await fetch(`${API}/api/videos`);

      if (!response.ok) return;

      const data = await response.json();
      setVideos(data.videos || []);
    } catch {
      // The backend may still be starting.
    }
  };

  useEffect(() => {
    refreshVideos();

    return () => {
      if (pollRef.current) {
        clearInterval(pollRef.current);
      }
    };
  }, []);

  const pollJob = (jobId) => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
    }

    pollRef.current = setInterval(async () => {
      try {
        const response = await fetch(`${API}/api/jobs/${jobId}`);

        if (!response.ok) {
          throw new Error("Unable to check generation status.");
        }

        const data = await response.json();

        setJob(data);

        if (data.status === "completed" || data.status === "failed") {
          clearInterval(pollRef.current);
          pollRef.current = null;

          setGenerating(false);
          refreshVideos();

          if (data.status === "failed") {
            setError(data.error || data.message || "Video generation failed.");
          }
        }
      } catch (err) {
        setError(err.message);

        clearInterval(pollRef.current);
        pollRef.current = null;

        setGenerating(false);
      }
    }, 2000);
  };

  const generateVideo = async () => {
    if (prompt.trim().length < 10) {
      setError("Please enter a more detailed prompt (at least 10 characters).");
      return;
    }

    setError("");
    setJob(null);
    setGenerating(true);
    setActiveTab("create");

    try {
      const response = await fetch(`${API}/api/generate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          prompt: prompt.trim(),
          duration,
          aspect_ratio: aspectRatio,
          style,
          visual_mode: visualMode,
          quality,
          captions,
          background_music: backgroundMusic,
          music_volume: musicVolume,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not start video generation.");
      }

      setJob({
        job_id: data.job_id,
        status: data.status,
        progress: 0,
        message: "Your video is queued.",
      });

      pollJob(data.job_id);
    } catch (err) {
      setError(err.message || "Unable to connect to the video server.");
      setGenerating(false);
    }
  };

  const startNewVideo = () => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }

    setPrompt("");
    setJob(null);
    setError("");
    setGenerating(false);
    setActiveTab("create");
  };

  const videoPath = job?.result?.video_url || job?.video_url;

  const videoUrl = videoPath
    ? `${MEDIA_URL}${videoPath}`
    : null;

  const filename = job?.result?.filename || job?.filename;

  const completed = job?.status === "completed";

  const formatSize = (bytes) => {
    if (!bytes) return "0 MB";
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Aperture size={22} />
          </div>

          <div>
            <div className="brand-name">
              MOTION<span>STUDIO</span>
            </div>
            <div className="brand-caption">AI VIDEO CREATOR</div>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <button
          className={`nav-item ${activeTab === "create" ? "active" : ""}`}
          onClick={() => setActiveTab("create")}
        >
          <WandSparkles size={18} />
          <span>Create video</span>
          <span className="nav-shortcut">01</span>
        </button>

        <button
          className={`nav-item ${activeTab === "library" ? "active" : ""}`}
          onClick={() => {
            setActiveTab("library");
            refreshVideos();
          }}
        >
          <History size={18} />
          <span>My videos</span>
          <span className="nav-count">{videos.length}</span>
        </button>

        <div className="sidebar-bottom">
          <div className="local-card">
            <div className="local-status">
              <span className="status-dot" />
              LOCAL ENGINE
            </div>

            <p>Powered by your local AI environment.</p>

            <div className="local-model">
              <span className="model-dot" />
              Llama 3.1 · 8B
            </div>
          </div>

          <div className="sidebar-footer">
            <span>VERSION 2.0.0</span>
            <span>MADE FOR CREATORS</span>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span className="breadcrumb-slash">/</span>
            <strong>
              {activeTab === "create" ? "Create video" : "My videos"}
            </strong>
          </div>

          <div className="topbar-right">
            <div className="engine-pill">
              <span className="status-dot" />
              Engine ready
            </div>

            <div className="avatar">M</div>
          </div>
        </header>

        {activeTab === "create" ? (
          <div className="page-content">
            <div className="page-heading">
              <div>
                <div className="eyebrow">
                  <Sparkles size={14} />
                  YOUR IDEAS, IN MOTION
                </div>

                <h1>
                  Turn a prompt into a <span>video.</span>
                </h1>

                <p>
                  Describe what you want to create. Let Motion Studio bring it to life.
                </p>
              </div>

              <div className="heading-art">
                <Film size={35} strokeWidth={1.2} />
              </div>
            </div>

            <div className="workspace-grid">
              <section className="creator-panel">
                <div className="panel-heading">
                  <div className="step-number">01</div>

                  <div>
                    <h2>Describe your video</h2>
                    <p>What should your video be about?</p>
                  </div>
                </div>

                <div className="prompt-box">
                  <div className="prompt-label">
                    <span>YOUR PROMPT</span>
                    <span className="optional-label">BE DESCRIPTIVE</span>
                  </div>

                  <textarea
                    value={prompt}
                    onChange={(event) => setPrompt(event.target.value)}
                    placeholder="Describe the video you want to create. For example: Create an engaging educational video explaining how artificial intelligence is changing modern medicine, with real-world examples..."
                    maxLength={2000}
                  />

                  <div className="prompt-bottom">
                    <span>
                      <Sparkles size={13} />
                      AI will write the script and create the scenes
                    </span>

                    <span>{prompt.length}/2000</span>
                  </div>
                </div>

                <div className="examples">
                  <span className="examples-label">NEED AN IDEA?</span>

                  {examples.map((example) => (
                    <button
                      key={example}
                      onClick={() => setPrompt(example)}
                    >
                      <Plus size={12} />
                      {example}
                    </button>
                  ))}
                </div>

                <div className="settings-divider" />

                <div className="panel-heading settings-heading">
                  <div className="step-number">02</div>

                  <div>
                    <h2>Production direction</h2>
                    <p>Choose how your video should look and feel.</p>
                  </div>
                </div>

                <div className="production-mode-grid">
                  <button
                    className={`production-mode-card ${visualMode === "Animated Educational" ? "selected" : ""}`}
                    onClick={() => setVisualMode("Animated Educational")}
                  >
                    <div className="production-mode-icon educational-icon">
                      <Sparkles size={22} />
                    </div>

                    <div className="production-mode-copy">
                      <strong>Animated Educational</strong>
                      <span>
                        Illustrations, diagrams, moving graphics and clear explanations.
                      </span>
                    </div>

                    {visualMode === "Animated Educational" && (
                      <Check size={17} className="production-check" />
                    )}
                  </button>

                  <button
                    className={`production-mode-card ${visualMode === "Cinematic Documentary" ? "selected" : ""}`}
                    onClick={() => setVisualMode("Cinematic Documentary")}
                  >
                    <div className="production-mode-icon cinematic-icon">
                      <Clapperboard size={22} />
                    </div>

                    <div className="production-mode-copy">
                      <strong>Cinematic Documentary</strong>
                      <span>
                        Dramatic compositions, cinematic movement and documentary titles.
                      </span>
                    </div>

                    {visualMode === "Cinematic Documentary" && (
                      <Check size={17} className="production-check" />
                    )}
                  </button>
                </div>

                <div className="settings-divider" />

                <div className="panel-heading settings-heading">
                  <div className="step-number">03</div>

                  <div>
                    <h2>Video settings</h2>
                    <p>Fine-tune your creative output.</p>
                  </div>
                </div>

                <div className="setting-group">
                  <div className="setting-title">
                    <span>STORYTELLING STYLE</span>
                    <span className="setting-hint">CHOOSE A TONE</span>
                  </div>

                  <div className="style-grid">
                    {styles.slice(0, showAllStyles ? 5 : 4).map((item, index) => (
                      <button
                        key={item.value}
                        className={`style-option ${style === item.value ? "selected" : ""}`}
                        onClick={() => setStyle(item.value)}
                      >
                        <div className={`style-preview style-preview-${index}`}>
                          <span>{["◈", "▤", "◉", "✳", "◇"][index]}</span>
                        </div>

                        <div className="style-info">
                          <strong>{item.label}</strong>
                          <small>{item.description}</small>
                        </div>

                        {style === item.value && (
                          <Check className="style-check" size={15} />
                        )}
                      </button>
                    ))}
                  </div>

                  <button
                    className="text-button"
                    onClick={() => setShowAllStyles(!showAllStyles)}
                  >
                    {showAllStyles ? "Show fewer styles" : "Show all styles"}
                    <ChevronDown
                      size={14}
                      className={showAllStyles ? "rotate" : ""}
                    />
                  </button>
                </div>

                <div className="settings-row">
                  <div className="setting-group">
                    <div className="setting-title">
                      <span>VIDEO LENGTH</span>
                    </div>

                    <div className="segmented">
                      {[30, 60, 90].map((value) => (
                        <button
                          key={value}
                          className={duration === value ? "selected" : ""}
                          onClick={() => setDuration(value)}
                        >
                          {value}s
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="setting-group">
                    <div className="setting-title">
                      <span>ASPECT RATIO</span>
                    </div>

                    <div className="segmented ratio-segmented">
                      <button
                        className={aspectRatio === "16:9" ? "selected" : ""}
                        onClick={() => setAspectRatio("16:9")}
                      >
                        <MonitorPlay size={14} />
                        16:9
                      </button>

                      <button
                        className={aspectRatio === "9:16" ? "selected" : ""}
                        onClick={() => setAspectRatio("9:16")}
                      >
                        <Film size={14} />
                        9:16
                      </button>
                    </div>
                  </div>
                </div>

                <div className="setting-group advanced-setting">
                  <div className="setting-title">
                    <span>EXPORT QUALITY</span>
                    <span className="setting-hint">FULL HD AVAILABLE</span>
                  </div>

                  <div className="quality-grid">
                    <button
                      className={`quality-option ${quality === "720p" ? "selected" : ""}`}
                      onClick={() => setQuality("720p")}
                    >
                      <Video size={17} />
                      <span>
                        <strong>HD 720p</strong>
                        <small>Faster rendering</small>
                      </span>
                      {quality === "720p" && <Check size={15} />}
                    </button>

                    <button
                      className={`quality-option ${quality === "1080p" ? "selected" : ""}`}
                      onClick={() => setQuality("1080p")}
                    >
                      <Maximize2 size={17} />
                      <span>
                        <strong>Full HD 1080p</strong>
                        <small>YouTube-ready resolution</small>
                      </span>
                      {quality === "1080p" && <Check size={15} />}
                    </button>
                  </div>
                </div>

                <div className="settings-divider" />

                <div className="setting-group">
                  <div className="setting-title">
                    <span>PRODUCTION EXTRAS</span>
                    <span className="setting-hint">OPTIONAL</span>
                  </div>

                  <label className="production-toggle">
                    <div className="toggle-description">
                      <div className="toggle-icon">
                        <Subtitles size={18} />
                      </div>

                      <div>
                        <strong>On-screen captions</strong>
                        <small>Display explanatory text within each scene.</small>
                      </div>
                    </div>

                    <input
                      type="checkbox"
                      checked={captions}
                      onChange={(event) => setCaptions(event.target.checked)}
                    />

                    <span className="toggle-switch" />
                  </label>

                  <label className="production-toggle">
                    <div className="toggle-description">
                      <div className="toggle-icon">
                        <Music2 size={18} />
                      </div>

                      <div>
                        <strong>Background music</strong>
                        <small>Add an original synthesized ambient soundtrack.</small>
                      </div>
                    </div>

                    <input
                      type="checkbox"
                      checked={backgroundMusic}
                      onChange={(event) => setBackgroundMusic(event.target.checked)}
                    />

                    <span className="toggle-switch" />
                  </label>

                  {backgroundMusic && (
                    <div className="music-volume-control">
                      <div className="volume-label">
                        <span>BACKGROUND MUSIC VOLUME</span>
                        <strong>{musicVolume}%</strong>
                      </div>

                      <input
                        type="range"
                        min="0"
                        max="50"
                        step="1"
                        value={musicVolume}
                        onChange={(event) => setMusicVolume(Number(event.target.value))}
                      />

                      <div className="volume-hints">
                        <span>Subtle</span>
                        <span>Stronger</span>
                      </div>
                    </div>
                  )}
                </div>

                {error && (
                  <div className="error-message">
                    <X size={15} />
                    {error}
                  </div>
                )}

                <button
                  className="generate-button"
                  onClick={generateVideo}
                  disabled={generating}
                >
                  {generating ? (
                    <>
                      <LoaderCircle className="spin" size={18} />
                      Creating your video...
                    </>
                  ) : (
                    <>
                      <Sparkles size={18} />
                      Generate my video
                      <span>→</span>
                    </>
                  )}
                </button>

                <div className="generate-note">
                  <Zap size={13} />
                  Generated locally · No paid AI API key required
                </div>
              </section>

              <section className="preview-column">
                <div className="preview-panel">
                  <div className="preview-header">
                    <div>
                      <h3>Video preview</h3>
                      <p>
                        {completed
                          ? "Your video is ready to watch"
                          : "Your creation will appear here"}
                      </p>
                    </div>

                    <span className={`preview-status ${completed ? "ready" : ""}`}>
                      <span className="status-dot" />
                      {completed
                        ? "READY"
                        : generating
                          ? "GENERATING"
                          : "PREVIEW"}
                    </span>
                  </div>

                  {completed && videoUrl ? (
                    <div className={`video-frame ${aspectRatio === "9:16" ? "vertical-frame" : ""}`}>
                      <video
                        src={videoUrl}
                        controls
                        autoPlay
                      />
                    </div>
                  ) : (
                    <div className={`empty-preview ${aspectRatio === "9:16" ? "vertical-empty" : ""}`}>
                      <div className="preview-glow" />

                      <div className="preview-icon">
                        <Clapperboard size={35} />
                      </div>

                      <div className="preview-empty-title">
                        {generating
                          ? "Creating something amazing"
                          : "Your story starts here"}
                      </div>

                      <p>
                        {generating
                          ? "We're building your video, scene by scene."
                          : "Enter a prompt and watch your idea become a video."}
                      </p>

                      {!generating && (
                        <div className="preview-play">
                          <Play size={13} fill="currentColor" />
                        </div>
                      )}
                    </div>
                  )}

                  {generating && (
                    <div className="progress-section">
                      <div className="progress-label">
                        <span>{job?.message || "Preparing your video..."}</span>
                        <strong>{job?.progress || 0}%</strong>
                      </div>

                      <div className="progress-track">
                        <div
                          className="progress-fill"
                          style={{ width: `${job?.progress || 0}%` }}
                        />
                      </div>

                      <div className="progress-footnote">
                        Please keep this page open while your video is being created.
                      </div>
                    </div>
                  )}

                  {completed && videoUrl && (
                    <div className="video-actions">
                      <a
                        href={videoUrl}
                        download={filename || "motion-studio-video.mp4"}
                        className="download-button"
                      >
                        <ArrowDownToLine size={16} />
                        Download MP4
                      </a>

                      <button
                        className="new-video-button"
                        onClick={startNewVideo}
                      >
                        <Plus size={16} />
                        New video
                      </button>
                    </div>
                  )}
                </div>

                <div className="workflow-card">
                  <div className="workflow-title">
                    <Sparkles size={15} />
                    HOW IT WORKS
                  </div>

                  <div className="workflow-steps">
                    <div className="workflow-step">
                      <div className="workflow-icon">
                        <WandSparkles size={16} />
                      </div>

                      <div>
                        <strong>Script generation</strong>
                        <span>AI writes your story</span>
                      </div>
                    </div>

                    <div className="workflow-step">
                      <div className="workflow-icon">
                        <Film size={16} />
                      </div>

                      <div>
                        <strong>Visual production</strong>
                        <span>Artwork, animation and captions</span>
                      </div>
                    </div>

                    <div className="workflow-step">
                      <div className="workflow-icon">
                        <MonitorPlay size={16} />
                      </div>

                      <div>
                        <strong>Video rendering</strong>
                        <span>Narration, music and MP4 export</span>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="privacy-note">
                  <div className="privacy-symbol">
                    <Check size={14} />
                  </div>

                  <div>
                    <strong>Your workspace, your creations.</strong>
                    <span>Videos are generated and stored on your computer.</span>
                  </div>
                </div>
              </section>
            </div>
          </div>
        ) : (
          <div className="page-content library-page">
            <div className="page-heading">
              <div>
                <div className="eyebrow">
                  <History size={14} />
                  YOUR CREATIVE LIBRARY
                </div>

                <h1>
                  My <span>videos.</span>
                </h1>

                <p>Your generated videos, ready to preview and download.</p>
              </div>

              <button
                className="library-create-button"
                onClick={startNewVideo}
              >
                <Plus size={16} />
                Create video
              </button>
            </div>

            {videos.length === 0 ? (
              <div className="library-empty">
                <div className="preview-icon">
                  <Film size={30} />
                </div>

                <h2>No videos yet</h2>
                <p>Your finished videos will appear here.</p>

                <button
                  className="generate-button library-empty-button"
                  onClick={startNewVideo}
                >
                  <Sparkles size={16} />
                  Create your first video
                </button>
              </div>
            ) : (
              <div className="video-library-grid">
                {videos.map((video) => {
                  const url = `${MEDIA_URL}${video.video_url}`;

                  return (
                    <div className="library-card" key={video.filename}>
                      <div className="library-thumbnail">
                        <Film size={30} />
                        <span>MP4 VIDEO</span>
                      </div>

                      <div className="library-card-content">
                        <strong>{video.filename}</strong>

                        <span>
                          {formatSize(video.size)} ·{" "}
                          {new Date(video.created_at).toLocaleString()}
                        </span>

                        <div className="library-card-actions">
                          <a
                            href={url}
                            target="_blank"
                            rel="noreferrer"
                          >
                            <Play size={14} />
                            Preview
                          </a>

                          <a
                            href={url}
                            download={video.filename}
                          >
                            <ArrowDownToLine size={14} />
                            Download
                          </a>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
