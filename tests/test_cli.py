from pathlib import Path

from typer.testing import CliRunner

from pylzsg.cli import app

runner = CliRunner()


def test_help_shows_legacy_commands() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "expFileList" in result.output
    assert "iniDup" in result.output
    assert "gen-project-py" in result.output
    assert "temp" in result.output


def test_version_option() -> None:
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert result.output.strip()


def test_temp_command() -> None:
    result = runner.invoke(app, ["temp"])

    assert result.exit_code == 0
    assert "temporary command" in result.output


def test_exp_file_list_exports_items(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "a.txt").write_text("a", encoding="utf-8")
    (source / "b.txt").write_text("b", encoding="utf-8")

    output = tmp_path / "out"
    result = runner.invoke(app, ["expFileList", str(source), str(output), "files.txt"])

    assert result.exit_code == 0
    exported = (output / "files.txt").read_text(encoding="utf-8").splitlines()
    assert set(exported) == {"a.txt", "b.txt"}


def test_ini_dup_reads_ini_tree(tmp_path: Path) -> None:
    ini_dir = tmp_path / "cfg"
    ini_dir.mkdir()
    (ini_dir / "app.ini").write_text("[demo]\nkey = value\n", encoding="utf-8")

    result = runner.invoke(app, ["iniDup", str(ini_dir), "--sections", "--keys"])

    assert result.exit_code == 0
    assert "Sections in" in result.output
    assert "demo" in result.output
    assert "key" in result.output


def test_gen_project_py_generates_python_module(tmp_path: Path) -> None:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[project]
name = "demo"
version = "1.2.3"
description = "Sample project"
requires-python = ">=3.12"
authors = [{name = "Alice", email = "alice@example.com"}]
""".strip()
        + "\n",
        encoding="utf-8",
    )
    destination = tmp_path / "generated" / "project.py"

    result = runner.invoke(app, ["gen-project-py", str(pyproject), str(destination)])

    assert result.exit_code == 0
    generated = destination.read_text(encoding="utf-8")
    assert "name = 'demo'" in generated or 'name = "demo"' in generated
    assert "version = '1.2.3'" in generated or 'version = "1.2.3"' in generated
    assert "Alice" in generated

