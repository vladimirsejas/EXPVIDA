from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "SAIDA_HORIUCI_ARTIGO2" / "CONTRIBUICOES_HORIUCI_IDADE_CAUSA.csv"
OUTPUT = ROOT / "results" / "grafico2_artigo2.png"

REGIONS = ["Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"]
MEASURES = [("e0", "e₀"), ("e_dagger", "e†")]
CAUSE_ORDER = [
    "agressoes", "transporte", "externas_demais", "circulatorias", "perinatais",
    "infecciosas_gravidez", "respiratorias", "neoplasias", "digestivas",
    "endocrinas", "mal_definidas", "outras",
]
CAUSE_LABELS = {
    "agressoes": "Agressões",
    "transporte": "Acidentes de transporte",
    "externas_demais": "Demais causas externas",
    "circulatorias": "Doenças circulatórias",
    "perinatais": "Afecções perinatais",
    "infecciosas_gravidez": "Infecciosas, gravidez, parto e puerpério",
    "respiratorias": "Doenças respiratórias",
    "neoplasias": "Neoplasias malignas",
    "digestivas": "Doenças digestivas",
    "endocrinas": "Doenças endócrinas e metabólicas",
    "mal_definidas": "Causas mal definidas",
    "outras": "Outras causas",
}
AGE_LABELS = {0: "0", 1: "1–4", 90: "90+"}
HATCHES = {"mal_definidas": "///", "outras": "xx"}


def age_label(age):
    age = int(age)
    if age in AGE_LABELS:
        return AGE_LABELS[age]
    return f"{age}–{age + 4}"


def main():
    df = pd.read_csv(INPUT, sep=";")
    df = df[(df["sexo"] == "homens") & df["causa"].isin(CAUSE_ORDER)].copy()
    ages = sorted(int(x) for x in df["idade_inicio"].unique())
    labels = [age_label(x) for x in ages]
    n = len(ages)

    fig, axes = plt.subplots(
        nrows=len(REGIONS), ncols=2, figsize=(13.2, 14.5),
        sharey=True, constrained_layout=False,
    )
    handles = None
    legend_labels = None

    for row, region in enumerate(REGIONS):
        for col, (measure, measure_label) in enumerate(MEASURES):
            ax = axes[row, col]
            part = df[(df["regiao"] == region) & (df["medida"] == measure)]
            pivot = (
                part.pivot_table(index="idade_inicio", columns="causa",
                                 values="contribuicao_anos", aggfunc="sum", fill_value=0)
                .reindex(index=ages, columns=CAUSE_ORDER, fill_value=0)
            )
            y = np.arange(n)
            left_pos = np.zeros(n)
            left_neg = np.zeros(n)
            panel_handles = []
            for cause in CAUSE_ORDER:
                vals = pivot[cause].to_numpy(float)
                pos = np.clip(vals, 0, None)
                neg = np.clip(vals, None, 0)
                hp = ax.barh(y, pos, left=left_pos, height=0.78,
                             label=CAUSE_LABELS[cause], hatch=HATCHES.get(cause))
                ax.barh(y, neg, left=left_neg, height=0.78,
                        label=CAUSE_LABELS[cause], hatch=HATCHES.get(cause))
                left_pos += pos
                left_neg += neg
                if col == 0 and row == 0:
                    panel_handles.append(hp[0])
            if col == 0 and row == 0:
                handles = panel_handles
                legend_labels = [CAUSE_LABELS[c] for c in CAUSE_ORDER]

            ax.axvline(0, linewidth=0.7)
            ax.grid(axis="x", alpha=0.22)
            if row == 0:
                ax.set_title(measure_label, fontsize=11, pad=8)
            ax.set_yticks(y)
            if col == 0:
                ax.set_yticklabels(labels, fontsize=6.5)
                ax.set_ylabel(region, fontsize=8)
            else:
                ax.tick_params(axis="y", labelleft=False)
            ax.tick_params(axis="x", labelsize=7)
            if row == len(REGIONS) - 1:
                ax.set_xlabel("Contribuição (anos)", fontsize=8)
            ax.invert_yaxis()
            max_abs = float(np.max(np.abs(np.concatenate([left_pos, left_neg]))))
            bound = max_abs * 1.12 if max_abs > 0 else 0.01
            ax.set_xlim(-bound, bound)

    fig.suptitle(
        "Contribuições por idade e causa para a mudança de e₀ e e†\n"
        "Homens, grandes regiões, Brasil, 2008–2018",
        fontsize=12, y=0.985,
    )
    fig.legend(handles, legend_labels, loc="lower center", ncol=4,
               bbox_to_anchor=(0.5, 0.015), frameon=False, fontsize=7.2)
    fig.tight_layout(rect=(0.02, 0.10, 0.99, 0.95), h_pad=0.55, w_pad=0.8)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Gráfico gravado: {OUTPUT}")
    print(f"Faixas etárias: {n}; grupos de causas: {len(CAUSE_ORDER)}")


if __name__ == "__main__":
    main()
