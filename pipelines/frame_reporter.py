#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
frame_report.py
==============

Script ultra‑simples:

  1️⃣  Execute:  python frame_report.py
  2️⃣  Cole o caminho da pasta (ou arquivo) que contém os vídeos.
  3️⃣  Pressione ENTER para usar a pasta de saída padrão (./output) ou informe outra.
  4️⃣  Pressione ENTER para usar 5 frames por vídeo (ou digite outro número).

Ele extrai frames com ffmpeg, grava PNGs, cria:
   - output/frames/<nome_video>/...
   - output/frames_summary.csv
   - output/report.html (dark theme, timeline vertical, textarea + botão “Exportar CSV”).

Requisitos externos:
  • ffmpeg + ffprobe (devem estar no PATH)
  • Python 3.8+ (apenas a biblioteca padrão)

Autor: ChatGPT – 2025
"""

import base64
import csv
import datetime
import os
import subprocess
import sys
from pathlib import Path

# ------------------------------------------------------------
# Configurações (você pode mudar se quiser)
# ------------------------------------------------------------
VIDEO_EXT = {
    ".mp4", ".mov", ".avi", ".mkv", ".wmv", ".webm", ".flv"
}
DEFAULT_N_FRAMES = 5               # quantos frames por vídeo (padrão)
DEFAULT_OUTPUT = "output"          # pasta criada ao lado do script se o usuário não escolher outra


# ------------------------------------------------------------
# Funções auxiliares
# ------------------------------------------------------------
def ask(prompt: str, default: str | None = None) -> str:
    """Prompt simples que aceita ENTER para usar o valor padrão."""
    resp = input(prompt).strip()
    return resp if resp else (default if default is not None else "")


def is_video(p: Path) -> bool:
    """Retorna True se o caminho tem extensão de vídeo reconhecida."""
    return p.is_file() and p.suffix.lower() in VIDEO_EXT


def collect_videos(entry: Path) -> list[Path]:
    """
    Recebe um caminho (arquivo ou pasta) e devolve lista de todos os
    vídeos encontrados recursivamente.
    """
    if entry.is_file() and is_video(entry):
        return [entry]
    if entry.is_dir():
        return [f for f in entry.rglob("*") if is_video(f)]
    return []


def ffprobe_duration(video: Path) -> float:
    """Usa ffprobe para obter a duração (em segundos) do vídeo."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video)
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def compute_timestamps(duration: float, n: int) -> list[float]:
    """Distribui uniformemente n timestamps ao longo da duração."""
    step = duration / n
    return [(i + 0.5) * step for i in range(n)]   # centro de cada sub‑intervalo


def extract_frame(video: Path, ts: float, out_file: Path) -> None:
    """Chama ffmpeg para salvar um frame PNG no timestamp indicado."""
    cmd = [
        "ffmpeg",
        "-loglevel", "error",
        "-ss", f"{ts:.3f}",
        "-i", str(video),
        "-frames:v", "1",
        "-q:v", "2",
        "-y",
        str(out_file)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)


