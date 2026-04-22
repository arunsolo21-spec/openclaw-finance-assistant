import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.columns import Columns
from rich.text import Text
from rich import box
from typing import Dict, Any

console = Console()

def format_sentiment(score: float, label: str) -> Text:
    if label == "positive":
        return Text(f"{score:+.3f} ↑", style="bold green")
    elif label == "negative":
        return Text(f"{score:+.3f} ↓", style="bold red")
    else:
        return Text(f"{score:+.3f} ●", style="bold yellow")

def format_decision(signal: str, confidence: float) -> Text:
    if signal == "BUY":
        return Text(f"{signal} ({confidence:.0%})", style="bold green")
    elif signal == "SELL":
        return Text(f"{signal} ({confidence:.0%})", style="bold red")
    elif signal == "HOLD":
        return Text(f"{signal} ({confidence:.0%})", style="bold yellow")
    else:
        return Text(f"{signal} ({confidence:.0%})", style="bold cyan")

def render_step_icon(status: str) -> str:
    if status == "completed":
        return "[bold green]✓[/]"
    elif status == "failed":
        return "[bold red]✗[/]"
    elif status == "skipped":
        return "[bold yellow]○[/]"
    else:
        return "[dim]○[/]"

def display_analysis_result(result: Dict[str, Any]):
    console.clear()
    
    ticker = result["ticker"]
    sentiment_score = result["sentiment_score"]
    sentiment_label = result["sentiment_label"]
    impact = result["impact_level"]
    decision = result["decision"]
    confidence = result["confidence"]
    summary = result["summary"]
    headline = result.get("headline", "")
    steps = result.get("steps", [])
    metrics = result.get("metrics", {})

    header = Panel(
        Text(f"OPENCLAW ANALYSIS — {ticker}", style="bold cyan"),
        box=box.HEAVY,
        border_style="cyan"
    )
    console.print(header)
    
    if headline:
        console.print(Text(headline, style="italic dim"), justify="center")
        console.print()
    
    layout = Layout()
    layout.split_column(
        Layout(name="metrics", size=3),
        Layout(name="summary", size=5),
        Layout(name="steps", size=10)
    )
    
    sentiment_display = format_sentiment(sentiment_score, sentiment_label)
    decision_display = format_decision(decision, confidence)
    
    metrics_table = Table(show_header=False, box=box.SIMPLE, padding=(0,2))
    metrics_table.add_column(style="bold cyan")
    metrics_table.add_column()
    metrics_table.add_column(style="bold cyan")
    metrics_table.add_column()
    
    metrics_table.add_row(
        "Sentiment:", sentiment_display,
        "Impact:", Text(impact.upper(), style="bold yellow" if impact == "low" else "bold red")
    )
    metrics_table.add_row(
        "Decision:", decision_display,
        "Confidence:", Text(f"{confidence:.0%}", style="bold white")
    )
    
    layout["metrics"].update(Panel(metrics_table, title="Key Metrics", border_style="blue"))
    
    layout["summary"].update(
        Panel(
            Text(summary, style="white"),
            title="Executive Summary",
            border_style="magenta"
        )
    )
    
    steps_table = Table(show_header=True, box=box.SIMPLE_HEAVY, border_style="dim")
    steps_table.add_column("Step", style="dim", width=4)
    steps_table.add_column("Agent", style="cyan")
    steps_table.add_column("Status", width=10)
    steps_table.add_column("Duration", justify="right", style="dim")
    steps_table.add_column("Details", style="white")
    
    for step in steps:
        icon = render_step_icon(step["status"])
        status_text = f"{icon} {step['status']}"
        duration = f"{step.get('duration_ms', 0):.0f}ms" if step.get('duration_ms') else "—"
        details = step.get("details", "")[:40]
        steps_table.add_row(
            str(step["step_id"]),
            step["name"],
            status_text,
            duration,
            details
        )
    
    layout["steps"].update(Panel(steps_table, title="Pipeline Execution", border_style="green"))
    
    console.print(layout)
    
    footer_left = Text(f"Total: {metrics.get('total_duration_ms', 0):.0f}ms", style="dim")
    footer_right = Text(f"News: {metrics.get('news_fetched', 0)} articles | Source: {metrics.get('market_data_source', 'unknown')}", style="dim")
    console.print(Columns([footer_left, footer_right]))
    
    result_line = Panel(
        Text(f"→ Signal: {decision} ({confidence:.0%})", style="bold white"),
        border_style="cyan",
        box=box.HEAVY
    )
    console.print(result_line)