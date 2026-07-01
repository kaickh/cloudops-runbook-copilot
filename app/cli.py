import typer

from app.config import build_run_config
from app.guard import AI_DISCLAIMER
from app.research.runner import build_research_result, stream_research_events
from app.runner import build_triage_result, stream_triage_events
from app.state import IncidentState

app = typer.Typer(add_completion=False, no_args_is_help=True)


def _print_disclaimer() -> None:
    typer.secho(f"\nNote: {AI_DISCLAIMER}", fg=typer.colors.BRIGHT_BLACK, err=True)


@app.callback()
def main():
    """CloudOps Runbook Copilot CLI."""


@app.command()
def triage(
    incident: str = typer.Option(..., "--incident", help="Incident description"),
    service_hint: str = typer.Option(None, "--service-hint"),
    environment: str = typer.Option("unknown", "--environment"),
):
    state: IncidentState = {
        "incident_text": incident,
        "service_hint": service_hint,
        "environment": environment,
    }
    config = build_run_config(environment, service_hint)
    streamed = False
    for kind, data in stream_triage_events(state, config):
        if kind == "token":
            typer.echo(data, nl=False)
            streamed = True
        elif kind == "final" and not streamed:
            typer.echo(build_triage_result(data)["final_response"])
    typer.echo("")
    _print_disclaimer()


@app.command()
def research(
    question: str = typer.Option(..., "--question", help="Research question"),
    incident_context: str = typer.Option(None, "--incident-context"),
):
    """Run the deep-research agent (Tavily web search) and stream a briefing."""
    config = build_run_config("research", None, mode="deep-research")
    streamed = False
    for kind, data in stream_research_events(question, incident_context, config=config):
        if kind == "trace":
            typer.secho(f"\n[{data.get('stage')}] {data}", fg=typer.colors.CYAN, err=True)
        elif kind == "token":
            typer.echo(data, nl=False)
            streamed = True
        elif kind == "final" and not streamed:
            typer.echo(build_research_result(data)["report"])
    typer.echo("")
    _print_disclaimer()


if __name__ == "__main__":
    app()
