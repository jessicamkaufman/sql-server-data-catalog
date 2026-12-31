"""
Gera js/dados.js a partir do modelo fictício (modelo.py).

Etapas: interpreta o modelo, gera dados sintéticos determinísticos, carrega em SQLite,
cria as views, valida tipos, chaves e regras de negócio, gera e EXECUTA as consultas
de exemplo e, só se tudo passar, exporta. Os dados dos municípios são públicos (IBGE).
Só usa a biblioteca padrão; não acessa rede nem banco de dados externo.
Uso: python gerar_catalogo.py            gera e grava js/dados.js
     python gerar_catalogo.py --validar  refaz tudo e compara com js/dados.js, sem gravar
"""
from __future__ import annotations

import json
import random
import re
import sqlite3
import sys
import unicodedata
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo import BANCOS, GLOSSARIO, TABELAS, VIEWS  # noqa: E402
import realismo  # noqa: E402

SAIDA = Path(__file__).resolve().parent.parent / "js" / "dados.js"
COLETA = datetime(2026, 12, 23, 6, 0)
HOJE = COLETA.date()
LINHAS_GERADAS = 60
rnd = random.Random(20261223)

# ---------------------------------------------------------------------- convenção de nomes -> tipo
TIPOS = {"id": "INT", "cd": "VARCHAR(20)", "nm": "NVARCHAR(120)", "ds": "NVARCHAR(500)", "tx": "NVARCHAR(MAX)",
         "dt": "DATE", "dh": "DATETIME2(0)", "hr": "TIME(0)", "vl": "DECIMAL(18,2)", "qt": "INT", "pc": "DECIMAL(5,2)",
         "fl": "BIT", "tp": "VARCHAR(30)", "st": "VARCHAR(30)", "sg": "VARCHAR(10)", "nr": "INT", "an": "SMALLINT",
         "md": "DECIMAL(5,2)", "nt": "DECIMAL(5,2)", "guid": "UNIQUEIDENTIFIER", "arq": "VARBINARY(MAX)", "sk": "INT"}
ESPECIAIS = {"nr_cpf": "CHAR(14)", "nr_cpf_responsavel": "CHAR(14)", "nr_telefone": "VARCHAR(20)",
             "ds_email": "VARCHAR(150)", "ds_email_corporativo": "VARCHAR(150)", "ds_email_contato": "VARCHAR(150)"}

# ---------------------------------------------------------------------- descrições a partir do nome
ACENTOS = dict(p.split(":") for p in """
academico:acadêmico acessivel:acessível adesao:adesão admissao:admissão admissoes:admissões aliquota:alíquota
alteracao:alteração analise:análise aplicacao:aplicação aquisicao:aquisição area:área autorizacao:autorização
auxilio:auxílio avaliacao:avaliação avaliacoes:avaliações beneficio:benefício beneficio:benefício calculo:cálculo
capacitacao:capacitação captacao:captação comentario:comentário competencia:competência competencias:competências
concessao:concessão conclusao:conclusão concluidas:concluídas conteudo:conteúdo contribuicao:contribuição
conversao:conversão coordenacao:coordenação coparticipacao:coparticipação criacao:criação deficiencia:deficiência
depreciacao:depreciação descricao:descrição devolucao:devolução digitavel:digitável diario:diário divida:dívida
dominio:domínio duracao:duração emissao:emissão emprestimos:empréstimos emprestimo:empréstimo endereco:endereço
exercicio:exercício execucao:execução expiracao:expiração extracao:extração etaria:etária fisica:física
formula:fórmula frequencia:frequência habilitacao:habilitação horario:horário inadimplencia:inadimplência
inauguracao:inauguração inicio:início inscricao:inscrição inscricoes:inscrições instituicao:instituição
integracao:integração interacao:interação liberacao:liberação liquido:líquido localizacao:localização
matricula:matrícula matriculas:matrículas medio:médio media:média mes:mês minimas:mínimas minima:mínima
maxima:máxima movimentacao:movimentação municipio:município necessidade:necessidade negociacao:negociação
numero:número objetivo:objetivo observacao:observação obrigatoria:obrigatória obrigatorio:obrigatório
ocupacao:ocupação opcao:opção orcamento:orçamento orcado:orçado orcamentaria:orçamentária os:ordem_de_serviço
participacao:participação periodicidade:periodicidade periodo:período permanencia:permanência populacao:população
pontuacao:pontuação posicoes:posições pratica:prática praticas:práticas preco:preço presenca:presença
presencas:presenças previsao:previsão producao:produção publicacao:publicação rescisao:rescisão
recomendacao:recomendação referencia:referência remuneracao:remuneração renovacoes:renovações
responsavel:responsável revogacao:revogação saida:saída salario:salário satisfacao:satisfação seguranca:segurança
servico:serviço servicos:serviços sessao:sessão situacao:situação solicitacao:solicitação solucao:solução
substituicao:substituição tecnico:técnico titulacao:titulação transacao:transação transferencias:transferências
ultimo:último ultima:última unitario:unitário usuario:usuário utilidade:utilidade utilidades:utilidades
validacao:validação verificacao:verificação versao:versão vigencia:vigência vinculo:vínculo apolice:apólice
manutencao:manutenção raca:raça domicilio:domicílio proxima:próxima ate:até km2:km² m2:m² idh:IDH pib:PIB
cpf:CPF cnpj:CNPJ cep:CEP isbn:ISBN lgpd:LGPD mfa:MFA ead:EAD xml:XML url:URL sql:SQL json:JSON iss:ISS
cid:CID nps:NPS sla:SLA email:e-mail saude:saúde convocacao:convocação titulo:título convenio:convênio modulo:módulo
comercio:comércio industria:indústria agropecuaria:agropecuária construcao:construção educacao:educação
superior:superior urbanizacao:urbanização alfabetizacao:alfabetização informalidade:informalidade
arrecadacao:arrecadação servicos:serviços frequencia:frequência competencia:competência revisao:revisão
documentacao:documentação historico:histórico vaga:vaga apresentacao:apresentação conciliado:conciliado
acao:ação aceitavel:aceitável aderencia:aderência agencia:agência analitica:analítica aprovacao:aprovação atribuida:atribuída
cartao:cartão certificacao:certificação classificacao:classificação comunicacao:comunicação concluida:concluída construida:construída
creditos:créditos critica:crítica debitos:débitos desativacao:desativação diarias:diárias diarios:diários efetivacao:efetivação
especifica:específica estagio:estágio estagios:estágios evasao:evasão fabricacao:fabricação horaria:horária implantacao:implantação
indice:índice indisponivel:indisponível invalidos:inválidos lancamento:lançamento licencas:licenças maximas:máximas maximo:máximo
medicao:medição medicoes:medições minimo:mínimo nivel:nível operacao:operação posicao:posição prerequisito:pré-requisito
quitacao:quitação rematriculas:rematrículas reposicao:reposição resolucao:resolução reuniao:reunião serie:série titulos:títulos
util:útil visivel:visível
""".split())
PREFIXOS = {"id": "Identificador de", "cd": "Código de", "nm": "Nome de", "ds": "Descrição de", "tx": "Texto de",
            "dt": "Data de", "dh": "Data e hora de", "hr": "Horário de", "vl": "Valor de", "qt": "Quantidade de",
            "pc": "Percentual de", "fl": "Indica (1 = sim):", "tp": "Tipo de", "st": "Situação", "sg": "Sigla de",
            "nr": "Número de", "an": "Ano de", "md": "Média de", "nt": "Nota de", "guid": "GUID de", "arq": "Arquivo de",
            "sk": "Chave substituta de"}
ADJETIVOS = set("total bruto liquido previsto prevista realizado mensal anual final pago orcado suplementado unitario "
                "recebido investido executado residual acordado contratado estimado real atual observado original "
                "maxima obtida atribuida base social fantasia mediano".split())


def rotulo(obj):
    return f'{obj["banco"]}.{obj["schema"]}.{obj["nome"]}'


def do(entidade):
    art, resto = entidade.split(" ", 1)
    return {"a": "da ", "o": "do "}[art] + resto


