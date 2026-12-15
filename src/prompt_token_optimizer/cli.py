"""CLI 界面：命令行参数解析、Rich 视觉效果、文件 I/O"""
import sys
from pathlib import Path
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.live import Live
from rich.progress import Progress, SpinnerColumn, TextColumn
import time

from .core import PromptOptimizer, OptimizationResult
from .utils import OptimizerMode

app = typer.Typer(help="优化 Prompt 以减少 Token 使用和 API 成本")
console = Console()


def show_optimization_animation(result: OptimizationResult, animate: bool = True):
    """显示优化动画效果"""
    if not animate:
        return

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task(
            f"优化中... {result.original_tokens} → {result.optimized_tokens} tokens",
            total=50
        )

        for i in range(50):
            progress.update(task, advance=1)
            time.sleep(0.02)


def show_comparison_table(result: OptimizationResult):
    """显示对比表格"""
    table = Table(title="✨ 优化结果", show_header=True, header_style="bold magenta")
    table.add_column("指标", style="cyan", width=20)
    table.add_column("优化前", style="red", justify="right", width=15)
    table.add_column("优化后", style="green", justify="right", width=15)
    table.add_column("节省", style="yellow", justify="right", width=15)

    table.add_row(
        "Token 数量",
        str(result.original_tokens),
        str(result.optimized_tokens),
        f"{result.tokens_saved} ({result.reduction_percentage:.1f}%)"
    )

    table.add_row(
        "单次成本",
        f"${result.original_cost:.6f}",
        f"${result.optimized_cost:.6f}",
        f"${result.cost_saved:.6f}"
    )

    # 计算 1000 次请求的成本
    cost_1k_original = result.original_cost * 1000
    cost_1k_optimized = result.optimized_cost * 1000
    cost_1k_saved = cost_1k_original - cost_1k_optimized

    table.add_row(
        "1000 次请求",
        f"${cost_1k_original:.2f}",
        f"${cost_1k_optimized:.2f}",
        f"${cost_1k_saved:.2f}"
    )

    # 计算月度成本（假设 10k 请求）
    cost_month_original = result.original_cost * 10000
    cost_month_optimized = result.optimized_cost * 10000
    cost_month_saved = cost_month_original - cost_month_optimized

    table.add_row(
        "月度 (10k 请求)",
        f"${cost_month_original:.2f}",
        f"${cost_month_optimized:.2f}",
        f"${cost_month_saved:.2f}"
    )

    console.print(table)


def show_text_comparison(result: OptimizationResult):
    """显示文本对比"""
    console.print("\n[bold cyan]优化前:[/bold cyan]")
    console.print(Panel(result.original_text, border_style="red"))

    console.print("\n[bold green]优化后:[/bold green]")
    console.print(Panel(result.optimized_text, border_style="green"))


@app.command()
def optimize(
    input_file: Optional[Path] = typer.Option(
        None, "--input", "-i", help="输入文件路径（默认从 stdin 读取）"
    ),
    output_file: Optional[Path] = typer.Option(
        None, "--output", "-o", help="输出文件路径（默认输出到 stdout）"
    ),
    mode: str = typer.Option(
        "balanced", "--mode", "-m", help="优化模式: conservative, balanced, aggressive"
    ),
    provider: str = typer.Option(
        "openai", "--provider", "-p", help="API 提供商: openai, anthropic"
    ),
    model: str = typer.Option(
        "gpt-4", "--model", help="模型名称（用于 token 计数和成本计算）"
    ),
    show_diff: bool = typer.Option(
        True, "--diff/--no-diff", help="显示优化前后对比"
    ),
    animate: bool = typer.Option(
        True, "--animate/--no-animate", help="显示动画效果"
    ),
):
    """优化 Prompt 文本以减少 Token 使用"""
    try:
        # 读取输入
        if input_file:
            if not input_file.exists():
                console.print(f"[red]错误: 文件不存在: {input_file}[/red]")
                raise typer.Exit(1)
            text = input_file.read_text(encoding="utf-8")
        else:
            text = sys.stdin.read()

        if not text.strip():
            console.print("[yellow]警告: 输入文本为空[/yellow]")
            raise typer.Exit(0)

        # 解析模式
        try:
            optimizer_mode = OptimizerMode(mode.lower())
        except ValueError:
            console.print(f"[red]错误: 无效的优化模式: {mode}[/red]")
            console.print("可用模式: conservative, balanced, aggressive")
            raise typer.Exit(1)

        # 创建优化器
        optimizer = PromptOptimizer(mode=optimizer_mode)

        # 执行优化
        with console.status("[bold green]正在优化...", spinner="dots"):
            result = optimizer.optimize(text, provider=provider, model=model)

        # 显示动画
        show_optimization_animation(result, animate)

        # 显示结果
        console.print(f"\n[bold]模式:[/bold] {result.mode.value}")
        console.print(f"[bold]提供商:[/bold] {result.provider}")
        console.print(f"[bold]模型:[/bold] {result.model}\n")

        show_comparison_table(result)

        if show_diff:
            show_text_comparison(result)

        # 输出优化后的文本
        if output_file:
            output_file.write_text(result.optimized_text, encoding="utf-8")
            console.print(f"\n[green]✓ 已保存到: {output_file}[/green]")
        else:
            if show_diff:
                console.print("\n[bold cyan]优化后文本（用于复制）:[/bold cyan]")
            console.print(result.optimized_text)

        # 警告：过度优化
        if result.reduction_percentage > 60:
            console.print(
                "\n[yellow]⚠️  警告: 优化率超过 60%，请检查语义是否完整[/yellow]"
            )

    except KeyboardInterrupt:
        console.print("\n[yellow]已取消[/yellow]")
        raise typer.Exit(0)
    except typer.Exit:
        # typer.Exit 继承自 RuntimeError/Exception，必须原样向上抛，
        # 否则退出码会被宽泛的 except 改写成 1。
        raise
    except Exception as e:
        console.print(f"\n[red]错误: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def version():
    """显示版本信息"""
    from . import __version__
    console.print(f"prompt-token-optimizer v{__version__}")


if __name__ == "__main__":
    app()
