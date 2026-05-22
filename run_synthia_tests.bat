@echo off
title 🎯  Synthia – Testes (Um Clique)

:: ------------------------------
:: 1 – Verifica se o PowerShell está disponível
:: ------------------------------
where powershell >nul 2>&1
if errorlevel 1 (
    echo Erro: PowerShell não encontrado no PATH.
    pause
    exit /b 1
)

:: ------------------------------
:: 2 – Executa o script PowerShell que faz todo o resto
:: ------------------------------
powershell -NoProfile -ExecutionPolicy Bypass -File "_setup_synthia.ps1"
if errorlevel 1 (
    echo -------------------------------------------------
    echo ❌  Algum passo falhou. Veja a mensagem acima.
    echo -------------------------------------------------
    pause
    exit /b 1
)

:: ------------------------------
:: 3 – Tudo OK – abre o dashboard HTML gerado
:: ------------------------------
for /f "delims=" %%F in ('dir /b /s "tests\reports\test_dashboard_*.html" 2^>nul') do (
    start "" "%%F"
    goto :opened
)
:opened
echo -------------------------------------------------
echo ✅  Testes concluídos! Dashboard aberto no navegador.
echo -------------------------------------------------
pause
exit /b 0
