#!/usr/bin/env python3
"""
SYNTHIA DNA IA - Interface de Linha de Comando
"""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from foundation.synthia_ai import SynthiaAIFoundation
from tests.test_companion import SynthiaCompanionTests, run_all_tests

console = Console()


@click.group()
def cli():
    """Synthia DNA IA - Fundação com IA desde o nascimento"""
    pass


@cli.command()
@click.option('--path', default='.', help='Caminho para análise')
@click.option('--foundation', default='SYNTHIA_FOUNDATION', help='Pasta da fundação')
def analyze(path, foundation):
    """Executa análise inteligente com IA"""
    
    console.print(Panel.fit(
        "[bold cyan]SYNTHIA DNA COM IA[/bold cyan]\n"
        "[dim]Análise inteligente com machine learning hereditário[/dim]",
        border_style="cyan"
    ))
    
    target_path = Path(path)
    foundation_path = Path(foundation)
    
    if not target_path.exists():
        console.print(f"[red]❌ Caminho não existe: {target_path}[/red]")
        return
    
    # Inicializar com progresso
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        
        task1 = progress.add_task("[cyan]Inicializando fundação...", total=None)
        foundation = SynthiaAIFoundation(foundation_path)
        progress.update(task1, completed=1)
        
        task2 = progress.add_task("[cyan]Analisando com IA...", total=None)
        results = foundation.intelligent_analysis(target_path)
        progress.update(task2, completed=1)
    
    # Mostrar resultados bonitos
    show_results(results)


@cli.command()
def test():
    """Executa testes paternos completos"""
    success = run_all_tests()
    
    if success:
        console.print("\n[green]✅ Todos os testes paternos passaram![/green]")
        console.print("[bold]🎉 Synthia DNA IA está pronto para produção![/bold]")
    else:
        console.print("\n[red]❌ Alguns testes falharam. Verifique acima.[/red]")


@cli.command()
@click.option('--type', default='full', help='Tipo de fundação: basic, full, custom')
@click.option('--path', default='SYNTHIA_FOUNDATION', help='Caminho da fundação')
def init(type, path):
    """Inicializa uma nova fundação Synthia"""
    
    foundation_path = Path(path)
    
    console.print(Panel.fit(
        f"[bold green]Inicializando Fundação Synthia {type.upper()}[/bold green]\n"
        f"[dim]Local: {foundation_path}[/dim]",
        border_style="green"
    ))
    
    foundation = SynthiaAIFoundation(foundation_path)
    
    console.print(f"\n[green]✅ Fundação criada em: {foundation_path}[/green]")
    
    # Mostrar estrutura
    table = Table(title="Estrutura da Fundação")
    table.add_column("Diretório", style="cyan")
    table.add_column("Descrição", style="dim")
    
    for item in foundation_path.rglob("*"):
        if item.is_dir():
            rel_path = item.relative_to(foundation_path)
            table.add_row(str(rel_path), "Diretório do sistema")
        elif item.suffix == '.json':
            rel_path = item.relative_to(foundation_path)
            table.add_row(str(rel_path), "Configuração IA")
    
    console.print(table)


def show_results(results):
    """Mostra resultados de forma bonita"""
    
    console.print("\n" + "=" * 70)
    console.print("[bold cyan]📊 RESULTADOS DA ANÁLISE COM IA[/bold cyan]")
    console.print("=" * 70)
    
    synthesis = results["phases"].get("ai_synthesis", {})
    
    # Painel de insights
    insights = synthesis.get("key_insights", [])
    if insights:
        console.print(Panel.fit(
            "\n".join(f"• {insight}" for insight in insights[:5]),
            title="🔍 Insights Principais",
            border_style="blue"
        ))
    
    # Métricas
    risk_assessment = synthesis.get("risk_assessment", {})
    opportunities = synthesis.get("opportunity_analysis", {})
    
    metrics_table = Table(title="📈 Métricas da Análise")
    metrics_table.add_column("Métrica", style="cyan")
    metrics_table.add_column("Valor", style="bold")
    metrics_table.add_column("Status", justify="right")
    
    risk = risk_assessment.get("overall_risk", 0)
    risk_status = "[green]BAIXO[/green]" if risk < 0.3 else "[yellow]MÉDIO[/yellow]" if risk < 0.7 else "[red]ALTO[/red]"
    metrics_table.add_row("Risco", f"{risk:.1%}", risk_status)
    
    health = risk_assessment.get("health_score", 0)
    health_status = "[green]SAUDÁVEL[/green]" if health > 0.7 else "[yellow]REGULAR[/yellow]" if health > 0.4 else "[red]CRÍTICO[/red]"
    metrics_table.add_row("Saúde", f"{health:.1%}", health_status)
    
    discoveries = opportunities.get("discovery_count", 0)
    metrics_table.add_row("Descobertas", str(discoveries), "[cyan]OPORTUNIDADES[/cyan]" if discoveries > 0 else "[dim]NENHUMA[/dim]")
    
    evolution = synthesis.get("evolution_potential", 0)
    evolution_status = "[green]ALTO[/green]" if evolution > 0.6 else "[yellow]MÉDIO[/yellow]" if evolution > 0.3 else "[dim]BAIXO[/dim]"
    metrics_table.add_row("Potencial Evolutivo", f"{evolution:.1%}", evolution_status)
    
    console.print(metrics_table)
    
    # Recomendações
    recommendations = results["phases"].get("evolutionary_recommendations", [])
    if recommendations:
        console.print(Panel.fit(
            "\n\n".join(
                f"[bold]{rec['type']}[/bold] ([{rec['priority'].lower()}]{rec['priority']}[/])\n"
                f"{rec['action']}\n"
                f"[dim]Confiança IA: {rec['confidence']:.1%}[/dim]"
                for rec in recommendations[:3]
            ),
            title="🚀 Recomendações Evolutivas",
            border_style="yellow"
        ))


if __name__ == "__main__":
    cli()