#!/usr/bin/env python3
"""
✅ PROJECT VALIDATOR - Valida e organiza novos projetos
"""

import os
import sys
import shutil
from pathlib import Path
from datetime import datetime


class ProjectValidator:
    """Validador e organizador de projetos Synthia"""

    def __init__(self, synthia_home: str = None):
        self.synthia_home = Path(synthia_home or self._find_synthia_home())
        self.projects_dir = self.synthia_home / "foundations"
        self.experiments_dir = self.synthia_home / "experiments"

        # Criar diretórios se não existirem
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.experiments_dir.mkdir(parents=True, exist_ok=True)

        # Regras de validação
        self.validation_rules = {
            "required_dirs": ["foundation", "tests"],
            "required_files": ["README.md", "pyproject.toml"],
            "forbidden_names": ["test", "temp", "backup", "old"],
            "max_size_mb": 100,
            "allowed_extensions": [".py", ".md", ".json", ".yaml", ".txt"],
        }

    def _find_synthia_home(self) -> Path:
        """Encontra ou cria a pasta SYNTHIA_HOME"""
        # Tenta encontrar em locais comuns
        possible_locations = [
            Path.home() / "SYNTHIA_HOME",
            Path.cwd().parent / "SYNTHIA_HOME",
            Path("/opt/SYNTHIA_HOME"),
        ]

        for location in possible_locations:
            if location.exists():
                return location

        # Cria no diretório do usuário
        synthia_home = Path.home() / "SYNTHIA_HOME"
        synthia_home.mkdir(exist_ok=True)
        return synthia_home

    def validate_project(self, project_path: str) -> dict:
        """Valida um projeto existente"""
        project = Path(project_path).resolve()

        report = {
            "project": str(project),
            "is_valid": True,
            "issues": [],
            "warnings": [],
            "suggestions": [],
            "score": 100,
        }

        # 1. Verificar se está dentro de SYNTHIA_HOME
        if not str(project).startswith(str(self.synthia_home)):
            report["issues"].append("Projeto fora do SYNTHIA_HOME")
            report["suggestions"].append(f"Mover para {self.projects_dir}")
            report["score"] -= 30

        # 2. Verificar estrutura
        for req_dir in self.validation_rules["required_dirs"]:
            if not (project / req_dir).exists():
                report["issues"].append(f"Diretório faltando: {req_dir}")
                report["score"] -= 15

        # 3. Verificar arquivos
        for req_file in self.validation_rules["required_files"]:
            if not (project / req_file).exists():
                report["warnings"].append(f"Arquivo recomendado faltando: {req_file}")
                report["score"] -= 5

        # 4. Verificar tamanho
        total_size = sum(f.stat().st_size for f in project.rglob("*") if f.is_file())
        size_mb = total_size / (1024 * 1024)
        if size_mb > self.validation_rules["max_size_mb"]:
            report["warnings"].append(f"Projeto muito grande: {size_mb:.1f}MB")

        # 5. Verificar nome
        project_name = project.name
        for forbidden in self.validation_rules["forbidden_names"]:
            if forbidden in project_name.lower():
                report["issues"].append(f"Nome não descritivo: contém '{forbidden}'")
                report["score"] -= 10

        # Determinar validade
        report["is_valid"] = report["score"] >= 70

        return report

    def register_new_project(self, source_path: str, project_name: str = None) -> str:
        """Registra um novo projeto na estrutura Synthia"""
        source = Path(source_path).resolve()

        # Gerar nome se não fornecido
        if not project_name:
            project_name = source.name
            if project_name in self.validation_rules["forbidden_names"]:
                project_name = f"project_{datetime.now().strftime('%Y%m%d_%H%M')}"

        # Validar projeto de origem
        validation = self.validate_project(source_path)
        if not validation["is_valid"]:
            print(f"❌ Projeto inválido:")
            for issue in validation["issues"]:
                print(f"   - {issue}")
            raise ValueError("Projeto não atende aos padrões Synthia")

        # Definir destino
        if "experiment" in project_name.lower() or "test" in project_name.lower():
            dest_dir = self.experiments_dir
        else:
            dest_dir = self.projects_dir

        destination = dest_dir / project_name

        # Se já existe, adicionar sufixo
        if destination.exists():
            counter = 1
            while (dest_dir / f"{project_name}_{counter}").exists():
                counter += 1
            destination = dest_dir / f"{project_name}_{counter}"
            project_name = f"{project_name}_{counter}"

        # Copiar ou mover
        if source.parent == dest_dir:
            print(f"✅ Projeto já em {dest_dir}")
            return str(destination)

        print(f"📂 Registrando projeto: {project_name}")
        print(f"   De: {source}")
        print(f"   Para: {destination}")

        # Copiar
        shutil.copytree(source, destination)

        # Criar metadados
        metadata = {
            "registered_date": datetime.now().isoformat(),
            "original_path": str(source),
            "validation_score": validation["score"],
            "type": "experiment" if dest_dir == self.experiments_dir else "foundation",
        }

        metadata_file = destination / ".synthia_meta.json"
        with open(metadata_file, "w") as f:
            import json

            json.dump(metadata, f, indent=2)

        print(f"✅ Projeto registrado com sucesso!")

        return str(destination)

    def list_projects(self, project_type: str = "all") -> list:
        """Lista todos os projetos organizados"""
        projects = []

        if project_type in ["all", "foundation"]:
            for project in self.projects_dir.iterdir():
                if project.is_dir() and not project.name.startswith("."):
                    projects.append(
                        {
                            "name": project.name,
                            "path": str(project),
                            "type": "foundation",
                            "size_mb": self._get_folder_size(project) / (1024 * 1024),
                        }
                    )

        if project_type in ["all", "experiment"]:
            for project in self.experiments_dir.iterdir():
                if project.is_dir() and not project.name.startswith("."):
                    projects.append(
                        {
                            "name": project.name,
                            "path": str(project),
                            "type": "experiment",
                            "size_mb": self._get_folder_size(project) / (1024 * 1024),
                        }
                    )

        return projects

    def _get_folder_size(self, path: Path) -> int:
        """Calcula tamanho da pasta"""
        total = 0
        for file in path.rglob("*"):
            if file.is_file():
                total += file.stat().st_size
        return total

    def cleanup_experiments(self, older_than_days: int = 30):
        """Limpa experimentos antigos"""
        cutoff = datetime.now().timestamp() - (older_than_days * 24 * 3600)

        cleaned = []
        for experiment in self.experiments_dir.iterdir():
            if experiment.is_dir():
                # Verificar idade
                try:
                    metadata_file = experiment / ".synthia_meta.json"
                    if metadata_file.exists():
                        with open(metadata_file, "r") as f:
                            metadata = json.load(f)
                            reg_date = datetime.fromisoformat(
                                metadata["registered_date"]
                            )
                            if reg_date.timestamp() < cutoff:
                                shutil.rmtree(experiment)
                                cleaned.append(experiment.name)
                    else:
                        # Se não tem metadata, verifica data de modificação
                        mtime = experiment.stat().st_mtime
                        if mtime < cutoff:
                            shutil.rmtree(experiment)
                            cleaned.append(experiment.name)
                except Exception as e:
                    print(f"⚠️ Erro ao limpar {experiment}: {e}")

        if cleaned:
            print(f"🧹 Experimentos limpos ({len(cleaned)}):")
            for exp in cleaned:
                print(f"   • {exp}")
        else:
            print("✅ Nenhum experimento antigo para limpar")


