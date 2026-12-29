"""Phase 0 diagnostic CLI for inspecting providers and testing the LLM Gateway."""

from __future__ import annotations

import argparse
import asyncio
import sys

from pydantic import BaseModel, Field
from rich.console import Console
from rich.table import Table

from ai_factory.config import load_settings
from ai_factory.llm import ChatMessage, LLMGateway, ModelAlias
from ai_factory.logging_config import configure_logging

console = Console()


class SmokeTestSpec(BaseModel):
    """Minimal structured output schema used to verify Phase 0 JSON extraction."""

    project_name: str = Field(description="Short snake_case project name")
    language: str = Field(description="Primary programming language")
    endpoints: list[str] = Field(min_length=1, description="List of HTTP endpoints")


async def _cmd_status(gateway: LLMGateway) -> int:
    statuses = await gateway.provider_statuses()
    table = Table(title="AI-AGENT-SYSTEM — LLM Provider Status")
    table.add_column("Provider", style="cyan", no_wrap=True)
    table.add_column("Configured", style="bold")
    table.add_column("Reachable")
    table.add_column("Models")
    table.add_column("Notes")

    for st in statuses:
        cfg = "[green]YES[/green]" if st.configured else "[yellow]NO[/yellow]"
        if st.reachable is True:
            reach = "[green]ONLINE[/green]"
        elif st.reachable is False:
            reach = "[red]OFFLINE[/red]"
        else:
            reach = "[dim]cloud[/dim]"
        table.add_row(st.provider, cfg, reach, ", ".join(st.models), st.notes)

    console.print(table)
    console.print(f"[bold]Active LLM_MODE:[/bold] {gateway.settings.llm_mode.value}")
    return 0


async def _cmd_smoke(gateway: LLMGateway, alias: ModelAlias, structured: bool) -> int:
    messages = [
        ChatMessage(
            role="user",
            content=(
                "Propose a tiny FastAPI Todo API with project_name, language, "
                "and 2 REST endpoints."
            ),
        )
    ]
    console.print(f"Running smoke test on alias=[cyan]{alias.value}[/cyan] structured={structured}")
    resp = await gateway.complete(
        messages,
        alias=alias,
        response_model=SmokeTestSpec if structured else None,
        max_tokens=256,
    )
    console.print(f"[green]Success![/green] provider={resp.provider} model={resp.model}")
    actual_tokens = (
        str(resp.usage.total_tokens) if resp.usage.total_tokens is not None else "n/a"
    )
    console.print(
        f"latency={resp.latency_ms}ms usage_source={resp.usage.usage_source} "
        f"actual_tokens={actual_tokens} estimated_tokens={resp.usage.estimated_total_tokens} "
        f"fallback_used={resp.fallback_used} retry_count={resp.retry_count} "
        f"structured_retries={resp.structured_retries}"
    )
    if resp.parsed is not None:
        console.print(resp.parsed.model_dump())
    else:
        console.print(resp.content)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ai-factory-llm", description="Phase 0 LLM Gateway CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status", help="Inspect configured providers and Ollama health")

    smoke = sub.add_parser("smoke", help="Run a live completion smoke test")
    smoke.add_argument(
        "--alias",
        type=str,
        default=ModelAlias.LOCAL.value,
        choices=[a.value for a in ModelAlias],
    )
    smoke.add_argument("--structured", action="store_true", help="Validate Pydantic JSON output")

    args = parser.parse_args(argv)
    settings = load_settings()
    configure_logging(settings.log_level, settings.secret_values())
    gateway = LLMGateway(settings)

    if args.command == "status":
        return asyncio.run(_cmd_status(gateway))
    if args.command == "smoke":
        return asyncio.run(_cmd_smoke(gateway, ModelAlias(args.alias), args.structured))
    return 1


if __name__ == "__main__":
    sys.exit(main())
