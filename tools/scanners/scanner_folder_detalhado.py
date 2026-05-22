#!/usr/bin/env python3
"""
📁 Synthia Folder Scanner - Dedo Duro v1.0

Escaneia pastas e arquivos, mostra:
- O que existe
- Se funciona ou não (básico)
- Duplicados (por conteúdo e nome)
- Status básico

USO: python scanner.py /caminho/da/pasta
"""

import os
import sys
import hashlib
import mimetypes
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# ========== CONFIGURAÇÃO RÁPIDA ==========
IGNORE_DIRS = {".git", "__pycache__", "node_modules", "venv", ".idea", ".vscode"}
IGNORE_EXT = {".pyc", ".pyo", ".pyd", ".so", ".dll", ".exe", ".log", ".tmp"}


# ========== FUNÇÕES DE DETECÇÃO ==========
def detect_file_type(file_path):
    """Detecta tipo de arquivo de forma simples"""
    ext = os.path.splitext(file_path)[1].lower()

    type_map = {
        ".py": "Python Script",
        ".js": "JavaScript",
        ".ts": "TypeScript",
        ".java": "Java",
        ".cpp": "C++",
        ".c": "C",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".php": "PHP",
        ".html": "HTML",
        ".css": "CSS",
        ".json": "JSON",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".xml": "XML",
        ".md": "Markdown",
        ".txt": "Text",
        ".csv": "CSV",
        ".sql": "SQL",
        ".sh": "Shell Script",
        ".bat": "Batch",
        ".ps1": "PowerShell",
        ".dockerfile": "Dockerfile",
        ".yml": "YAML",
        ".toml": "TOML",
        ".ini": "INI Config",
        ".cfg": "Config",
        ".env": "Environment",
        ".lock": "Lock File",
    }

    return type_map.get(ext, "Unknown")


def get_file_hash(file_path, quick=True):
    """Calcula hash do arquivo (rápido ou completo)"""
    try:
        if quick:
            # Método rápido: pega só primeiros 4KB + tamanho + nome
            file_size = os.path.getsize(file_path)
            with open(file_path, "rb") as f:
                sample = f.read(4096)
            content = f"{file_size}:{file_path.name}:{sample}"
            return hashlib.md5(content.encode()).hexdigest()
        else:
            # Método completo: hash de todo conteúdo
            with open(file_path, "rb") as f:
                return hashlib.md5(f.read()).hexdigest()
    except:
        return "ERROR"


def check_if_works(file_path):
    """Verificação básica se arquivo 'funciona'"""
    try:
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".py":
            # Tenta compilar Python
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                source = f.read()
            compile(source, file_path, "exec")
            return "✅ PROVAVELMENTE OK"

        elif ext in [".json", ".yaml", ".yml"]:
            # Tenta abrir como JSON/YAML
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            if ext == ".json":
                import json

                json.loads(content)
            return "✅ PROVAVELMENTE OK"

        elif os.access(file_path, os.X_OK):
            return "✅ EXECUTÁVEL"

        else:
            # Arquivo pode ser lido?
            with open(file_path, "rb") as f:
                f.read(1)
            return "✅ LEGÍVEL"

    except SyntaxError as e:
        return f"❌ ERRO SINTAXE: {str(e)[:50]}"
    except Exception as e:
        return f"❌ ERRO: {type(e).__name__}"
    return "⚠️  NÃO VERIFICADO"


