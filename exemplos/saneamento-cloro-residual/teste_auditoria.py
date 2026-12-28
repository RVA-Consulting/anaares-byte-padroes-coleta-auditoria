"""Executa os testes de auditoria T01 e T02 sobre os arquivos de amostra.

Rode só depois que os arquivos passarem no validador.

    python3 teste_auditoria.py [amostras.csv] [plano.csv]
"""
import csv
import os
import sys
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
# Portaria GM/MS nº 888/2021 (padrão de potabilidade): cloro residual livre de no mínimo 0,2 mg/L e no máximo
# 5 mg/L em toda a extensão do sistema de distribuição. Confira a redação vigente antes de usar.
CLORO_MIN, CLORO_MAX = 0.2, 5.0
NOMES = {"4205407": "Florianópolis", "4216602": "São José", "4211900": "Palhoça"}  # municípios do exemplo


def ler(caminho):
    with open(caminho, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def main(arq_amostras, arq_plano):
    amostras, plano = ler(arq_amostras), ler(arq_plano)
    achados = 0

    # T01 — o cloro na distribuição (reservatórios e rede) está entre o mínimo e o máximo?
    print(f"T01 · Cloro residual livre na distribuição entre {CLORO_MIN} e {CLORO_MAX} mg/L")
    total, fora = Counter(), defaultdict(list)
    for a in amostras:
        if a["situacao"] != "ANALISADA" or a["tipo_ponto"] == "SAIDA_TRATAMENTO":
            continue
        m, v = a["cod_municipio_ibge"], float(a["cloro_residual_livre"])
        total[m] += 1
        if not CLORO_MIN <= v <= CLORO_MAX:
            fora[m].append(a)
    for m in sorted(total):
        marca = "  ← ACHADO" if fora[m] else ""
        achados += bool(marca)
        print(f"  {NOMES.get(m, m):14} {len(fora[m]):2} de {total[m]:2} amostras fora da faixa{marca}")
        for a in fora[m]:
            print(f"      {a['id_amostra']} · ponto {a['cod_ponto']} · {a['data_hora_coleta']} · {a['cloro_residual_livre']} mg/L")

    # T02 — o prestador analisou ao menos o número de amostras do plano?
    print("\nT02 · Amostras analisadas x mínimo do plano, por município e tipo de ponto")
    feitas = Counter((a["cod_municipio_ibge"], a["data_hora_coleta"][:7], a["tipo_ponto"])
                     for a in amostras if a["situacao"] == "ANALISADA")
    for p in plano:
        chave = (p["cod_municipio_ibge"], p["ano_mes"], p["tipo_ponto"])
        f, minimo = feitas[chave], int(p["amostras_minimas"])
        marca = "  ← ACHADO" if f < minimo else ""
        achados += bool(marca)
        print(f"  {NOMES.get(chave[0], chave[0]):14} {chave[1]}  {chave[2]:17} {f:3} de {minimo:3}{marca}")

    print(f"\nTotal de achados: {achados}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:] or [os.path.join(AQUI, "amostra-amostras.csv"), os.path.join(AQUI, "amostra-plano.csv")]
    sys.exit(main(*a))