FIXAS = {
    "dh_cadastro": "Data e hora de inclusão do registro.", "dh_alteracao": "Data e hora da última alteração do registro.",
    "dh_atualizacao": "Data e hora da última atualização de negócio {do}.", "nm_usuario_alteracao": "Usuário responsável pela última alteração.",
    "cd_sistema_origem": "Sistema que originou o registro.", "ds_email": "E-mail de contato {do}.",
    "ds_email_corporativo": "E-mail corporativo {do}.", "ds_email_contato": "E-mail da pessoa de contato {do}.",
    "fl_ativo": "Indica se o registro está ativo (1 = sim).", "fl_ativa": "Indica se o registro está ativo (1 = sim).",
    "an_ano": "Ano civil.", "an_referencia": "Ano a que se referem os dados {do}.", "cd_competencia": "Competência (AAAA-MM) {do}.",
    "ds_formula_calculo": "Fórmula de cálculo {do}.", "ds_fonte_dados": "Fonte dos dados usados no cálculo {do}.",
    "guid_integracao": "Identificador global usado nas integrações.", "rv_registro": "Versão da linha, para controle de concorrência.",
    "nr_cpf": "CPF {do} (fictício e inválido).", "nr_cnpj": "CNPJ {do} (fictício e inválido).",
}