# ========== SCANNER PRINCIPAL ==========
class FolderScanner:
    def __init__(self, root_path):
        self.root = Path(root_path).resolve()
        self.files = []
        self.duplicates = defaultdict(list)
        self.stats = {
            "total_files": 0,
            "total_size": 0,
            "by_type": defaultdict(int),
            "working": 0,
            "broken": 0,
            "unknown": 0,
        }

    def scan(self):
        """Varredura completa da pasta"""
        print(f"\n🔍 ESCANEANDO: {self.root}")
        print("=" * 60)

        for root_dir, dirs, files in os.walk(self.root):
            # Remove diretórios ignorados
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

            for file_name in files:
                if any(file_name.endswith(ext) for ext in IGNORE_EXT):
                    continue

                file_path = Path(root_dir) / file_name
                rel_path = file_path.relative_to(self.root)

                try:
                    # Coleta informações básicas
                    size = file_path.stat().st_size
                    file_type = detect_file_type(file_path)
                    file_hash = get_file_hash(file_path)
                    status = check_if_works(file_path)
                    modified = datetime.fromtimestamp(
                        file_path.stat().st_mtime
                    ).strftime("%Y-%m-%d %H:%M")

                    # Armazena
                    file_info = {
                        "path": str(rel_path),
                        "full_path": str(file_path),
                        "name": file_name,
                        "size": size,
                        "type": file_type,
                        "hash": file_hash,
                        "status": status,
                        "modified": modified,
                    }

                    self.files.append(file_info)

                    # Estatísticas
                    self.stats["total_files"] += 1
                    self.stats["total_size"] += size
                    self.stats["by_type"][file_type] += 1

                    if "✅" in status:
                        self.stats["working"] += 1
                    elif "❌" in status:
                        self.stats["broken"] += 1
                    else:
                        self.stats["unknown"] += 1

                    # Detecção de duplicados
                    self.duplicates[file_hash].append(file_info)

                except Exception as e:
                    print(f"Erro ao processar {rel_path}: {e}")

    def print_report(self):
        """Imprime relatório detalhado"""
        print(f"\n📊 RELATÓRIO COMPLETO - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("=" * 60)

        # Estatísticas gerais
        print(f"\n📈 ESTATÍSTICAS:")
        print(f"  Total de arquivos: {self.stats['total_files']}")
        print(f"  Tamanho total: {self.stats['total_size'] / (1024*1024):.2f} MB")
        print(f"  Funcionando: {self.stats['working']}")
        print(f"  Com problemas: {self.stats['broken']}")
        print(f"  Não verificados: {self.stats['unknown']}")

        # Arquivos por tipo
        print(f"\n📁 ARQUIVOS POR TIPO:")
        for file_type, count in sorted(
            self.stats["by_type"].items(), key=lambda x: x[1], reverse=True
        ):
            if count > 0:
                print(f"  {file_type}: {count}")

        # Duplicados
        print(f"\n🔄 ARQUIVOS DUPLICADOS (por conteúdo):")
        dup_count = 0
        for file_hash, files in self.duplicates.items():
            if len(files) > 1:
                dup_count += len(files)
                print(f"\n  Hash: {file_hash[:16]}...")
                for f in files:
                    print(f"    • {f['path']} ({f['size']} bytes)")

        if dup_count == 0:
            print("  Nenhum duplicado encontrado!")
        else:
            print(f"\n  Total de arquivos duplicados: {dup_count}")

        # Lista completa
        print(f"\n📋 LISTA COMPLETA DE ARQUIVOS:")
        print("-" * 60)

        # Ordena por tipo e nome
        sorted_files = sorted(self.files, key=lambda x: (x["type"], x["path"]))

        current_type = None
        for file in sorted_files:
            if file["type"] != current_type:
                current_type = file["type"]
                print(f"\n[{current_type}]")

            # Ícone baseado no status
            if "✅" in file["status"]:
                icon = "✓"
            elif "❌" in file["status"]:
                icon = "✗"
            else:
                icon = "?"

            size_str = f"{file['size']:>8} bytes"
            print(f"  {icon} {file['path']:<50} {size_str} {file['status']}")

    def export_json(self, output_file):
        """Exporta resultados para JSON"""
        result = {
            "scan_date": datetime.now().isoformat(),
            "root_path": str(self.root),
            "stats": self.stats,
            "files": self.files,
            "duplicates": {
                hash: [f["path"] for f in files]
                for hash, files in self.duplicates.items()
                if len(files) > 1
            },
        }

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"\n💾 Exportado para: {output_file}")


# ========== EXECUÇÃO ==========
def main():
    """Função principal"""
    parser = argparse.ArgumentParser(description="Scanner de pastas - Dedo Duro")
    parser.add_argument("path", help="Caminho da pasta para escanear")
    parser.add_argument("--json", help="Exportar para JSON")
    parser.add_argument(
        "--quick", action="store_true", help="Modo rápido (não lê arquivos grandes)"
    )

    args = parser.parse_args()

    if not os.path.exists(args.path):
        print(f"❌ Caminho não existe: {args.path}")
        sys.exit(1)

    # Executa scanner
    scanner = FolderScanner(args.path)

    print("\n🚀 Iniciando varredura...")
    scanner.scan()

    # Mostra relatório
    scanner.print_report()

    # Exporta se solicitado
    if args.json:
        scanner.export_json(args.json)

    # Resumo final
    print(f"\n{'='*60}")
    print("✅ VARREdura CONCLUÍDA!")
    print(f"📍 Pasta: {scanner.root}")
    print(f"📁 Arquivos encontrados: {scanner.stats['total_files']}")

    # Sugestões rápidas
    if scanner.stats["broken"] > 0:
        print(f"\n⚠️  ATENÇÃO: {scanner.stats['broken']} arquivos com problemas!")

    dup_files = sum(
        len(files) for files in scanner.duplicates.values() if len(files) > 1
    )
    if dup_files > 0:
        print(
            f"♻️  {dup_files} arquivos duplicados encontrados (oportunidade de limpeza)"
        )


if __name__ == "__main__":
    main()
