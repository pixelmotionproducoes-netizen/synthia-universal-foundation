# teste_completo_pasta_baguncada.py - VERSÃO OTIMIZADA
import subprocess
import json
import shutil
from pathlib import Path
import sys

def executar_teste_completo(caminho_pasta: str):
    """Executa bateria completa de testes"""
    
    # CAMINHO FIXO DO SCANNER (já sabemos onde está!)
    caminho_scanner = Path("tools/scanners/scanner_omnibus.py").resolve()
    
    if not caminho_scanner.exists():
        print(f"❌ ERRO CRÍTICO: Scanner não encontrado em {caminho_scanner}")
        print("   Verifique se o arquivo existe ou ajuste o caminho abaixo:")
        print("   Line 13: caminho_scanner = Path(\"tools/scanners/scanner_omnibus.py\").resolve()")
        return []
    
    print(f"📍 Scanner localizado: {caminho_scanner}")
    
    # Testes a executar
    testes = [
        {
            "nome": "📊 Volume Básico", 
            "comando": ["python", str(caminho_scanner), caminho_pasta, "--quick"],
            "descricao": "Análise rápida da estrutura básica"
        },
        {
            "nome": "🔍 Análise Completa", 
            "comando": ["python", str(caminho_scanner), caminho_pasta, "--format", "json"],
            "descricao": "Scan detalhado com saída JSON"
        },
        {
            "nome": "⚠️ Detecção Anomalias", 
            "comando": ["python", str(caminho_scanner), caminho_pasta, "--scan-hidden"],
            "descricao": "Inclui arquivos/diretórios ocultos"
        },
        {
            "nome": "🌐 Relatório HTML", 
            "comando": ["python", str(caminho_scanner), caminho_pasta, "--format", "html"],
            "descricao": "Gera dashboard visual interativo"
        },
    ]
    
    resultados = []
    pasta_scanner = caminho_scanner.parent
    
    for i, teste in enumerate(testes, 1):
        print(f"\n{'='*60}")
        print(f"🚀 TESTE {i}/4: {teste['nome']}")
        print(f"   {teste['descricao']}")
        print(f"   Comando: {' '.join(teste['comando'][1:])}")
        print(f"{'='*60}")
        
        try:
            # Executa o scanner
            resultado = subprocess.run(
                teste['comando'],
                capture_output=True,
                text=True,
                timeout=180,  # 3 minutos por teste
                cwd=pasta_scanner  # IMPORTANTE: executa no diretório do scanner
            )
            
            # Analisa resultado
            if resultado.returncode == 0:
                print(f"✅ {teste['nome'].split()[1]} - SUCESSO!")
                
                # Processa saída específica
                if "--format json" in " ".join(teste['comando']):
                    try:
                        # Procura o JSON mais recente
                        json_files = list(pasta_scanner.glob('synthia_scan_*.json'))
                        if json_files:
                            arquivo_json = max(json_files, key=lambda x: x.stat().st_mtime)
                            print(f"   📄 JSON: {arquivo_json.name}")
                            
                            with open(arquivo_json, 'r', encoding='utf-8') as f:
                                dados = json.load(f)
                                
                                # Move o JSON para pasta de resultados
                                pasta_resultados = Path("test_results")
                                pasta_resultados.mkdir(exist_ok=True)
                                novo_caminho = pasta_resultados / arquivo_json.name
                                shutil.move(arquivo_json, novo_caminho)
                                
                                resultados.append({
                                    'teste': teste['nome'],
                                    'status': 'sucesso',
                                    'arquivo': str(novo_caminho),
                                    'dados': dados.get('summary', {}).get('key_findings', {})
                                })
                    except Exception as e:
                        print(f"   ⚠️  Aviso JSON: {e}")
                        
            else:
                print(f"❌ {teste['nome'].split()[1]} - FALHA")
                if resultado.stderr:
                    # Mostra apenas erros relevantes
                    linhas_erro = [l for l in resultado.stderr.strip().split('\n') 
                                  if l and 'warning' not in l.lower()]
                    if linhas_erro:
                        print(f"   Erro: {linhas_erro[0][:100]}")
                
        except subprocess.TimeoutExpired:
            print(f"⏱️  {teste['nome'].split()[1]} - TIMEOUT (3 minutos)")
        except Exception as e:
            print(f"💥 {teste['nome'].split()[1]} - ERRO INESPERADO: {e}")
    
    return resultados

