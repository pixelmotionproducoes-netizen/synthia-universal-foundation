#!/usr/bin/env python3
"""
synthia_cli – The single console entry point
"""
import click
from synthia_cli.commands import init, analyze, report, ui, teach

@click.group()
@click.version_option()
def cli():
    """
    Synthia Universal Foundation – CLI

    Use sub‑commands to initialise a project, run analysis, view reports, etc.
    """
    pass

# Register sub‑commands
cli.add_command(init.init)
cli.add_command(analyze.analyze)
cli.add_command(report.report)
cli.add_command(ui.ui)
cli.add_command(teach.teach)

if __name__ == "__main__":
    cli()