def sem_acento(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().replace(" de ", " ")


def descrever(col, obj):
    if col in FIXAS:
        return FIXAS[col].format(do=do(obj["entidade"]))
    partes = col.split("_")
    pre = partes[0]
    ent = obj["entidade"]
    if pre not in PREFIXOS or len(partes) < 2:
        return f"Atributo {col} {do(ent)}."
    resto = " ".join(ACENTOS.get(p, p) for p in partes[1:]).replace("_", " ")
    base = PREFIXOS[pre]
    if partes[1] in ADJETIVOS:
        base = base.removesuffix(" de")
    nucleo = ent.split(" ", 1)[1]
    if base.endswith(" de") and sem_acento(nucleo).startswith(sem_acento(resto)):
        return f"{base[:-3]} {do(ent)}."
    if pre == "st":
        return f"Situação {do(ent)}."
    if pre == "fl" or nucleo in resto:
        return f"{base} {resto}."
    return f"{base} {resto} {do(ent)}."


# ---------------------------------------------------------------------- interpretação do modelo
def tokens(spec):
    saida, atual, nivel = [], "", 0
    for ch in spec:
        nivel += ch in "{[("
        nivel -= ch in "}])"
        if ch == " " and nivel == 0:
            if atual:
                saida.append(atual)
            atual = ""
        else:
            atual += ch
    return saida + ([atual] if atual else [])


CLASSES = {"P": "Dado pessoal", "S": "Pessoal sensível", "C": "Confidencial"}


def interpretar(tok, obj):
    m = re.match(r"^([A-Za-z0-9_]+)", tok)
    nome, resto = m.group(1), tok[m.end():]
    c = {"nome": nome, "tipo": None, "ref": None, "pk": False, "nulo": False, "classe": None, "unica": False,
         "valores": None, "cond": None, "formula": None, "copia": None}
    while resto:
        if (m := re.match(r"^:([A-Z0-9]+(?:\([0-9A-Z,]+\))?)", resto)):
            c["tipo"] = m.group(1)
        elif (m := re.match(r"^>([A-Za-z0-9_.]+)", resto)):
            c["ref"] = m.group(1)
        elif (m := re.match(r"^\*", resto)):
            c["pk"] = True
        elif (m := re.match(r"^\?", resto)):
            c["nulo"] = True
        elif (m := re.match(r"^!([PSCU])", resto)):
            if m.group(1) == "U":
                c["unica"] = True
            else:
                c["classe"] = CLASSES[m.group(1)]
        elif (m := re.match(r"^\{([^}]*)\}", resto)):
            c["valores"] = m.group(1).split("|")
        elif (m := re.match(r"^\[([^=]+)=([^\]]*)\]", resto)):
            c["cond"], c["nulo"] = (m.group(1), m.group(2).split("|")), True
        elif (m := re.match(r"^~(.*)$", resto)):
            expr = m.group(1)
            if (classe := re.search(r"!([PSC])$", expr)):
                c["classe"], expr = CLASSES[classe.group(1)], expr[:-2]
            c["formula"] = expr
        elif (m := re.match(r"^<([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)", resto)):
            c["copia"] = (m.group(1), m.group(2))
        else:
            raise ValueError(f"token inválido em {rotulo(obj)}: {tok}")
        resto = resto[m.end():]
    if c["classe"] is None and (nome in ("nr_cpf", "dt_nascimento") or nome.startswith(("nm_aluno", "nm_colaborador"))):
        c["classe"] = "Dado pessoal"
    if c["tipo"] is None and not c["ref"]:
        c["tipo"] = ESPECIAIS.get(nome) or TIPOS.get(nome.split("_")[0])
        assert c["tipo"], f"sem tipo: {rotulo(obj)}.{nome}"
    return c


def resolver_ref(ref, obj):
    partes = ref.split(".")
    if len(partes) == 3:
        cand = [t for t in TABELAS if rotulo(t) == ref]
    elif len(partes) == 2:
        cand = [t for t in TABELAS if [t["schema"], t["nome"]] == partes and t["banco"] == obj["banco"]]
    else:
        cand = [t for t in TABELAS if t["nome"] == ref and t["banco"] == obj["banco"]]
        cand = [t for t in cand if t["schema"] == obj["schema"]] or cand
    assert len(cand) == 1, f"referência não resolvida: {ref} em {rotulo(obj)}"
    return cand[0]


def preparar():
    ids = [rotulo(t) for t in TABELAS] + [rotulo(v) for v in VIEWS]
    assert len(ids) == len(set(ids)), "objetos duplicados"
    for t in TABELAS:
        t["id"], t["tipo"] = rotulo(t), "TABELA"
        t["cols"] = [interpretar(x, t) for x in tokens(t["spec"])]
        nomes = [c["nome"] for c in t["cols"]]
        assert len(nomes) == len(set(nomes)), f"coluna duplicada: {t['id']}"
        if not any(c["pk"] for c in t["cols"]) and nomes[0].startswith("id_") and t["schema"] != "stg":
            t["cols"][0]["pk"] = True
        for c in t["cols"]:
            if c["ref"]:
                c["alvo"] = resolver_ref(c["ref"], t)
    for _ in range(3):  # o tipo da FK é o da chave referenciada
        for t in TABELAS:
            for c in t["cols"]:
                if c["ref"]:
                    pk = [x for x in c["alvo"]["cols"] if x["pk"]]
                    assert len(pk) == 1, f"FK para chave composta: {t['id']}.{c['nome']}"
                    c["col_alvo"], c["tipo"] = pk[0]["nome"], pk[0]["tipo"]


def ordenar():
    feitos, ordem, pilha = set(), [], set()

    def visitar(t):
        if t["id"] in feitos:
            return
        assert t["id"] not in pilha, f"ciclo em {t['id']}"
        pilha.add(t["id"])
        for c in t["cols"]:
            if c["ref"] and c["alvo"] is not t:
                visitar(c["alvo"])
        pilha.discard(t["id"])
        feitos.add(t["id"])
        ordem.append(t)

    for t in TABELAS:
        visitar(t)
    return ordem


# ---------------------------------------------------------------------- dados sintéticos
PRENOMES = "Alana Bento Caio Dara Elis Fábio Gaia Heitor Iara Jonas Kaila Lauro Maíra Nilo Olívia Pietro Quitéria Raul Sofia Tales Uiara Vicente Yara Zeca".split()
SOBRENOMES = "Alvorada Serrano Valverde Montanari Ribeirinho Campestre Luzardo Aroeira Pedreira Marítimo Florentino Boaventura".split()
MESES = "Janeiro Fevereiro Março Abril Maio Junho Julho Agosto Setembro Outubro Novembro Dezembro".split()
SEMANA = "Segunda-feira Terça-feira Quarta-feira Quinta-feira Sexta-feira Sábado Domingo".split()
FRASES = ["Registro criado para a demonstração", "Informação conferida pela área responsável", "Sem ressalvas no período",
          "Revisão prevista para o próximo ciclo", "Atendido conforme o procedimento padrão", "Aguardando complemento",
          "Ajuste realizado após conferência", "Situação acompanhada pela coordenação"]
FUTURAS = ("fim", "prazo", "vencimento", "validade", "previst", "proxima", "encerramento", "garantia", "desativacao")


def pessoa(i):
    a, b = (i * 5 + 3) % len(SOBRENOMES), (i * 7 + 1) % len(SOBRENOMES)
    b = (b + 1) % len(SOBRENOMES) if a == b else b
    return f"{PRENOMES[i % len(PRENOMES)]} {SOBRENOMES[a]} {SOBRENOMES[b]}"


def documento_valido(numero):
    """Confere os dígitos verificadores de CPF (11) ou CNPJ (14)."""
    n = [int(x) for x in re.sub(r"\D", "", numero)]
    if len(n) not in (11, 14) or len(set(n)) == 1:
        return False
    for corte in (len(n) - 2, len(n) - 1):
        pesos = range(corte + 1, 1, -1) if len(n) == 11 else [2 + (corte - 1 - i) % 8 for i in range(corte)]
        if (sum(a * b for a, b in zip(n, pesos)) * 10 % 11) % 10 != n[corte]:
            return False
    return True


def invalidar(numero):
    """Troca os dígitos verificadores quando o número sorteado seria válido por acaso."""
    return numero[:-2] + "11" if documento_valido(numero) else numero


def limite(tipo):
    m = re.search(r"\((\d+)", tipo)
    return int(m.group(1)) if m else None


def valor(t, c, i, linha, base):
    """Valor sintético de uma coluna sem chave, respeitando tipo e nome."""
    nome, tipo = c["nome"].lower(), c["tipo"]
    pre = nome.split("_")[0]
    ent = t["entidade"].split(" ", 1)[1]
    n = limite(tipo)
    if c["valores"]:
        v = rnd.choice(c["valores"]) if i >= len(c["valores"]) else c["valores"][(i + len(nome)) % len(c["valores"])]
        return int(v) if tipo in ("TINYINT", "INT", "SMALLINT") else v
    if tipo == "BIT":
        if nome in ("fl_ativo", "fl_ativa", "fl_atual"):
            return int(i % 9 != 7)
        return int(rnd.random() < (.8 if re.search("presente|consentimento|entregue|conciliado|aprovado|concluiu|util", nome) else .35))
    if tipo.startswith("VARBINARY") or tipo == "IMAGE":
        tam = min(n or 8, 12)
        return "0x" + "".join(rnd.choice("0123456789ABCDEF") for _ in range(tam * 2))
    if tipo == "UNIQUEIDENTIFIER":
        return str(uuid.UUID(int=rnd.getrandbits(128), version=4)).upper()
    if tipo.startswith(("DATE", "SMALLDATETIME")):
        if "nasc" in nome:
            d = date(1968, 1, 1) + timedelta(days=rnd.randrange(14600))
        elif any(k in nome for k in FUTURAS):
            d = base + timedelta(days=rnd.randint(30, 300))
        elif re.search("quitacao|pagamento", nome) and linha.get("dt_vencimento"):
            d = min(HOJE, date.fromisoformat(linha["dt_vencimento"]) - timedelta(days=rnd.randint(0, 6)))
        elif re.search("atualizacao|resposta|retorno|conclusao|fechamento|quitacao|devolucao|rescisao|validacao|aprovacao|_alt", nome):
            d = min(HOJE - timedelta(days=1), base + timedelta(days=rnd.randint(1, 25)))
        else:
            d = base
        if tipo == "DATE":
            return d.isoformat()
        return f"{d.isoformat()} {rnd.randint(7, 21):02d}:{rnd.randrange(60):02d}:{rnd.randrange(60):02d}"
    if tipo.startswith("TIME"):
        h = linha.setdefault("_h", rnd.randint(7, 18))
        return f"{h + (3 if re.search('fim|saida', nome) else 0):02d}:{'30' if h % 2 else '00'}:00"
    if tipo in ("INT", "BIGINT", "SMALLINT", "TINYINT"):
        if pre == "an":
            return 2022 + i % 5
        if "nota_recomendacao" in nome:
            return rnd.randint(4, 10)
        faixas = {"carga_horaria": [40, 160, 240, 800, 1200], "qt_vagas": [20, 25, 30, 35, 40], "qt_parcelas": [1, 2, 5, 10, 12]}
        for chave, op in faixas.items():
            if chave in nome:
                return rnd.choice(op)
        curtas = {"pessoas": (1, 7), "renovacoes": (0, 3), "posicoes": (1, 5), "dependentes": (0, 4), "parcelas_cartao": (1, 12),
                  "tentativas": (0, 5), "horas_semanais": (20, 44), "turmas_previstas": (1, 4), "idade": (14, 21)}
        for chave, faixa in curtas.items():
            if chave in nome:
                return rnd.randint(*faixa)
        if pre == "nr":
            return 1 + i % 12
        return rnd.randint(14, 40) if tipo == "TINYINT" else rnd.randint(5, 900)
    if tipo.startswith(("DECIMAL", "NUMERIC")):
        casas = int(tipo.split(",")[1].rstrip(")"))
        if pre in ("nt", "md", "not"):
            return round(rnd.uniform(30, 80) if "nps" in nome else rnd.uniform(55, 99), casas)
        if pre in ("pc", "per"):
            faixa = (2, 5) if "aliquota" in nome else (5, 30) if re.search("desconto|evasao|inadimplencia|coparticipacao|peso", nome) else (55, 100)
            return round(rnd.uniform(*faixa), casas)
        if "idh" in nome:
            return round(rnd.uniform(.62, .84), 3)
        if re.search("multa|juros", nome):
            return round(rnd.uniform(0, 18), casas)
        if "desconto" in nome:
            return round(rnd.uniform(0, 300), casas)
        if pre in ("qt", "nr"):
            return round(rnd.uniform(1, 9 if "horas" in nome else 400), casas)
        return round(rnd.uniform(850, 4800), casas)
    # textos
    if nome == "nm_social" or nome == "nm_responsavel_legal":
        return pessoa(i + 11) if i % 9 == 3 else None
    if "logradouro" in nome or nome == "end_alu":
        return f"Rua {['das Acácias', 'do Horizonte', 'das Palmeiras', 'da Serra', 'do Lago', 'das Oficinas'][i % 6]}"[:n]
    if "bairro" in nome:
        return ["Centro", "Jardim Aurora", "Vila Nobre", "Bela Serra", "Parque das Águas"][i % 5]
    if nome == "nr_endereco":
        return str(10 + i * 17 % 990)
    if "linha_digitavel" in nome:
        return "00000.00000 " + f"{i:05d}.{(i * 7919) % 1000000:06d}"
    if nome in ("nr_cpf", "nr_cpf_responsavel", "num_doc"):
        return invalidar(f"000.{100 + i:03d}.{(i * 37) % 1000:03d}-00")
    if nome == "nr_cnpj":
        return invalidar(f"00.{100 + i:03d}.{(i * 53) % 1000:03d}/0000-00")
    if "cep" in nome:
        return f"00000-{100 + i:03d}"
    if "telefone" in nome or nome.startswith("fon_"):
        return f"(00) 90000-{1000 + i:04d}"
    if "email" in nome or nome.startswith("eml"):
        return f"contato{i + 1:03d}@exemplo.invalid"
    if "url" in nome:
        return f"https://conteudo.exemplo.invalid/material/{i + 1:04d}"
    if "login" in nome or nome.startswith("usr_") or "usuario" in nome:
        return f"usuario{i + 1:03d}"
    if "competencia" in nome and pre == "cd" and n == 7:
        return f"2026-{1 + i % 12:02d}"
    if "ciclo" in nome and pre == "cd":
        return f"{2021 + i // 2 % 8}-{1 + i % 2}"
    if re.match(r"(nm|nom)_(aluno|alu|colaborador|lead|contato|autor|responsavel|mae|pai|social)", nome):
        return pessoa(i + len(nome))
    if pre in ("nm", "nom"):
        if nome == "nm_arquivo":
            return f"arquivo_{i + 1:04d}.pdf"
        if "objeto" in nome:
            return rotulo(TABELAS[(i * 7) % len(TABELAS)])[:n]
        if "coluna" in nome:
            return ["id_aluno", "dt_matricula", "vl_parcela", "nr_cpf", "st_turma"][i % 5]
        lista = t.get("valores") or t.get("nomes")
        if lista:
            texto = lista[i % len(lista)] + ["", " II", " III", " IV", " V", " VI"][i // len(lista)]
        else:
            texto = f"{ent.capitalize()} {i + 1:02d}"
        return texto[:n]
    if "sql_" in nome:
        return "SELECT COUNT(*) FROM objeto WHERE coluna IS NULL;"
    if "xml" in nome:
        return f"<nfse><numero>{i + 1}</numero></nfse>"
    if "json" in nome:
        return json.dumps({"origem": "lote", "sequencia": i + 1})
    if "hash" in nome:
        return "".join(rnd.choice("0123456789abcdef") for _ in range(n or 32))
    if "texto" in nome and "data" in nome:
        return base.strftime("%d/%m/%Y")
    if "texto" in nome and "valor" in nome:
        return f"{rnd.uniform(80, 900):.2f}".replace(".", ",")
    if pre in ("cd", "nr", "cod", "num"):
        sigla = "".join(x for x in t["nome"] if x.isupper())[:3] or "COD"
        if tipo.startswith("CHAR"):
            return f"{sigla}{i + 1:0{n}d}"[-n:]
        return f"{sigla}-{i + 1:05d}"[-(n or 20):]
    if pre == "sg":
        return f"{SOBRENOMES[i % 12][:2]}{i % 10}".upper()[: n or 10]
    if pre == "ds" and t.get("lookup"):
        return f"Classificação usada para registros de {t['valores'][i].lower()}."[:n]
    texto = rnd.choice(FRASES) + "."
    return texto[:n] if n else texto


def copiar_valor(c, linha, t, dados):
    origem, atributo = c["copia"]
    fonte = next(x for x in t["cols"] if x["nome"] == origem)
    if not fonte["ref"]:  # atributos de calendário derivados de uma data
        d = date.fromisoformat(linha[origem])
        return {"ano": d.year, "semestre": 1 if d.month <= 6 else 2, "trimestre": (d.month - 1) // 3 + 1,
                "mes": d.month, "nome_mes": MESES[d.month - 1], "dia_semana": SEMANA[d.weekday()]}[atributo]
    if linha[origem] is None:
        return None
    return next(r for r in dados[fonte["alvo"]["id"]] if r[fonte["col_alvo"]] == linha[origem])[atributo]


def calcular(formula, linha):
    if "|" in formula:  # "0|expr": zero na maior parte das vezes, ou o valor da expressão
        return int(rnd.random() < .5) and int(eval(formula.split("|", 1)[1], {}, dict(linha)))
    usadas = [k for k in linha if re.search(rf"\b{k}\b", formula)]
    if any(linha[k] is None for k in usadas):
        return None
    return eval(formula, {"round": round, "int": int, "min": min}, {**linha, "r": rnd.uniform(.35, 1.0)})


def pai(dados, t, coluna, l):
    c = next(x for x in t["cols"] if x["nome"] == coluna)
    return next(r for r in dados[c["alvo"]["id"]] if r[c["col_alvo"]] == l[coluna])


def entre(a, b):
    return a + timedelta(days=rnd.randint(0, max((b - a).days, 0)))


def coerencia(t, l, i, dados):
    """Regras entre um registro e o registro que ele referencia."""
    nome = t["nome"]
    if nome == "Matricula":
        turma = pai(dados, t, "id_turma", l)
        ini, fim = date.fromisoformat(turma["dt_inicio"]), date.fromisoformat(turma["dt_fim"])
        dm = min(ini - timedelta(days=rnd.randint(3, 40)), HOJE - timedelta(days=rnd.randint(2, 30)))
        # códigos de SituacaoMatricula: 1 pré, 2 ativa, 3 trancada, 4 concluída, 5 evadida, 6 cancelada, 7 transferida, 10 aguardando
        sit = {"Concluída": [4, 4, 4, 5, 4, 6, 4], "Em andamento": [2, 2, 3, 2, 5, 6, 2], "Planejada": [1, 10],
               "Cancelada": [6, 7]}[turma["st_turma"]]
        sit = sit[i % len(sit)]
        quando = fim if sit == 4 else dm if sit in (1, 2, 10) else entre(dm, min(fim, HOJE))
        l.update(id_situacao_matricula=sit, dt_matricula=dm.isoformat(), dt_situacao=quando.isoformat(),
                 dt_conclusao=fim.isoformat() if sit == 4 else None,
                 tp_motivo_saida=(l["tp_motivo_saida"] or "Trabalho") if sit in (5, 6) else None)
        if sit != 4:
            l["md_final"] = None
    elif nome == "Aula":
        diario = pai(dados, t, "id_diario", l)
        d = entre(date.fromisoformat(diario["dt_inicio"]), date.fromisoformat(diario["dt_fim"]))
        l["dt_aula"] = d.isoformat()
        l["st_aula"] = "Prevista" if d > HOJE else "Cancelada" if i % 11 == 7 else "Realizada"
    elif nome == "Parcela":
        contrato = pai(dados, t, "id_contrato", l)
        l["vl_parcela"] = round(contrato["vl_liquido"] / contrato["qt_parcelas"], 2)
        l["nr_parcela"] = 1 + i % contrato["qt_parcelas"]
    elif nome == "Recebimento":
        p = pai(dados, t, "id_parcela", l)
        l["vl_recebido"] = round(p["vl_parcela"] + p["vl_multa"] + p["vl_juros"], 2)
        l["dt_recebimento"] = p["dt_quitacao"]
    elif nome == "FatoReceita":
        p = pai(dados, t, "id_parcela", l)
        recebido = p["vl_parcela"] if p["st_parcela"] == "Paga" else 0
        l.update(vl_previsto=p["vl_parcela"], vl_recebido=recebido, vl_em_aberto=round(p["vl_parcela"] - recebido, 2))
    elif nome == "FatoMatricula":
        m = pai(dados, t, "id_matricula", l)
        l.update(fl_concluida=int(m["id_situacao_matricula"] == 4), fl_evadida=int(m["id_situacao_matricula"] == 5),
                 fl_bolsista=m["fl_bolsista"], pc_frequencia=m["pc_frequencia_acumulada"], md_final=m["md_final"])


def ajustar(l, i):
    """Coerência entre situação, datas e referências de um mesmo registro."""
    if "st_turma" in l:
        ini, fim = date.fromisoformat(l["dt_inicio"]), date.fromisoformat(l["dt_fim"])
        l["st_turma"] = "Cancelada" if i % 13 == 12 else "Planejada" if ini > HOJE else "Concluída" if fim < HOJE else "Em andamento"
    for chave, aberto, pago, vencido in (("st_parcela", "Em aberto", "Paga", "Vencida"), ("st_titulo", "Aberto", "Pago", "Aberto")):
        if chave in l and "dt_vencimento" in l:
            l[chave] = aberto if date.fromisoformat(l["dt_vencimento"]) > HOJE else vencido if i % 7 == 4 else pago
    if "dt_quitacao" in l and l.get("st_parcela") == "Paga" and l["dt_quitacao"] is None:
        l["dt_quitacao"] = l["dt_vencimento"]
    if "dt_pagamento" in l and l.get("st_titulo") == "Pago" and l["dt_pagamento"] is None:
        l["dt_pagamento"] = l["dt_vencimento"]
    if "st_inscricao" in l and "id_matricula" in l:
        if l["id_matricula"] is not None:
            l["st_inscricao"] = "Convertida"
        elif l["st_inscricao"] == "Convertida":
            l["st_inscricao"] = "Confirmada"
    if "cd_competencia" in l and l.get("dt_pagamento") and "vl_salario_base" in l:
        d = date.fromisoformat(l["dt_pagamento"]).replace(day=1) - timedelta(days=1)
        l["cd_competencia"] = d.strftime("%Y-%m")


def gerar():
    dados: dict[str, list[dict]] = {}
    bases: dict[str, dict] = {}
    for t in ordenar():
        n = len(t["valores"]) if t.get("lookup") else realismo.quantidade(t, dados, LINHAS_GERADAS)
        for c in t["cols"]:                                        # referência única: no máximo uma linha por registro-pai
            if c["unica"]:
                n = min(n, len(realismo.candidatos(t, c, dados[c["alvo"]["id"]], {}, dados)))
        linhas, usadas = [], set()
        pks = [c for c in t["cols"] if c["pk"]]
        composta = len(pks) > 1
        for i in range(n):
            linha, base = {}, date(2024, 2, 1) + timedelta(days=rnd.randrange(720))
            # chaves estrangeiras primeiro (definem a data de referência da linha).
            # As 12 primeiras linhas apontam para as 10 primeiras do pai: as amostras se cruzam.
            for tentativa in range(600):
                escolha = {}
                for c in [x for x in t["cols"] if x["ref"]]:
                    if c["alvo"] is t:
                        escolha[c["nome"]] = None if i < 3 else linhas[rnd.randrange(3)][c["col_alvo"]]
                        continue
                    alvo = realismo.candidatos(t, c, dados[c["alvo"]["id"]], escolha, dados)
                    if not alvo and c["nulo"]:
                        escolha[c["nome"]] = None
                        continue
                    if c["unica"] or (c["pk"] and not composta):
                        escolha[c["nome"]] = alvo[i % len(alvo)][c["col_alvo"]]
                        continue
                    teto = min(10, len(alvo)) if i < 12 else len(alvo)
                    pos = (i + len(c["nome"])) % teto if i < 12 and tentativa == 0 else rnd.randrange(teto)
                    escolha[c["nome"]] = alvo[pos][c["col_alvo"]]
                    if c["nulo"] and not c["cond"] and i % 6 == 4:
                        escolha[c["nome"]] = None
                chave = tuple(escolha.get(c["nome"], i) for c in pks)
                if not composta or chave not in usadas:
                    break
            assert not composta or chave not in usadas, f"chave composta esgotada: {t['id']}"
            usadas.add(chave)
            for c in t["cols"]:
                if c["ref"] and c["alvo"] is not t and escolha[c["nome"]] is not None and c["alvo"]["schema"] != "dim":
                    pai = bases[c["alvo"]["id"]].get(escolha[c["nome"]])
                    if pai and not c["alvo"].get("lookup"):
                        base = max(base, pai + timedelta(days=rnd.randint(0, 12)))
            base = min(base, HOJE - timedelta(days=30))

            for c in t["cols"]:
                nome = c["nome"]
                if c["ref"]:
                    v = escolha[nome]
                elif c["pk"] and composta and nome.startswith("an_"):  # ano desempata a chave composta
                    refs = [x["nome"] for x in pks if x["ref"]]
                    v = 2026 - sum(all(l[k] == escolha[k] for k in refs) for l in linhas)
                elif c["pk"] and c["tipo"] in ("INT", "BIGINT"):
                    v = i + 1
                elif c["pk"] and c["tipo"].startswith("VARCHAR"):
                    v = f"PAR_{i + 1:03d}"
                elif t["nome"] == "DimData" and nome == "dt_data":
                    v = (date(2026, 1, 5) + timedelta(days=i * 5)).isoformat()
                elif c["copia"]:
                    v = copiar_valor(c, linha, t, dados)
                elif c["formula"] is not None:
                    v = calcular(c["formula"], linha)
                else:
                    v = valor(t, c, i, linha, base)
                    # nulos espalhados, inclusive nas linhas da amostra
                    if c["nulo"] and not c["cond"] and (i * 7 + t["cols"].index(c) * 3) % 11 == 2:
                        v = None
                linha[nome] = v
            coerencia(t, linha, i, dados)
            ajustar(linha, i)
            realismo.acertar(t, linha, i, dados)
            for c in t["cols"]:  # só depois: a condição pode depender de coluna posterior
                if c["cond"] and str(linha[c["cond"][0]]) not in c["cond"][1]:
                    linha[c["nome"]] = None
            linha.pop("_h", None)
            linhas.append(linha)
            bases.setdefault(t["id"], {})[linha[t["cols"][0]["nome"]]] = base
        dados[t["id"]] = linhas
    dados.pop("_parcelas", None)
    dados.pop("_recebidas", None)
    return dados


# ---------------------------------------------------------------------- SQL
def q(oid):
    return oid.replace(".", "__")


def para_sqlite(sql):
    """Traduz o subconjunto de T-SQL usado aqui para SQLite."""
    top = re.search(r"\bTOP \((\d+)\)\s*", sql)
    if top:
        sql = sql.replace(top.group(0), "", 1)
    sql = re.sub(r"\b(Inova\w+)\.(\w+)\.(\w+)", r"\1__\2__\3", sql)
    sql = sql.replace("COUNT_BIG(", "COUNT(")
    return sql.rstrip().rstrip(";") + (f"\nLIMIT {top.group(1)}" if top else "")


def col_de(obj, nome):
    return next(c for c in obj["cols"] if c["nome"] == nome)


def montar_view(v):
    v["id"], v["tipo"] = rotulo(v), "VIEW"

    def achar(ref):
        partes = ref.split(".")
        if len(partes) == 1:
            partes = [v["schema"], ref]
        if len(partes) == 2:
            partes = [v["banco"], *partes]
        cand = [t for t in TABELAS if [t["banco"], t["schema"], t["nome"]] == partes]
        if not cand and "." not in ref:
            cand = [t for t in TABELAS if t["nome"] == ref and t["banco"] == v["banco"]]
        assert len(cand) == 1, f"view {v['id']}: objeto {ref}"
        return cand[0]

    ref, alias = v["de"].split()
    fontes, juncoes, externos = {alias: achar(ref)}, [], set()
    base_alias = alias
    for item in v["juntar"].split(","):
        ref, alias = item.split()
        novo, cond = achar(ref), None
        for a, t in fontes.items():
            for c in t["cols"]:
                if c["ref"] and c["alvo"] is novo and not cond:
                    cond = (f"{alias}.{c['col_alvo']} = {a}.{c['nome']}", c["nulo"] or a in externos)
            for c in novo["cols"]:
                if c["ref"] and c["alvo"] is t and not cond:
                    cond = (f"{alias}.{c['nome']} = {a}.{c['col_alvo']}", True)
        assert cond, f"view {v['id']}: sem relação para {novo['id']}"
        fontes[alias] = novo
        if cond[1]:
            externos.add(alias)
        juncoes.append(f"{'LEFT' if cond[1] else 'INNER'} JOIN {novo['id']} AS {alias}\n       ON {cond[0]}")

    selecao, grupos, colunas, agregada = [], [], [], False
    for item in tokens(v["cols"]):
        if ":" in item:
            expr, nome = item.rsplit(":", 1)
            agregada = True
            funcao, interno = expr.split("(", 1)
            interno = interno[:-1]
            origem = re.search(r"\b([a-z]+)\.(\w+)", interno)
            fonte = col_de(fontes[origem.group(1)], origem.group(2)) if origem else None
            if funcao == "count":
                tipo = "INT"
                expr = f"COUNT(DISTINCT {interno[9:-1]})" if interno.startswith("distinct(") else f"COUNT({interno})"
            elif funcao == "avg":
                tipo, expr = "DECIMAL(18,2)", f"CAST(ROUND(AVG({interno}), 2) AS DECIMAL(18,2))"
            elif funcao == "sum":
                if fonte["tipo"].startswith(("DECIMAL", "NUMERIC")):
                    tipo, expr = "DECIMAL(18,2)", f"CAST(ROUND(SUM({interno}), 2) AS DECIMAL(18,2))"
                else:
                    tipo, expr = "BIGINT", f"SUM({interno})"
            else:
                tipo, expr = fonte["tipo"], f"{funcao.upper()}({interno})"
            selecao.append(f"{expr} AS {nome}")
            classe = fonte["classe"] if fonte and funcao in ("sum", "max", "min") else None
            colunas.append({"nome": nome, "tipo": tipo, "nulo": funcao != "count", "pk": False, "ref": None,
                            "classe": classe, "desc": descrever(nome, {"entidade": "o grupo"}).replace(" do grupo", " no agrupamento")})
        else:
            a, nome = item.split(".")
            c = col_de(fontes[a], nome)
            selecao.append(item)
            grupos.append(item)
            colunas.append({**c, "pk": False, "ref": None, "nulo": c["nulo"] or a in externos, "desc": descrever(nome, fontes[a])})

    sql = "SELECT " + ",\n       ".join(selecao) + f"\nFROM {fontes[base_alias]['id']} AS {base_alias}\n" + "\n".join(juncoes)
    if agregada:
        sql += "\nGROUP BY " + ", ".join(grupos)
    v["definicao"], v["cols"], v["agregada"] = sql, colunas, agregada
    v["fontes"] = [t["id"] for t in fontes.values()]
    v["dominio"] = v["dominio"] or next(b for b in BANCOS if b["nome"] == v["banco"])["schemas"][v["schema"]]["dominio"]
    agrupado = fontes[grupos[0].split(".")[0]] if agregada else fontes[base_alias]
    v["linhas"] = min(agrupado["linhas"], fontes[base_alias]["linhas"])
    v["linhas"] = {"vw_CustoPessoal": 360, "vw_ReceitaMensal": 72, "vw_EvasaoCursoUnidade": 2480}.get(v["nome"], v["linhas"])


def carregar(dados):
    con = sqlite3.connect(":memory:")
    for t in TABELAS:
        nomes = [c["nome"] for c in t["cols"]]
        defs = ", ".join(f'"{c["nome"]}"' + ("" if c["nulo"] else " NOT NULL") for c in t["cols"])
        pk = [c["nome"] for c in t["cols"] if c["pk"]]
        con.execute(f'CREATE TABLE {q(t["id"])} ({defs}' + (f", PRIMARY KEY ({', '.join(pk)})" if pk else "") + ")")
        con.executemany(f'INSERT INTO {q(t["id"])} VALUES ({",".join("?" * len(nomes))})',
                        [[r[n] for n in nomes] for r in dados[t["id"]]])
    for v in VIEWS:
        montar_view(v)
        con.execute(f'CREATE VIEW {q(v["id"])} AS {para_sqlite(v["definicao"])}')
    return con


def literal(x):
    return str(x) if isinstance(x, (int, float)) else "N'" + str(x).replace("'", "''") + "'"


def para_execucao(sql):
    return para_sqlite(re.sub(r"\bN'", "'", sql))


def rotular(t):
    return next((c["nome"] for c in t["cols"] if c["nome"].lower().startswith(("nm_", "nom_")) and not c["classe"]), None) or \
        next((c["nome"] for c in t["cols"] if not c["pk"] and not c["ref"] and not c["classe"]), t["cols"][0]["nome"])


def consultas(o, con):
    """Exemplos de SQL do objeto. Todos são executados antes de exportar."""
    nomes = [c["nome"] for c in o["cols"]]
    saida = [("Primeiras 10 linhas", "SELECT TOP (10)\n       " + ",\n       ".join(nomes) + f"\nFROM {o['id']};"),
             ("Contagem de registros", f"SELECT COUNT_BIG(*) AS qt_registros\nFROM {o['id']};")]
    seguras = [c for c in o["cols"] if not c["classe"] and not c["tipo"].startswith(("VARBINARY", "IMAGE", "TEXT", "NVARCHAR(MAX)"))]
    dominio = next((c for c in seguras if c["nome"].split("_")[0] in ("st", "tp", "SIT")), None)
    data = next((c for c in seguras if c["tipo"].startswith(("DATE", "SMALLDATETIME"))), None)
    if seguras:
        sql = "SELECT " + ",\n       ".join(c["nome"] for c in seguras[:6]) + f"\nFROM {o['id']}"
        if dominio:
            exemplo = con.execute(f'SELECT {dominio["nome"]} FROM {q(o["id"])} WHERE {dominio["nome"]} IS NOT NULL LIMIT 1').fetchone()
            if exemplo:
                sql += f"\nWHERE {dominio['nome']} = {literal(exemplo[0])}"
        if data:
            sql += f"\nORDER BY {data['nome']} DESC"
        saida.append(("Seleção de colunas não sensíveis", sql + ";"))
    if dominio:
        saida.append((f"Distribuição por {dominio['nome']}",
                      f"SELECT {dominio['nome']},\n       COUNT(*) AS qt_registros\nFROM {o['id']}\nGROUP BY {dominio['nome']}\nORDER BY qt_registros DESC;"))
    if o["tipo"] == "TABELA":
        fks = [c for c in o["cols"] if c["ref"]]
        minhas = [c["nome"] for c in seguras if not c["ref"]][:3] or [nomes[0]]
        juntar = lambda c, a: f"{'LEFT' if c['nulo'] else 'INNER'} JOIN {c['alvo']['id']} AS {a}\n       ON {a}.{c['col_alvo']} = t.{c['nome']}"
        for c in fks:
            p = c["alvo"]
            saida.append((f"JOIN com {p['schema']}.{p['nome']} ({c['nome']})",
                          "SELECT TOP (50)\n       " + ",\n       ".join(f"t.{m}" for m in minhas) +
                          f",\n       r.{rotular(p)} AS {p['nome']}_{rotular(p)}\nFROM {o['id']} AS t\n{juntar(c, 'r')};"))
        if len(fks) > 1:
            campos = [f"t.{m}" for m in minhas] + [f"r{k}.{rotular(c['alvo'])} AS {c['nome']}_descricao" for k, c in enumerate(fks, 1)]
            saida.append(("JOIN com todas as tabelas referenciadas",
                          "SELECT TOP (50)\n       " + ",\n       ".join(campos) + f"\nFROM {o['id']} AS t\n" +
                          "\n".join(juntar(c, f"r{k}") for k, c in enumerate(fks, 1)) + ";"))
        filhos = [(t, c) for t in TABELAS for c in t["cols"] if c["ref"] and c["alvo"] is o and t is not o]
        for t, c in filhos[:3]:
            chave, desc = c["col_alvo"], rotular(o)
            grupo = f"t.{chave}" + (f", t.{desc}" if desc != chave else "")
            saida.append((f"Registros de {t['schema']}.{t['nome']} por {o['nome']}",
                          f"SELECT TOP (50)\n       {grupo},\n       COUNT(f.{c['nome']}) AS qt_{t['nome']}\nFROM {o['id']} AS t\n"
                          f"LEFT JOIN {t['id']} AS f\n       ON f.{c['nome']} = t.{chave}\nGROUP BY {grupo}\nORDER BY qt_{t['nome']} DESC;"))
    for titulo, sql in saida:
        assert con.execute(para_execucao(sql)).fetchone() is not None, f"sem resultado: {o['id']} / {titulo}\n{sql}"
    return saida


# ---------------------------------------------------------------------- validação
def conferir_tipo(tipo, v):
    if tipo in ("INT", "SMALLINT", "TINYINT", "BIGINT"):
        faixa = {"TINYINT": (0, 255), "SMALLINT": (-32768, 32767), "INT": (-2**31, 2**31 - 1), "BIGINT": (-2**63, 2**63 - 1)}[tipo]
        return isinstance(v, int) and faixa[0] <= v <= faixa[1]
    if tipo == "BIT":
        return v in (0, 1)
    if tipo.startswith(("DECIMAL", "NUMERIC")):
        p, s = map(int, re.findall(r"\d+", tipo))
        return isinstance(v, (int, float)) and abs(v) < 10 ** (p - s) and abs(round(v, s) - v) < 1e-9
    if tipo == "DATE":
        return bool(date.fromisoformat(v))
    if tipo.startswith(("DATETIME", "SMALLDATETIME")):
        return bool(datetime.fromisoformat(v))
    if tipo.startswith("TIME"):
        return bool(re.fullmatch(r"\d\d:\d\d:\d\d", v))
    if tipo.startswith(("CHAR", "VARCHAR", "NCHAR", "NVARCHAR", "TEXT")):
        n = limite(tipo)
        return isinstance(v, str) and (n is None or len(v) <= n)
    return isinstance(v, str)


def validar(con, objetos):
    fks = valores = 0
    for o in objetos:
        nomes = [c["nome"] for c in o["cols"]]
        reais = [r[1] for r in con.execute(f'PRAGMA table_info({q(o["id"])})')]
        assert reais == nomes, f"estrutura divergente: {o['id']}: {reais} {nomes}"
        linhas = con.execute(f'SELECT * FROM {q(o["id"])}').fetchall()
        assert len(linhas) >= 10, f"menos de 10 linhas: {o['id']} ({len(linhas)})"
        for linha in linhas:
            for c, v in zip(o["cols"], linha):
                if v is None:
                    assert c["nulo"], f"NULL indevido: {o['id']}.{c['nome']}"
                else:
                    assert conferir_tipo(c["tipo"], v), f"tipo {c['tipo']} violado: {o['id']}.{c['nome']} = {v!r}"
                    valores += 1
        for c in o["cols"]:
            if c.get("unica"):
                repetidos = con.execute(f'SELECT COUNT({c["nome"]}) - COUNT(DISTINCT {c["nome"]}) FROM {q(o["id"])}').fetchone()[0]
                assert repetidos == 0, f"referência única repetida: {o['id']}.{c['nome']}"
            if c.get("ref"):
                p = c["alvo"]
                orfaos = con.execute(f'SELECT COUNT(*) FROM {q(o["id"])} f LEFT JOIN {q(p["id"])} p ON p.{c["col_alvo"]} = f.{c["nome"]} '
                                     f'WHERE f.{c["nome"]} IS NOT NULL AND p.{c["col_alvo"]} IS NULL').fetchone()[0]
                assert orfaos == 0, f"órfãos: {o['id']}.{c['nome']}"
                fks += 1
    return fks, valores


def conferir_privacidade(dados):
    """Nenhum identificador pessoal gerado pode ser válido no mundo real."""
    total = 0
    for tabela, linhas in dados.items():
        for linha in linhas:
            for col, v in linha.items():
                if not isinstance(v, str):
                    continue
                onde = f"{tabela}.{col} = {v}"
                if re.search(r"cpf|cnpj|^NUM_DOC$", col):
                    assert not documento_valido(v), f"documento válido: {onde}"
                elif "telefone" in col or col.startswith("FON_"):
                    assert v.startswith("(00) "), f"telefone com DDD real: {onde}"
                elif "email" in col or col.startswith("EML_"):
                    assert v.endswith("@exemplo.invalid"), f"e-mail com domínio real: {onde}"
                elif "cep" in col.split("_"):
                    assert v.startswith("00000-"), f"CEP real: {onde}"
                elif col == "ds_url":
                    assert ".invalid/" in v, f"endereço real: {onde}"
                else:
                    continue
                total += 1
    return total


REGRAS = {
    'turma com bolsa integral não gera contrato': "SELECT COUNT(*) FROM InovaFinanceiro__receber__Contrato c JOIN InovaAcademico__secretaria__Matricula m USING(id_matricula) JOIN InovaAcademico__secretaria__Turma t USING(id_turma) WHERE t.tp_financiamento = 'Bolsa integral'",
    'turma e matriz são do mesmo curso': 'SELECT COUNT(*) FROM InovaAcademico__secretaria__Turma t JOIN InovaAcademico__portfolio__MatrizCurricular m USING(id_matriz_curricular) WHERE t.id_curso <> m.id_curso',
    'aula dura o intervalo informado': "SELECT COUNT(*) FROM InovaAcademico__diario__Aula WHERE ABS((strftime('%s', hr_fim) - strftime('%s', hr_inicio)) / 3600.0 - qt_horas_aula) > 0.01",
    'frequência e nota só de aluno da turma': 'SELECT COUNT(*) FROM InovaAcademico__diario__Frequencia f JOIN InovaAcademico__diario__Aula a USING(id_aula) JOIN InovaAcademico__diario__Diario d USING(id_diario) JOIN InovaAcademico__secretaria__Matricula m USING(id_matricula) WHERE d.id_turma <> m.id_turma',
    'nota só de aluno da turma': 'SELECT COUNT(*) FROM InovaAcademico__diario__NotaAvaliacao f JOIN InovaAcademico__diario__Avaliacao a USING(id_avaliacao) JOIN InovaAcademico__diario__Diario d USING(id_diario) JOIN InovaAcademico__secretaria__Matricula m USING(id_matricula) WHERE d.id_turma <> m.id_turma',
    'certificado só de matrícula concluída, após a conclusão': 'SELECT COUNT(*) FROM InovaAcademico__secretaria__Certificado c JOIN InovaAcademico__secretaria__Matricula m USING(id_matricula) WHERE m.id_situacao_matricula <> 4 OR c.dt_emissao < m.dt_conclusao',
    'estágio vigente não está vencido e respeita 30h': "SELECT COUNT(*) FROM InovaAcademico__estagio__ContratoEstagio WHERE (st_contrato='Vigente' AND dt_fim < '2026-12-23') OR qt_horas_semanais > 30",
    'recebimento não é processado antes de ocorrer': "SELECT COUNT(*) FROM InovaFinanceiro__receber__Recebimento WHERE date(dh_processamento) < dt_recebimento OR dt_recebimento > '2026-12-23'",
    'parcela recebida uma única vez': 'SELECT COUNT(*) - COUNT(DISTINCT id_parcela) FROM InovaFinanceiro__receber__Recebimento',
    'número de parcela único no contrato e dentro do total': "SELECT COUNT(*) - COUNT(DISTINCT p.id_contrato || '-' || p.nr_parcela) + SUM(p.nr_parcela > c.qt_parcelas) FROM InovaFinanceiro__receber__Parcela p JOIN InovaFinanceiro__receber__Contrato c USING(id_contrato)",
    'registro não é alterado antes de criado': 'SELECT (SELECT COUNT(*) FROM InovaAcademico__secretaria__Matricula WHERE dh_alteracao < dh_cadastro) + (SELECT COUNT(*) FROM InovaFinanceiro__receber__Parcela WHERE dh_alteracao < dh_cadastro)',
    "datas finais não antecedem as iniciais": "SELECT COUNT(*) FROM InovaAcademico__secretaria__Turma WHERE dt_fim < dt_inicio",
    "matrícula não é posterior ao início da turma": """SELECT COUNT(*) FROM InovaAcademico__secretaria__Matricula m
        JOIN InovaAcademico__secretaria__Turma t USING(id_turma) WHERE m.dt_matricula > t.dt_inicio""",
    "matrícula concluída só em turma concluída": """SELECT COUNT(*) FROM InovaAcademico__secretaria__Matricula m
        JOIN InovaAcademico__secretaria__Turma t USING(id_turma) WHERE m.id_situacao_matricula = 4 AND t.st_turma <> 'Concluída'""",
    "parcela quitada tem data de quitação": """SELECT COUNT(*) FROM InovaFinanceiro__receber__Parcela
        WHERE (st_parcela = 'Paga') <> (dt_quitacao IS NOT NULL)""",
    "recebimento confere com a parcela": """SELECT COUNT(*) FROM InovaFinanceiro__receber__Recebimento r
        JOIN InovaFinanceiro__receber__Parcela p USING(id_parcela)
        WHERE p.st_parcela <> 'Paga' OR ABS(r.vl_recebido - p.vl_parcela - p.vl_multa - p.vl_juros) > 0.01""",
    "fato de receita confere com a parcela": """SELECT COUNT(*) FROM InovaDW__fato__FatoReceita f
        JOIN InovaFinanceiro__receber__Parcela p USING(id_parcela) WHERE ABS(f.vl_previsto - p.vl_parcela) > 0.01""",
    "fato de matrícula confere com a situação": """SELECT COUNT(*) FROM InovaDW__fato__FatoMatricula f
        JOIN InovaAcademico__secretaria__Matricula m USING(id_matricula)
        WHERE f.fl_concluida <> (m.id_situacao_matricula = 4) OR f.fl_evadida <> (m.id_situacao_matricula = 5)""",
    "turma não começa antes do lançamento do curso": """SELECT COUNT(*) FROM InovaAcademico__secretaria__Turma t
        JOIN InovaAcademico__portfolio__Curso c USING(id_curso) JOIN InovaAcademico__portfolio__MatrizCurricular m USING(id_matriz_curricular)
        WHERE t.dt_inicio < c.dt_lancamento OR t.dt_inicio < m.dt_inicio_vigencia""",
    "curso no eixo do seu segmento": """SELECT COUNT(*) FROM InovaAcademico__portfolio__Curso c
        JOIN InovaAcademico__portfolio__Segmento s USING(id_segmento) WHERE c.id_eixo_formativo <> s.id_eixo_formativo""",
    "unidade só em município marcado como sede, e vice-versa": """SELECT COUNT(*) FROM InovaMercado__territorio__Municipio m
        WHERE m.fl_possui_unidade <> EXISTS (SELECT 1 FROM InovaInfra__espacos__Unidade u WHERE u.id_municipio = m.id_municipio)""",
    "sala da turma fica na unidade da turma": """SELECT COUNT(*) FROM InovaAcademico__secretaria__Turma t
        JOIN InovaInfra__espacos__Ambiente a ON a.id_ambiente = t.id_sala WHERE a.id_unidade <> t.id_unidade""",
    "dimensões repetem o cadastro de origem": """SELECT (SELECT COUNT(*) FROM InovaDW__dim__DimCurso d JOIN InovaAcademico__portfolio__Curso c USING(id_curso)
        WHERE d.id_eixo_formativo <> c.id_eixo_formativo) + (SELECT COUNT(*) FROM InovaDW__dim__DimUnidade d
        JOIN InovaInfra__espacos__Unidade u USING(id_unidade) WHERE d.id_municipio <> u.id_municipio)""",
    "bolsa no contrato só de bolsista": """SELECT COUNT(*) FROM InovaFinanceiro__receber__Contrato c
        JOIN InovaAcademico__secretaria__Matricula m USING(id_matricula) WHERE m.fl_bolsista <> (c.id_programa_bolsa IS NOT NULL)""",
    "população por faixa sem repetição": """SELECT COUNT(*) - COUNT(DISTINCT id_municipio || tp_faixa_etaria || sg_sexo || an_referencia)
        FROM InovaMercado__territorio__PopulacaoFaixaEtaria""",
    "contrato: líquido = bruto - desconto": """SELECT COUNT(*) FROM InovaFinanceiro__receber__Contrato
        WHERE ABS(vl_bruto - vl_desconto - vl_liquido) > 0.01""",
}


# ---------------------------------------------------------------------- exportação
def ultima_atualizacao(per, k):
    atras = {"A cada hora": timedelta(minutes=5 + k % 40), "A cada 6 horas": timedelta(hours=1, minutes=k % 50),
             "Diária": timedelta(hours=2 + k % 3, minutes=k * 7 % 60), "Semanal": timedelta(days=2, hours=k % 5),
             "Mensal": timedelta(days=21, hours=k % 7), "Congelada": timedelta(days=720)}[per]
    return (COLETA - atras).strftime("%Y-%m-%d %H:%M")


ORDEM_CLASSE = ["Público", "Interno", "Confidencial", "Dado pessoal", "Pessoal sensível"]


def main(gravar=True):
    preparar()
    info_schema = {(b["nome"], n): (b, s) for b in BANCOS for n, s in b["schemas"].items()}
    for t in TABELAS:
        t["dominio"] = t.get("dominio") or info_schema[t["banco"], t["schema"]][1]["dominio"]
    dados = gerar()
    con = carregar(dados)
    objetos = TABELAS + VIEWS
    fks, valores = validar(con, objetos)
    privados = conferir_privacidade(dados)
    print(f"{privados} documentos, telefones, e-mails, CEPs e endereços conferidos: nenhum é válido")
    for regra, sql in REGRAS.items():
        n = con.execute(sql).fetchone()[0]
        assert n == 0, f"regra violada ({regra}): {n}"
    print(f"{len(REGRAS)} regras de coerência entre tabelas atendidas")

    saida, total_sql = [], 0
    for k, o in enumerate(objetos):
        banco, info = info_schema[o["banco"], o["schema"]]
        colunas = []
        for j, c in enumerate(o["cols"]):
            desc = c.get("desc") or o.get("descricoes", {}).get(c["nome"])
            if desc is None:
                if c["ref"]:
                    art, nucleo = c["alvo"]["entidade"].split(" ", 1)
                    desc = f"Referência {'à' if art == 'a' else 'ao'} {nucleo}."
                elif c["pk"]:
                    desc = f"Identificador único {do(o['entidade'])}."
                else:
                    desc = descrever(c["nome"], o)
            # lacunas de documentação propositais, como em um catálogo real
            if info["doc"] == "ausente" and not c["pk"] and (j + k) % 8:
                desc = ""
            elif info["doc"] == "parcial" and not c["pk"] and not c["ref"] and (j * 3 + k) % 5 == 0:
                desc = ""
            classe = c["classe"] or ("Público" if info["classe"] == "Público" else
                                     "Confidencial" if info["classe"] == "Confidencial" and c["nome"].startswith("vl_") else "Interno")
            colunas.append([c["nome"], c["tipo"], desc, int(c["nulo"]), int(c["pk"]),
                            f"{c['alvo']['id']}.{c['col_alvo']}" if c.get("ref") else "", classe, int(c.get("unica", False))])
        classe = max((c[6] for c in colunas), key=ORDEM_CLASSE.index)
        if info["classe"] == "Confidencial" and ORDEM_CLASSE.index(classe) < 2:
            classe = "Confidencial"
        nomes = [c["nome"] for c in o["cols"]]
        amostra = [list(r) for r in con.execute(f'SELECT {", ".join(nomes)} FROM {q(o["id"])} LIMIT 10')]
        sqls = consultas(o, con)
        total_sql += len(sqls)
        per = info["periodicidade"]
        if o["tipo"] == "TABELA":
            pk = [c["nome"] for c in o["cols"] if c["pk"]]
            refs = len([c for c in o["cols"] if c["ref"]])
            especie = {"stg": "Tabela de staging", "dim": "Tabela de dimensão", "fato": "Tabela fato"}.get(
                o["schema"], "Tabela de domínio" if o.get("lookup") else "Tabela")
            tecnica = (f"{especie} em {banco['servidor']}. " + (f"Chave primária ({', '.join(pk)})." if pk else "Sem chave primária declarada.") +
                       (f" {refs} referência(s) a outras tabelas." if refs else ""))
        else:
            tecnica = f"View {'agregada' if o['agregada'] else 'não agregada'} sobre {len(o['fontes'])} tabelas, em {banco['servidor']}. Não materializada."
        notas = []
        if any(c["tipo"].startswith(("VARBINARY", "IMAGE")) for c in o["cols"]):
            notas.append("Colunas binárias aparecem na amostra em hexadecimal truncado.")
        if o["schema"] == "stg":
            notas.append("Conteúdo substituído a cada carga; a amostra reflete o último lote.")
        if o["banco"] == "InovaLegado":
            notas.append("Base congelada, sem cargas desde a migração. Sem constraints garantidas.")
        ausente = info["doc"] == "ausente"
        saida.append({
            "id": o["id"], "tipo": o["tipo"], "dominio": o["dominio"], "classe": classe,
            "negocio": "" if ausente and k % 2 else o["negocio"], "tecnica": tecnica,
            "finalidade": "" if ausente else o["finalidade"], "grao": o["grao"],
            "linhas": o["linhas"], "periodicidade": per, "atualizado": ultima_atualizacao(per, k),
            "colunas": colunas, "amostra": amostra, "consultas": sqls,
            "origem": o["origem"], "definicao": o.get("definicao", ""), "fontes": o.get("fontes", []), "notas": notas,
        })

    nomes_obj = {o["id"].split(".")[2] for o in saida}
    nomes_col = {c[0] for o in saida for c in o["colunas"]}
    glossario = []
    for termo, definicao, itens in GLOSSARIO:
        itens = itens.split()
        for i in itens:
            assert i in nomes_obj or i in nomes_col, f"glossário: {termo} -> {i} não existe"
        glossario.append({"termo": termo, "definicao": definicao, "itens": itens})

    bancos = {b["nome"]: {"servidor": b["servidor"], "descricao": b["descricao"], "area": b["area"],
                          "schemas": {n: s["descricao"] for n, s in b["schemas"].items()}} for b in BANCOS}
    pacote = {"coleta": COLETA.strftime("%Y-%m-%d %H:%M"), "bancos": bancos, "objetos": saida, "glossario": glossario}
    texto = ("/* Gerado por ferramentas/gerar_catalogo.py; não edite à mão. Conteúdo sintético, exceto os dados públicos\n"
             " * dos municípios de Minas Gerais (IBGE e Ipeadata). A origem de cada objeto está no campo \"origem\". */\n"
             "window.CATALOGO=" + json.dumps(pacote, ensure_ascii=False, separators=(",", ":")) + ";\n")
    if gravar:
        SAIDA.parent.mkdir(parents=True, exist_ok=True)
        SAIDA.write_text(texto, encoding="utf-8", newline="\n")
    cols = sum(len(o["colunas"]) for o in saida)
    print(f"{len(bancos)} bancos, {sum(len(b['schemas']) for b in bancos.values())} schemas, {len(TABELAS)} tabelas, "
          f"{len(VIEWS)} views, {cols} colunas (máx. {max(len(o['colunas']) for o in saida)}), {fks} FKs sem órfãos, "
          f"{valores} valores conferidos por tipo, {total_sql} consultas executadas, "
          f"{len(texto.encode()) / 1024:.0f} KB")
    if not gravar:
        assert SAIDA.read_text(encoding="utf-8") == texto, "js/dados.js difere do que o modelo gera; execute sem --validar"
        print("js/dados.js é idêntico ao resultado do gerador")


if __name__ == "__main__":
    main(gravar="--validar" not in sys.argv[1:])