def gerar_relatorio_consolidado(resultados: list):
    """Gera relatório consolidado"""
    
    relatorio_path = Path("test_results/relatorio_consolidado.md")
    relatorio_path.parent.mkdir(exist_ok=True)
    
    with open(relatorio_path, 'w', encoding='utf-8') as f:
        f.write("# 📊 RELATÓRIO DE TESTES - SYNTHIA SCANNER\n\n")
        f.write(f"**Gerado em:** {Path.cwd()}\\n")
        f.write(f"**Scanner usado:** tools\\scanners\\scanner_omnibus.py\\n\\n")
        
        if not resultados:
            f.write("## ❌ NENHUM TESTE COMPLETADO COM SUCESSO\n\n")
            f.write("### Possíveis causas:\n")
            f.write("1. Permissões insuficientes para acessar arquivos\n")
            f.write("2. Scanner com erros de execução\n")
            f.write("3. Timeout em operações longas\n\n")
            f.write("### Solução:\n")
            f.write("Execute manualmente: `python tools/scanners/scanner_omnibus.py . --quick`\\n")
            return
        
        f.write("## ✅ TESTES BEM-SUCEDIDOS\n\n")
        
        for resultado in resultados:
            dados = resultado.get('dados', {})
            
            f.write(f"### {resultado['teste']}\\n")
            f.write(f"- **Status:** ✅ Sucesso\\n")
            f.write(f"- **Arquivos analisados:** {dados.get('total_files', 0):,}\\n")
            f.write(f"- **Tamanho total:** {dados.get('total_size_mb', 0):.2f} MB\\n")
            f.write(f"- **Score organização:** {dados.get('organization_score', 0)}/100\\n")
            
            # Avaliação baseada no score
            score = dados.get('organization_score', 0)
            if score >= 80:
                avaliacao = "EXCELENTE"
            elif score >= 60:
                avaliacao = "REGULAR"
            else:
                avaliacao = "PRECISA MELHORAR"
            
            f.write(f"- **Avaliação:** {avaliacao}\\n")
            f.write(f"- **Anomalias:** {dados.get('anomalies_found', 0)}\\n")
            f.write(f"- **Tipo projeto:** {dados.get('project_type', 'unknown')}\\n")
            f.write(f"- **Arquivo resultado:** `{resultado.get('arquivo', '')}`\\n\\n")
        
        f.write("## 📈 RECOMENDAÇÕES\n\\n")
        
        # Recomendações baseadas nos resultados
        if resultados:
            primeiro_resultado = resultados[0].get('dados', {})
            score = primeiro_resultado.get('organization_score', 0)
            
            if score < 60:
                f.write("### 🚨 PRIORIDADE ALTA\\n")
                f.write("- Reestruturar organização de arquivos\\n")
                f.write("- Corrigir nomenclatura problemática\\n")
                f.write("- Remover arquivos duplicados\\n\\n")
            
            if primeiro_resultado.get('anomalies_found', 0) > 0:
                f.write("### ⚠️  PRIORIDADE MÉDIA\\n")
                f.write("- Investigar anomalias de segurança\\n")
                f.write("- Verificar arquivos muito grandes\\n")
                f.write("- Analisar diretórios vazios\\n\\n")
            
            f.write("### 💡 PRIORIDADE BAIXA\\n")
            f.write("- Otimizar estrutura de pastas\\n")
            f.write("- Adicionar documentação (README)\\n")
            f.write("- Criar .gitignore adequado\\n\\n")
        
        f.write("## 🔄 PRÓXIMOS PASSOS\\n\\n")
        f.write("1. **Revise os arquivos JSON completos** em `test_results/`\\n")
        f.write("2. **Execute análise manual** para ver detalhes: `python tools/scanners/scanner_omnibus.py . --verbose`\\n")
        f.write("3. **Gere dashboard visual**: `python tools/scanners/scanner_omnibus.py . --format html`\\n")
        f.write("4. **Consulte as recomendações** específicas nos relatórios\\n")
    
    print(f"\\n📄 Relatório gerado: {relatorio_path}")
    return relatorio_path

# Função principal simplificada
if __name__ == "__main__":
    print("🔧 CONFIGURAÇÃO DO TESTE")
    print("=" * 50)
    
    # Verifica se o scanner existe
    scanner_path = Path("tools/scanners/scanner_omnibus.py")
    if not scanner_path.exists():
        print(f"❌ ERRO: Scanner não encontrado em {scanner_path.resolve()}")
        print("\\n📁 ESTRUTURA ATUAL DO PROJETO:")
        for item in Path(".").glob("*"):
            if item.is_dir():
                print(f"  📂 {item.name}/")
            else:
                print(f"  📄 {item.name}")
        sys.exit(1)
    
    print(f"✅ Scanner encontrado: {scanner_path}")
    
    # Obtém pasta para análise
    pasta_padrao = str(Path.cwd())
    entrada = input(f"\\n📁 Pasta para análise [Enter para '{pasta_padrao}']: ").strip()
    
    caminho_pasta = entrada if entrada else pasta_padrao
    caminho_obj = Path(caminho_pasta)
    
    if not caminho_obj.exists():
        print(f"❌ Pasta não encontrada: {caminho_pasta}")
        sys.exit(1)
    
    print(f"🎯 Analisando: {caminho_obj.resolve()}")
    print("=" * 50)
    
    # Executa testes
    resultados = executar_teste_completo(str(caminho_obj))
    
    # Gera relatório
    if resultados:
        relatorio = gerar_relatorio_consolidado(resultados)
        print(f"\\n✅ TESTES CONCLUÍDOS - {len(resultados)}/4 bem-sucedidos")
        print(f"📁 Resultados salvos em: {relatorio.parent}")
    else:
        print("\\n❌ NENHUM TESTE COMPLETADO COM SUCESSO")
        print("💡 Execute manualmente para diagnosticar:")
        print(f"   python {scanner_path} . --quick")
    
    print("\\nPressione Enter para sair...")
    input()