"""Makale grafikleri: her biri acik ve koyu tema PNG (GitHub <picture> ile secilir).

    python make_figures.py <data klasoru> <cikti klasoru>
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

TEMA = {
    "light": {"bg": "#ffffff", "text": "#191919", "text2": "#666666", "grid": "#e6e6e6", "s1": "#257de0", "s2": "#f47230",
              "box": "#f2f2f2"},
    "dark": {"bg": "#191919", "text": "#efefef", "text2": "#9c9c9c", "grid": "#333333", "s1": "#338ced", "s2": "#e76624",
             "box": "#262626"},
}
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11})


def eksen(ax, t, x=True, y=True):
    ax.set_facecolor(t["bg"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(t["grid"])
        ax.spines[s].set_linewidth(1)
    ax.tick_params(colors=t["text2"], length=0)
    ax.grid(axis="y" if y and not x else "x" if x and not y else "both", color=t["grid"], linewidth=1)
    ax.set_axisbelow(True)


def kaydet(fig, cikti, ad, tema):
    fig.savefig(Path(cikti) / f"{ad}-{tema}.png", dpi=200, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)


def baslik(fig, t, ana, alt):
    fig.subplots_adjust(top=0.80)
    x = fig.axes[0].get_position().x0
    fig.text(x, 0.95, ana, color=t["text"], fontsize=14, fontweight="semibold", va="top")
    fig.text(x, 0.87, alt, color=t["text2"], fontsize=10.5, va="top")


def sekil_bolme(cikti, tema):
    """'Ankara'da yasiyorum' iki kuralla nasil bolunuyor."""
    t = TEMA[tema]
    satirlar = [("Bilge kuralı (doğru)", ["Ankara", "'da", " yaşıyorum"], {1}, t["s1"]),
                ("Llama 3 kuralı (llama-bpe)", ["Ankara", "'d", "a", " yaşıyorum"], {1, 2}, t["s2"])]
    fig, ax = plt.subplots(figsize=(8, 3.0), facecolor=t["bg"])
    ax.set_facecolor(t["bg"]); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 10)
    for r, (ad, parcalar, vurgu, renk) in enumerate(satirlar):
        y = 6.6 - r * 5.0
        ax.text(0, y + 2.0, ad, color=t["text"], fontsize=11, fontweight="semibold")
        x = 0
        for i, p in enumerate(parcalar):
            w = 3.2 + len(p.strip()) * 2.6
            ax.add_patch(FancyBboxPatch((x, y - 1.2), w, 2.4, boxstyle="round,pad=0,rounding_size=0.6",
                                        facecolor=renk if i in vurgu else t["box"], edgecolor="none"))
            ax.text(x + w / 2, y, p.strip(), ha="center", va="center", fontsize=12,
                    color="#ffffff" if i in vurgu else t["text"], family="Consolas")
            x += w + 1.2
    ax.text(74, 6.6, "ek tek parça", color=t["text2"], fontsize=10.5, va="center")
    ax.text(74, 1.6, "ek bölünüyor: 'd + a", color=t["text2"], fontsize=10.5, va="center")
    kaydet(fig, cikti, "01-bolme", tema)


def sekil_etki(veri, cikti, tema):
    t = TEMA[tema]
    b = json.loads(Path(veri, "pre_effect_bpc.json").read_text(encoding="utf-8"))
    kural = [("Llama 3\n(llama-bpe)", "llama-bpe"), ("Qwen 3.5\n(qwen35)", "qwen35")]
    fig, ax = plt.subplots(figsize=(8, 3.6), facecolor=t["bg"])
    eksen(ax, t, x=True, y=False)
    h = 0.32
    for i, (ad, k) in enumerate(kural):
        for j, (metin, renk, et) in enumerate((("genel", t["s1"], "Genel metin"), ("kesmeli", t["s2"], "Kesmeli cümleler"))):
            v = b[metin][k]["fark_%"]
            yy = i + (j - 0.5) * (h + 0.04)
            ax.barh(yy, v, height=h, color=renk, label=et if i == 0 else None)
            ax.text(v + 0.3, yy, f"+%{v:.1f}".replace(".", ","), va="center", color=t["text"], fontsize=10.5)
    ax.axvline(0.6, color=t["text2"], linewidth=1.5, linestyle=(0, (6, 4)))
    ax.text(0.8, 1.62, "Q8_0 → Q4_K_M küçültme: +%0,6", color=t["text2"], fontsize=9.5)
    ax.set_yticks(range(len(kural))); ax.set_yticklabels([a for a, _ in kural], color=t["text"])
    ax.invert_yaxis(); ax.set_xlim(0, 19.5); ax.set_ylim(1.8, -0.6)
    ax.set_xlabel("Karakter başına kayıptaki artış (Bilge kuralına göre, %)", color=t["text2"])
    ax.legend(frameon=False, labelcolor=t["text"], loc="upper right")
    baslik(fig, t, "Yanlış kural, aynı ağırlıklarla Türkçeyi daha kötü tahmin ettiriyor",
           "Bilge-9B Q8_0, ağırlıklar aynı, yalnız tokenizer.ggml.pre farklı · BILGE-Wiki-Tr-Plus")
    kaydet(fig, cikti, "01-etki", tema)