def sec_to_timestamp(s: float) -> str:
    """Converte segundos → HH:MM:SS.mmm."""
    td = datetime.timedelta(seconds=s)
    total = td.total_seconds()
    h = int(total // 3600)
    m = int((total % 3600) // 60)
    sec = total % 60
    return f"{h:02d}:{m:02d}:{sec:06.3f}"


def img_to_data_uri(p: Path) -> str:
    """Lê PNG e devolve string data‑uri (base64)."""
    data = p.read_bytes()
    return f"data:image/png;base64,{base64.b64encode(data).decode()}"


def write_csv(csv_path: Path, vids: list[dict]) -> None:
    """Grava o CSV mestre (frames_summary.csv)."""
    fields = ["video_name", "frame_index", "frame_file", "timestamp", "descricao"]
    with csv_path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.writer(fp)
        writer.writerow(fields)
        for v in vids:
            for f in v["frames"]:
                writer.writerow([
                    v["source"].name,
                    f["index"],
                    f["file"].as_posix(),
                    f["ts_str"],
                    ""
                ])


def generate_html(html_path: Path, vids: list[dict], n_frames: int) -> None:
    """Cria o relatório HTML autocontido (dark + timeline vertical)."""
    # ---------- CSS ----------
    style = f"""
    <style>
    :root{{--grad-start:#ff7e5f;--grad-end:#ffb7c5;--bg:#111;--txt:#eee;--card:#222;--border:#444;}}
    body{{margin:0;padding:0;background:var(--bg);color:var(--txt);font-family:"Segoe UI",Arial,sans-serif;}}
    h1{{text-align:center;margin:1rem 0;font-weight:300;}}
    .container{{width:95%;max-width:1400px;margin:auto;overflow-x:auto;padding-bottom:2rem;}}
    .timeline{{position:relative;display:grid;grid-template-columns:60px repeat({len(vids)},1fr);gap:0 1rem;padding-top:2rem;}}
    .timeline::before{{content:"";position:absolute;top:0;bottom:0;left:30px;width:4px;background:linear-gradient(to bottom,var(--grad-start),var(--grad-end));border-radius:2px;}}
    .frame-number{{grid-column:1;writing-mode:vertical-rl;transform:rotate(180deg);text-align:center;font-size:0.9rem;color:#bbb;}}
    .item{{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:0.75rem;margin-bottom:2rem;position:relative;}}
    .item::before{{content:"";position:absolute;top:0;left:-45px;width:20px;height:20px;background:linear-gradient(45deg,var(--grad-start),var(--grad-end));border-radius:50%;box-shadow:0 0 6px rgba(255,255,255,.4);}}
    .thumb{{display:block;max-width:100%;height:auto;border-radius:4px;margin:auto;margin-bottom:0.5rem;}}
    .timestamp{{font-size:0.85rem;text-align:center;margin-bottom:0.4rem;color:#ffddaa;}}
    textarea{{width:100%;height:70px;resize:vertical;border:1px solid var(--border);border-radius:4px;background:#2a2a2a;color:#eee;padding:0.4rem;font-family:inherit;}}
    button{{display:block;margin:2rem auto 0;padding:0.8rem 2rem;font-size:1rem;font-weight:600;color:#fff;background:linear-gradient(45deg,var(--grad-start),var(--grad-end));border:none;border-radius:6px;cursor:pointer;transition:transform .15s;}}
    button:hover{{transform:scale(1.05);}}
    @media(max-width:768px){{.timeline{{grid-template-columns:60px 1fr;}}.timeline>*:not(.frame-number){{grid-column:2;}}}}
    </style>
    """

    # ---------- Header ----------
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    html = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><title>Relatório – {now}</title>{style}</head>
<body><h1>Relatório – {now}</h1>
<div class="container"><div class="timeline"><div class="frame-number">FRAME</div>
"""

    # Cabeçalhos (nomes dos vídeos)
    for v in vids:
        html += f'<div class="item"><strong>{v["name"]}</strong></div>\n'

    # Corpo – linhas = frames
    for i in range(1, n_frames + 1):
        html += f'<div class="frame-number">#{i}</div>\n'
        for v in vids:
            f = v["frames"][i - 1]          # 0‑based
            html += (
                '<div class="item">'
                f'<img class="thumb" src="{f["data_uri"]}" alt="{v["name"]}_frame_{i}">'
                f'<div class="timestamp">{f["ts_str"]}</div>'
                '<textarea placeholder="Digite sua anotação aqui..."></textarea>'
                '</div>\n'
            )

    # Footer – botão Exportar CSV + JavaScript
    video_names_js = ", ".join(f'"{v["name"]}"' for v in vids)
    html += f"""</div></div></div>
<button id="exportCsv">Exportar CSV</button>
<script>
document.getElementById('exportCsv').addEventListener('click',()=>{{
    const vids=[{video_names_js}];
    const items=Array.from(document.querySelectorAll('.timeline .item'));
    const data=items.slice(vids.length); // remove cabeçalhos
    const rows=[['video_name','frame_index','timestamp','descricao']];
    data.forEach((cell,i)=>{{
        const frameIdx=Math.floor(i/vids.length)+1;
        const vidIdx=i%vids.length;
        const video=vids[vidIdx];
        const ts=cell.querySelector('.timestamp').textContent.trim();
        const desc=cell.querySelector('textarea').value.trim();
        rows.push([video,frameIdx,ts,desc]);
    }});
    const csv=rows.map(r=>r.map(v=>`"${{v.replace(/"/g,'""')}"`).join(',')).join('\\n');
    const blob=new Blob([csv],{{type:'text/csv;charset=utf-8;'}});
    const url=URL.createObjectURL(blob);
    const a=document.createElement('a');
    a.href=url;a.download='frames_report.csv';a.click();URL.revokeObjectURL(url);
}});
</script>
</body></html>"""

    html_path.write_text(html, encoding="utf-8")


# ------------------------------------------------------------
# Função principal – modo “col‑e‑cola”
# ------------------------------------------------------------
def main():
    print("\n=== Frame Reporter – cole o caminho dos seus vídeos ===\n")

    # 1️⃣  Caminho de entrada (arquivo ou pasta)
    in_raw = ask("Cole o caminho da pasta ou arquivo de vídeo: ")
    in_path = Path(in_raw).expanduser().resolve()
    if not in_path.exists():
        print(f"\n❌  Caminho não encontrado: {in_path}")
        sys.exit(1)

    # 2️⃣  Pasta de saída (Enter = ./output)
    out_raw = ask(f"Pasta de saída (Enter = ./{DEFAULT_OUTPUT}): ", DEFAULT_OUTPUT)
    out_root = Path(out_raw).expanduser().resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    # 3️⃣  Quantos frames por vídeo?
    n_raw = ask(f"Número de frames por vídeo? (Enter = {DEFAULT_N_FRAMES}): ", str(DEFAULT_N_FRAMES))
    try:
        n_frames = int(n_raw)
        if n_frames <= 0:
            raise ValueError
    except ValueError:
        print("⚠️  Valor inválido → usando padrão 5.")
        n_frames = DEFAULT_N_FRAMES

    # -------------------------------------------------
    # 4️⃣  Coleta dos vídeos
    # -------------------------------------------------
    videos = collect_videos(in_path)
    if not videos:
        print("\n❌  Nenhum arquivo de vídeo encontrado no caminho informado.")
        sys.exit(1)

    print(f"\n🔎  Serão processados {len(videos)} vídeo(s).")
    frames_root = out_root / "frames"
    frames_root.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------
    # 5️⃣  Processamento de cada vídeo
    # -------------------------------------------------
    all_data = []          # [{name, frames:[{file, ts_str, data_uri, index}], source}
    for vid in videos:
        try:
            dur = ffprobe_duration(vid)
            timestamps = compute_timestamps(dur, n_frames)

            vid_dir = frames_root / vid.stem
            vid_dir.mkdir(parents=True, exist_ok=True)

            frame_infos = []
            for idx, ts in enumerate(timestamps, start=1):
                out_file = vid_dir / f"{vid.stem}_frame_{idx:02d}.png"
                extract_frame(vid, ts, out_file)

                frame_infos.append({
                    "file": out_file,
                    "timestamp": ts,
                    "ts_str": sec_to_timestamp(ts),
                    "data_uri": img_to_data_uri(out_file),
                    "index": idx
                })
            all_data.append({"name": vid.stem, "frames": frame_infos, "source": vid})
            print(f"✅  {vid.name}")
        except Exception as e:
            print(f"❌  Falha ao processar {vid.name}: {e}")

    # -------------------------------------------------
    # 6️⃣  CSV mestre
    # -------------------------------------------------
    csv_path = out_root / "frames_summary.csv"
    write_csv(csv_path, all_data)
    print(f"\n📄  CSV salvo em: {csv_path}")

    # -------------------------------------------------
    # 7️⃣  HTML (dark + timeline)
    # -------------------------------------------------
    html_path = out_root / "report.html"
    generate_html(html_path, all_data, n_frames)
    print(f"🖥️  HTML gerado em: {html_path}")

    # -------------------------------------------------
    # 8️⃣  Tenta abrir no navegador (se o SO suportar)
    # -------------------------------------------------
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
