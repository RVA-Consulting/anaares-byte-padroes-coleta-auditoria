"""Testes do validador e dos exemplos. Rode da raiz do repositório: python3 -m unittest discover ferramentas"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validar import validar  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(RAIZ, "exemplos")

ESQUEMA = {
    "primaryKey": ["id"],
    "fields": [
        {"name": "id", "type": "string", "constraints": {"required": True}},
        {"name": "valor", "type": "number", "constraints": {"minimum": 0}},
        {"name": "inicio", "type": "date"},
        {"name": "fim", "type": "date"},
        {"name": "tipo", "type": "string", "constraints": {"enum": ["A", "B"]}},
        {"name": "obs", "type": "string"},
    ],
    "x-regras": [
        {"id": "R1", "tipo": "comparacao", "campo": "fim", "operador": ">=", "outro": "inicio"},
        {"id": "R2", "tipo": "condicional", "se": {"campo": "tipo", "valores": ["B"]}, "entao_obrigatorios": ["obs"]},
        {"id": "R3", "tipo": "faixa", "campo": "valor", "maximo": 100, "gravidade": "alerta"},
    ],
}


def rodar(linhas, esquema=ESQUEMA):
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")
    try:
        rel, _ = validar(esquema, f.name)
        return {(p["linha"], p["regra"]) for p in rel.problemas}, rel.totais()
    finally:
        os.unlink(f.name)


class TestValidador(unittest.TestCase):
    CAB = "id;valor;inicio;fim;tipo;obs"

    def test_arquivo_valido(self):
        probs, t = rodar([self.CAB, "1;10.5;2026-01-01;2026-01-02;A;"])
        self.assertEqual(t, {"erro": 0, "alerta": 0}, probs)

    def test_tipos_e_restricoes(self):
        probs, _ = rodar([self.CAB, "1;10,5;01/01/2026;2026-01-02;C;", ";-1;2026-01-01;2026-01-01;A;"])
        for esperado in [(2, "tipo"), (2, "dominio"), (3, "obrigatorio"), (3, "faixa")]:
            self.assertIn(esperado, probs)

    def test_chave_duplicada(self):
        probs, _ = rodar([self.CAB, "1;1;;;A;", "1;2;;;A;"])
        self.assertIn((3, "chave_primaria"), probs)

    def test_regras(self):
        probs, t = rodar([self.CAB, "1;500;2026-01-05;2026-01-01;B;"])
        self.assertIn((2, "R1"), probs)
        self.assertIn((2, "R2"), probs)
        self.assertIn((2, "R3"), probs)
        self.assertEqual(t, {"erro": 2, "alerta": 1})

    def test_coluna_faltando(self):
        probs, _ = rodar(["id;valor", "1;2"])
        self.assertIn((1, "estrutura"), probs)


class TestExemplos(unittest.TestCase):
    """Os exemplos são parte da documentação: amostras válidas passam, amostras com erros não."""

    CASOS = [
        ("energia-continuidade", "esquema-interrupcoes.json", "amostra-interrupcoes.csv", True),
        ("energia-continuidade", "esquema-indicadores.json", "amostra-indicadores.csv", True),
        ("energia-continuidade", "esquema-interrupcoes.json", "amostra-interrupcoes-com-erros.csv", False),
        ("saneamento-cloro-residual", "esquema-amostras.json", "amostra-amostras.csv", True),
        ("saneamento-cloro-residual", "esquema-plano.json", "amostra-plano.csv", True),
        ("saneamento-cloro-residual", "esquema-amostras.json", "amostra-amostras-com-erros.csv", False),
    ]

    def test_amostras(self):
        for pasta, esq, csv, valido in self.CASOS:
            with self.subTest(arquivo=csv):
                with open(os.path.join(EX, pasta, esq), encoding="utf-8") as f:
                    rel, n = validar(json.load(f), os.path.join(EX, pasta, csv))
                self.assertGreater(n, 0)
                self.assertEqual(rel.totais()["erro"] == 0, valido, rel.problemas)

    def test_modelo_em_branco_e_json_valido(self):
        with open(os.path.join(RAIZ, "modelos", "esquema.json"), encoding="utf-8") as f:
            self.assertIn("fields", json.load(f))

    def test_scripts_de_auditoria(self):
        for pasta, achados in (("energia-continuidade", 3), ("saneamento-cloro-residual", 2)):
            with self.subTest(pasta=pasta):
                saida = subprocess.run([sys.executable, os.path.join(EX, pasta, "teste_auditoria.py")],
                                       capture_output=True, text=True, check=True).stdout
                self.assertIn(f"Total de achados: {achados}", saida)


if __name__ == "__main__":
    unittest.main()