def sekil_repolar(veri, cikti, tema):
    t = TEMA[tema]
    p = json.loads(Path(veri, "pre_scan.json").read_text(encoding="utf-8"))
    sira = ["bilge", "llama-bpe", "dbrx", "qwen35", "diğer"]
    ind = {k: 0 for k in sira}; say = {k: 0 for k in sira}
    for r in p["repos"]:
        say[r["pre"] if r["pre"] in sira else "diğer"] += 1
    for k, n in p["downloads_by_rule"].items():
        ind[k if k in sira else "diğer"] += n
    fig, ax = plt.subplots(figsize=(8, 3.4), facecolor=t["bg"])
    eksen(ax, t, x=True, y=False)
    for i, k in enumerate(sira):
        renk = t["s1"] if k == "bilge" else t["s2"]
        ax.barh(i, ind[k], height=0.55, color=renk, label=("Doğru kural" if k == "bilge" else "Farklı kural") if k in ("bilge", "llama-bpe") else None)
        ax.text(ind[k] + 150, i, f"{ind[k]:,} indirme · {say[k]} repo".replace(",", "."), va="center", color=t["text"], fontsize=10)
    ax.set_yticks(range(len(sira))); ax.set_yticklabels(sira, color=t["text"], family="Consolas")
    ax.invert_yaxis(); ax.set_xlim(0, max(ind.values()) * 1.45)
    ax.set_xlabel("İndirme sayısı (12 Aralık 2026)", color=t["text2"])
    ax.legend(frameon=False, labelcolor=t["text"], loc="lower right")
    baslik(fig, t, "29 Bilge-9B GGUF reposunun 9'u farklı kural kullanıyor",
           "tokenizer.ggml.pre alanına göre repo ve indirme dağılımı · Hugging Face")
    kaydet(fig, cikti, "01-repolar", tema)


def sekil_kuantlar(veri, cikti, tema):
    t = TEMA[tema]
    q = json.loads(Path(veri, "quant_kld.json").read_text(encoding="utf-8"))
    nok = sorted(((v["gb"], v["ayni_top"], k.replace("Pinn ", "")) for k, v in q.items() if "imatrix" not in k))
    fig, ax = plt.subplots(figsize=(8, 4.2), facecolor=t["bg"])
    eksen(ax, t, x=False, y=True)
    ax.scatter([n[0] for n in nok], [n[1] for n in nok], s=44, color=t["s1"], edgecolors=t["bg"], linewidths=2, zorder=3)
    yer = {"IQ1_S": (22, 0), "IQ2_M": (30, -18), "IQ3_M": (24, -40), "IQ4_XS": (-60, 30), "Q4_K_M": (30, -36),
           "Q5_K_M": (10, 26), "Q8_0": (-40, -34)}
    for gb, y, ad in nok:
        if ad in yer:
            ax.scatter([gb], [y], s=70, facecolors="none", edgecolors=t["text"], linewidths=1.2, zorder=4)
            ax.annotate(f"{ad}  %{y:.1f}".replace(".", ","), (gb, y), textcoords="offset points", xytext=yer[ad],
                        color=t["text"], fontsize=9.5, va="center",
                        arrowprops={"arrowstyle": "-", "color": t["text2"], "linewidth": 0.8, "shrinkA": 2, "shrinkB": 5})
    ax.set_xlabel("Dosya boyutu (GB)", color=t["text2"]); ax.set_ylabel("Asıl modelle aynı ilk tahmin (%)", color=t["text2"])
    ax.set_ylim(55, 100); ax.set_xlim(1.8, 10.8)
    baslik(fig, t, "4 bitin altında kalite hızla düşüyor",
           "Bilge-9B, 27 küçültme seviyesi (Q8_0 dışında Türkçe ayarlı) · BF16'ya göre aynı sonraki kelime oranı")
    kaydet(fig, cikti, "02-kuantlar", tema)


def sekil_imatrix(veri, cikti, tema):
    t = TEMA[tema]
    q = json.loads(Path(veri, "quant_kld.json").read_text(encoding="utf-8"))
    a, b = q["Pinn Q4_K_M"]["kld"], q["Pinn Q4_K_M imatrix'siz"]["kld"]
    fig, ax = plt.subplots(figsize=(8, 2.3), facecolor=t["bg"])
    eksen(ax, t, x=True, y=False)
    for i, (ad, v, renk) in enumerate((("Türkçe ayarlı", a, t["s1"]), ("Ayarsız", b, t["s2"]))):
        ax.barh(i, v, height=0.5, color=renk)
        ax.text(v + 0.0004, i, f"{v:.4f}".replace(".", ","), va="center", color=t["text"], fontsize=10.5)
    ax.set_yticks([0, 1]); ax.set_yticklabels(["Türkçe ayarlı", "Ayarsız"], color=t["text"])
    ax.invert_yaxis(); ax.set_xlim(0, b * 1.25)
    ax.set_xlabel("Asıl modelden ortalama sapma (KLD, düşük iyi)", color=t["text2"])
    baslik(fig, t, "Türkçe ayar, aynı boyutta sapmayı %28,5 azaltıyor", "Bilge-9B Q4_K_M, 5,53 GB · BILGE-Wiki-Tr-Plus")
    kaydet(fig, cikti, "02-imatrix", tema)


if __name__ == "__main__":
    veri, cikti = sys.argv[1], sys.argv[2]
    Path(cikti).mkdir(parents=True, exist_ok=True)
    for tema in TEMA:
        sekil_bolme(cikti, tema)
        sekil_etki(veri, cikti, tema)
        sekil_repolar(veri, cikti, tema)
        sekil_kuantlar(veri, cikti, tema)
        sekil_imatrix(veri, cikti, tema)
    print("tamam:", sorted(p.name for p in Path(cikti).glob("*.png")))
