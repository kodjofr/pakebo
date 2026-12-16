import typer

app = typer.Typer(
    name="pakebo",
    help="Build, deploy, and manage modern data platforms.",
    no_args_is_help=True,
)


@app.callback()
def main() -> None:
    """
    PAKEBO — Framework for modern data platforms.
    """
    pass


@app.command()
def version() -> None:
    """Display PAKEBO version."""
    typer.echo("PAKEBO v0.1.0-dev")


if __name__ == "__main__":
    app()
