#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
frame_reporter.py
================

Script “one‑file” que:

  1️⃣  Detecta/instala (ou orienta) a instalação do ffmpeg/ffprobe;
  2️⃣  Recebe interativamente o caminho da pasta/arquivo de vídeo;
  3️⃣  Recebe a pasta de saída (Enter = ./output);
  4️⃣  Recebe a quantidade de frames por vídeo (Enter = 5);
  5️⃣  Extrai os frames, gera:
        - output/frames/<nome_video>/...
        - output/frames_summary.csv
        - output/report.html (dark theme, timeline vertical,
          textarea + botão “Exportar CSV”);
  6️⃣  Abre o HTML no navegador padrão.

Requisitos externos:
   • ffmpeg + ffprobe (serão instalados via winget, se possível)
   • Python 3.8+ (apenas a biblioteca padrão)

Autor: ChatGPT – 2025
"""

import os
import sys
import subprocess
import shutil
import datetime
import base64
import csv
from pathlib import Path

# ------------------------------------------------------------
# CONFIGURAÇÕES
# ------------------------------------------------------------
VIDEO_EXT = {
    ".mp4", ".mov", ".avi", ".mkv", ".wmv", ".webm", ".flv"
}
DEFAULT_N_FRAMES = 5          # número padrão de frames por vídeo
DEFAULT_OUTPUT   = "output"   # pasta criada ao lado do script se o usuário não escolher outra


# ------------------------------------------------------------
# UTILIDADES GERAIS
# ------------------------------------------------------------
def ask(prompt: str, default: str | None = None) -> str:
    """Prompt que aceita ENTER para usar o valor padrão."""
    resp = input(prompt).strip()
    return resp if resp else (default if default is not None else "")


def is_video(p: Path) -> bool:
    return p.is_file() and p.suffix.lower() in VIDEO_EXT


def collect_videos(entry: Path) -> list[Path]:
    """Retorna todos os arquivos de vídeo (recursivamente) dentro de entry."""
    if entry.is_file() and is_video(entry):
        return [entry]
    if entry.is_dir():
        return [f for f in entry.rglob("*") if is_video(f)]
    return []


def ffprobe_duration(video: Path) -> float:
    """Obtém a duração (segundos) de um vídeo usando ffprobe."""
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video)
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def compute_timestamps(duration: float, n: int) -> list[float]:
    """Distribui n timestamps uniformemente ao longo da duração."""
    step = duration / n
    return [(i + 0.5) * step for i in range(n)]


def extract_frame(video: Path, ts: float, out_file: Path) -> None:
    """Usa ffmpeg para salvar um frame PNG no timestamp ts."""
    cmd = [
        "ffmpeg", "-loglevel", "error", "-ss", f"{ts:.3f}",
        "-i", str(video), "-frames:v", "1", "-q:v", "2", "-y", str(out_file)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL, check=True)


def sec_to_timestamp(s: float) -> str:
    td = datetime.timedelta(seconds=s)
    total = td.total_seconds()
    h = int(total // 3600)
    m = int((total % 3600) // 60)
    sec = total % 60
    return f"{h:02d}:{m:02d}:{sec:06.3f}"


def img_to_data_uri(p: Path) -> str:
    """Lê um PNG e devolve a string data‑uri (base64)."""
    data = p.read_bytes()
    return f"data:image/png;base64,{base64.b64encode(data).decode()}"


def write_csv(csv_path: Path, vids: list[dict]) -> None:
    """Grava o CSV mestre (frames_summary.csv)."""
    fields = ["video_name", "frame_index", "frame_file", "timestamp", "descricao"]
    with csv_path.open("w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        w.writerow(fields)
        for v in vids:
            for f in v["frames"]:
                w.writerow([
                    v["source"].name,
                    f["index"],
                    f["file"].as_posix(),
                    f["ts_str"],
                    ""
                ])


# ------------------------------------------------------------
# GERAÇÃO DO HTML (dark + timeline vertical)
# ------------------------------------------------------------
def generate_html(html_path: Path, vids: list[dict], n_frames: int) -> None:
    """
    Cria um HTML autocontido:
      - fundo preto;
      - barra vertical degradê laranja → rosa;
      - colunas = vídeos, linhas = frames;
      - cada célula: miniatura (base64), timestamp, textarea;
      - botão “Exportar CSV” que coleta as anotações via JavaScript.
    """

    # ---------- CSS ----------
    css = f"""
    :root {{
        --grad-start:#ff7e5f;
        --grad-end:#ffb7c5;
        --bg:#111;
        --txt:#eee;
        --card:#222;
        --border:#444;
    }}
    body {{margin:0;padding:0;background:var(--bg);color:var(--txt);
          font-family:"Segoe UI",Arial,sans-serif;}}
    h1 {{text-align:center;margin:1rem 0;font-weight:300;}}
    .container {{width:95%;max-width:1400px;margin:auto;overflow-x:auto;padding-bottom:2rem;}}
    .timeline {{position:relative;display:grid;
                grid-template-columns:60px repeat({len(vids)},1fr);
                gap:0 1rem;padding-top:2rem;}}
    .timeline::before {{content:"";position:absolute;top:0;bottom:0;left:30px;
                       width:4px;background:linear-gradient(to bottom,
                       var(--grad-start),var(--grad-end));border-radius:2px;}}
    .frame-number {{grid-column:1;writing-mode:vertical-rl;transform:rotate(180deg);
                   text-align:center;font-size:0.9rem;color:#bbb;}}
    .item {{background:var(--card);border:1px solid var(--border);
           border-radius:8px;padding:0.75rem;margin-bottom:2rem;position:relative;}}
    .item::before {{content:"";position:absolute;top:0;left:-45px;width:20px;height:20px;
                  background:linear-gradient(45deg,var(--grad-start),var(--grad-end));
                  border-radius:50%;box-shadow:0 0 6px rgba(255,255,255,.4);}}
    .thumb {{display:block;max-width:100%;height:auto;border-radius:4px;
            margin:auto;margin-bottom:0.5rem;}}
    .timestamp {{font-size:0.85rem;text-align:center;margin-bottom:0.4rem;
                color:#ffddaa;}}
    textarea {{width:100%;height:70px;resize:vertical;border:1px solid var(--border);
              border-radius:4px;background:#2a2a2a;color:#eee;padding:0.4rem;
              font-family:inherit;}}
    button {{display:block;margin:2rem auto 0;padding:0.8rem 2rem;
            font-size:1rem;font-weight:600;color:#fff;
            background:linear-gradient(45deg,var(--grad-start),var(--grad-end));
            border:none;border-radius:6px;cursor:pointer;
            transition:transform .15s;}}
    button:hover {{transform:scale(1.05);}}
    @media(max-width:768px){{
        .timeline{{grid-template-columns:60px 1fr;}}
        .timeline>*:not(.frame-number){{grid-column:2;}}
    }}
    """

    # ---------- Header ----------
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    html = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><title>Relatório – {now}</title>
<style>{css}</style></head>
<body><h1>Relatório – {now}</h1>
<div class="container"><div class="timeline"><div class="frame-number">FRAME</div>
"""

    # ----- Cabeçalhos (nomes dos vídeos) -----
    for v in vids:
        html += f'<div class="item"><strong>{v["name"]}</strong></div>\n'

    # ----- Linhas (frames) -----
    for i in range(1, n_frames + 1):
        html += f'<div class="frame-number">#{i}</div>\n'
        for v in vids:
            f = v["frames"][i - 1]   # 0‑based
            html += (
                '<div class="item">'
                f'<img class="thumb" src="{data_uri}" alt="{alt}">'.format(
                    data_uri=f["data_uri"],
                    alt=f'{v["name"]}_frame_{i}'
                )
                f'<div class="timestamp">{f["ts_str"]}</div>'
                '<textarea placeholder="Digite sua anotação aqui..."></textarea>'
                '</div>\n'
            )

    # ----- Footer + JavaScript (as chaves do JS são escapadas com {{ }}) -----
    video_names_js = ", ".join(f'"{v["name"]}"' for v in vids)
    footer = f"""</div></div></div>
<button id="exportCsv">Exportar CSV</button>
<script>
document.getElementById('exportCsv').addEventListener('click', function() {{
    const videoNames = [{video_names_js}];
    const items = Array.from(document.querySelectorAll('.timeline .item'));
    const data = items.slice(videoNames.length); // remove cabeçalhos
    const rows = [['video_name','frame_index','timestamp','descricao']];
    data.forEach(function(cell,i) {{
        const frameIdx = Math.floor(i / videoNames.length) + 1;
        const vidIdx = i % videoNames.length;
        const video = videoNames[vidIdx];
        const ts = cell.querySelector('.timestamp').textContent.trim();
        const desc = cell.querySelector('textarea').value.trim();
        rows.push([video, frameIdx, ts, desc]);
    }});
    const csv = rows.map(r => r.map(v => `"${{v.replace(/"/g, '""')}"`).join(',')).join('\\n');
    const blob = new Blob([csv], {{type:'text/csv;charset=utf-8;'}});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'frames_report.csv'; a.click();
    URL.revokeObjectURL(url);
}});
</script>
</body></html>
"""
    html += footer
    html_path.write_text(html, encoding="utf-8")


# ------------------------------------------------------------
# INSTALAÇÃO / DETECÇÃO DO FFMPEG
# ------------------------------------------------------------
def ffmpeg_exists() -> bool:
    return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


def try_install_ffmpeg_winget() -> bool:
    winget = shutil.which("winget")
    if not winget:
        return False
    try:
        print("🚀  Tentando instalar ffmpeg via winget …")
        subprocess.run(
            [winget, "install", "-e", "--id", "Gyan.FFmpeg", "-y"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return ffmpeg_exists()
    except Exception:
        return False


def try_install_ffmpeg_choco() -> bool:
    choco = shutil.which("choco")
    if not choco:
        return False
    try:
        print("🚀  Tentando instalar ffmpeg via chocolatey …")
        subprocess.run(
            [choco, "install", "-y", "ffmpeg"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return ffmpeg_exists()
    except Exception:
        return False


def ensure_ffmpeg() -> None:
    """Garante que ffmpeg/ffprobe estejam disponíveis."""
    if ffmpeg_exists():
        print("✅  ffmpeg e ffprobe já disponíveis.")
        return

    print("⚠️  ffmpeg não encontrado no PATH. Tentando instalar …")
    if try_install_ffmpeg_winget():
        print("✅  ffmpeg instalado via winget.")
        return
    if try_install_ffmpeg_choco():
        print("✅  ffmpeg instalado via chocolatey.")
        return

    # Nenhum instalador funcionou → orienta o usuário
    print(
        "\n❌  Não foi possível instalar ffmpeg automaticamente.\n"
        "   • Baixe o build estático em https://ffmpeg.org/download.html\n"
        "   • Extraia, por exemplo, em C:\\ffmpeg\n"
        "   • Adicione C:\\ffmpeg\\bin ao PATH (variáveis de ambiente → Path)\n"
        "   • Abra um novo terminal e teste novamente com 'ffmpeg -version'.\n"
    )
    sys.exit(1)


# ------------------------------------------------------------
# FUNÇÃO PRINCIPAL – INTERATIVA
# ------------------------------------------------------------
def main() -> None:
    # 1️⃣  Garantir ffmpeg
    ensure_ffmpeg()

    # 2️⃣  Perguntas ao usuário
    print("\n=== Frame Reporter – cole o caminho dos seus vídeos ===\n")
    in_raw = input("Cole o caminho da pasta ou arquivo de vídeo: ").strip()
    in_path = Path(in_raw).expanduser().resolve()
    if not in_path.exists():
        print(f"\n❌  Caminho não encontrado: {in_path}")
        sys.exit(1)

    out_raw = input(f"Pasta de saída (Enter = ./{DEFAULT_OUTPUT}): ").strip()
    out_root = Path(out_raw or DEFAULT_OUTPUT).expanduser().resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    n_raw = input(f"Número de frames por vídeo? (Enter = {DEFAULT_N_FRAMES}): ").strip()
    try:
        n_frames = int(n_raw) if n_raw else DEFAULT_N_FRAMES
        if n_frames <= 0:
            raise ValueError
    except ValueError:
        print("⚠️  Valor inválido → usando padrão 5.")
        n_frames = DEFAULT_N_FRAMES

    # 3️⃣  Coleta dos vídeos
    videos = collect_videos(in_path)
    if not videos:
        print("\n❌  Nenhum vídeo encontrado no caminho informado.")
        sys.exit(1)

    print(f"\n🔎  Serão processados {len(videos)} vídeo(s).")
    frames_root = out_root / "frames"
    frames_root.mkdir(parents=True, exist_ok=True)

    # 4️⃣  Processamento
    all_data = []   # [{name, frames:[{file, ts_str, data_uri, index}], source}
    for vid in videos:
        try:
            dur = ffprobe_duration(vid)
            timestamps = compute_timestamps(dur, n_frames)

            vid_dir = frames_root / vid.stem
            vid_dir.mkdir(parents=True, exist_ok=True)

            frames = []
            for idx, ts in enumerate(timestamps, start=1):
                out_file = vid_dir / f"{vid.stem}_frame_{idx:02d}.png"
                extract_frame(vid, ts, out_file)
                frames.append({
                    "file": out_file,
                    "timestamp": ts,
                    "ts_str": sec_to_timestamp(ts),
                    "data_uri": img_to_data_uri(out_file),
                    "index": idx,
                })
            all_data.append({"name": vid.stem, "frames": frames, "source": vid})
            print(f"✅  {vid.name}")
        except Exception as e:
            print(f"❌  Falha ao processar {vid.name}: {e}")

    # 5️⃣  CSV mestre
    csv_path = out_root / "frames_summary.csv"
    write_csv(csv_path, all_data)
    print(f"\n📄  CSV salvo em: {csv_path}")

    # 6️⃣  HTML
    html_path = out_root / "report.html"
    generate_html(html_path, all_data, n_frames)
    print(f"🖥️  HTML gerado em: {html_path}")

    # 7️⃣  Abrir no navegador (se suportado)
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(html_path))
        elif sys.platform == "darwin":
            subprocess.run(["open", str(html_path)])
        else:
            subprocess.run(["xdg-open", str(html_path)])
        print("\n🔎  Abrindo relatório no navegador…")
    except Exception:
        print("\n⚠️  Não foi possível abrir o navegador automaticamente.")
    print("\n=== FIM ===\n")


if __name__ == "__main__":
    main()
