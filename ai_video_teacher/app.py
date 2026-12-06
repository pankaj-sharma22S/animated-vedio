"""
AI Technical Teaching Video Generator - Clean Streamlit Application.
"""

import asyncio
from pathlib import Path
import streamlit as st

from ai_video_teacher.pipeline import VideoTeacherPipeline

st.set_page_config(
    page_title="AI Teaching Video Generator",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .block-container { padding-top: 3rem; max-width: 800px; }
    .stButton>button {
        width: 100%;
        height: 3.2rem;
        font-size: 1.15rem;
        font-weight: 700;
        background: linear-gradient(135deg, #3B82F6, #1D4ED8);
        border: none;
        border-radius: 8px;
        color: white;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #2563EB, #1E40AF);
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)


def main():
    st.title("🎬 AI Technical Teaching Video")

    topic = st.text_input(
        "What do you want to learn?",
        value="Explain Retrieval Augmented Generation",
        placeholder="Enter a topic (e.g. Explain Retrieval Augmented Generation, How Backpropagation Works...)",
    )

    generate_btn = st.button("✨ Generate Video", type="primary")

    if "final_video_path" not in st.session_state:
        st.session_state.final_video_path = None

    if generate_btn and topic.strip():
        progress_bar = st.progress(0.0)
        status_text = st.empty()

        def on_progress(message: str, pct: float):
            progress_bar.progress(pct)
            status_text.info(f"⏳ {message}")

        pipeline = VideoTeacherPipeline(
            output_dir="outputs",
            on_progress=on_progress,
        )

        try:
            with st.spinner("Generating your technical teaching video..."):
                final_video_path = asyncio.run(pipeline.generate_video(topic.strip()))
                st.session_state.final_video_path = str(final_video_path)
                status_text.success("🎉 Video ready!")
                progress_bar.progress(1.0)
        except Exception as e:
            status_text.error(f"Error generating video: {str(e)}")

    # Display video player and download button when video is ready
    if st.session_state.final_video_path:
        video_path = Path(st.session_state.final_video_path)
        if video_path.exists():
            st.markdown("---")
            st.video(str(video_path))

            with open(video_path, "rb") as vf:
                video_bytes = vf.read()

            st.download_button(
                label="📥 Download MP4",
                data=video_bytes,
                file_name=video_path.name,
                mime="video/mp4",
                use_container_width=True,
            )


if __name__ == "__main__":
    main()
