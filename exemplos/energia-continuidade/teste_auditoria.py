"""Executa os testes de auditoria T01, T02 e T03 sobre os arquivos de amostra.

Rode só depois que os arquivos passarem no validador: aqui o dado já é confiável e a pergunta
é se a distribuidora cumpriu a regra (achado de auditoria), não se o arquivo está bem formado.

    python3 teste_auditoria.py [interrupcoes.csv] [indicadores.csv]
"""
import csv
import os
import sys
from collections import defaultdict
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
TOLERANCIA_T01 = 0.01  # 1% de diferença entre informado e recalculado
LIMITE_T02 = 0.20      # mais de 20% das horas de interrupção expurgadas pede documentação


def ler(caminho):
    with open(caminho, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def main(arq_int, arq_ind):
    interrupcoes, indicadores = ler(arq_int), ler(arq_ind)
    achados = 0

    # T03 — a duração informada bate com fim − início? (uma duração menor reduz o DEC)
    print("T03 · Duração informada = fim − início (tolerância de 1 minuto)")
    for l in interrupcoes:
        real = (datetime.fromisoformat(l["fim"]) - datetime.fromisoformat(l["inicio"])).total_seconds() / 60
        if abs(real - float(l["duracao_min"])) > 1:
            achados += 1
            print(f"  ACHADO {l['id_interrupcao']} (conjunto {l['cod_conjunto']}): informado {l['duracao_min']} min, "
                  f"fim − início = {real:.0f} min")

    # T01 — DEC e FEC informados batem com o recálculo a partir das interrupções?
    #   DEC = Σ(unidades afetadas × duração em horas) / unidades do conjunto
    #   FEC = Σ(unidades afetadas) / unidades do conjunto      (só interrupções não expurgadas)
    # O recálculo usa fim − início, e não a duração informada, para não herdar um erro achado no T03.
    chi, ci, chi_exp = defaultdict(float), defaultdict(float), defaultdict(float)
    for l in interrupcoes:
        horas = (datetime.fromisoformat(l["fim"]) - datetime.fromisoformat(l["inicio"])).total_seconds() / 3600
        ch = int(l["consumidores_afetados"]) * horas
        if l["expurgo"] == "S":
            chi_exp[l["cod_conjunto"]] += ch
        else:
            chi[l["cod_conjunto"]] += ch
            ci[l["cod_conjunto"]] += int(l["consumidores_afetados"])
    print(f"\nT01 · DEC/FEC informados x recalculados (tolerância de {TOLERANCIA_T01:.0%})")
    print(f"  {'conjunto':9} {'DEC inf.':>9} {'DEC rec.':>9} {'dif.':>7}   {'FEC inf.':>9} {'FEC rec.':>9} {'dif.':>7}")
    for l in indicadores:
        c, uc = l["cod_conjunto"], int(l["consumidores"])
        dec_r, fec_r = chi[c] / uc, ci[c] / uc
        dec_i, fec_i = float(l["dec_informado"]), float(l["fec_informado"])
        dd = (dec_i - dec_r) / dec_r if dec_r else 0
        df = (fec_i - fec_r) / fec_r if fec_r else 0
        marca = "  ← ACHADO" if abs(dd) > TOLERANCIA_T01 or abs(df) > TOLERANCIA_T01 else ""
        achados += bool(marca)
        print(f"  {c:9} {dec_i:9.2f} {dec_r:9.2f} {dd:+7.1%}   {fec_i:9.2f} {fec_r:9.2f} {df:+7.1%}{marca}")

    # T02 — o expurgo está sendo usado em excesso?
    print(f"\nT02 · Parcela das horas de interrupção expurgadas (pede documentação acima de {LIMITE_T02:.0%})")
    for l in indicadores:
        c = l["cod_conjunto"]
        total = chi[c] + chi_exp[c]
        p = chi_exp[c] / total if total else 0
        marca = "  ← pedir comprovação dos expurgos" if p > LIMITE_T02 else ""
        achados += bool(marca)
        print(f"  conjunto {c}: {p:.1%} expurgado{marca}")

    print(f"\nTotal de achados: {achados}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:] or [os.path.join(AQUI, "amostra-interrupcoes.csv"), os.path.join(AQUI, "amostra-indicadores.csv")]
    sys.exit(main(*a))
