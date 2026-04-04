"""Typer CLI for the pylzsg command."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import typer

from pylizlib.core.app.configini import CfgPath  # type: ignore[import-untyped]
from pylizlib.core.app.pytoml import PyProjectToml  # type: ignore[import-untyped]
from pylizlib.core.os.path import PathMatcher  # type: ignore[import-untyped]

app = typer.Typer(
    name="pylzsg",
    help="Legacy pylizlib utility commands, repackaged as the pylzsg CLI.",
    add_completion=False,
)


def _get_version() -> str:
    try:
        return version("pylzsg")
    except PackageNotFoundError:
        return "0.1.0"


@app.callback(invoke_without_command=True)
def main_callback(
    ctx: typer.Context,
    version_flag: bool = typer.Option(
        False,
        "--version",
        help="Show the installed pylzsg version and exit.",
        is_eager=True,
    ),
) -> None:
    """Provide top-level CLI options."""

    if version_flag:
        typer.echo(_get_version())
        raise typer.Exit()

    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())
        raise typer.Exit()


@app.command("expFileList")
def exp_file_list(
    input: Path = typer.Argument(..., help="Input path to scan"),
    output: Path = typer.Argument(..., help="Output path where to save the file"),
    file_name: str = typer.Argument(..., help="Name of the file to save"),
    recursive: bool = typer.Option(False, "--recursive", help="Enable recursive scan"),
) -> None:
    """Export the scanned path contents to a text file."""

    matcher = PathMatcher()
    matcher.load_path(input, recursive)
    output.mkdir(parents=True, exist_ok=True)
    matcher.export_file_list(output, file_name)


@app.command("iniDup")
def ini_dup(
    input: Path = typer.Argument(..., help="Input path to scan"),
    sections: bool = typer.Option(
        False, "--sections", help="Enable search for duplicate sections"
    ),
    keys: bool = typer.Option(False, "--keys", help="Enable search for duplicate keys"),
) -> None:
    """Inspect INI files under a directory and print sections and keys."""

    cfg = CfgPath(input)
    cfg.check_duplicates(keys, sections)


@app.command("gen-project-py")
def gen_project_py(
    pyproject_path: Path = typer.Argument(..., help="Path to the pyproject.toml file"),
    py_file: Path = typer.Argument(..., help="Path to the Python file to update"),
) -> None:
    """Generate a Python module from a pyproject.toml file."""

    try:
        toml = PyProjectToml(pyproject_path)
        toml.gen_project_py(py_file)
    except Exception as exc:  # pragma: no cover - exercised through CLI behavior
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc


@app.command("temp")
def temp() -> None:
    """Temporary placeholder command preserved from the legacy CLI."""

    typer.echo("This is a temporary command.")


def main() -> None:
    """Entrypoint used by the installed console script."""

    app()


if __name__ == "__main__":
    main()
