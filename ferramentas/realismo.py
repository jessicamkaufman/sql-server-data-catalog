"""
Coerência de negócio dos dados sintéticos.

O gerador preenche cada coluna pelo nome e pelo tipo; aqui os registros são acertados para
fazerem sentido entre colunas e entre tabelas (cursos, turmas, matrículas, financeiro etc.)
e os textos livres passam a falar do assunto da coluna.
"""
from __future__ import annotations

import json
import random
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import padrao_inovapro as padrao

rnd = random.Random(7)
HOJE = date(2026, 12, 23)
FEMININOS = {"Alana", "Dara", "Elis", "Gaia", "Iara", "Kaila", "Maíra", "Olívia", "Quitéria", "Sofia", "Uiara", "Yara"}

# Faixas de referência (preço, vagas, ocupação, turnos, salários) plausíveis para uma empresa de
# educação profissional. Valores arredondados e variados; nenhum registro é real.
# letra do tipo de curso -> (id do nível de ensino, valor da hora, certificação)
NIVEIS = {"H": (1, 9.5, "Diploma"), "Q": (2, 9.0, "Certificado"), "A": (3, 8.5, "Certificado"), "F": (4, 10.0, "Certificado"), "E": (5, 11.0, "Certificado"),
          "P": (6, 15.0, "Declaração"), "O": (7, 14.0, "Declaração"), "M": (9, 12.0, "Certificado"), "C": (10, 10.0, "Certificado")}
DESCRICOES = {
    "Técnico em Desenvolvimento de Sistemas": "Desenvolvimento, teste e manutenção de sistemas web e bancos de dados.",
    "Técnico em Administração": "Rotinas de pessoas, finanças, compras e atendimento em organizações.",
    "Técnico em Enfermagem": "Assistência de enfermagem em serviços de saúde, com estágio supervisionado.",
    "Cozinheiro": "Preparo de alimentos, higiene, fichas técnicas e organização da cozinha.",
    "Painéis e Análise de Dados": "Modelagem, medidas e construção de painéis de indicadores.",
    "Técnico em Logística": "Armazenagem, transporte, estoques e cadeia de suprimentos.",
    "Técnico em Produção de Moda": "Pesquisa de tendências, produção de coleções e composição de imagem.",
    "Cabeleireiro": "Corte, coloração, tratamento e finalização dos cabelos.",
    "Recepcionista de Hotel": "Recepção, reservas e atendimento ao hóspede.",
    "Cuidador de Idoso": "Cuidados diários, segurança e bem-estar da pessoa idosa.",
}
EIXO_DO_SEGMENTO = {s: padrao.EIXOS.index(e) + 1 for s, (e, _) in padrao.SEGMENTOS.items()}
ID_SEGMENTO = {s: i for i, s in enumerate(padrao.SEGMENTOS, 1)}

# Dados públicos dos municípios (ver baixar_territorio.py). As primeiras linhas misturam municípios
# com e sem unidade; depois vêm as demais sedes da rede e, por fim, o restante do estado.
_TERRITORIO = {m["nome"]: m for m in json.loads((Path(__file__).resolve().parent / "territorio_mg.json").read_text(encoding="utf-8"))["municipios"]}
_PRIMEIROS = ["Belo Horizonte", "Uberlândia", "Contagem", "Sete Lagoas", "Juiz de Fora", "Montes Claros", "Uberaba", "Ribeirão das Neves", "Betim", "Governador Valadares"]
MUNICIPIOS = [_TERRITORIO[n] for n in dict.fromkeys([*_PRIMEIROS, *padrao.SEDES, *_TERRITORIO])]
assert len(MUNICIPIOS) == len(_TERRITORIO) == 853
FAIXAS = ["14 a 17", "18 a 24", "25 a 39", "40 a 59", "60 ou mais"]

# salário-base mensal por cargo (mesma ordem da tabela de cargos)
SALARIOS = [2900, 3850, 2700, 1980, 5400, 4300, 2450, 6200, 2800, 1650]
# noite predomina, depois manhã e tarde (ids da tabela de turnos)
TURNOS = [3, 3, 1, 3, 2, 3, 1, 2, 3, 1, 3, 5, 3, 1, 2, 3, 1, 3, 2, 3]

UCS = ["Algoritmos, estruturas de controle e resolução de problemas.", "Modelagem relacional, SQL e integridade dos dados.",
       "Protocolos, arquivos, atendimento e rotinas de escritório.", "Prevenção de contaminação e uso de equipamentos de proteção.",
       "Cortes, bases culinárias e métodos de cocção.", "Fornecedores, armazenagem, distribuição e indicadores logísticos.",
       "Representação gráfica, escalas e leitura de projetos.", "Contratos, jornada e direitos e deveres nas relações de trabalho.",
       "Escuta, comunicação clara e tratamento de reclamações.", "Projeto em equipe que integra os conteúdos do curso."]
BENS = {1: "Notebook 14 polegadas", 2: "Mesa escolar com duas cadeiras", 3: "Forno combinado", 4: "Furadeira de impacto",
        5: "Manequim de treinamento", 6: "Projetor multimídia", 7: "Veículo utilitário", 8: "Switch de rede 48 portas",
        9: "Condicionador de ar split", 10: "Balança de precisão"}
INDICADORES = [("Matrículas evadidas / matrículas totais", "Sistema acadêmico"), ("Matrículas concluídas / matrículas encerradas", "Sistema acadêmico"),
               ("Matriculados / vagas ofertadas", "Sistema acadêmico"), ("Valor vencido em aberto / valor previsto", "Financeiro"),
               ("Matrículas / leads captados", "CRM de captação"), ("% promotores - % detratores", "Pesquisa de satisfação"),
               ("Egressos empregados / egressos respondentes", "Pesquisa de egressos"), ("Valor realizado / valor orçado", "Orçamento"),
               ("Horas de capacitação / colaboradores ativos", "Gestão de pessoas"), ("Custo total / alunos-hora", "Contabilidade e acadêmico")]

