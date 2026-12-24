"""Tests for Flask CLI operational management commands."""

from cli.management import register_cli_commands


def test_cli_management_commands(app, tmp_path):
    register_cli_commands(app)
    runner = app.test_cli_runner()

    res_seed = runner.invoke(args=["seed-catalog"])
    assert res_seed.exit_code == 0
    assert "Catalog ready:" in res_seed.output

    res_audit = runner.invoke(args=["quality-audit", "--users", "2", "--k", "5"])
    assert res_audit.exit_code == 0
    assert "Coverage=" in res_audit.output

    out_file = tmp_path / "out.json"
    res_export = runner.invoke(args=["export-catalog", "--output", str(out_file)])
    assert res_export.exit_code == 0
    assert out_file.exists()

    res_clean = runner.invoke(args=["cleanup-sessions"])
    assert res_clean.exit_code == 0
