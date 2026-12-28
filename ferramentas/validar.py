"""Valida um arquivo CSV contra um esquema de padrão de coleta.

Uso:
    python3 validar.py ESQUEMA.json ARQUIVO.csv [--json]

O esquema segue o Frictionless Table Schema (fields, constraints, primaryKey, missingValues)
com extensões documentadas em docs/02-elementos-do-padrao.md:
    dialect.delimiter / dialect.encoding   separador e codificação do CSV
    x-regras                               regras entre campos (comparação, faixa, condicional)

Saída: lista de problemas com linha, campo, regra e gravidade ("erro" bloqueia o arquivo,
"alerta" pede verificação). Código de saída 1 se houver algum erro, 0 caso contrário.

Só usa a biblioteca padrão (Python 3.11 ou mais novo).
"""
import csv
import json
import re
import sys
from datetime import date, datetime

LIMITE_POR_REGRA = 20  # depois disso, só conta as ocorrências


def converter(valor, tipo):
    """Converte o texto para o tipo do campo. Levanta ValueError se não for possível."""
    if tipo == "string":
        return valor
    if tipo == "integer":
        if not re.fullmatch(r"-?\d+", valor):
            raise ValueError("número inteiro sem separador de milhar")
        return int(valor)
    if tipo == "number":
        if not re.fullmatch(r"-?\d+(\.\d+)?", valor):
            raise ValueError("número com ponto decimal, sem separador de milhar (ex.: 1234.56)")
        return float(valor)
    if tipo == "date":
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor):
            raise ValueError("data no formato AAAA-MM-DD")
        return date.fromisoformat(valor)
    if tipo == "datetime":
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2})?([+-]\d{2}:\d{2}|Z)?", valor):
            raise ValueError("data e hora no formato AAAA-MM-DDTHH:MM:SS")
        return datetime.fromisoformat(valor.replace("Z", "+00:00"))
    if tipo == "boolean":
        if valor not in ("true", "false"):
            raise ValueError("true ou false")
        return valor == "true"
    raise ValueError(f"tipo desconhecido no esquema: {tipo}")


OPERADORES = {
    "<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b,
}


class Relatorio:
    def __init__(self):
        self.problemas = []
        self.contagem = {}

    def add(self, linha, campo, regra, mensagem, gravidade="erro", valor=None):
        chave = (campo, regra, gravidade)
        self.contagem[chave] = self.contagem.get(chave, 0) + 1
        if self.contagem[chave] <= LIMITE_POR_REGRA:
            self.problemas.append({"linha": linha, "campo": campo, "regra": regra, "gravidade": gravidade,
                                   "valor": valor, "mensagem": mensagem})
        elif self.contagem[chave] == LIMITE_POR_REGRA + 1:
            self.problemas.append({"linha": None, "campo": campo, "regra": regra, "gravidade": gravidade,
                                   "valor": None, "mensagem": f"mais ocorrências omitidas (limite de {LIMITE_POR_REGRA})"})

    def totais(self):
        t = {"erro": 0, "alerta": 0}
        for (_, _, gravidade), n in self.contagem.items():
            t[gravidade] += n
        return t


def validar(esquema, caminho_csv):
    rel = Relatorio()
    dialeto = esquema.get("dialect", {})
    ausentes = set(esquema.get("missingValues", [""]))
    campos = {f["name"]: f for f in esquema["fields"]}
    with open(caminho_csv, newline="", encoding=dialeto.get("encoding", "utf-8-sig")) as arq:
        leitor = csv.DictReader(arq, delimiter=dialeto.get("delimiter", ";"))
        cabecalho = leitor.fieldnames or []

        # 1) estrutura: colunas esperadas, sem sobras nem faltas
        for nome in campos:
            if nome not in cabecalho:
                rel.add(1, nome, "estrutura", "coluna obrigatória do esquema não está no arquivo")
        for nome in cabecalho:
            if nome not in campos:
                rel.add(1, nome, "estrutura", "coluna não prevista no esquema", "alerta")
        if any(p["regra"] == "estrutura" and p["gravidade"] == "erro" for p in rel.problemas):
            return rel, 0

        chave_primaria = esquema.get("primaryKey", [])
        if isinstance(chave_primaria, str):
            chave_primaria = [chave_primaria]
        vistos_pk, vistos_unicos = {}, {n: {} for n, f in campos.items() if f.get("constraints", {}).get("unique")}
        n_linhas = 0

        for num, bruto in enumerate(leitor, start=2):  # linha 1 é o cabeçalho
            n_linhas += 1
            if None in bruto:
                rel.add(num, "*", "estrutura", "linha com mais colunas que o cabeçalho (separador dentro do texto?)")
            linha = {}
            # 2) cada campo: obrigatório, tipo e restrições
            for nome, campo in campos.items():
                texto = (bruto.get(nome) or "")
                restr = campo.get("constraints", {})
                if texto != texto.strip():
                    rel.add(num, nome, "espacos", "valor com espaços no início ou no fim", "alerta", texto)
                    texto = texto.strip()
                if texto in ausentes:
                    if restr.get("required"):
                        rel.add(num, nome, "obrigatorio", "campo obrigatório vazio")
                    linha[nome] = None
                    continue
                try:
                    valor = converter(texto, campo.get("type", "string"))
                except ValueError as e:
                    rel.add(num, nome, "tipo", f"esperado {campo.get('type')}: {e}", valor=texto)
                    linha[nome] = None
                    continue
                linha[nome] = valor
                if "enum" in restr and texto not in [str(v) for v in restr["enum"]]:
                    rel.add(num, nome, "dominio", f"valor fora da lista permitida {restr['enum']}", valor=texto)
                if "pattern" in restr and not re.fullmatch(restr["pattern"], texto):
                    rel.add(num, nome, "formato", f"não segue o padrão {restr['pattern']}", valor=texto)
                if "minLength" in restr and len(texto) < restr["minLength"]:
                    rel.add(num, nome, "tamanho", f"menos de {restr['minLength']} caracteres", valor=texto)
                if "maxLength" in restr and len(texto) > restr["maxLength"]:
                    rel.add(num, nome, "tamanho", f"mais de {restr['maxLength']} caracteres", valor=texto)
                for lim, op, txt in (("minimum", "<", "menor que"), ("maximum", ">", "maior que")):
                    if lim in restr:
                        ref = converter(str(restr[lim]), campo.get("type", "string"))
                        if OPERADORES[op](valor, ref):
                            rel.add(num, nome, "faixa", f"{txt} {restr[lim]}", valor=texto)
                if nome in vistos_unicos:
                    if texto in vistos_unicos[nome]:
                        rel.add(num, nome, "unico", f"valor repetido (já aparece na linha {vistos_unicos[nome][texto]})", valor=texto)
                    else:
                        vistos_unicos[nome][texto] = num

            # 3) chave primária: identifica cada linha uma única vez
            if chave_primaria:
                pk = tuple(bruto.get(c, "").strip() for c in chave_primaria)
                if pk in vistos_pk:
                    rel.add(num, "+".join(chave_primaria), "chave_primaria",
                            f"linha duplicada: mesma chave da linha {vistos_pk[pk]}", valor=" | ".join(pk))
                else:
                    vistos_pk[pk] = num

            # 4) regras entre campos
            for regra in esquema.get("x-regras", []):
                aplicar_regra(regra, linha, bruto, num, rel)

    if n_linhas == 0:
        rel.add(None, "*", "vazio", "arquivo sem linhas de dados")
    return rel, n_linhas


