import json
import sys
from typing import Dict, List


def compare_benchmarks(current: str, baseline: str = "baseline.json"):
    """
    Compara resultados de benchmark com baseline.
    """
    try:
        with open(current, "r") as f:
            current_data = json.load(f)

        with open(baseline, "r") as f:
            baseline_data = json.load(f)
    except FileNotFoundError:
        print("Baseline não encontrado, criando novo...")
        with open(baseline, "w") as f:
            json.dump(current_data, f, indent=2)
        return

    print("📊 COMPARAÇÃO DE BENCHMARKS")
    print("=" * 50)

    for test in current_data.get("benchmarks", []):
        name = test["name"]
        current_time = test["stats"]["mean"]

        # Encontrar baseline correspondente
        baseline_test = next(
            (b for b in baseline_data.get("benchmarks", []) if b["name"] == name), None
        )

        if baseline_test:
            baseline_time = baseline_test["stats"]["mean"]
            diff = ((current_time - baseline_time) / baseline_time) * 100

            if diff > 10:
                status = "🔴 REGRESSÃO"
            elif diff < -10:
                status = "🟢 MELHORIA"
            else:
                status = "🟡 ESTÁVEL"

            print(f"{status}")
            print(f"Teste: {name}")
            print(f"Atual: {current_time:.4f}s | Baseline: {baseline_time:.4f}s")
            print(f"Diferença: {diff:+.2f}%")
            print("-" * 30)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python compare_benchmarks.py <arquivo_atual> [baseline]")
        sys.exit(1)

    compare_benchmarks(
        sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "baseline.json"
    )
