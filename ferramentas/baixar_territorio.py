"""
Baixa dados territoriais PÚBLICOS dos 853 municípios de Minas Gerais e grava territorio_mg.json.

Só é preciso executar para atualizar o arquivo, que já acompanha o projeto: o gerador do
catálogo lê o JSON e não acessa a rede. Usa só a biblioteca padrão.
Uso: python baixar_territorio.py

Fontes: IBGE (servicodados.ibge.gov.br) e Ipeadata (ipeadata.gov.br)
  - Localidades: código, nome e mesorregião
  - Tabela 6579: população residente estimada
  - Tabela 4714: área da unidade territorial (Censo 2022)
  - Tabela 9514: população por sexo e idade (Censo 2022)
  - Indicador 47001: PIB per capita, a preços correntes
  - Série ADH_IDHM do Ipeadata: IDHM 2010 (Atlas do Desenvolvimento Humano: PNUD, Ipea e FJP)
"""
from __future__ import annotations

import gzip
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://servicodados.ibge.gov.br/api"
IPEA = "https://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='ADH_IDHM')"
SAIDA = Path(__file__).resolve().parent / "territorio_mg.json"
UF = 31
ANO_POP, ANO_PIB = "2026", "2023"
FAIXAS = {"14 a 17": range(14, 18), "18 a 24": range(18, 25), "25 a 39": range(25, 40), "40 a 59": range(40, 60), "60 ou mais": range(60, 200)}


def baixar(caminho):
    pedido = urllib.request.Request(caminho if caminho.startswith("https:") else API + caminho, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(pedido, timeout=180) as r:
        corpo = r.read()
        return json.loads(gzip.decompress(corpo) if r.headers.get("Content-Encoding") == "gzip" else corpo)


def agregado(tabela, periodo, variavel, extra=""):
    """{código do município: valor} de uma tabela do SIDRA, para toda a UF."""
    r = baixar(f"/v3/agregados/{tabela}/periodos/{periodo}/variaveis/{variavel}?localidades=N6%5BN3%5B{UF}%5D%5D{extra}")
    return [(res["classificacoes"], {s["localidade"]["id"]: s["serie"][periodo] for s in res["series"]}) for res in r[0]["resultados"]]


def idade_em_anos(nome):
    """'14 anos' -> 14; '100 anos ou mais' -> 100; faixas e meses -> None."""
    p = nome.split()
    return int(p[0]) if len(p) >= 2 and p[0].isdigit() and p[1] in ("ano", "anos") else None


def main():
    municipios = {str(m["id"]): {"codigo": str(m["id"]), "nome": m["nome"], "mesorregiao": m["microrregiao"]["mesorregiao"]["nome"]}
                  for m in baixar(f"/v1/localidades/estados/{UF}/municipios")}
    codigos = sorted(municipios)

    for cod, v in agregado(6579, ANO_POP, 9324)[0][1].items():
        municipios[cod]["populacao"] = int(v)
    for cod, v in agregado(4714, "2022", 6318)[0][1].items():
        municipios[cod]["area_km2"] = float(v)

    # este indicador usa o código de seis dígitos, sem o verificador
    completo = {c[:6]: c for c in codigos}
    lotes = ["%7C".join(codigos[i:i + 50]) for i in range(0, len(codigos), 50)]
    with ThreadPoolExecutor(4) as fila:
        for resposta in fila.map(lambda lote: baixar(f"/v1/pesquisas/indicadores/47001/resultados/{lote}"), lotes):
            for r in resposta[0]["res"]:
                municipios[completo[r["localidade"]]]["pib_per_capita"] = float(r["res"][ANO_PIB])
    for r in baixar(IPEA)["value"]:
        if r["NIVNOME"] == "Municípios" and r["VALDATA"].startswith("2010") and r["TERCODIGO"] in municipios:
            municipios[r["TERCODIGO"]]["idhm"] = r["VALVALOR"]

    categorias = next(c for c in baixar("/v3/agregados/9514/metadados")["classificacoes"] if c["id"] == 287)["categorias"]
    anos = {c["id"]: idade_em_anos(c["nome"]) for c in categorias}
    pedidos = []
    for faixa, idades in FAIXAS.items():
        ids = [k for k, a in anos.items() if a in idades]
        pedidos += [(faixa, ",".join(map(str, ids[i:i + 8]))) for i in range(0, len(ids), 8)]
    with ThreadPoolExecutor(4) as fila:
        consulta = lambda p: (p[0], agregado(9514, "2022", 93, f"&classificacao=2%5B4,5%5D%7C287%5B{p[1]}%5D"))
        for faixa, resultado in fila.map(consulta, pedidos):
            for classes, serie in resultado:
                sexo = "M" if "4" in next(c for c in classes if c["id"] == "2")["categoria"] else "F"
                for cod, v in serie.items():
                    alvo = municipios[cod].setdefault("faixas", {}).setdefault(faixa, {"F": 0, "M": 0})
                    alvo[sexo] += int(v) if v.isdigit() else 0

    lista = [municipios[c] for c in codigos]
    campos = {"populacao", "area_km2", "pib_per_capita", "idhm", "faixas"}
    incompletos = {m["nome"]: sorted(campos - m.keys()) for m in lista if campos - m.keys()}
    assert len(lista) == 853 and not incompletos, incompletos
    pacote = {"fonte": "IBGE; IDHM: Ipeadata", "populacao": f"Estimativas {ANO_POP}", "area": "Censo 2022", "faixas": "Censo 2022",
              "pib_per_capita": f"PIB dos Municípios {ANO_PIB}", "idhm": "2010 (PNUD, Ipea e FJP)", "municipios": lista}
    texto = json.dumps(pacote, ensure_ascii=False, separators=(",", ":")).replace('{"codigo"', '\n{"codigo"')
    SAIDA.write_text(texto + "\n", encoding="utf-8", newline="\n")
    print(f"{len(lista)} municípios gravados em {SAIDA.name}")


if __name__ == "__main__":
    main()
