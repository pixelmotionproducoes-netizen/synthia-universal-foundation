#!/usr/bin/env python3
"""
🔄 IMPORT FIX INTELIGENTE - Reutilizável e Auto-detectável
Corrige imports e organiza projetos automaticamente
"""

import sys
import os
import json
import shutil
from pathlib import Path
from typing import Optional, Dict, List
import re


class ImportFixer:
    """Corretor inteligente de imports com detecção de estrutura"""

    def __init__(self, project_path: Optional[str] = None):
        self.project_path = Path(project_path or os.getcwd()).resolve()
        self.config = self._load_config()
        self.fixes_applied = []

    def _load_config(self) -> Dict:
        """Carrega configuração de correção"""
        default_config = {
            "python_paths": ["foundation", "src", "lib"],
            "allowed_imports": [
                "numpy",
                "pandas",
                "tensorflow",
                "torch",
                "scikit-learn",
                "matplotlib",
                "requests",
            ],
            "fix_strategies": ["sys_path", "relative_import", "module_exec"],
            "backup_before_fix": True,
            "auto_organize": True,
        }

        # Tenta carregar configuração do projeto
        config_path = self.project_path / ".synthia_imports.json"
        if config_path.exists():
            with open(config_path, "r") as f:
                user_config = json.load(f)
                default_config.update(user_config)

        return default_config

    def analyze_project(self) -> Dict:
        """Analisa estrutura do projeto e problemas de import"""
        print(f"\n🔍 ANALISANDO PROJETO: {self.project_path}")

        analysis = {
            "project_root": str(self.project_path),
            "python_files": [],
            "import_issues": [],
            "missing_modules": [],
            "potential_fixes": [],
            "structure_score": 0,
        }

        # Encontrar todos arquivos Python
        for py_file in self.project_path.rglob("*.py"):
            rel_path = py_file.relative_to(self.project_path)
            analysis["python_files"].append(str(rel_path))

            # Analisar imports
            imports = self._analyze_imports_in_file(py_file)
            if imports.get("issues"):
                analysis["import_issues"].append(
                    {
                        "file": str(rel_path),
                        "issues": imports["issues"],
                        "suggested_fix": imports["suggested_fix"],
                    }
                )

        # Verificar estrutura
        analysis["structure_score"] = self._calculate_structure_score()

        # Sugerir correções
        analysis["potential_fixes"] = self._suggest_fixes(analysis)

        return analysis

    def _analyze_imports_in_file(self, file_path: Path) -> Dict:
        """Analisa imports em um arquivo específico"""
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        issues = []
        suggested_fix = None

        # Padrões de import problemáticos
        patterns = {
            "absolute_import": r"from foundation\.",
            "missing_init": r"from (\w+) import",
            "sys_path_hack": r"sys\.path\.insert.*foundation",
        }

        for line_num, line in enumerate(content.splitlines(), 1):
            if line.strip().startswith("import ") or line.strip().startswith("from "):

                # Problema: import absoluto sem __init__.py
                if (
                    "from foundation." in line
                    and not (file_path.parent / "__init__.py").exists()
                ):
                    issues.append(f"Linha {line_num}: Import absoluto sem __init__.py")
                    suggested_fix = "change_to_relative"

                # Problema: sys.path hack
                elif "sys.path.insert" in line and "foundation" in line:
                    issues.append(f"Linha {line_num}: Uso de sys.path hack")
                    suggested_fix = "use_relative_or_package"

        return {"issues": issues, "suggested_fix": suggested_fix}

    def _calculate_structure_score(self) -> int:
        """Calcula score de estrutura (0-100)"""
        score = 100

        # Verificar se tem __init__.py nos pacotes
        for potential_package in self.config["python_paths"]:
            package_path = self.project_path / potential_package
            if package_path.exists() and package_path.is_dir():
                init_file = package_path / "__init__.py"
                if not init_file.exists():
                    score -= 20  # Penalidade por falta de __init__.py

        # Verificar se tem setup.py ou pyproject.toml
        required_files = ["setup.py", "pyproject.toml", "requirements.txt"]
        for req_file in required_files:
            if not (self.project_path / req_file).exists():
                score -= 10

        return max(0, score)

    def _suggest_fixes(self, analysis: Dict) -> List[str]:
        """Sugere correções baseadas na análise"""
        fixes = []

        if analysis["import_issues"]:
            fixes.append("Corrigir imports problemáticos")

        if analysis["structure_score"] < 70:
            fixes.append("Melhorar estrutura do projeto")

        # Verificar se precisa de __init__.py
        for package in self.config["python_paths"]:
            package_path = self.project_path / package
            if package_path.exists() and not (package_path / "__init__.py").exists():
                fixes.append(f"Criar __init__.py em {package}/")

        return fixes

    def fix_imports(self, strategy: str = "auto") -> Dict:
        """Aplica correções nos imports"""
        print(f"\n🔧 APLICANDO CORREÇÕES...")

        results = {"files_modified": [], "fixes_applied": [], "errors": []}

        analysis = self.analyze_project()

        for issue in analysis["import_issues"]:
            file_path = self.project_path / issue["file"]

            try:
                if self.config["backup_before_fix"]:
                    self._create_backup(file_path)

                # Aplicar fix baseado na sugestão
                if issue["suggested_fix"] == "change_to_relative":
                    self._convert_to_relative_imports(file_path)
                    results["fixes_applied"].append(
                        f"Convertido para imports relativos: {issue['file']}"
                    )

                elif issue["suggested_fix"] == "use_relative_or_package":
                    self._remove_syspath_hacks(file_path)
                    results["fixes_applied"].append(
                        f"Removido sys.path hack: {issue['file']}"
                    )

                results["files_modified"].append(str(issue["file"]))

            except Exception as e:
                results["errors"].append(f"Erro em {issue['file']}: {e}")

        # Melhorar estrutura se necessário
        if self.config["auto_organize"]:
            self._organize_project_structure()
            results["fixes_applied"].append("Estrutura do projeto organizada")

        return results

    def _convert_to_relative_imports(self, file_path: Path):
        """Converte imports absolutos para relativos"""
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Converte 'from foundation.module' para 'from .module'
        new_content = re.sub(r"from foundation\.(\w+)", r"from .\1", content)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_content)

    def _remove_syspath_hacks(self, file_path: Path):
        """Remove hacks de sys.path desnecessários"""
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        new_lines = []
        for line in lines:
            if not ("sys.path.insert" in line and "foundation" in line):
                new_lines.append(line)

        with open(file_path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)

    def _create_backup(self, file_path: Path):
        """Cria backup do arquivo"""
        backup_path = file_path.with_suffix(f"{file_path.suffix}.backup")
        shutil.copy2(file_path, backup_path)

    def _organize_project_structure(self):
        """Organiza estrutura básica do projeto"""
        # Criar __init__.py nos pacotes
        for package in self.config["python_paths"]:
            package_path = self.project_path / package
            if package_path.exists() and package_path.is_dir():
                init_file = package_path / "__init__.py"
                if not init_file.exists():
                    init_file.write_text("# Package initialization\n")
                    print(f"✅ Criado: {init_file}")

        # Criar estrutura básica se não existir
        dirs_to_create = ["tests", "docs", "examples", "data"]
        for dir_name in dirs_to_create:
            dir_path = self.project_path / dir_name
            if not dir_path.exists():
                dir_path.mkdir(exist_ok=True)
                (dir_path / ".gitkeep").touch()  # Para manter no git
                print(f"✅ Criado: {dir_path}/")

    def create_import_snippet(self, module_name: str) -> str:
        """Cria snippet de import reutilizável"""
        snippets = {
            "synthia_dna": """#!/usr/bin/env python3
# Import Synthia DNA AI
import sys
from pathlib import Path

# Adiciona o projeto ao path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Importa módulos
from foundation.neural_dna import SynthiaNeuralDNA
from foundation.synthia_ai import SynthiaAIFoundation

print("✅ Synthia DNA AI importado com sucesso!")

# Uso:
dna = SynthiaNeuralDNA()
foundation = SynthiaAIFoundation()""",
            "numpy_basic": '''import numpy as np
from typing import List, Dict, Tuple, Optional, Any

# Para uso com Synthia DNA
def create_neural_input(data: List[float]) -> np.ndarray:
    """Converte dados para entrada neural"""
    return np.array(data, dtype=np.float32)''',
            "test_import": '''#!/usr/bin/env python3
"""
Import fix test - Use este template para novos projetos
"""

import sys
from pathlib import Path

def fix_imports():
    """Corrige imports automaticamente"""
    current = Path(__file__).parent
    project_root = current.parent
    
    sys.path.insert(0, str(project_root))
    
    # Tenta importar
    try:
        import foundation
        print("✅ Foundation importado!")
        return True
    except ImportError:
        print("⚠️  Foundation não encontrado")
        return False

if __name__ == "__main__":
    fix_imports()''',
        }

        return snippets.get(module_name, "# Snippet não encontrado")

    def export_config(self, output_file: str = ".synthia_imports.json"):
        """Exporta configuração para o projeto"""
        config_path = self.project_path / output_file
        with open(config_path, "w") as f:
            json.dump(self.config, f, indent=2)
        print(f"📁 Configuração exportada: {config_path}")


