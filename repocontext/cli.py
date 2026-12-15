from pathlib import Path
from typing import Optional
import typer
from rich.console import Console

app = typer.Typer(help="Pack your codebase into a token-optimized context for LLMs.")
console = Console()

@app.command()
def pack(
      path: Path = typer.Argument(Path("."), help="Path to repository root."),
      output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file path."),
):
      console.print(f"[bold green]Scanning and packing repository:[/bold green] {path.resolve()}")

if __name__ == "__main__":
      app()
