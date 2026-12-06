"""
CLI Entry point for the Multi-Agent Video Generation Pipeline.
"""

import argparse
import asyncio
import os
import sys
from pathlib import Path

# Configure utf-8 console output for Windows compatibility
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from .models.schemas import VideoManifest
from .providers.llm_provider import MockProvider, GeminiProvider, OpenAIProvider, LLMProvider
from .pipeline.orchestrator import VideoPipelineOrchestrator
from .exporters.manim_exporter import ManimExporter
from .exporters.html_exporter import HTMLExporter

console = Console(force_terminal=True, legacy_windows=False)


def create_provider(provider_name: str) -> LLMProvider:
    if provider_name == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            console.print("[yellow]Warning: GEMINI_API_KEY not found in environment, falling back to MockProvider.[/yellow]")
            return MockProvider()
        return GeminiProvider(api_key=api_key)
    elif provider_name == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            console.print("[yellow]Warning: OPENAI_API_KEY not found in environment, falling back to MockProvider.[/yellow]")
            return MockProvider()
        return OpenAIProvider(api_key=api_key)
    else:
        return MockProvider()


async def run_pipeline(
    topic: str,
    learning_goal: str,
    provider_name: str,
    theme: str,
    output_dir: str,
):
    provider = create_provider(provider_name)
    
    console.print(Panel.fit(
        f"[bold cyan]Master Educational Video Generator[/bold cyan]\n"
        f"[bold]Topic:[/bold] {topic}\n"
        f"[bold]Theme:[/bold] {theme}\n"
        f"[bold]Provider:[/bold] {provider.__class__.__name__}\n"
        f"[bold]Output Dir:[/bold] {output_dir}",
        border_style="cyan"
    ))

    def on_event(event_type: str, payload: dict):
        if event_type == "outline_completed":
            console.print(f"[green][+] Master Outline Planner:[/green] Generated {payload['scene_count']} pedagogical scenes.")
        elif event_type == "fan_out_started":
            console.print(f"  [cyan][>] Fan-Out ({payload['scene_id']}):[/cyan] Executing Speaker, Writer, Visual agents in parallel...")
        elif event_type == "fan_out_completed":
            console.print(f"  [green][+] Fan-Out Completed ({payload['scene_id']}):[/green] {payload['narration_words']} words, {payload['text_elements_count']} text anchors, {payload['visual_actions_count']} board actions.")
        elif event_type == "scene_merged":
            console.print(f"  [magenta][*] Merger Agent ({payload['scene_id']}):[/magenta] Temporal alignment synchronized ({payload['actual_duration']}s, scale={payload['adjustment_factor']}).")
        elif event_type == "validation_completed":
            val_status = "[bold green]VALID[/bold green]" if payload["is_valid"] else "[bold red]INVALID[/bold red]"
            console.print(f"[bold yellow][✓] Final Video Plan Validator:[/bold yellow] Status: {val_status} | {payload['error_count']} errors, {payload['warning_count']} warnings.")

    orchestrator = VideoPipelineOrchestrator(provider=provider, theme=theme, on_event=on_event)
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Running Multi-Agent Video Pipeline...", total=None)
        manifest: VideoManifest = await orchestrator.run(
            topic=topic,
            learning_goal=learning_goal,
        )

    # Save outputs
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # 1. JSON Master Manifest
    manifest_file = out_path / "manifest.json"
    with open(manifest_file, "w", encoding="utf-8") as f:
        f.write(manifest.model_dump_json(indent=2))

    # 2. Final Validated Plan JSON
    validated_file = out_path / "validated_plan.json"
    if manifest.validated_plan:
        with open(validated_file, "w", encoding="utf-8") as f:
            f.write(manifest.validated_plan.model_dump_json(indent=2))

    # 3. Manim Python Script
    manim_exporter = ManimExporter()
    manim_code = manim_exporter.export_to_code(manifest)
    manim_file = out_path / "scene_script.py"
    with open(manim_file, "w", encoding="utf-8") as f:
        f.write(manim_code)

    # 4. HTML5 Preview Player
    html_exporter = HTMLExporter()
    html_content = html_exporter.export_to_html(manifest)
    html_file = out_path / "preview.html"
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_content)

    # Print summary table
    table = Table(title="Generated Video Curriculum Summary", border_style="green")
    table.add_column("Scene ID", style="cyan", no_wrap=True)
    table.add_column("Title", style="white")
    table.add_column("Duration", justify="right", style="green")
    table.add_column("Words", justify="right", style="yellow")
    table.add_column("Text Anchors", justify="right", style="blue")
    table.add_column("Board Actions", justify="right", style="magenta")

    for s in manifest.scenes:
        table.add_row(
            s.scene_id,
            s.title,
            f"{s.actual_duration_seconds}s",
            str(s.speaker.word_count),
            str(len(s.writer.text_elements)),
            str(len(s.visual.visual_actions))
        )

    console.print("\n")
    console.print(table)
    console.print(Panel(
        f"[bold green]Pipeline Execution Completed Successfully![/bold green]\n\n"
        f"Master Manifest: {manifest_file.resolve()}\n"
        f"Validated Video Plan: {validated_file.resolve()}\n"
        f"Manim Script: {manim_file.resolve()}\n"
        f"Interactive HTML Preview: {html_file.resolve()}",
        title="Outputs",
        border_style="green"
    ))


def main():
    parser = argparse.ArgumentParser(description="Master Educational Video Generator")
    parser.add_argument(
        "--topic",
        type=str,
        default="Multi-Agent Architecture for Automated Educational Video Generation",
        help="Educational topic to generate curriculum and video for",
    )
    parser.add_argument(
        "--goal",
        type=str,
        default="Mastering multi-agent fan-out and temporal merge architectures",
        help="Target learning goal",
    )
    parser.add_argument(
        "--theme",
        type=str,
        choices=["dark", "blackboard", "colorful", "whiteboard"],
        default="dark",
        help="Visual digital board theme",
    )
    parser.add_argument(
        "--provider",
        type=str,
        choices=["mock", "gemini", "openai"],
        default="mock",
        help="LLM Provider backend (default: mock)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Directory to save output files",
    )

    args = parser.parse_args()
    asyncio.run(
        run_pipeline(
            topic=args.topic,
            learning_goal=args.goal,
            theme=args.theme,
            provider_name=args.provider,
            output_dir=args.output_dir,
        )
    )


if __name__ == "__main__":
    main()