# ========== CLI ==========
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="✅ Validador de Projetos Synthia")
    parser.add_argument("action", choices=["validate", "register", "list", "cleanup"])
    parser.add_argument("path", nargs="?", help="Caminho do projeto")
    parser.add_argument("--name", help="Nome do projeto")
    parser.add_argument(
        "--type", choices=["foundation", "experiment"], default="foundation"
    )

    args = parser.parse_args()

    validator = ProjectValidator()

    if args.action == "validate":
        if not args.path:
            print("❌ Forneça um caminho para validar")
            sys.exit(1)

        report = validator.validate_project(args.path)

        print(f"\n📋 VALIDAÇÃO DO PROJETO: {Path(args.path).name}")
        print(f"   Score: {report['score']}/100")
        print(f"   Válido: {'✅' if report['is_valid'] else '❌'}")

        if report["issues"]:
            print(f"\n❌ PROBLEMAS:")
            for issue in report["issues"]:
                print(f"   • {issue}")

        if report["warnings"]:
            print(f"\n⚠️  AVISOS:")
            for warning in report["warnings"]:
                print(f"   • {warning}")

        if report["suggestions"]:
            print(f"\n💡 SUGESTÕES:")
            for suggestion in report["suggestions"]:
                print(f"   • {suggestion}")

    elif args.action == "register":
        if not args.path:
            print("❌ Forneça um caminho para registrar")
            sys.exit(1)

        new_path = validator.register_new_project(args.path, args.name)
        print(f"\n✅ Projeto registrado em: {new_path}")

    elif args.action == "list":
        projects = validator.list_projects()

        print(f"\n📁 PROJETOS SYNTHIA ({len(projects)} encontrados):")
        print("-" * 60)

        for project in projects:
            icon = "🧪" if project["type"] == "experiment" else "🏗️"
            print(
                f"{icon} {project['name']:30} {project['type']:12} {project['size_mb']:.1f} MB"
            )

    elif args.action == "cleanup":
        print("🧹 Limpando experimentos antigos...")
        validator.cleanup_experiments()
