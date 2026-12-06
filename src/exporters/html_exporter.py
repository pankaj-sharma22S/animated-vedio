"""
Interactive HTML5 Video Preview with Strict Scene Isolation & Reference 2 Visual Design.
"""

from ..models.schemas import VideoManifest


class HTMLExporter:
    """Exports a VideoManifest to a rich, standalone interactive HTML5 preview with full scene isolation."""

    def export_to_html(self, manifest: VideoManifest) -> str:
        manifest_json = manifest.model_dump_json(indent=2)

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{manifest.topic} - AI Teacher Video Preview</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <style>
        body {{ background-color: #0B0F19; color: #E2E8F0; font-family: system-ui, -apple-system, sans-serif; }}
        .glass-card {{ background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(12px); border: 1px solid rgba(51, 65, 85, 0.6); }}
        .active-tab {{ background: linear-gradient(135deg, rgba(59, 130, 246, 0.25), rgba(147, 51, 234, 0.25)); border-color: #38BDF8; }}
        .pulse-border {{ box-shadow: 0 0 15px rgba(56, 189, 248, 0.25); }}
    </style>
</head>
<body class="min-h-screen p-4 md:p-8 flex flex-col items-center justify-center">

    <div class="max-w-5xl w-full space-y-6">
        <!-- Header -->
        <div class="glass-card rounded-2xl p-6 shadow-2xl flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
            <div>
                <span class="px-3 py-1 rounded-full text-xs font-bold bg-purple-500/20 text-purple-300 border border-purple-500/30">
                    <i class="fas fa-chalkboard-user mr-1.5"></i>AI TECHNICAL TEACHER
                </span>
                <h1 class="text-2xl md:text-3xl font-extrabold text-white mt-2 tracking-tight">{manifest.topic}</h1>
                <p class="text-xs md:text-sm text-slate-400 mt-1">{manifest.learning_goal}</p>
            </div>
            <div class="flex items-center space-x-3">
                <button id="btn-play-all" onclick="toggleAutoPlay()" class="px-5 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white text-xs font-bold rounded-xl shadow-lg transition flex items-center space-x-2">
                    <i id="play-icon" class="fas fa-play"></i> <span id="play-text">Play Full Lesson</span>
                </button>
            </div>
        </div>

        <!-- Main Workspace Grid -->
        <div class="grid grid-cols-1 lg:grid-cols-4 gap-6">
            <!-- Sidebar: Scene Navigation -->
            <div class="glass-card rounded-2xl p-4 space-y-3 h-fit">
                <div class="text-xs font-bold text-slate-400 uppercase tracking-wider px-2">Teaching Outline</div>
                <div id="scene-list" class="space-y-2"></div>
            </div>

            <!-- Main Stage Viewer (Strictly Isolated Scene Canvas) -->
            <div class="lg:col-span-3 space-y-6">
                <!-- Isolated Digital Board Card (Reference 2 Visual Quality) -->
                <div class="glass-card rounded-2xl p-6 relative min-h-[420px] flex flex-col justify-between overflow-hidden shadow-2xl border-purple-500/20 pulse-border">
                    <!-- Top Zone: Scene Header & Intuition -->
                    <div id="stage-header-zone" class="border-b border-slate-700/60 pb-4">
                        <div class="flex justify-between items-center mb-1">
                            <span id="stage-badge" class="px-2.5 py-0.5 rounded text-xs font-bold bg-purple-500/30 text-purple-300">S1</span>
                            <span id="stage-duration" class="text-xs font-semibold text-emerald-400">Duration: 30s</span>
                        </div>
                        <h2 id="stage-title" class="text-xl font-bold text-white tracking-wide">Scene Title</h2>
                        <p id="stage-intuition" class="text-sm text-slate-300 mt-1 leading-relaxed italic"></p>
                    </div>

                    <!-- Center Zone: Structured Visual Artifact Stage -->
                    <div id="stage-visual-zone" class="py-6 flex flex-col items-center justify-center min-h-[220px]">
                        <!-- Dynamic isolated visual elements will be injected here without stacking -->
                    </div>

                    <!-- Bottom Zone: Key Takeaway / Equation Footer -->
                    <div id="stage-footer-zone" class="border-t border-slate-700/60 pt-3 flex items-center justify-between">
                        <div id="stage-footer-text" class="text-xs font-semibold text-amber-300 flex items-center">
                            <i class="fas fa-lightbulb mr-2 text-amber-400"></i><span id="stage-takeaway">Core Takeaway</span>
                        </div>
                        <span class="text-[10px] text-slate-500 uppercase tracking-widest">Isolated Board</span>
                    </div>
                </div>

                <!-- Spoken Teacher Audio Narration Track -->
                <div class="glass-card rounded-2xl p-5 shadow-xl border-emerald-500/20">
                    <div class="flex items-center justify-between mb-2">
                        <div class="flex items-center space-x-3">
                            <div class="w-8 h-8 rounded-full bg-emerald-500/20 flex items-center justify-center text-emerald-400">
                                <i class="fas fa-microphone-lines text-sm"></i>
                            </div>
                            <span class="text-xs font-bold text-slate-300 uppercase tracking-wider">Teacher Spoken Narration</span>
                        </div>
                        <button onclick="playSceneVoice()" class="px-3 py-1.5 bg-emerald-600/80 hover:bg-emerald-500 text-white text-xs font-semibold rounded-lg transition flex items-center space-x-1.5">
                            <i class="fas fa-volume-high text-xs"></i> <span>Speak</span>
                        </button>
                    </div>
                    <div id="stage-narration" class="text-sm leading-relaxed text-emerald-100 bg-slate-900/60 p-3.5 rounded-xl border border-emerald-500/20"></div>
                </div>
            </div>
        </div>
    </div>

    <script>
        const manifestData = {manifest_json};
        let currentSceneIndex = 0;
        let isAutoPlaying = false;
        let playTimer = null;
        let currentSceneVersion = 0;

        function renderSceneList() {{
            const listEl = document.getElementById('scene-list');
            listEl.innerHTML = '';
            manifestData.scenes.forEach((s, idx) => {{
                const btn = document.createElement('button');
                btn.className = `w-full text-left p-3 rounded-xl transition flex flex-col space-y-1 ${{idx === currentSceneIndex ? 'active-tab border text-white font-bold' : 'hover:bg-slate-800/60 text-slate-400'}}`;
                btn.onclick = () => {{ stopAutoPlay(); selectScene(idx); }};
                btn.innerHTML = `
                    <div class="flex justify-between items-center text-xs">
                        <span class="font-bold text-purple-400">${{s.scene_id}}</span>
                        <span class="text-[10px] text-slate-500">${{s.actual_duration_seconds || s.duration || 30}}s</span>
                    </div>
                    <div class="text-xs truncate">${{s.title || ('Scene ' + (idx + 1))}}</div>
                `;
                listEl.appendChild(btn);
            }});
        }}

        // Strict Scene Isolation Contract: Cleans previous state completely before rendering Scene N
        function selectScene(index) {{
            currentSceneIndex = index;
            currentSceneVersion++; // Version increments to invalidate any dangling async operations
            const scene = manifestData.scenes[index];
            if (!scene) return;

            renderSceneList();

            // 1. Reset Header Zone
            document.getElementById('stage-badge').innerText = scene.scene_id;
            document.getElementById('stage-title').innerText = scene.title || scene.concept || `Scene ${{index + 1}}`;
            document.getElementById('stage-duration').innerText = `Duration: ${{scene.actual_duration_seconds || scene.duration || 30}}s`;
            
            const firstSentence = (scene.speaker && scene.speaker.narration) ? scene.speaker.narration.split('.')[0] + '.' : (scene.concept || '');
            document.getElementById('stage-intuition').innerText = firstSentence;

            // 2. Wipe Visual Zone Completely (Zero Stale Elements)
            const visualZone = document.getElementById('stage-visual-zone');
            visualZone.innerHTML = '';

            // 3. Build Structured Diagram matching Reference Image 2
            const visualActions = (scene.visual && scene.visual.visual_actions) ? scene.visual.visual_actions : [];
            const container = document.createElement('div');
            container.className = 'w-full flex flex-col items-center justify-center space-y-4';

            if (visualActions.length > 0) {{
                const grid = document.createElement('div');
                grid.className = 'grid grid-cols-1 md:grid-cols-2 gap-3 w-full max-w-2xl';

                visualActions.forEach((act, stepIdx) => {{
                    const card = document.createElement('div');
                    const label = (act.parameters && (act.parameters.label || act.parameters.text || act.parameters.new_text)) || act.object_id;
                    card.className = 'bg-slate-800/80 border border-purple-500/30 rounded-xl p-3.5 flex items-center justify-between shadow-lg transform transition hover:scale-[1.02]';
                    card.innerHTML = `
                        <div class="flex items-center space-x-2.5">
                            <span class="w-6 h-6 rounded-full bg-purple-500/20 text-purple-300 text-xs font-bold flex items-center justify-center">${{stepIdx + 1}}</span>
                            <span class="text-sm font-semibold text-white">${{label}}</span>
                        </div>
                        <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-900/60 text-cyan-400 border border-cyan-500/20">${{act.action}}</span>
                    `;
                    grid.appendChild(card);
                }});
                container.appendChild(grid);
            }} else {{
                container.innerHTML = `
                    <div class="p-6 rounded-2xl bg-slate-800/60 border border-slate-700 text-center text-slate-400 text-sm">
                        <i class="fas fa-brain text-purple-400 text-3xl mb-2"></i>
                        <div>${{scene.concept || 'Foundational Principles'}}</div>
                    </div>
                `;
            }}
            visualZone.appendChild(container);

            // 4. Update Footer Takeaway
            const textElems = (scene.writer && scene.writer.text_elements) ? scene.writer.text_elements : [];
            const takeawayText = textElems.length > 0 ? textElems[textElems.length - 1].text : (scene.concept || 'Key Takeaway');
            document.getElementById('stage-takeaway').innerText = takeawayText;

            // 5. Update Narration
            const narration = (scene.speaker && scene.speaker.narration) ? scene.speaker.narration : 'No narration provided.';
            document.getElementById('stage-narration').innerText = `"${{narration}}"`;
        }}

        function playSceneVoice() {{
            window.speechSynthesis.cancel();
            const scene = manifestData.scenes[currentSceneIndex];
            if (!scene || !scene.speaker || !scene.speaker.narration) return;

            const utterance = new SpeechSynthesisUtterance(scene.speaker.narration);
            utterance.rate = 1.0;
            window.speechSynthesis.speak(utterance);
        }}

        function toggleAutoPlay() {{
            if (isAutoPlaying) {{
                stopAutoPlay();
            }} else {{
                startAutoPlay();
            }}
        }}

        function startAutoPlay() {{
            isAutoPlaying = true;
            document.getElementById('play-icon').className = 'fas fa-pause';
            document.getElementById('play-text').innerText = 'Pause Lesson';
            runSceneAutoPlay();
        }}

        function stopAutoPlay() {{
            isAutoPlaying = false;
            if (playTimer) clearTimeout(playTimer);
            window.speechSynthesis.cancel();
            document.getElementById('play-icon').className = 'fas fa-play';
            document.getElementById('play-text').innerText = 'Play Full Lesson';
        }}

        function runSceneAutoPlay() {{
            if (!isAutoPlaying) return;
            selectScene(currentSceneIndex);
            playSceneVoice();

            const scene = manifestData.scenes[currentSceneIndex];
            const durationMs = ((scene.actual_duration_seconds || scene.duration || 10) * 1000) + 500;

            playTimer = setTimeout(() => {{
                if (!isAutoPlaying) return;
                if (currentSceneIndex < manifestData.scenes.length - 1) {{
                    currentSceneIndex++;
                    runSceneAutoPlay();
                }} else {{
                    stopAutoPlay();
                }}
            }}, durationMs);
        }}

        // Initialize on load
        selectScene(0);
    </script>
</body>
</html>"""