_F = lambda s: [x.strip() for x in s.split(";")]
TEXTOS = {k: _F(v) for k, v in {
    "MatrizCurricular.ds_justificativa": "Atualização das unidades práticas; Ajuste de carga horária; Adequação ao catálogo de cursos; Inclusão de projeto integrador",
    "Aluno.ds_necessidade_especifica": "Material em fonte ampliada; Intérprete de Libras; Acesso por rampa; Tempo adicional em avaliações",
    "HistoricoSituacao.ds_observacao": "Registro feito pela secretaria; Atualização após fechamento do diário; Solicitação presencial do aluno",
    "Ocorrencia.ds_relato": "Atraso recorrente nas primeiras aulas; Elogio pela colaboração em grupo; Uso de celular durante a prática; Mal-estar atendido na unidade",
    "Aula.ds_conteudo_ministrado": "Apresentação do tema e exercícios guiados; Prática em laboratório; Estudo de caso em grupos; Revisão para avaliação",
    "Frequencia.ds_justificativa": "Atestado médico apresentado; Convocação de trabalho; Problema no transporte",
    "NotaAvaliacao.ds_devolutiva": "Bom domínio do conteúdo; Revisar os exercícios práticos; Atendeu aos critérios propostos; Entrega incompleta",
    "PlanoAula.ds_objetivo": "Aplicar o conceito em situação prática; Revisar e consolidar o conteúdo; Desenvolver trabalho em equipe",
    "PlanoAula.tx_metodologia": "Aula dialogada seguida de prática; Estudo de caso em grupos; Demonstração e execução orientada",
    "PlanoAula.tx_recursos": "Projetor e computadores; Laboratório e materiais de consumo; Apostila e quadro",
    "AcompanhamentoEstagio.ds_parecer": "Atividades compatíveis com o plano de estágio; Boa adaptação à equipe; Melhorar registro das atividades",
    "AvaliacaoDesempenho.ds_plano_desenvolvimento": "Curso de metodologias ativas; Mentoria com a coordenação; Capacitação em análise de dados",
    "LancamentoContabil.ds_historico": "Reconhecimento de receita de mensalidades; Pagamento a fornecedor; Apropriação de folha; Depreciação mensal",
    "InteracaoLead.ds_resumo": "Pediu informações sobre horários; Perguntou sobre formas de pagamento; Agendou visita à unidade; Sem resposta à ligação",
    "Chamado.ds_solicitacao": "Não consigo acessar o portal; Solicito segunda via do boleto; Minha frequência está incorreta; Quando sai o certificado?",
    "ChamadoMensagem.tx_mensagem": "Recebemos sua solicitação; Segue o documento solicitado; Pode informar o número da matrícula?; O acesso foi restabelecido",
    "PesquisaSatisfacao.tx_comentario_positivo": "Professores atenciosos; Boa estrutura dos laboratórios; Atendimento rápido",
    "PesquisaSatisfacao.tx_comentario_melhoria": "Ampliar horários da biblioteca; Melhorar o sinal de internet; Divulgar o calendário com antecedência",
    "ReservaAmbiente.ds_finalidade": "Aula prática; Reunião pedagógica; Aplicação de avaliação; Oficina aberta à comunidade",
    "MovimentacaoBem.ds_motivo": "Transferência entre laboratórios; Envio para manutenção; Redistribuição de equipamentos",
    "OrdemServico.ds_problema": "Equipamento não liga; Vazamento na pia; Ar-condicionado sem refrigeração; Tomada sem energia; Porta emperrada",
    "OrdemServico.tx_solucao": "Peça substituída e testada; Reparo concluído no local; Limpeza e regulagem realizadas",
    "PlanoManutencao.ds_rotina": "Limpeza de filtros; Inspeção elétrica; Calibração de equipamentos; Teste de extintores",
    "MetaIndicador.ds_analise_critica": "Meta atingida no período; Resultado abaixo do esperado, ação aberta; Tendência de melhora",
    "Atividade.ds_enunciado": "Resolva a lista de exercícios; Envie o relatório da prática; Responda ao estudo de caso",
    "Execucao.ds_mensagem_erro": "Arquivo de origem não encontrado; Violação de chave única no destino; Tempo limite excedido",
    "AlunoCarga.ds_cidade_origem": "Belo Horizonte; Uberlândia; Montes Claros; Juiz de Fora",
    "AlunoCarga.ds_escolaridade_origem": "MEDIO COMPLETO; FUNDAMENTAL; SUPERIOR INCOMPLETO",
    "MatriculaCarga.ds_situacao_origem": "ATIVA; CONCLUIDA; EVADIDA; TRANCADA",
    "Transferencia.ds_motivo": "Mudança de turno; Mudança de endereço; Conflito com o horário de trabalho",
    "Requerimento.ds_parecer": "Documentação conferida; Prazo regimental atendido; Falta anexar comprovante",
    "Recuperacao.ds_plano": "Lista de exercícios e nova avaliação; Atividade prática orientada; Plantão de dúvidas",
    "ConselhoClasse.tx_ata": "Turma com bom aproveitamento; Acompanhar alunos com baixa frequência; Reforçar as atividades práticas",
    "Candidatura.ds_parecer": "Perfil aderente à vaga; Aprovado para entrevista; Experiência abaixo do requisito",
    "MovimentoBancario.ds_historico": "Liquidação de boletos; Pagamento a fornecedor; Tarifa bancária; Transferência entre contas",
    "IncidenteTI.ds_incidente": "Portal indisponível; Lentidão no diário de classe; Falha no envio de e-mails",
    "IncidenteTI.tx_causa_raiz": "Disco sem espaço; Certificado expirado; Consulta sem índice",
    "PlanoAcao.ds_acao": "Ligar para alunos com faltas; Revisar régua de cobrança; Abrir turma no contraturno",
    "Risco.ds_risco": "Queda na procura por cursos; Indisponibilidade de sistemas; Aumento da inadimplência; Falta de docentes",
    "Risco.ds_resposta": "Ampliar canais de captação; Criar rotina de contingência; Renegociar débitos; Manter banco de candidatos",
    "LogAlteracao.ds_valor_anterior": "Ativa; Em aberto; 25; Noite",
    "LogAlteracao.ds_valor_novo": "Concluída; Paga; 30; Tarde",
    "Objetivo.ds_objetivo": "Reduzir a evasão; Ampliar a ocupação de vagas; Melhorar a satisfação; Controlar a inadimplência",
}.items()}

# data do fato que o registro documenta: o registro não pode ser criado antes dela
EVENTO = {"Matricula": "dt_matricula", "Certificado": "dt_emissao", "Recebimento": "dt_recebimento", "Contrato": "dt_assinatura",
          "Chamado": "dh_abertura", "OrdemServico": "dh_abertura", "Lead": "dh_captura", "Inscricao": "dt_inscricao",
          "TituloPagar": "dt_emissao", "Emprestimo": "dt_emprestimo", "AcompanhamentoEstagio": "dt_referencia",
          "Frequencia": "dh_registro", "NotaAvaliacao": "dh_lancamento", "Aula": "dt_aula", "ContratoEstagio": "dt_inicio"}


