# ui/app.py
#!/usr/bin/env python3
"""
Servidor web para o Synthia DNA AI com interface integrada
"""
import sys
import os
import json
import logging
from pathlib import Path
from datetime import datetime

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS

# Adicionar o diretório raiz ao path para importar módulos
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Importar componentes do Synthia
try:
    from integrations.ollama.ollama_synthia import SynthiaOllamaAnalyzer

    SYNTHIA_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Synthia não disponível: {e}")
    SYNTHIA_AVAILABLE = False

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Inicializar Flask app
app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)

# Configurações
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"py", "txt", "js", "html", "css", "java", "cpp", "c", "cs"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Criar diretório de uploads se não existir
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Inicializar analyzer
analyzer = None


def initialize_analyzer():
    """Inicializa o analisador híbrido Synthia+Ollama"""
    global analyzer
    try:
        # Usar o modelo phi3:14b que você já tem instalado
        analyzer = SynthiaOllamaAnalyzer(ollama_model="phi3:14b", use_synthia=True)
        logger.info("✅ Analisador híbrido inicializado com sucesso!")
        return True
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar analisador: {e}")
        return False


def allowed_file(filename):
    """Verifica se o arquivo tem extensão permitida"""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    """Página principal"""
    return render_template("index.html")


@app.route("/api/status")
def system_status():
    """Retorna status do sistema"""
    if not analyzer:
        return (
            jsonify(
                {
                    "synthia_available": False,
                    "ollama_connected": False,
                    "error": "Sistema não inicializado",
                }
            ),
            500,
        )

    try:
        # Verificar status do Ollama
        models = analyzer.get_available_models()
        ollama_connected = len(models) > 0

        return jsonify(
            {
                "synthia_available": SYNTHIA_AVAILABLE,
                "ollama_connected": ollama_connected,
                "models": models,
                "default_model": (
                    getattr(analyzer.ollama, "model", "N/A")
                    if analyzer.ollama
                    else "N/A"
                ),
            }
        )
    except Exception as e:
        return (
            jsonify(
                {
                    "synthia_available": SYNTHIA_AVAILABLE,
                    "ollama_connected": False,
                    "error": str(e),
                }
            ),
            500,
        )


@app.route("/api/analyze", methods=["POST"])
def analyze_code():
    """Endpoint para análise de código"""
    if not analyzer:
        return jsonify({"error": "Sistema não inicializado"}), 500

    try:
        data = request.get_json()
        code = data.get("code", "")
        analysis_type = data.get("type", "security_and_quality")

        if not code.strip():
            return jsonify({"error": "Código não fornecido"}), 400

        # Realizar análise híbrida
        logger.info("🔍 Iniciando análise de código...")
        result = analyzer.analyze_code(code)
        logger.info("✅ Análise concluída com sucesso!")

        return jsonify(result)
    except Exception as e:
        logger.error(f"❌ Erro na análise: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/analyze-file", methods=["POST"])
def analyze_file():
    """Endpoint para análise de arquivo enviado"""
    if not analyzer:
        return jsonify({"error": "Sistema não inicializado"}), 500

    try:
        # Verificar se arquivo foi enviado
        if "file" not in request.files:
            return jsonify({"error": "Nenhum arquivo enviado"}), 400

        file = request.files["file"]

        if file.filename == "":
            return jsonify({"error": "Nenhum arquivo selecionado"}), 400

        if file and allowed_file(file.filename):
            # Salvar arquivo temporariamente
            filename = (
                f"temp_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
            )
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            # Ler conteúdo do arquivo
            with open(filepath, "r", encoding="utf-8") as f:
                code = f.read()

            # Remover arquivo temporário
            os.remove(filepath)

            # Realizar análise
            logger.info(f"🔍 Iniciando análise do arquivo: {file.filename}")
            result = analyzer.analyze_code(code)
            logger.info("✅ Análise de arquivo concluída!")

            return jsonify(result)
        else:
            return jsonify({"error": "Tipo de arquivo não suportado"}), 400
    except Exception as e:
        logger.error(f"❌ Erro na análise de arquivo: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/models")
def get_models():
    """Retorna modelos disponíveis"""
    if not analyzer:
        return jsonify({"models": []})

    try:
        models = analyzer.get_available_models()
        return jsonify({"models": models})
    except Exception as e:
        logger.error(f"❌ Erro ao obter modelos: {e}")
        return jsonify({"models": []})


@app.route("/api/clear-cache", methods=["POST"])
def clear_cache():
    """Limpa o cache do Ollama"""
    if not analyzer:
        return jsonify({"error": "Sistema não inicializado"}), 500

    try:
        analyzer.clear_cache()
        return jsonify({"message": "Cache limpo com sucesso"})
    except Exception as e:
        logger.error(f"❌ Erro ao limpar cache: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/health")
def health_check():
    """Endpoint de health check"""
    return jsonify(
        {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "synthia_available": SYNTHIA_AVAILABLE,
        }
    )


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint não encontrado"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Erro interno do servidor"}), 500


def main():
    """Função principal para iniciar o servidor"""
    print("🧬 Synthia DNA AI - Servidor Web")
    print("=" * 40)

    # Inicializar analisador
    if not initialize_analyzer():
        print("❌ Falha ao inicializar o sistema. Verifique as dependências.")
        return

    # Verificar status do sistema
    try:
        status = system_status()
        status_data = json.loads(status[0].get_data())

        if status_data.get("ollama_connected"):
            print("✅ Ollama conectado")
            print(
                f"📦 Modelos disponíveis: {', '.join([m.get('name', 'N/A') for m in status_data.get('models', [])])}"
            )
        else:
            print("⚠️  Ollama não conectado. Verifique se o serviço está rodando.")

        if status_data.get("synthia_available"):
            print("🧬 Synthia DNA disponível")
        else:
            print("⚠️  Synthia DNA não disponível")

    except Exception as e:
        print(f"⚠️  Não foi possível verificar o status: {e}")

    print(f"\n🚀 Servidor iniciado em: http://localhost:5000")
    print("Pressione CTRL+C para encerrar\n")

    # Iniciar servidor Flask
    app.run(debug=True, host="0.0.0.0", port=5000, threaded=True)


if __name__ == "__main__":
    main()