# ========== INTERFACE DE LINHA DE COMANDO ==========
def main():
    """Interface CLI para o ImportFixer"""
    import argparse

    parser = argparse.ArgumentParser(description="🔄 Import Fixer Inteligente")
    parser.add_argument("path", nargs="?", default=".", help="Caminho do projeto")
    parser.add_argument("--analyze", action="store_true", help="Apenas analisar")
    parser.add_argument("--fix", action="store_true", help="Aplicar correções")
    parser.add_argument("--organize", action="store_true", help="Organizar estrutura")
    parser.add_argument("--snippet", help="Gerar snippet para módulo")
    parser.add_argument("--config", help="Exportar configuração")

    args = parser.parse_args()

    fixer = ImportFixer(args.path)

    if args.snippet:
        snippet = fixer.create_import_snippet(args.snippet)
        print(f"\n📋 SNIPPET PARA '{args.snippet}':")
        print("=" * 50)
        print(snippet)
        return

    if args.config:
        fixer.export_config(args.config)
        return

    if args.analyze or not (args.fix or args.organize):
        # Modo análise
        analysis = fixer.analyze_project()

        print(f"\n📊 ANÁLISE DO PROJETO:")
        print(f"   Arquivos Python: {len(analysis['python_files'])}")
        print(f"   Problemas de import: {len(analysis['import_issues'])}")
        print(f"   Score de estrutura: {analysis['structure_score']}/100")

        if analysis["import_issues"]:
            print(f"\n⚠️  PROBLEMAS ENCONTRADOS:")
            for issue in analysis["import_issues"][:3]:  # Mostra até 3
                print(f"   • {issue['file']}: {', '.join(issue['issues'][:2])}")

        if analysis["potential_fixes"]:
            print(f"\n💡 SUGESTÕES:")
            for fix in analysis["potential_fixes"]:
                print(f"   • {fix}")

        print(f"\n🔧 Para corrigir: python import_fix.py {args.path} --fix")

    if args.fix:
        results = fixer.fix_imports()

        print(f"\n✅ CORREÇÕES APLICADAS:")
        print(f"   Arquivos modificados: {len(results['files_modified'])}")
        print(f"   Correções: {len(results['fixes_applied'])}")

        if results["fixes_applied"]:
            for fix in results["fixes_applied"]:
                print(f"   • {fix}")

        if results["errors"]:
            print(f"\n❌ ERROS:")
            for error in results["errors"]:
                print(f"   • {error}")

    if args.organize:
        fixer._organize_project_structure()
        print("\n✅ ESTRUTURA ORGANIZADA!")


if __name__ == "__main__":
    main()
