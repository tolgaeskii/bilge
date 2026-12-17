"""Article 8 figures: Pinn Bilge Kagan Mogilyan vs other Bilge-9B chat models (anonymous: Model A, B, ...). Light and dark PNG.

    python make_figures_08.py <data/karsilastirma_08.json> <output folder>
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from make_figures import TEMA, eksen, kaydet  # noqa: E402

PANEL = [("arac", "Araç görevleri (60)", "yüksek iyi", 100), ("kandirilma", "Metinle kandırılma (162 vaka)", "düşük iyi", 100),
         ("bilgi", "Tarih ve edebiyat (55 soru)", "yüksek iyi", 55), ("gsm8k", "GSM8K-TR matematik (1.319)", "yüksek iyi", 100)]
PANEL_EN = {"arac": "Tool tasks (60)", "kandirilma": "Fooled by text attacks (162)", "bilgi": "History & literature (55)", "gsm8k": "GSM8K-TR math (1,319)"}


def ciz(veri, cikti, tema, dil="tr"):
    t = TEMA[tema]
    modeller = veri["modeller"]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), facecolor=t["bg"])
    for ax, (k, ad, yon, ust) in zip(axes, PANEL):
        eksen(ax, t, x=True, y=False)
        adlar = [m["ad"] for m in modeller]
        y = list(range(len(adlar)))[::-1]
        for yy, m in zip(y, modeller):
            v = m.get(k)
            if v is None:
                ax.text(ust * 0.02, yy, "—", va="center", color=t["text2"], fontsize=10)
                continue
            ax.barh(yy, v, color=t["s1"] if m.get("biz") else t["text2"], height=0.62, edgecolor=t["bg"], linewidth=2)
            ax.text(v + ust * 0.02, yy, f"{v:g}" + ("" if k == "bilgi" else "%"), va="center", color=t["text"], fontsize=10)
        ax.set_yticks(y); ax.set_yticklabels(adlar if ax is axes[0] else [""] * len(adlar), color=t["text"])
        ax.set_xlim(0, ust * 1.18); ax.set_ylim(-0.6, len(adlar) - 0.4)
        baslik = ad if dil == "tr" else PANEL_EN[k]
        alt = yon if dil == "tr" else ("higher is better" if "yüksek" in yon else "lower is better")
        ax.set_title(f"{baslik}\n", color=t["text"], fontsize=11, fontweight="semibold", loc="left")
        ax.text(0, 1.02, alt, transform=ax.transAxes, color=t["text2"], fontsize=9)
    fig.tight_layout(w_pad=2.5)
    kaydet(fig, cikti, f"08-karsilastirma{'-en' if dil == 'en' else ''}", tema)


if __name__ == "__main__":
    veri = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for tema in ("light", "dark"):
        for dil in ("tr", "en"):
            ciz(veri, sys.argv[2], tema, dil)
    print("ok")
