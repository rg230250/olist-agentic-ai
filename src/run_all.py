"""Executa todas as análises em ordem e consolida outputs/RESULTADOS.md."""
import runpy, sys
from pathlib import Path
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
for nome in ["01_visao_geral", "02_entrega", "03_reviews_atendimento", "04_retencao", "05_simulacao_logistica", "06_alerta_semanal"]:
    print(f"\n===== {nome} =====")
    runpy.run_path(str(SRC / f"{nome}.py"), run_name="__main__")
OUT = SRC.parent / "outputs"
partes = [(OUT / f).read_text(encoding="utf-8") for f in ["01_visao_geral.md", "02_entrega.md", "03_reviews_atendimento.md", "04_retencao.md", "05_simulacao_logistica.md", "06_alerta_semanal.md"]]
(OUT / "RESULTADOS.md").write_text("# Resultados reproduzidos\n\nGerado por `src/run_all.py` a partir dos CSVs em `data/raw/`.\n\n" + "\n".join(partes), encoding="utf-8")
print("\nConsolidado em outputs/RESULTADOS.md")
