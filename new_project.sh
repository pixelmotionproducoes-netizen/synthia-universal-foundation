#!/bin/bash
# new_project.sh - Cria novo projeto organizado

PROJECT_NAME=$1
PROJECT_PATH="$HOME/SYNTHIA_HOME/foundations/$PROJECT_NAME"

echo "🚀 Criando projeto: $PROJECT_NAME"
mkdir -p "$PROJECT_PATH"
cd "$PROJECT_PATH"

# Estrutura base
mkdir -p foundation tests examples docs
touch foundation/__init__.py
touch README.md

echo "# $PROJECT_NAME" > README.md
echo "__version__ = '0.1.0'" > foundation/__version__.py

echo "✅ Projeto criado em: $PROJECT_PATH"