def aplicar_regra(regra, linha, bruto, num, rel):
    """linha: valores convertidos (None se vazio ou inválido); bruto: textos originais, para o relatório."""
    tipo, grav, rid = regra["tipo"], regra.get("gravidade", "erro"), regra.get("id", regra["tipo"])
    desc = regra.get("descricao", "")
    if tipo == "comparacao":
        a = linha.get(regra["campo"])
        b = linha.get(regra["outro"]) if "outro" in regra else regra.get("valor")
        if a is None or b is None:
            return
        if not OPERADORES[regra["operador"]](a, b):
            rel.add(num, regra["campo"], rid, desc or f"{regra['campo']} {regra['operador']} {regra.get('outro', regra.get('valor'))} não se cumpre",
                    grav, (bruto.get(regra["campo"]) or "").strip())
    elif tipo == "faixa":
        v = linha.get(regra["campo"])
        if v is None:
            return
        if ("minimo" in regra and v < regra["minimo"]) or ("maximo" in regra and v > regra["maximo"]):
            rel.add(num, regra["campo"], rid, desc or f"fora da faixa plausível {regra.get('minimo')}–{regra.get('maximo')}", grav,
                    (bruto.get(regra["campo"]) or "").strip())
    elif tipo == "condicional":
        se = regra["se"]
        if linha.get(se["campo"]) is not None and str(linha[se["campo"]]) in [str(v) for v in se["valores"]]:
            for campo in regra["entao_obrigatorios"]:
                if not (bruto.get(campo) or "").strip():  # vazio de fato; valor inválido já foi apontado no tipo
                    rel.add(num, campo, rid, desc or f"obrigatório quando {se['campo']} = {linha[se['campo']]}", grav)
    else:
        raise ValueError(f"tipo de regra desconhecido no esquema: {tipo}")


def imprimir(rel, n_linhas, caminho):
    t = rel.totais()
    print(f"Arquivo: {caminho}")
    print(f"Linhas de dados: {n_linhas}  |  erros: {t['erro']}  |  alertas: {t['alerta']}")
    if not rel.problemas:
        print("Nenhum problema encontrado.")
        return
    print()
    print(f"{'linha':>6}  {'gravidade':9}  {'campo':24}  {'regra':18}  mensagem")
    for p in rel.problemas:
        lin = "" if p["linha"] is None else p["linha"]
        val = f"  [valor: {p['valor']}]" if p["valor"] not in (None, "") else ""
        print(f"{lin:>6}  {p['gravidade']:9}  {p['campo'][:24]:24}  {p['regra'][:18]:18}  {p['mensagem']}{val}")
    print()
    print("RESULTADO:", "REPROVADO (há erros bloqueantes)" if t["erro"] else "APROVADO" + (" com alertas" if t["alerta"] else ""))


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    with open(args[0], encoding="utf-8") as f:
        esquema = json.load(f)
    rel, n = validar(esquema, args[1])
    if "--json" in argv:
        print(json.dumps({"arquivo": args[1], "linhas": n, "totais": rel.totais(), "problemas": rel.problemas},
                         ensure_ascii=False, indent=2))
    else:
        imprimir(rel, n, args[1])
    return 1 if rel.totais()["erro"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