def d(x):
    return date.fromisoformat(x[:10])


def dia(a, b):
    """Data sorteada entre a e b."""
    return a + timedelta(days=rnd.randint(0, max((b - a).days, 0)))


def hora(data, h=None):
    return f"{data.isoformat()} {h if h is not None else rnd.randint(8, 19):02d}:{rnd.randrange(60):02d}:{rnd.randrange(60):02d}"


def achar(dados, sufixo, chave, v):
    tabela = next(k for k in dados if k.endswith("." + sufixo))
    return next((r for r in dados[tabela] if r[chave] == v), None)


def linhas_de(dados, sufixo):
    return dados[next(k for k in dados if k.endswith("." + sufixo))]


def indicador_municipal(l, pop, pib):
    """Preenche a tabela larga com valores sintéticos proporcionais à população do município."""
    u = rnd.uniform
    faixas = {"0_13": 0.18, "14_17": 0.05, "18_24": 0.10, "25_39": 0.23, "40_59": 0.27, "60_mais": 0.17}
    setores = {"comercio": 0.22, "industria": 0.17, "servicos": 0.27, "agropecuaria": 0.05, "construcao": 0.07, "saude": 0.07,
               "tecnologia": 0.02, "educacao": 0.05, "turismo": 0.03, "transporte": 0.05}
    ensino = {"infantil": 0.045, "fundamental": 0.12, "medio": 0.036, "tecnico": 0.011, "superior": 0.035, "eja": 0.008, "integral": 0.03, "rural": 0.012}
    taxas = {"urbanizacao": (62, 98), "alfabetizacao": (84, 98), "ensino_medio_completo": (24, 42), "superior_completo": (7, 24), "desemprego": (4, 11),
             "informalidade": (28, 48), "saneamento": (58, 97), "internet_banda_larga": (52, 93), "jovens_sem_estudo": (11, 26), "frequencia_escolar": (86, 98)}
    for nome, faixa in taxas.items():
        l[f"pc_{nome}"] = round(u(*faixa), 2)
    urbana = l["pc_urbanizacao"] / 100
    for faixa, parte in faixas.items():
        total = pop * parte * u(0.95, 1.05)
        l[f"qt_populacao_{faixa}_urbana"], l[f"qt_populacao_{faixa}_rural"] = round(total * urbana), round(total * (1 - urbana))
    for setor, parte in setores.items():
        empregos = pop * 0.24 * parte * u(0.7, 1.3)
        l.update({f"qt_empregos_{setor}": round(empregos), f"qt_estabelecimentos_{setor}": max(1, round(empregos / u(6, 14))),
                  f"qt_admissoes_{setor}": round(empregos * u(0.28, 0.45)), f"qt_desligamentos_{setor}": round(empregos * u(0.26, 0.44))})
    for etapa, parte in ensino.items():
        l[f"qt_matriculas_{etapa}"] = round(pop * parte * u(0.85, 1.15))
    produto = pop * pib
    l.update(vl_pib_agropecuaria=round(produto * u(0.02, 0.12), 2), vl_pib_industria=round(produto * u(0.15, 0.3), 2), vl_pib_servicos=round(produto * u(0.4, 0.6), 2),
             vl_renda_media=round(u(1500, 3900), 2), vl_arrecadacao=round(produto * u(0.05, 0.1), 2), vl_investimento_educacao=round(produto * u(0.012, 0.025), 2),
             vl_massa_salarial=round(produto * u(0.2, 0.35), 2))


def quantidade(t, dados, geradas):
    """Tabelas cujo número de linhas depende de quantos registros-pai existem de fato."""
    completas = {"Unidade": len(padrao.UNIDADES), "Segmento": len(padrao.SEGMENTOS), "Curso": len(padrao.CURSOS), "Municipio": len(MUNICIPIOS),
                 "Ocupacao": sum(map(len, padrao.OCUPACOES.values()))}
    if t["nome"] in completas:
        return completas[t["nome"]]
    if t["nome"] == "Recebimento":
        return min(geradas, sum(r["st_parcela"] == "Paga" for r in linhas_de(dados, "Parcela")))
    if t["nome"] == "Certificado":
        return min(geradas, sum(r["id_situacao_matricula"] == 4 for r in linhas_de(dados, "Matricula")))
    return geradas


def candidatos(t, c, alvo, escolha, dados):
    """Restringe os registros que uma chave estrangeira pode apontar."""
    n, col = t["nome"], c["nome"]
    if col == "id_turma" and n in ("Matricula", "Diario"):
        return alvo[:10]                                           # alunos e diários nas mesmas turmas
    if n == "Recebimento":
        usadas = dados.get("_recebidas", set())
        return [r for r in alvo if r["st_parcela"] == "Paga" and r["id_parcela"] not in usadas]   # cada parcela paga, uma vez
    if n == "Contrato" and col == "id_matricula":                   # turma com bolsa integral não gera cobrança
        gratis = {x["id_turma"] for x in linhas_de(dados, "Turma") if x["tp_financiamento"] == "Bolsa integral"}
        return [r for r in alvo if r["id_turma"] not in gratis]
    if n == "Turma" and col == "id_sala":                           # a sala fica na unidade da turma
        return [r for r in alvo if r["id_unidade"] == escolha["id_unidade"]]
    if n == "CursoOcupacao" and col == "id_ocupacao":
        segmento = achar(dados, "Curso", "id_curso", escolha["id_curso"])["id_segmento"]
        return [r for r in alvo if r["nm_ocupacao"] in padrao.OCUPACOES[list(padrao.SEGMENTOS)[segmento - 1]]]
    if n in ("Certificado", "PesquisaEgresso") and col == "id_matricula":
        return [r for r in alvo if r["id_situacao_matricula"] == 4]
    if n == "Frequencia" and col == "id_aula":
        return [r for r in alvo if r["st_aula"] == "Realizada"]
    if col == "id_matricula" and n in ("Frequencia", "NotaAvaliacao"):
        chave, origem = ("id_aula", "Aula") if n == "Frequencia" else ("id_avaliacao", "Avaliacao")
        diario = achar(dados, "Diario", "id_diario", achar(dados, origem, chave, escolha[chave])["id_diario"])
        return [r for r in alvo if r["id_turma"] == diario["id_turma"]]
    if n == "Recuperacao" and col == "id_diario":
        m = achar(dados, "Matricula", "id_matricula", escolha["id_matricula"])
        return [r for r in alvo if r["id_turma"] == m["id_turma"]] or alvo
    return alvo


