"""测试 CLI 功能"""
import pytest
from typer.testing import CliRunner
from prompt_token_optimizer.cli import app

runner = CliRunner()


def test_cli_version():
    """测试版本命令"""
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "prompt-token-optimizer" in result.stdout


def test_cli_help():
    """测试帮助命令"""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "优化 Prompt" in result.stdout


def test_cli_optimize_stdin(tmp_path):
    """测试从 stdin 优化"""
    input_text = "Please help me to understand this concept"
    result = runner.invoke(app, ["optimize", "--no-animate"], input=input_text)
    assert result.exit_code == 0


def test_cli_optimize_file(tmp_path):
    """测试从文件优化"""
    input_file = tmp_path / "input.txt"
    output_file = tmp_path / "output.txt"

    input_file.write_text("Please help me to understand this concept")

    result = runner.invoke(app, [
        "optimize",
        "-i", str(input_file),
        "-o", str(output_file),
        "--no-animate"
    ])

    assert result.exit_code == 0
    assert output_file.exists()
    assert len(output_file.read_text()) > 0


def test_cli_invalid_mode():
    """测试无效的优化模式"""
    result = runner.invoke(app, [
        "optimize",
        "-m", "invalid_mode"
    ], input="test")

    assert result.exit_code == 1
    assert "无效的优化模式" in result.stdout
    assert "错误: 1" not in result.stdout


def test_cli_empty_input():
    """测试空输入"""
    result = runner.invoke(app, ["optimize"], input="")
    assert result.exit_code == 0
    assert "警告" in result.stdout or "空" in result.stdout


def test_cli_different_modes(tmp_path):
    """测试不同优化模式"""
    input_text = "Please help me to understand this concept carefully"

    for mode in ["conservative", "balanced", "aggressive"]:
        result = runner.invoke(app, [
            "optimize",
            "-m", mode,
            "--no-animate",
            "--no-diff"
        ], input=input_text)

        assert result.exit_code == 0
