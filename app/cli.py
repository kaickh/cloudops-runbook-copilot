import typer

from app.config import build_run_config
from app.runner import build_triage_result, stream_triage_events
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
    config = build_run_config(environment, service_hint)
    streamed = False
    for kind, data in stream_triage_events(state, config):
        if kind == "token":
            typer.echo(data, nl=False)
            streamed = True
        elif kind == "final" and not streamed:
            typer.echo(build_triage_result(data)["final_response"])
    typer.echo("")


if __name__ == "__main__":
    app()