def acertar(t, l, i, dados):
    """Acerta um registro recém-gerado. Chaves estrangeiras e registros-pai já são finais."""
    nome = t["nome"]
    nulos = {c["nome"] for c in t["cols"] if c["nulo"]}

    for chave in list(l):
        opcoes = TEXTOS.get(f"{nome}.{chave}") or (TEXTOS["Objetivo.ds_objetivo"] if nome == "ObjetivoEstrategico" and chave == "ds_objetivo" else None)
        if opcoes and l[chave] is not None:
            l[chave] = opcoes[(i + len(chave)) % len(opcoes)]

    if nome == "Curso":
        curso, segmento, tipo, carga = padrao.CURSOS[i]
        nivel, hora_aula, cert = NIVEIS[tipo]
        l.update(id_nivel_ensino=nivel, id_modalidade=[1, 1, 1, 1, 9, 2][i % 6] if tipo in "FQCMP" else 1, id_eixo_formativo=EIXO_DO_SEGMENTO[segmento],
                 id_segmento=ID_SEGMENTO[segmento], qt_carga_horaria=carga, tp_certificacao=cert,
                 vl_referencia=float(max(30, round(carga * hora_aula * (0.92 + i % 5 * 0.04) / 10) * 10)),
                 ds_curso=DESCRICOES.get(curso, f"{padrao.TIPOS[tipo]} de {carga} horas no segmento {segmento}."),
                 qt_vagas_minimas=[16, 20, 12, 15][i % 4], fl_aceita_bolsa=int(tipo in "HQE" and i % 3 != 2), fl_ativo=int(i % 9 != 7))
        lancado = date(2021, 2, 1) + timedelta(days=i * 11 % 1000)       # antes de qualquer turma
        l.update(dt_lancamento=lancado.isoformat(), dh_atualizacao=hora(dia(lancado + timedelta(days=30), date(2026, 11, 20))))
        l["dt_desativacao"] = (HOJE - timedelta(days=20 + i % 40)).isoformat()   # vale só para os inativos
    elif nome == "EixoFormativo":
        l["fl_ativo"] = int(i < padrao.EIXOS_COM_OFERTA)
    elif nome == "Segmento":
        segmento = l["nm_segmento"]
        l.update(id_eixo_formativo=EIXO_DO_SEGMENTO[segmento], nm_ambiente_predominante=padrao.SEGMENTOS[segmento][1], fl_ativo=1)
    elif nome == "Mesorregiao":
        l.update(ds_mesorregiao="Mesorregião de Minas Gerais, na divisão regional do IBGE.", fl_ativo=1)
    elif nome == "Municipio":
        m = MUNICIPIOS[i]
        l.update(cd_municipio=m["codigo"], nm_municipio=m["nome"], qt_populacao=m["populacao"], qt_area_km2=round(m["area_km2"], 2),
                 vl_pib_per_capita=m["pib_per_capita"], nr_idh=m["idhm"], fl_possui_unidade=int(m["nome"] in padrao.SEDES),
                 id_mesorregiao=next(r["id_mesorregiao"] for r in linhas_de(dados, "Mesorregiao") if r["nm_mesorregiao"] == m["mesorregiao"]))
    elif nome == "PopulacaoFaixaEtaria":                            # dez municípios × faixas, alternando o sexo
        m, k = MUNICIPIOS[i % 10], i // 10
        faixa, sexo = FAIXAS[(i % 10 + k) % 5], "FM"[(i % 10 // 5 + k // 5) % 2]
        l.update(id_municipio=i % 10 + 1, an_referencia=2022, tp_faixa_etaria=faixa, sg_sexo=sexo, qt_habitantes=m["faixas"][faixa][sexo])
    elif nome == "IndicadorMunicipal":                              # sintético, em escala com a população
        m = achar(dados, "Municipio", "id_municipio", l["id_municipio"])
        indicador_municipal(l, m["qt_populacao"], m["vl_pib_per_capita"])
    elif nome == "MovimentacaoEmprego":
        porte = achar(dados, "Municipio", "id_municipio", l["id_municipio"])["qt_populacao"] ** 0.5
        l["qt_admissoes"] = max(2, int(porte * rnd.uniform(0.08, 0.45)))
        l["qt_desligamentos"] = max(1, int(l["qt_admissoes"] * rnd.uniform(0.7, 1.15)))
        l["qt_saldo"] = l["qt_admissoes"] - l["qt_desligamentos"]
    elif nome == "Unidade":
        unidade, municipio = padrao.UNIDADES[i]
        l.update(nm_unidade=unidade, id_municipio=achar(dados, "Municipio", "nm_municipio", municipio)["id_municipio"], sg_unidade=padrao.SIGLAS[i],
                 tp_unidade="Escola e sede administrativa" if i == 0 else "Polo" if i >= 28 else "Escola", fl_ativa=1,
                 qt_area_construida_m2=float(round(rnd.uniform(900, 2200) if i >= 28 else rnd.uniform(2400, 6800))),
                 dt_inauguracao=dia(date(2004 + i // 3, 1, 20), date(2004 + i // 3, 11, 30)).isoformat())
    elif nome == "DimCurso":
        c = achar(dados, "Curso", "id_curso", l["id_curso"])
        l.update(id_eixo_formativo=c["id_eixo_formativo"], nm_eixo_formativo=padrao.EIXOS[c["id_eixo_formativo"] - 1])
    elif nome == "DimUnidade":
        u = achar(dados, "Unidade", "id_unidade", l["id_unidade"])
        l.update(id_municipio=u["id_municipio"], fl_atual=1, nm_municipio=achar(dados, "Municipio", "id_municipio", u["id_municipio"])["nm_municipio"])
    elif nome == "MatrizCurricular":
        curso = linhas_de(dados, "Curso")[i % len(linhas_de(dados, "Curso"))]
        l.update(id_curso=curso["id_curso"], qt_carga_horaria=curso["qt_carga_horaria"], cd_versao=f"{2024 + i % 2}.1",
                 dt_inicio_vigencia=date(2024 + i % 2, 2, 1).isoformat(),
                 dt_fim_vigencia=None, st_matriz="Vigente")
    elif nome == "UnidadeCurricular":
        l["ds_ementa"] = UCS[i % 10]
        l["qt_carga_horaria"] = [40, 60, 80][i % 3]
        l["qt_horas_praticas"] = l["qt_carga_horaria"] // 2
    elif nome == "Competencia":
        l["ds_competencia"] = f"Capacidade de {l['nm_competencia'].rstrip(' IVX').lower()} em situações reais de trabalho."
    elif nome == "Prerequisito":
        l["ds_prerequisito"] = {"Idade mínima": "Idade mínima na data de início da turma.", "Escolaridade": "Comprovar a escolaridade exigida.",
                                "Curso anterior": "Ter concluído o curso indicado.", "Documento": "Apresentar o documento exigido na matrícula."}[l["tp_prerequisito"]]

    elif nome == "Aluno":
        primeiro = l["nm_aluno"].split()[0]
        l["sg_sexo"] = "F" if primeiro in FEMININOS else "M"
        sobrenomes = l["nm_aluno"].split()[1:]
        idade = (HOJE - d(l["dt_nascimento"])).days // 365
        if i % 8 == 5:                                             # alguns alunos menores de idade
            l["dt_nascimento"] = dia(date(2009, 3, 1), date(2011, 8, 1)).isoformat()
            idade = (HOJE - d(l["dt_nascimento"])).days // 365
        l["nm_social"] = None
        l["nm_responsavel_legal"] = f"{['Regina', 'Marcos', 'Helena', 'Paulo'][i % 4]} {' '.join(sobrenomes)}" if idade < 18 else None
        if idade < 18:
            l.update(tp_estado_civil="Solteiro", tp_escolaridade="Médio incompleto", vl_renda_familiar_declarada=2400.0 + i * 13)
        if not l["fl_pessoa_com_deficiencia"] or i % 4:
            l["fl_pessoa_com_deficiencia"], l["ds_necessidade_especifica"] = 0, None
        if l["qt_pessoas_domicilio"] is not None:
            l["qt_pessoas_domicilio"] = 1 + i % 5
    elif nome == "Colaborador":
        l["sg_sexo"] = "F" if l["nm_colaborador"].split()[0] in FEMININOS else "M"
        l["fl_docente"] = int(l["id_cargo"] in (1, 2))
        l["qt_horas_semanais"] = [20, 30, 40, 44][i % 4]
        adm = dia(date(2016, 1, 1), date(2025, 6, 1))
        l["dt_admissao"] = adm.isoformat()
        l["st_colaborador"] = "Desligado" if i % 13 == 6 else "Afastado" if i % 11 == 4 else "Férias" if i % 9 == 2 else "Ativo"
        l["dt_desligamento"] = dia(adm + timedelta(days=200), HOJE - timedelta(days=20)).isoformat() if l["st_colaborador"] == "Desligado" else None

        if l["tp_vinculo"] == "Estagiário" and l["tp_titulacao"] not in ("Médio", "Técnico"):
            l["tp_vinculo"] = "CLT"

    elif nome == "Turma":
        matriz = achar(dados, "MatrizCurricular", "id_matriz_curricular", l["id_matriz_curricular"])
        curso = achar(dados, "Curso", "id_curso", matriz["id_curso"])
        l["id_curso"] = curso["id_curso"]
        duracao = max(42, round(curso["qt_carga_horaria"] / 18) * 7)
        fase = ("Concluída" if i % 2 == 0 else "Em andamento") if i < 10 else ["Concluída", "Em andamento", "Planejada"][i % 3]
        ini = (HOJE - timedelta(days=duracao + rnd.randint(20, 200)) if fase == "Concluída"
               else HOJE - timedelta(days=rnd.randint(min(25, duracao // 2), duracao - 20)) if fase == "Em andamento"
               else HOJE + timedelta(days=rnd.randint(20, 120)))
        fim = ini + timedelta(days=duracao)
        l["id_turno"] = TURNOS[i % len(TURNOS)]
        vagas = [16, 20, 25, 25, 30, 30, 40][i % 7]
        matriculados = max(1, round(vagas * rnd.uniform(0.62, 1.0)))
        l.update(qt_vagas=vagas, qt_matriculados=matriculados, pc_ocupacao=round(100 * matriculados / vagas, 2),
                 tp_financiamento="Corporativa" if curso["id_nivel_ensino"] == NIVEIS["A"][0] or i % 10 == 3 else "Bolsa integral" if i % 10 == 8 else "Pagante")
        turno = achar(dados, "Turno", "id_turno", l["id_turno"])
        l.update(dt_inicio=ini.isoformat(), dt_fim=fim.isoformat(), st_turma=fase,
                 nm_turma=f"{curso['nm_curso']} · {turno['nm_turno']} {ini.year}/{1 if ini.month <= 6 else 2}"[:120])
        criada = min(ini - timedelta(days=rnd.randint(40, 90)), HOJE - timedelta(days=40))
        l["dh_cadastro"] = hora(criada)
    elif nome == "Matricula":
        sit, turma = l["id_situacao_matricula"], achar(dados, "Turma", "id_turma", l["id_turma"])
        l["fl_bolsista"] = int(turma["tp_financiamento"] == "Bolsa integral" or (turma["tp_financiamento"] == "Pagante" and i % 7 == 1))
        if sit == 4:
            l.update(pc_frequencia_acumulada=round(rnd.uniform(78, 99), 2), md_final=round(rnd.uniform(62, 97), 2))
        elif sit in (5, 6):
            l["pc_frequencia_acumulada"] = round(rnd.uniform(15, 58), 2)
        elif sit in (1, 10) or d(turma["dt_inicio"]) > HOJE:
            l["pc_frequencia_acumulada"] = 0.0
        else:
            l["pc_frequencia_acumulada"] = round(rnd.uniform(70, 98), 2)

    elif nome == "Diario":
        turma = achar(dados, "Turma", "id_turma", l["id_turma"])
        ini, fim = d(turma["dt_inicio"]), d(turma["dt_fim"])
        previstas = [20, 24, 30, 40][i % 4]
        andamento = min(1.0, max(0.0, (HOJE - ini).days / max((fim - ini).days, 1)))
        l.update(dt_inicio=ini.isoformat(), dt_fim=fim.isoformat(), qt_aulas_previstas=previstas,
                 qt_aulas_ministradas=round(previstas * andamento), st_diario="Fechado" if fim < HOJE else "Aberto")
        l["dh_cadastro"] = hora(min(ini, HOJE - timedelta(days=30)))
    elif nome == "Aula":
        l["qt_horas_aula"] = 3.0
        if l["st_aula"] != "Realizada":
            l["ds_conteudo_ministrado"] = None
    elif nome == "Frequencia":
        aula = achar(dados, "Aula", "id_aula", l["id_aula"])
        l["fl_presente"] = int(i % 6 != 2)
        l["fl_falta_justificada"] = int(not l["fl_presente"] and i % 12 == 2)
        if not l["fl_falta_justificada"]:
            l["ds_justificativa"] = None
        l["dh_registro"] = f"{aula['dt_aula']} {aula['hr_fim']}"
    elif nome == "Avaliacao":
        tipos = {"Prova teórica": "Prova", "Projeto aplicado": "Projeto", "Atividade em laboratório": "Atividade prática",
                 "Recuperação final": "Recuperação", "Simulado": "Prova", "Portfólio": "Projeto"}
        diario = achar(dados, "Diario", "id_diario", l["id_diario"])
        l["tp_avaliacao"] = tipos.get(re.sub(r" (II|III|IV|V|VI)$", "", l["nm_avaliacao"]), "Atividade prática")
        l["dt_aplicacao"] = dia(d(diario["dt_inicio"]) + timedelta(days=14), min(d(diario["dt_fim"]), HOJE - timedelta(days=5))).isoformat()
        l["nt_maxima"], l["pc_peso"] = 100.0, [20.0, 25.0, 30.0][i % 3]
        l["dh_cadastro"] = hora(d(l["dt_aplicacao"]) - timedelta(days=10))
    elif nome == "NotaAvaliacao":
        prova = achar(dados, "Avaliacao", "id_avaliacao", l["id_avaliacao"])
        l["fl_entregue"] = int(i % 10 != 4)
        l["nt_obtida"] = round(rnd.uniform(52, 100), 1) if l["fl_entregue"] else None
        if not l["fl_entregue"]:
            l["ds_devolutiva"] = None
        l["dh_lancamento"] = hora(min(HOJE, d(prova["dt_aplicacao"]) + timedelta(days=rnd.randint(1, 4))))
    elif nome == "HistoricoSituacao":
        m = achar(dados, "Matricula", "id_matricula", l["id_matricula"])
        inicial = i % 2 == 0
        l["id_situacao_matricula"] = 2 if inicial else m["id_situacao_matricula"]
        l["dh_situacao"] = hora(d(m["dt_matricula"] if inicial else m["dt_situacao"]))
    elif nome == "Certificado":
        m = achar(dados, "Matricula", "id_matricula", l["id_matricula"])
        turma = achar(dados, "Turma", "id_turma", m["id_turma"])
        emissao = min(HOJE - timedelta(days=1), d(m["dt_conclusao"]) + timedelta(days=rnd.randint(5, 30)))
        l["tp_certificacao"] = achar(dados, "Curso", "id_curso", turma["id_curso"])["tp_certificacao"]
        l["dt_emissao"] = emissao.isoformat()
        l["dt_entrega"] = min(HOJE, emissao + timedelta(days=rnd.randint(2, 20))).isoformat() if i % 4 != 3 else None
        l["fl_segunda_via"] = 0

    elif nome == "ContratoEstagio":
        m = achar(dados, "Matricula", "id_matricula", l["id_matricula"])
        turma = achar(dados, "Turma", "id_turma", m["id_turma"])
        ini = min(dia(d(turma["dt_inicio"]), d(turma["dt_inicio"]) + timedelta(days=90)), HOJE - timedelta(days=30))
        fim = ini + timedelta(days=[180, 270, 365][i % 3])
        status = "Rescindido" if i % 9 == 3 else "Encerrado" if fim < HOJE else "Vigente"
        l.update(dt_inicio=ini.isoformat(), dt_fim=fim.isoformat(), qt_horas_semanais=[20, 25, 30][i % 3],
                 vl_bolsa_auxilio=float([750, 900, 1100, 1300][i % 4]), st_contrato=status,
                 dt_rescisao=dia(ini + timedelta(days=20), min(fim, HOJE)).isoformat() if status == "Rescindido" else None)
    elif nome == "AcompanhamentoEstagio":
        c = achar(dados, "ContratoEstagio", "id_contrato_estagio", l["id_contrato_estagio"])
        ini, ate = d(c["dt_inicio"]), min(d(c["dt_rescisao"] or c["dt_fim"]), HOJE)
        ref = dia(ini + timedelta(days=14), ate)
        l["dt_referencia"] = ref.isoformat()
        l["qt_horas_cumpridas"] = max(1, (ref - ini).days // 7 * c["qt_horas_semanais"])

    elif nome == "Chamado":
        # mesma ordem da tabela de assuntos
        l["ds_solicitacao"] = ["Preciso corrigir meus dados de matrícula.", "Solicito a segunda via do boleto.", "Quando sai o meu certificado?",
                               "Não consigo acessar o portal.", "Minha frequência está incorreta.", "Gostaria de revisar uma nota.",
                               "Ar-condicionado da sala sem funcionar.", "Como registro o meu estágio?", "Quero cancelar a matrícula.",
                               "Elogio ao atendimento da secretaria."][(l["id_assunto_chamado"] - 1) % 10]
        l["qt_horas_sla"] = {"Alta": 24, "Média": 48, "Baixa": 72}[l["tp_prioridade"]]
        aberto = d(l["dh_abertura"])
        if l["st_chamado"] == "Resolvido":
            l["dh_fechamento"] = hora(min(HOJE, aberto + timedelta(days=rnd.randint(1, 4))), 17)
        else:
            l["dh_fechamento"] = None
    elif nome == "Inscricao":
        lead = achar(dados, "Lead", "id_lead", l["id_lead"])
        l["dt_inscricao"] = min(HOJE, d(lead["dh_captura"]) + timedelta(days=rnd.randint(0, 20))).isoformat()
        l["tp_dispositivo"] = ["Celular", "Computador", "Celular", "Balcão"][i % 4]
        if l["vl_taxa_inscricao"] is not None:
            l["vl_taxa_inscricao"] = float([30, 45, 60][i % 3])
        if l["id_matricula"] is not None:
            lead["st_lead"], lead["tp_motivo_descarte"] = "Inscrito", None
    elif nome == "ValorCurso":
        base = achar(dados, "Curso", "id_curso", l["id_curso"])["vl_referencia"]
        l["vl_curso"] = round(base * (0.95 + (i % 5) * 0.025), 2)

    elif nome == "Contrato":
        m = achar(dados, "Matricula", "id_matricula", l["id_matricula"])
        turma = achar(dados, "Turma", "id_turma", m["id_turma"])
        bruto = achar(dados, "Curso", "id_curso", turma["id_curso"])["vl_referencia"]
        l["id_programa_bolsa"] = 1 + i % 10 if m["fl_bolsista"] else None
        pct = 0.0 if l["id_programa_bolsa"] is None else [0.1, 0.2, 0.3, 0.5][i % 4]
        l.update(vl_bruto=bruto, vl_desconto=round(bruto * pct, 2), qt_parcelas=[5, 10, 12][i % 3],
                 dt_assinatura=m["dt_matricula"], st_contrato="Cancelado" if m["id_situacao_matricula"] == 6 else "Ativo")
        l["vl_liquido"] = round(l["vl_bruto"] - l["vl_desconto"], 2)
    elif nome == "Parcela":
        c = achar(dados, "Contrato", "id_contrato", l["id_contrato"])
        anteriores = sum(r["id_contrato"] == l["id_contrato"] for r in dados.get("_parcelas", []))
        nr = anteriores + 1
        venc = d(c["dt_assinatura"]) + timedelta(days=30 * nr)
        status = "Em aberto" if venc > HOJE else "Vencida" if i % 7 == 4 else "Paga"
        quitacao = min(HOJE, venc - timedelta(days=rnd.randint(0, 4))) if status == "Paga" else None
        atraso = status == "Vencida"
        l.update(nr_parcela=nr, dt_vencimento=venc.isoformat(), vl_parcela=round(c["vl_liquido"] / c["qt_parcelas"], 2),
                 st_parcela=status, dt_quitacao=quitacao.isoformat() if quitacao else None)
        l.update(vl_multa=round(l["vl_parcela"] * 0.02, 2) if atraso else 0.0, vl_juros=round(l["vl_parcela"] * 0.01, 2) if atraso else 0.0)
        l["dh_cadastro"] = hora(d(c["dt_assinatura"]))
        dados.setdefault("_parcelas", []).append(l)
    elif nome == "Recebimento":
        dados.setdefault("_recebidas", set()).add(l["id_parcela"])
        p = achar(dados, "Parcela", "id_parcela", l["id_parcela"])
        l["dt_recebimento"] = p["dt_quitacao"]
        l["vl_recebido"] = round(p["vl_parcela"] + p["vl_multa"] + p["vl_juros"], 2)
        l["qt_parcelas_cartao"] = 1 if l["tp_meio_pagamento"] == "Cartão de crédito" else None
        l["dh_processamento"] = hora(d(p["dt_quitacao"]), 20)

    elif nome == "FolhaPagamento":
        cargo = achar(dados, "Colaborador", "id_colaborador", l["id_colaborador"])["id_cargo"]
        l["vl_salario_base"] = round(SALARIOS[(cargo - 1) % 10] * rnd.uniform(0.94, 1.12), 2)
        l["st_folha"] = "Paga" if d(l["dt_pagamento"]) <= HOJE else "Calculada"
        l["vl_proventos_adicionais"] = round(l["vl_salario_base"] * rnd.uniform(0, 0.15), 2)
        l["vl_descontos"] = round((l["vl_salario_base"] + l["vl_proventos_adicionais"]) * rnd.uniform(0.11, 0.22), 2)
        l["vl_liquido"] = round(l["vl_salario_base"] + l["vl_proventos_adicionais"] - l["vl_descontos"], 2)
        l["vl_encargos"] = round(l["vl_salario_base"] * 0.28, 2)
    elif nome == "FolhaLancamento":
        folha = achar(dados, "FolhaPagamento", "id_folha_pagamento", l["id_folha_pagamento"])
        verba, base = l["id_verba"], folha["vl_salario_base"]
        l["tp_natureza"] = "Desconto" if verba in (6, 7, 8, 9) else "Provento"
        fator = {1: 1.0, 2: 0.06, 3: 0.04, 4: 0.33, 5: 0.5, 6: 0.11, 7: 0.075, 8: 0.06, 9: 0.03, 10: 0.08}[verba]
        l["vl_lancamento"] = round(base * fator, 2)
        if l["qt_referencia"] is not None:
            l["qt_referencia"] = 30.0 if verba == 1 else 8.0 if verba in (2, 3) else 1.0
    elif nome == "Orcamento":
        orcado = float(rnd.randrange(40, 900) * 1000)
        supl = float(rnd.randrange(0, 8) * 2500)
        pct = round(rnd.uniform(48, 99), 2)
        l.update(vl_orcado=orcado, vl_suplementado=supl, vl_realizado=round((orcado + supl) * pct / 100, 2), pc_execucao=pct)

    elif nome == "Emprestimo":
        saiu = d(l["dt_emprestimo"]) if i % 3 else HOJE - timedelta(days=rnd.randint(1, 40))
        renov = i % 3 if i % 3 < 3 else 0
        prevista = saiu + timedelta(days=14 * (1 + renov))
        devolvido = i % 3 == 1
        volta = min(HOJE, saiu + timedelta(days=rnd.randint(3, 14 * (1 + renov) + 6))) if devolvido else None
        status = "Devolvido" if devolvido else "Atrasado" if prevista < HOJE else "Em aberto"
        atraso = max(0, ((volta or HOJE) - prevista).days)
        l.update(dt_emprestimo=saiu.isoformat(), dt_prevista_devolucao=prevista.isoformat(), qt_renovacoes=renov,
                 dt_devolucao=volta.isoformat() if volta else None, st_emprestimo=status, vl_multa=float(atraso) if atraso else 0.0)
    elif nome == "OrdemServico":
        aberto = d(l["dh_abertura"])
        l["dt_prazo"] = (aberto + timedelta(days={"Urgente": 2, "Alta": 5, "Média": 10, "Baixa": 20}[l["tp_prioridade"]])).isoformat()
        if l["st_os"] == "Concluída":
            l["dh_conclusao"] = hora(min(HOJE, aberto + timedelta(days=rnd.randint(1, 12))), 16)
            l["vl_custo_real"] = round((l["vl_custo_estimado"] or 500.0) * rnd.uniform(0.85, 1.2), 2)
        problema, solucao = {"Preventiva": ("Revisão periódica programada.", "Revisão executada e registrada."),
                             "Corretiva": ("Equipamento não liga.", "Peça substituída e testada."),
                             "Predial": ("Vazamento na pia do ambiente.", "Vazamento reparado no local."),
                             "Instalação": ("Instalar equipamento no ambiente.", "Equipamento instalado e testado.")}[l["tp_manutencao"]]
        l["ds_problema"] = problema
        if l["st_os"] == "Concluída":
            l["tx_solucao"] = solucao
    elif nome == "Execucao":
        ini = datetime.fromisoformat(l["dh_inicio"])
        rej = 0 if l["st_execucao"] == "Sucesso" else max(1, l["qt_linhas_lidas"] // 40)
        l["qt_linhas_rejeitadas"] = rej
        l["qt_linhas_gravadas"] = 0 if l["st_execucao"] == "Falha" else l["qt_linhas_lidas"] - rej
        if l["st_execucao"] == "Falha":
            l["qt_linhas_rejeitadas"] = l["qt_linhas_lidas"]
        l["dh_fim"] = None if l["st_execucao"] == "Em execução" else (ini + timedelta(minutes=rnd.randint(2, 45))).strftime("%Y-%m-%d %H:%M:%S")
    elif nome == "Ambiente":
        tipo = achar(dados, "TipoAmbiente", "id_tipo_ambiente", l["id_tipo_ambiente"])["nm_tipo_ambiente"]
        l["qt_capacidade"] = [20, 30, 30, 36][i % 4]
        l["qt_area_m2"] = round(l["qt_capacidade"] * rnd.uniform(1.6, 2.6), 2)
        l["qt_computadores"] = l["qt_capacidade"] if tipo == "Laboratório de informática" else 1
        l["nm_ambiente"] = f"{tipo} {i // 10 + 1:02d}"
        l["st_ambiente"] = "Em manutenção" if i % 11 == 7 else "Desativado" if i % 23 == 19 else "Disponível"
    elif nome == "BemPatrimonial":
        l["ds_bem"] = BENS[l["id_categoria_bem"]]
        base = {1: 3900, 2: 650, 3: 18500, 4: 480, 5: 5200, 6: 3100, 7: 98000, 8: 7400, 9: 2800, 10: 1350}[l["id_categoria_bem"]]
        l["vl_aquisicao"] = round(base * rnd.uniform(0.9, 1.15), 2)
        anos = (HOJE - d(l["dt_aquisicao"])).days / 365
        l["vl_depreciado"] = round(l["vl_aquisicao"] * min(0.9, anos * 0.2), 2)
        l["vl_residual"] = round(l["vl_aquisicao"] - l["vl_depreciado"], 2)
        if l["id_categoria_bem"] == 7 and "id_ambiente" in nulos:
            l["id_ambiente"] = None
        if l["dt_fim_garantia"] is not None:
            l["dt_fim_garantia"] = (d(l["dt_aquisicao"]) + timedelta(days=[365, 730][i % 2])).isoformat()
    elif nome == "ItemPedidoCompra":
        l["ds_item"] = list(BENS.values())[i % 10]
    elif nome == "Ocupacao":
        l["ds_atividades"] = f"Atividades típicas de {l['nm_ocupacao'].rstrip(' IVX').lower()}."
    elif nome == "Processo":
        l["ds_processo"] = f"{l['nm_processo'].rstrip(' IVX')} para a área analítica."
    elif nome == "Indicador":
        l["ds_formula_calculo"], l["ds_fonte_dados"] = INDICADORES[i % 10]
    elif nome == "RegraQualidade" and "ds_regra" in l:
        l["ds_regra"] = ["Campo obrigatório preenchido", "Chave sem duplicidade", "Data dentro do intervalo válido", "Referência existente na tabela de origem"][i % 4]
    elif nome == "TB_PARAMETROS":
        l["DES_PAR"] = ["Média mínima para aprovação", "Frequência mínima (%)", "Dias de tolerância de vencimento", "Vagas padrão por turma"][i % 4]
        l["VAL_PAR"] = ["60", "75", "3", "30"][i % 4]
    elif nome == "TB_ALU_ANTIGO":
        for chave in l:
            if re.match(r"CPL_\d", chave):
                l[chave] = None if chave in nulos else ""
        for chave, ops in (("CID_ALU", ["BELO HORIZONTE", "MONTES CLAROS", "UBERABA"]), ("OBS_ALU", ["MIGRADO", "SEM DOCUMENTO", "CADASTRO ANTIGO"]),
                           ("PRF_ALU", ["AUXILIAR", "ESTUDANTE", "VENDEDOR"])):
            if l.get(chave) is not None:
                l[chave] = ops[i % 3]

    elif nome in ("FatoMatricula", "FatoReceita", "FatoFrequenciaMensal"):
        if nome == "FatoReceita":
            p = achar(dados, "Parcela", "id_parcela", l["id_parcela"])
            m = achar(dados, "Matricula", "id_matricula", achar(dados, "Contrato", "id_contrato", p["id_contrato"])["id_matricula"])
            ref = d(p["dt_vencimento"])
        else:
            m = achar(dados, "Matricula", "id_matricula", l["id_matricula"])
            ref = d(m["dt_matricula"])
        turma = achar(dados, "Turma", "id_turma", m["id_turma"])
        for campo, dim, chave, v in (("sk_curso", "DimCurso", "id_curso", turma["id_curso"]), ("sk_unidade", "DimUnidade", "id_unidade", turma["id_unidade"]),
                                     ("sk_aluno", "DimAluno", "id_aluno", m["id_aluno"])):
            achado = achar(dados, dim, chave, v) if campo in l else None
            if achado:
                l[campo] = achado[campo]
        if nome == "FatoMatricula":
            c = next((r for r in linhas_de(dados, "Contrato") if r["id_matricula"] == m["id_matricula"]), None)
            if c:
                l["vl_contratado"] = c["vl_liquido"]
        del ref

    # carimbos: o registro nasce depois do fato e é alterado depois de nascer
    col = EVENTO.get(nome)
    if col and l.get(col):
        fato = d(l[col])
        if "dh_cadastro" in l:
            criado = min(fato, HOJE - timedelta(days=1))
            l["dh_cadastro"] = hora(criado, 20 if col in ("dh_registro", "dh_lancamento", "dt_recebimento") else 19)
            if col.startswith("dh_"):
                l["dh_cadastro"] = l[col]
        if nome == "Recebimento":
            l["dh_cadastro"] = l["dh_processamento"]
    criado = l.get("dh_cadastro")
    if criado:
        base = d(criado)
        for chave in ("dh_alteracao", "dh_atualizacao"):
            if l.get(chave):
                l[chave] = max(criado, hora(min(HOJE - timedelta(days=1), base + timedelta(days=rnd.randint(1, 20)))))
