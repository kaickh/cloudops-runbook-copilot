import typer

from app.graph import build_graph
from app.state import IncidentState

app = typer.Typer(add_completion=False, no_args_is_help=True)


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
    result = build_graph().invoke(state)
    if not result.get("response_streamed"):
        typer.echo(result.get("final_response", "(no response)"))


if __name__ == "__main__":
    app()
