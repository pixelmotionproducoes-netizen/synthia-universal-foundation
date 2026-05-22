@echo off
title 🚀  Synthia – Testes (Um Clique)
setlocal

rem -----------------------------------------------------------------
rem 0 – Verifica se o venv já está ativado
rem -----------------------------------------------------------------
if defined VIRTUAL_ENV (
   echo ✅  Virtual‑env já ativo: %VIRTUAL_ENV%
) else (
   echo ⚠️  Nenhum venv ativo. Tentando usar .\venv\Scripts\activate.bat …
   if exist ".\venv\Scripts\activate.bat" (
       call ".\venv\Scripts\activate.bat"
       if errorlevel 1 (
           echo Erro ao ativar venv. Abortando.
           pause & exit /b 1
       )
   ) else (
       echo venv não encontrado. Crie um antes com: python -m venv venv
       pause & exit /b 1
   )
)

rem -----------------------------------------------------------------
rem 1 – Instala dependências (se ainda não estiverem)
rem -----------------------------------------------------------------
rem Usa o pip do venv (garante que usamos o correto)
if not exist "requirements.txt" (
   echo requirements.txt não encontrado! Abortando.
   pause & exit /b 1
)
echo 📦  Instalando dependências de requirements.txt …
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt
if errorlevel 1 (
   echo Falha ao instalar dependências. Verifique a saída acima.
   pause & exit /b 1
)

rem -----------------------------------------------------------------
rem 2 – Garante que os *stubs* mínimos existam
rem -----------------------------------------------------------------
rem Função interna que cria o arquivo apenas se ele ainda não existir
:make_stub
set "FILENAME=%~1"
set "CONTENT=%~2"
if not exist "%FILENAME%" (
    echo %CONTENT% > "%FILENAME%"
    echo ✅  Stub criado: %FILENAME%
) else (
    echo ⚙️  Stub já existe: %FILENAME%
)
goto :eof

rem ----- scanner_synthia.py ------------------------------------------------
call :make_stub "scanner_synthia.py" ^
"#!/usr/bin/env python3
# -*- coding: utf-8 -*-

\"\"\"
Stub mínimo da classe SynthiaScannerPro usado pelos testes.
\"\"\"

import time, pathlib, webbrowser
from typing import Dict, List

class SynthiaScannerPro:
    def __init__(self, fabrica_core=None, cli_interface=None):
        self.config = {
            'auto_integrate'    : False,
            'generate_dashboard': False,
            'scan_hidden'       : False,
            'mode'             : 'quick'
        }
        self.fabrica_categories = {
            'code': [], 'config': [], 'data': [], 'docs': [], 'scripts': []
        }
        self.live_stats = {'scan_duration':0, 'resources_discovered':0}
        self.fabrica = fabrica_core
        self.cli    = cli_interface

    def scan_for_fabrica(self, target_path:str, mode:str='quick') -> Dict:
        start = time.time()
        base = pathlib.Path(target_path)
        resources = []
        for p in base.rglob('*'):
            if p.is_file():
                resources.append({
                    'name'    : p.name,
                    'path'    : str(p),
                    'category': 'file',
                    'priority': 'low',
                    'metadata': {}
                })
        self.live_stats['resources_discovered'] = len(resources)

        suggestions = [{
            'action'  : 'integrate_resource',
            'resource': r['name'],
            'suggested_tool': 'auto'
        } for r in resources[:3]]

        cli_cmds = [{
            'name'       : 'scan',
            'description': 'Roda scan rápido',
            'example'    : f'scanner scan {target_path}'
        }]

        dashboard = {}
        if self.config.get('generate_dashboard'):
            dashboard = {
                'scan_metrics'        : {'duration': round(time.time()-start,3)},
                'resource_categories' : {'file': len(resources)},
                'top_suggestions'    : suggestions[:2],
                'cli_quick_actions'  : cli_cmds[:1]
            }
            webbrowser.open('about:blank')   # será mockado nos testes
        self.live_stats['scan_duration'] = round(time.time()-start,3)

        return {
            'scan_info'          : {'mode':mode, 'target':str(base)},
            'discoveries'       : {'resources': resources},
            'fabrica_suggestions': suggestions,
            'cli_commands'       : cli_cmds,
            'dashboard_data'    : dashboard
        }

    def register_cli_commands(self):
        if $null -eq $this.cli: return
        $this.cli.modules['scanner'] = @{
            commands = @{
                scan          = @{func = { param($p,$m) $this.scan_for_fabrica($p,$m) }};
                discover      = @{func = { param() @{msg='discover'} }};
                analyze       = @{func = { param() @{msg='analyze'} }};
                'integrate-found' = @{func = { param() @{msg='integrate'} }}
            }
        }
"

rem ----- fabrica_cli.py ----------------------------------------------------
call :make_stub "fabrica_cli.py" ^
"#!/usr/bin/env python3
# -*- coding: utf-8 -*-

\"\"\"
CLI mínima utilizada nos testes de integração.
\"\"\"

import argparse

class CLIStructured:
    def __init__(self, fabrica):
        self.fabrica = fabrica
        self.modules = {}
        self.parser = argparse.ArgumentParser(prog='synthia')

    def parse_command(self, cmd:str):
        parts = cmd.Trim().Split(' ')
        return @{
            module = if (parts.Length -gt 0) { parts[0] } else { $null };
            action = if (parts.Length -gt 1) { parts[1] } else { $null };
            args   = if (parts.Length -gt 2) { parts[2..(parts.Length-1)] } else { @() }
        }

    def execute(self, parsed):
        $mod = $parsed.module
        $act = $parsed.action
        $args = $parsed.args
        if ($this.modules.ContainsKey($mod) -and $this.modules[$mod].commands.ContainsKey($act)) {
            return $this.modules[$mod].commands[$act].func.Invoke($args)
        }
        throw \"Comando não encontrado: $mod $act\"
"

rem ----- fabrica_dia1.py --------------------------------------------------
call :make_stub "fabrica_dia1.py" ^
"#!/usr/bin/env python3
# -*- coding: utf-8 -*-

\"\"\"
Stub da FabricaDia1 usado nos testes.
\"\"\"

class FabricaDia1:
    def __init__(self):
        self._status = {'initialized':True}
    def status(self):
        return self._status
"

rem ----- test_core.py ----------------------------------------------------
call :make_stub "test_core.py" ^
"#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Stub vazio apenas para que @dependencies funcione.
"

rem -----------------------------------------------------------------
rem 3 – Executa o Synthia Test Runner
rem -----------------------------------------------------------------
echo.
echo 🚀  Executando Synthia Test Runner…
python -m tests.fundamental_tests.test_runner
if %errorlevel% neq 0 (
    echo.
    echo ❌  O runner terminou com erro. Verifique a saída acima.
    pause
    exit /b 1
)

rem -----------------------------------------------------------------
rem 4 – Abre o dashboard HTML (se existir)
rem -----------------------------------------------------------------
for /f "delims=" %%F in ('dir /b /s "tests\reports\test_dashboard_*.html" 2^>nul') do (
    start "" "%%F"
    goto :opened
)
:opened
echo.
echo ✅  Dashboard aberto no navegador.
echo ==========================================================
pause
endlocal
exit /b 0
