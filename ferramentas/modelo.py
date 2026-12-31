"""
Modelo declarativo do ecossistema de dados da InovaPro (empresa privada FICTÍCIA).
Nenhum nome aqui vem de um ambiente real.

Sintaxe de coluna (tokens separados por espaço):
  nome[:TIPO][>Referencia][*][?][!P|!S|!C|!U]{v1|v2}[col=v1|v2]~formula<fk.coluna
  *  chave primária          ?  aceita NULL            >  chave estrangeira
  !P dado pessoal  !S pessoal sensível  !C confidencial  !U referência única (1:1)
  {} domínio de valores      [] preenchida só quando a condição vale
  ~  calculada               <  copiada do registro referenciado (desnormalização)
O tipo, quando omitido, segue a convenção de nomes (ver gerar_catalogo.py).
A primeira coluna "id_" sem referência é a chave primária.
"""

import padrao_inovapro as padrao

SINTETICO = "Registros sintéticos, gerados para a demonstração."
SINTETICO_TERRITORIAL = ("Municípios reais (IBGE); os demais valores são sintéticos, gerados para a demonstração. "
                         "Não representam estatísticas oficiais nem organizações existentes.")

BANCOS: list[dict] = []
TABELAS: list[dict] = []
VIEWS: list[dict] = []
_banco = _schema = None


def banco(nome, servidor, descricao, area, periodicidade):
    global _banco
    _banco = {"nome": nome, "servidor": servidor, "descricao": descricao, "area": area,
              "periodicidade": periodicidade, "schemas": {}}
    BANCOS.append(_banco)


def schema(nome, dominio, descricao, classe="Interno", doc="completa", periodicidade=None):
    global _schema
    _schema = nome
    _banco["schemas"][nome] = {"descricao": descricao, "dominio": dominio, "classe": classe,
                               "doc": doc, "periodicidade": periodicidade or _banco["periodicidade"]}


def T(nome, entidade, linhas, negocio, grao, finalidade, colunas, **extra):
    TABELAS.append({"banco": _banco["nome"], "schema": _schema, "nome": nome, "entidade": entidade,
                    "linhas": linhas, "negocio": negocio, "grao": grao, "finalidade": finalidade,
                    "spec": colunas, "origem": SINTETICO, "descricoes": {}, **extra})


def L(nome, entidade, valores, **extra):
    """Tabela de domínio, com no mínimo dez valores."""
    chave = "".join("_" + c.lower() if c.isupper() else c for c in nome).lstrip("_")
    valores = valores.split("|")
    assert len(valores) >= 10, nome
    T(nome, entidade, len(valores), f"Valores padronizados para classificar {entidade}.", f"Um registro por valor de {nome}",
      "Padronizar cadastros e permitir agrupamentos consistentes.",
      f"id_{chave} cd_{chave}:VARCHAR(10) nm_{chave} ds_{chave}:NVARCHAR(300)? fl_ativo dt_cadastro",
      valores=valores, lookup=True, **extra)


def V(nome, negocio, grao, finalidade, de, juntar, colunas, dominio=None):
    VIEWS.append({"banco": _banco["nome"], "schema": _schema, "nome": nome, "negocio": negocio, "grao": grao,
                  "finalidade": finalidade, "de": de, "juntar": juntar, "cols": colunas, "dominio": dominio, "origem": SINTETICO})


# =====================================================================
banco("InovaAcademico", "INV-SQL-OPER", "Portfólio de cursos, secretaria escolar, diário de classe e estágios.",
      "Gerência de Ensino", "Diária")
schema("portfolio", "Portfólio de cursos", "Catálogo de cursos, matrizes e componentes curriculares", "Público")
L("EixoFormativo", "o eixo formativo", "|".join(padrao.EIXOS))
T("Segmento", "o segmento", len(padrao.SEGMENTOS), "Segmentos do portfólio, agrupados por eixo formativo.", "Um registro por segmento",
  "Classificar cursos e comparar a oferta entre unidades.",
  "id_segmento cd_segmento:VARCHAR(10) nm_segmento id_eixo_formativo>EixoFormativo nm_ambiente_predominante fl_ativo dt_cadastro",
  nomes=list(padrao.SEGMENTOS))
L("Modalidade", "a modalidade", "Presencial|Híbrido|A distância|Semipresencial|Em empresa|Intensiva|Modular|Itinerante|On-line ao vivo|Alternância")
L("NivelEnsino", "o nível de ensino", "|".join([*list(padrao.TIPOS.values())[:7], "Trilha corporativa", *list(padrao.TIPOS.values())[7:]]))
T("Curso", "o curso", len(padrao.CURSOS), "Cursos que a InovaPro pode ofertar, com suas características comerciais e pedagógicas.", "Um registro por curso",
  "Base do portfólio para planejamento de turmas, divulgação e matrícula.",
  "id_curso cd_curso nm_curso ds_curso id_eixo_formativo>EixoFormativo id_segmento>Segmento id_modalidade>Modalidade id_nivel_ensino>NivelEnsino qt_carga_horaria:SMALLINT qt_vagas_minimas:SMALLINT vl_referencia tp_certificacao{Certificado|Diploma|Declaração} fl_ativo fl_aceita_bolsa dt_lancamento dt_desativacao?[fl_ativo=0] dh_atualizacao",
  nomes=[c[0] for c in padrao.CURSOS])
T("MatrizCurricular", "a matriz curricular", 410, "Versões da organização curricular de cada curso.", "Um registro por versão de matriz de um curso",
  "Controlar qual currículo vale para cada turma.",
  "id_matriz_curricular id_curso>Curso cd_versao:VARCHAR(10) dt_inicio_vigencia dt_fim_vigencia? qt_carga_horaria:SMALLINT st_matriz{Vigente|Em revisão|Encerrada} ds_justificativa? dh_atualizacao")
T("UnidadeCurricular", "a unidade curricular", 4800, "Componentes que formam as matrizes curriculares.", "Um registro por unidade curricular",
  "Base para diário de classe, avaliação e alocação docente.",
  "id_unidade_curricular cd_unidade_curricular nm_unidade_curricular ds_ementa:NVARCHAR(MAX) qt_carga_horaria:SMALLINT qt_horas_praticas:SMALLINT? tp_unidade{Teórica|Prática|Projeto integrador|Estágio} fl_ativo dh_atualizacao",
  nomes=["Lógica de Programação", "Banco de Dados", "Rotinas Administrativas", "Biossegurança", "Técnicas de Cozinha", "Cadeia de Suprimentos", "Desenho Técnico", "Legislação Trabalhista", "Atendimento ao Cliente", "Projeto Integrador"])
T("MatrizUnidadeCurricular", "a composição da matriz", 12400, "Posição e carga de cada unidade curricular dentro de uma matriz.", "Um registro por matriz e unidade curricular",
  "Montar o itinerário formativo.",
  "id_matriz_curricular*>MatrizCurricular id_unidade_curricular*>UnidadeCurricular nr_modulo:TINYINT nr_ordem:SMALLINT qt_carga_horaria:SMALLINT fl_obrigatoria")
T("Competencia", "a competência", 1250, "Competências profissionais desenvolvidas pelos cursos.", "Um registro por competência",
  "Relacionar currículo e demandas do mundo do trabalho.",
  "id_competencia cd_competencia nm_competencia ds_competencia tp_competencia{Técnica|Socioemocional|Digital} fl_ativo",
  nomes=["Modelar dados relacionais", "Organizar rotinas administrativas", "Aplicar boas práticas de higiene", "Comunicar-se com clareza", "Resolver problemas", "Trabalhar em equipe", "Planejar a produção", "Operar ferramentas digitais", "Prevenir riscos", "Atender com empatia"])
T("CursoCompetencia", "o vínculo entre curso e competência", 3900, "Competências esperadas em cada curso.", "Um registro por curso e competência",
  "Mapear o perfil de saída dos cursos.",
  "id_curso*>Curso id_competencia*>Competencia nr_prioridade:TINYINT qt_horas_dedicadas:SMALLINT")
T("Prerequisito", "o pré-requisito", 780, "Exigências para ingresso em um curso.", "Um registro por exigência de curso",
  "Validar inscrições.",
  "id_prerequisito id_curso>Curso tp_prerequisito{Idade mínima|Escolaridade|Curso anterior|Documento} ds_prerequisito nr_idade_minima:TINYINT?[tp_prerequisito=Idade mínima] fl_obrigatorio")

schema("secretaria", "Matrículas e alunos", "Alunos, turmas, matrículas e documentos escolares", "Interno")
T("Aluno", "o aluno", 184000, "Cadastro mestre dos estudantes.", "Um registro por estudante",
  "Identificar o estudante em toda a jornada acadêmica e financeira.",
  "id_aluno nr_registro_academico:CHAR(10)!P nm_aluno nm_social?!P nr_cpf!P dt_nascimento sg_sexo:CHAR(1){F|M|N}!P tp_raca_cor?{Branca|Preta|Parda|Amarela|Indígena|Não informada}!S fl_pessoa_com_deficiencia!S ds_necessidade_especifica?[fl_pessoa_com_deficiencia=1]!S tp_estado_civil?{Solteiro|Casado|União estável|Divorciado}!P ds_email!P nr_telefone?!P ds_logradouro?!P nr_endereco:VARCHAR(10)?!P ds_bairro?!P nr_cep:CHAR(9)?!P id_municipio?>InovaMercado.territorio.Municipio tp_escolaridade{Fundamental|Médio incompleto|Médio completo|Superior incompleto|Superior completo} tp_origem_escolar?{Pública|Privada|Mista} vl_renda_familiar_declarada?!C qt_pessoas_domicilio:TINYINT? nm_responsavel_legal?!P fl_aceite_comunicacao fl_ativo dh_cadastro dh_atualizacao guid_integracao rv_registro:VARBINARY(8)")
T("ContatoEmergencia", "o contato de emergência", 96000, "Pessoas a acionar em caso de necessidade.", "Um registro por contato de um aluno",
  "Apoiar a segurança do estudante.",
  "id_contato_emergencia id_aluno>Aluno nm_contato!P tp_parentesco{Mãe|Pai|Responsável|Cônjuge|Irmão} nr_telefone!P fl_principal dh_cadastro")
L("SituacaoMatricula", "a situação da matrícula", "Pré-matrícula|Ativa|Trancada|Concluída|Evadida|Cancelada|Transferida|Reprovada|Em dependência|Aguardando documentação")
L("Turno", "o turno", "Manhã|Tarde|Noite|Integral|Sábado|Manhã e tarde|Vespertino estendido|Noturno curto|Flexível|Domingo")
T("Turma", "a turma", 21500, "Ofertas concretas de um curso em uma unidade, com período, turno e vagas.", "Um registro por turma",
  "Controlar oferta, ocupação e calendário.",
  "id_turma cd_turma nm_turma id_curso>portfolio.Curso id_matriz_curricular>portfolio.MatrizCurricular id_unidade>InovaInfra.espacos.Unidade id_turno>Turno id_sala?>InovaInfra.espacos.Ambiente dt_inicio dt_fim qt_vagas:SMALLINT qt_matriculados:SMALLINT~int(qt_vagas*r) pc_ocupacao~round(100*qt_matriculados/qt_vagas,2) st_turma{Planejada|Inscrições abertas|Em andamento|Concluída|Cancelada} tp_financiamento{Pagante|Bolsa integral|Corporativa} dh_atualizacao")
T("Matricula", "a matrícula", 412000, "Vínculo do aluno com uma turma e sua evolução.", "Um registro por aluno e turma",
  "Acompanhar ingresso, permanência, conclusão e evasão.",
  "id_matricula:BIGINT nr_matricula:VARCHAR(20) id_aluno>Aluno id_turma>Turma id_situacao_matricula>SituacaoMatricula dt_matricula dt_situacao dt_conclusao?[id_situacao_matricula=4] tp_ingresso{Balcão|Site|Convênio|Transferência|Processo seletivo} tp_motivo_saida?[id_situacao_matricula=5|6]{Financeiro|Trabalho|Saúde|Mudança|Desinteresse} pc_frequencia_acumulada md_final? fl_bolsista fl_primeira_matricula dh_cadastro dh_atualizacao")
T("HistoricoSituacao", "o histórico de situação", 1020000, "Trilha das mudanças de situação das matrículas.", "Um registro por mudança de situação",
  "Auditar a jornada do aluno.",
  "id_historico_situacao:BIGINT id_matricula>Matricula id_situacao_matricula>SituacaoMatricula dh_situacao ds_observacao? nm_usuario_registro:VARCHAR(60)")
T("TipoDocumento", "o tipo de documento", 24, "Documentos exigidos ou emitidos pela secretaria.", "Um registro por tipo de documento",
  "Parametrizar pendências e emissões.",
  "id_tipo_documento nm_tipo_documento fl_obrigatorio_matricula qt_dias_validade:SMALLINT? fl_ativo",
  nomes=["Documento de identidade", "Comprovante de residência", "Histórico escolar", "Foto 3x4", "Declaração de renda", "Atestado médico", "Certificado", "Diploma", "Declaração de matrícula", "Termo de responsabilidade", "Autorização de imagem", "Carteira de vacinação"])
T("DocumentoAluno", "o documento do aluno", 738000, "Documentos entregues pelos alunos.", "Um registro por documento entregue",
  "Controlar pendências de secretaria.",
  "id_documento_aluno:BIGINT id_aluno>Aluno id_tipo_documento>TipoDocumento nm_arquivo:VARCHAR(200) arq_documento:VARBINARY(MAX)?!P dt_entrega dt_validade? st_documento{Pendente|Validado|Recusado} dh_validacao?[st_documento=Validado|Recusado]")
T("Certificado", "o certificado", 208000, "Certificados e diplomas emitidos.", "Um registro por certificado",
  "Comprovar a conclusão e permitir validação.",
  "id_certificado id_matricula!U>Matricula cd_validacao:CHAR(16) dt_emissao dt_entrega? tp_certificacao{Certificado|Diploma|Declaração} fl_segunda_via guid_certificado")
T("Ocorrencia", "a ocorrência escolar", 37500, "Registros disciplinares e de acompanhamento.", "Um registro por ocorrência",
  "Apoiar ações pedagógicas.",
  "id_ocorrencia id_matricula>Matricula tp_ocorrencia{Elogio|Advertência|Acompanhamento|Atendimento pedagógico} ds_relato:NVARCHAR(MAX)!S dh_ocorrencia fl_responsavel_comunicado")

schema("diario", "Gestão educacional", "Planos de aula, frequência e avaliações")
T("Diario", "o diário de classe", 162000, "Diário de cada unidade curricular ofertada em uma turma.", "Um registro por turma e unidade curricular",
  "Concentrar aulas, presença e notas.",
  "id_diario id_turma>secretaria.Turma id_unidade_curricular>portfolio.UnidadeCurricular id_colaborador>InovaPessoas.quadro.Colaborador dt_inicio dt_fim qt_aulas_previstas:SMALLINT qt_aulas_ministradas:SMALLINT~int(qt_aulas_previstas*r) st_diario{Aberto|Em fechamento|Fechado}")
T("Aula", "a aula", 2900000, "Aulas planejadas e realizadas.", "Um registro por aula",
  "Registrar o que foi ministrado.",
  "id_aula:BIGINT id_diario>Diario dt_aula hr_inicio hr_fim qt_horas_aula:DECIMAL(4,2) ds_conteudo_ministrado? fl_reposicao st_aula{Prevista|Realizada|Cancelada}")
T("Frequencia", "a frequência", 58000000, "Presença de cada matrícula em cada aula.", "Um registro por aula e matrícula",
  "Calcular assiduidade e sinalizar risco de evasão.",
  "id_aula*>Aula id_matricula*>secretaria.Matricula fl_presente fl_falta_justificada~0|(1-fl_presente) ds_justificativa?[fl_presente=0] dh_registro")
T("Avaliacao", "a avaliação", 486000, "Instrumentos avaliativos aplicados nos diários.", "Um registro por avaliação",
  "Organizar a composição da nota.",
  "id_avaliacao id_diario>Diario nm_avaliacao tp_avaliacao{Prova|Projeto|Atividade prática|Participação|Recuperação} dt_aplicacao pc_peso nt_maxima",
  nomes=["Prova teórica", "Projeto aplicado", "Atividade em laboratório", "Seminário", "Recuperação final", "Estudo de caso", "Simulado", "Relatório técnico", "Portfólio", "Autoavaliação"])
T("NotaAvaliacao", "a nota", 9400000, "Resultado de cada estudante em cada avaliação.", "Um registro por avaliação e matrícula",
  "Compor médias e menções.",
  "id_avaliacao*>Avaliacao id_matricula*>secretaria.Matricula nt_obtida?!P fl_entregue ds_devolutiva? dh_lancamento")
T("PlanoAula", "o plano de aula", 154000, "Planejamento pedagógico docente.", "Um registro por versão de plano de um diário",
  "Alinhar execução à matriz curricular.",
  "id_plano_aula id_diario>Diario nr_versao:TINYINT ds_objetivo tx_metodologia? tx_recursos? st_plano{Rascunho|Enviado|Aprovado|Devolvido} dh_envio? dh_aprovacao?[st_plano=Aprovado]")

schema("estagio", "Gestão educacional", "Estágios e aprendizagem profissional", doc="parcial")
T("ContratoEstagio", "o contrato de estágio", 18600, "Estágios formalizados entre o aluno, a empresa parceira e a InovaPro.", "Um registro por contrato",
  "Acompanhar vínculos e obrigações legais.",
  "id_contrato_estagio id_matricula>secretaria.Matricula id_empresa>InovaRelacionamento.parceria.Empresa id_colaborador_orientador?>InovaPessoas.quadro.Colaborador dt_inicio dt_fim qt_horas_semanais:TINYINT vl_bolsa_auxilio?!C st_contrato{Vigente|Encerrado|Rescindido} dt_rescisao?[st_contrato=Rescindido] nr_apolice_seguro:VARCHAR(30)")
T("AcompanhamentoEstagio", "o acompanhamento de estágio", 74000, "Relatórios periódicos de estágio.", "Um registro por relatório",
  "Verificar a supervisão.",
  "id_acompanhamento_estagio id_contrato_estagio>ContratoEstagio dt_referencia qt_horas_cumpridas:SMALLINT nt_supervisor? ds_parecer? fl_entregue_no_prazo")

# =====================================================================
banco("InovaPessoas", "INV-SQL-OPER", "Quadro de colaboradores e docentes, folha, benefícios e desenvolvimento.",
      "Gerência de Gestão de Pessoas", "Diária")
schema("quadro", "Recursos humanos", "Colaboradores, cargos e lotações", "Interno")
L("Cargo", "o cargo", "Instrutor|Professor|Analista administrativo|Assistente de secretaria|Coordenador pedagógico|Analista de dados|Técnico de suporte|Gerente de unidade|Bibliotecário|Auxiliar de serviços")
L("Departamento", "o departamento", "Ensino|Secretaria escolar|Financeiro|Gestão de pessoas|Tecnologia|Marketing|Infraestrutura|Planejamento|Relacionamento|Diretoria")
T("Colaborador", "o colaborador", 4300, "Cadastro de empregados e docentes.", "Um registro por colaborador",
  "Fonte mestre de pessoas para alocação, folha e acesso a sistemas.",
  "id_colaborador nr_registro_funcional:CHAR(8)!P nm_colaborador!P nr_cpf!P dt_nascimento sg_sexo:CHAR(1){F|M|N}!P ds_email_corporativo!P id_cargo>Cargo id_departamento>Departamento id_unidade?>InovaInfra.espacos.Unidade id_colaborador_gestor?>Colaborador tp_vinculo{CLT|Horista|Temporário|Estagiário} tp_titulacao{Médio|Técnico|Graduação|Especialização|Mestrado|Doutorado} qt_horas_semanais:TINYINT fl_docente dt_admissao dt_desligamento? st_colaborador{Ativo|Afastado|Férias|Desligado} dh_atualizacao")
T("HistoricoCargo", "o histórico de cargo", 11200, "Movimentações de cargo e departamento.", "Um registro por movimentação",
  "Rastrear a carreira.",
  "id_historico_cargo id_colaborador>Colaborador id_cargo>Cargo id_departamento>Departamento dt_inicio dt_fim? tp_movimentacao{Admissão|Promoção|Transferência|Enquadramento}")
T("HabilitacaoDocente", "a habilitação docente", 9800, "Unidades curriculares que cada docente está apto a ministrar.", "Um registro por docente e unidade curricular",
  "Apoiar a alocação de aulas.",
  "id_colaborador*>Colaborador id_unidade_curricular*>InovaAcademico.portfolio.UnidadeCurricular tp_nivel_dominio{Básico|Pleno|Especialista} dt_habilitacao dt_validade?")
T("Afastamento", "o afastamento", 6100, "Licenças e ausências prolongadas.", "Um registro por afastamento",
  "Planejar substituições.",
  "id_afastamento id_colaborador>Colaborador tp_afastamento{Férias|Licença médica|Licença parental|Capacitação} cd_cid:VARCHAR(6)?!S dt_inicio dt_fim_previsto dt_retorno? fl_substituicao")

schema("folha", "Recursos humanos", "Remuneração, benefícios e ponto", "Confidencial")
T("FolhaPagamento", "a folha de pagamento", 312000, "Resultado mensal da remuneração.", "Um registro por colaborador e competência",
  "Apurar pagamento e custos de pessoal.",
  "id_folha_pagamento:BIGINT id_colaborador>quadro.Colaborador cd_competencia:CHAR(7) vl_salario_base!C vl_proventos_adicionais!C vl_descontos!C vl_liquido~round(vl_salario_base+vl_proventos_adicionais-vl_descontos,2)!C vl_encargos!C dt_pagamento st_folha{Calculada|Conferida|Paga}")
L("Verba", "a verba de folha", "Salário base|Hora extra|Adicional noturno|Férias|13º salário|INSS|IRRF|Vale-transporte|Plano de saúde|Gratificação")
T("FolhaLancamento", "o lançamento de folha", 2450000, "Itens que compõem cada folha.", "Um registro por folha e verba",
  "Detalhar proventos e descontos.",
  "id_folha_lancamento:BIGINT id_folha_pagamento>FolhaPagamento id_verba>Verba tp_natureza{Provento|Desconto|Informativo} qt_referencia:DECIMAL(9,2)? vl_lancamento!C")
T("Beneficio", "o benefício", 18, "Benefícios oferecidos aos colaboradores.", "Um registro por benefício",
  "Parametrizar adesões.", "id_beneficio nm_beneficio tp_beneficio{Saúde|Alimentação|Transporte|Educação|Previdência} vl_custo_referencia pc_coparticipacao fl_ativo",
  nomes=["Plano de saúde", "Plano odontológico", "Vale-alimentação", "Vale-refeição", "Vale-transporte", "Auxílio creche", "Bolsa de estudos", "Seguro de vida", "Previdência complementar", "Convênio academia", "Auxílio home office", "Day off"])
T("BeneficioColaborador", "a adesão a benefício", 14800, "Benefícios ativos por colaborador.", "Um registro por colaborador e benefício",
  "Calcular custos e descontos.",
  "id_colaborador*>quadro.Colaborador id_beneficio*>Beneficio dt_adesao dt_cancelamento? vl_desconto_mensal!C qt_dependentes:TINYINT")
T("RegistroPonto", "o registro de ponto", 5600000, "Marcações diárias de jornada.", "Um registro por colaborador e dia",
  "Apurar horas trabalhadas.",
  "id_registro_ponto:BIGINT id_colaborador>quadro.Colaborador dt_referencia hr_entrada hr_saida? qt_horas_trabalhadas:DECIMAL(5,2) qt_horas_extras:DECIMAL(5,2) tp_origem{Relógio|Aplicativo|Ajuste manual}")

schema("desenvolvimento", "Recursos humanos", "Capacitação e avaliação de desempenho", doc="parcial")
T("Capacitacao", "a capacitação", 860, "Ações de formação para colaboradores.", "Um registro por ação",
  "Planejar o desenvolvimento das equipes.",
  "id_capacitacao nm_capacitacao tp_capacitacao{Interna|Externa|On-line} qt_carga_horaria:SMALLINT vl_investimento? dt_inicio dt_fim",
  nomes=["Metodologias ativas", "Segurança da informação", "LGPD na prática", "Liderança", "Excel avançado", "SQL para analistas", "Primeiros socorros", "Atendimento inclusivo", "Gestão do tempo", "Comunicação não violenta"])
T("ParticipacaoCapacitacao", "a participação em capacitação", 12700, "Presença e aproveitamento nas capacitações.", "Um registro por colaborador e capacitação",
  "Comprovar formação.",
  "id_capacitacao*>Capacitacao id_colaborador*>quadro.Colaborador pc_presenca nt_aproveitamento? fl_concluiu")
T("AvaliacaoDesempenho", "a avaliação de desempenho", 16400, "Ciclos de avaliação dos colaboradores.", "Um registro por colaborador e ciclo",
  "Orientar planos de desenvolvimento.",
  "id_avaliacao_desempenho id_colaborador>quadro.Colaborador id_colaborador_avaliador>quadro.Colaborador cd_ciclo:CHAR(6) nt_competencias!C nt_resultados!C md_final~round((nt_competencias+nt_resultados)/2,2)!C ds_plano_desenvolvimento? st_avaliacao{Aberta|Calibrada|Encerrada}")

# =====================================================================
banco("InovaFinanceiro", "INV-SQL-OPER", "Contas a receber e a pagar, orçamento e contabilidade.",
      "Gerência Financeira", "Diária")
schema("receber", "Gestão financeira", "Contratos educacionais, parcelas e recebimentos", "Confidencial")
L("ProgramaBolsa", "o programa de bolsa", "Bolsa InovaPro|Parceria empresarial|Egresso|Pontualidade|Mérito acadêmico|Colaborador|Dependente|Campanha sazonal|Primeiro emprego|Segunda matrícula")
T("Contrato", "o contrato educacional", 398000, "Condições financeiras de cada matrícula.", "Um registro por matrícula contratada",
  "Gerar cobranças e apurar receita.",
  "id_contrato:BIGINT nr_contrato:VARCHAR(20) id_matricula!U>InovaAcademico.secretaria.Matricula id_programa_bolsa?>ProgramaBolsa vl_bruto vl_desconto vl_liquido~round(vl_bruto-vl_desconto,2) qt_parcelas:TINYINT dt_assinatura nm_responsavel_financeiro?!P nr_cpf_responsavel?!P st_contrato{Ativo|Quitado|Renegociado|Cancelado} dh_atualizacao")
T("Parcela", "a parcela", 2860000, "Títulos a receber gerados pelos contratos.", "Um registro por parcela de contrato",
  "Controlar vencimentos e inadimplência.",
  "id_parcela:BIGINT id_contrato>Contrato nr_parcela:TINYINT dt_vencimento vl_parcela vl_multa vl_juros st_parcela{Paga|Em aberto|Vencida|Negociada|Cancelada} dt_quitacao?[st_parcela=Paga] nr_linha_digitavel:VARCHAR(60)?")
T("Recebimento", "o recebimento", 2410000, "Liquidações de parcelas.", "Um registro por pagamento recebido",
  "Conciliar valores recebidos.",
  "id_recebimento:BIGINT id_parcela>Parcela dt_recebimento vl_recebido tp_meio_pagamento{Pix|Boleto|Cartão de crédito|Cartão de débito|Dinheiro} cd_autorizacao? qt_parcelas_cartao:TINYINT?[tp_meio_pagamento=Cartão de crédito] fl_conciliado dh_processamento")
T("Negociacao", "a negociação", 42500, "Acordos para parcelas em atraso.", "Um registro por acordo",
  "Recuperar crédito.",
  "id_negociacao id_contrato>Contrato dt_acordo vl_divida_original vl_desconto_concedido vl_acordado~round(vl_divida_original-vl_desconto_concedido,2) qt_parcelas_acordo:TINYINT st_acordo{Em cumprimento|Cumprido|Quebrado}")
T("NotaFiscalServico", "a nota fiscal de serviço", 2380000, "Documentos fiscais emitidos sobre os recebimentos.", "Um registro por nota",
  "Cumprir obrigações fiscais.",
  "id_nota_fiscal_servico:BIGINT id_recebimento!U>Recebimento nr_nota:VARCHAR(15) dh_emissao vl_servico pc_aliquota_iss vl_iss~round(vl_servico*pc_aliquota_iss/100,2) cd_verificacao:CHAR(12) tx_xml:NVARCHAR(MAX)?")

schema("pagar", "Gestão financeira", "Fornecedores, compras e pagamentos")
T("Fornecedor", "o fornecedor", 3800, "Empresas que fornecem bens e serviços.", "Um registro por fornecedor",
  "Base de compras e pagamentos.",
  "id_fornecedor nr_cnpj:CHAR(18) nm_fornecedor nm_fantasia? tp_porte{MEI|Micro|Pequena|Média|Grande} ds_email? id_municipio>InovaMercado.territorio.Municipio fl_ativo dt_cadastro",
  nomes=["Papelaria Girassol Ltda", "Vértice Tecnologia", "Cedro Alimentos", "Farol Manutenção", "Orbe Mobiliário", "Jatobá Uniformes", "Maré Limpeza", "Aurora Gráfica", "Horizonte Equipamentos", "Prisma Azul Energia"])
T("PedidoCompra", "o pedido de compra", 28900, "Pedidos autorizados a fornecedores.", "Um registro por pedido",
  "Controlar compras e compromissos.",
  "id_pedido_compra nr_pedido:VARCHAR(15) id_fornecedor>Fornecedor id_centro_custo>orcamento.CentroCusto id_colaborador_solicitante>InovaPessoas.quadro.Colaborador dt_pedido dt_entrega_prevista vl_total st_pedido{Solicitado|Aprovado|Entregue|Cancelado} dt_entrega?[st_pedido=Entregue]")
T("ItemPedidoCompra", "o item de pedido", 112000, "Itens de cada pedido de compra.", "Um registro por item",
  "Detalhar o que foi comprado.",
  "id_item_pedido_compra id_pedido_compra>PedidoCompra ds_item qt_item:DECIMAL(12,3) vl_unitario vl_total~round(qt_item*vl_unitario,2)")
T("TituloPagar", "o título a pagar", 96000, "Obrigações financeiras com fornecedores.", "Um registro por título",
  "Programar o fluxo de caixa.",
  "id_titulo_pagar:BIGINT id_fornecedor>Fornecedor id_pedido_compra?>PedidoCompra nr_documento:VARCHAR(30) dt_emissao dt_vencimento vl_titulo st_titulo{Aberto|Programado|Pago|Contestado} dt_pagamento?[st_titulo=Pago]")

schema("orcamento", "Planejamento", "Orçamento anual e execução")
T("CentroCusto", "o centro de custo", 420, "Estrutura para apropriação de receitas e despesas.", "Um registro por centro de custo",
  "Organizar orçamento e custos.",
  "id_centro_custo cd_centro_custo nm_centro_custo id_unidade?>InovaInfra.espacos.Unidade id_centro_custo_superior?>CentroCusto tp_centro{Ensino|Apoio|Administrativo|Projeto} fl_ativo",
  nomes=["Ensino técnico", "Qualificação", "Secretaria", "Biblioteca", "Tecnologia", "Manutenção", "Marketing", "Diretoria", "Projetos especiais", "Laboratórios"])
L("NaturezaOrcamentaria", "a natureza orçamentária", "Receita de ensino|Receita corporativa|Pessoal|Encargos|Serviços de terceiros|Material de consumo|Equipamentos|Obras|Divulgação|Utilidades")
T("Orcamento", "a linha orçamentária", 64000, "Valores orçados por centro de custo, natureza e ano.", "Um registro por centro, natureza e ano",
  "Definir limites de gasto e metas de receita.",
  "id_orcamento id_centro_custo>CentroCusto id_natureza_orcamentaria>NaturezaOrcamentaria an_exercicio vl_orcado vl_suplementado vl_realizado~round((vl_orcado+vl_suplementado)*r,2) pc_execucao~round(100*vl_realizado/(vl_orcado+vl_suplementado),2) st_orcamento{Proposto|Aprovado|Revisado}")

schema("contabil", "Gestão financeira", "Plano de contas e lançamentos", "Confidencial")
T("PlanoContas", "a conta contábil", 1900, "Plano de contas contábil.", "Um registro por conta",
  "Classificar lançamentos.",
  "id_conta cd_conta:VARCHAR(20) nm_conta id_conta_superior?>PlanoContas tp_conta{Ativo|Passivo|Receita|Despesa|Patrimônio} nr_nivel:TINYINT fl_analitica",
  nomes=["Caixa e equivalentes", "Contas a receber", "Fornecedores a pagar", "Receita de mensalidades", "Despesas com pessoal", "Imobilizado", "Depreciação", "Receitas financeiras", "Serviços de terceiros", "Capital social"])
T("LancamentoContabil", "o lançamento contábil", 7800000, "Partidas contábeis.", "Um registro por partida",
  "Escriturar os fatos financeiros.",
  "id_lancamento_contabil:BIGINT id_conta>PlanoContas id_centro_custo?>orcamento.CentroCusto dt_competencia tp_partida{Débito|Crédito} vl_lancamento ds_historico tp_origem{Receber|Pagar|Folha|Manual} id_documento_origem:BIGINT? dh_lancamento")

# =====================================================================
banco("InovaRelacionamento", "INV-SQL-OPER", "Captação de alunos, atendimento e parcerias com empresas.",
      "Gerência de Relacionamento", "A cada 6 horas")
schema("captacao", "Inteligência de mercado", "Campanhas, leads e inscrições")
L("CanalCaptacao", "o canal de captação", "Redes sociais|Busca paga|Rádio local|Feiras e eventos|E-mail|Indicação|Site institucional|Balcão da unidade|Parceria empresarial|Mídia externa")
T("Campanha", "a campanha", 420, "Ações de divulgação.", "Um registro por campanha",
  "Medir investimento e retorno de captação.",
  "id_campanha cd_campanha nm_campanha id_canal_captacao>CanalCaptacao dt_inicio dt_fim vl_orcado vl_investido~round(vl_orcado*r,2) qt_alcance:BIGINT? st_campanha{Planejada|Ativa|Encerrada}",
  nomes=["Volta às aulas", "Carreira em movimento", "Portas abertas", "Semestre novo", "Profissões do futuro", "Qualifica já", "Tech para todos", "Sabores e ofícios", "Saúde que cuida", "Empreenda"])
T("Lead", "o lead", 620000, "Pessoas que demonstraram interesse.", "Um registro por manifestação de interesse",
  "Alimentar o funil de matrículas.",
  "id_lead:BIGINT nm_lead!P ds_email?!P nr_telefone?!P id_campanha?>Campanha id_canal_captacao>CanalCaptacao id_curso_interesse>InovaAcademico.portfolio.Curso id_municipio?>InovaMercado.territorio.Municipio dh_captura nr_pontuacao:SMALLINT st_lead{Novo|Em contato|Qualificado|Inscrito|Descartado} tp_motivo_descarte?[st_lead=Descartado]{Sem retorno|Preço|Horário|Distância} fl_consentimento_lgpd")
T("InteracaoLead", "a interação com lead", 1900000, "Contatos feitos com os interessados.", "Um registro por interação",
  "Acompanhar o atendimento comercial.",
  "id_interacao_lead:BIGINT id_lead>Lead id_colaborador?>InovaPessoas.quadro.Colaborador tp_canal_contato{Telefone|E-mail|Mensagem|Presencial} dh_interacao ds_resumo? fl_resposta")
T("Inscricao", "a inscrição", 468000, "Inscrições em turmas.", "Um registro por inscrição",
  "Converter interesse em matrícula.",
  "id_inscricao:BIGINT id_lead>Lead id_turma>InovaAcademico.secretaria.Turma id_matricula?>InovaAcademico.secretaria.Matricula dt_inscricao st_inscricao{Iniciada|Confirmada|Convertida|Expirada} vl_taxa_inscricao? tp_dispositivo{Celular|Computador|Balcão}")

schema("atendimento", "Matrículas e alunos", "Chamados e satisfação", doc="parcial")
L("AssuntoChamado", "o assunto do chamado", "Matrícula|Financeiro|Certificado|Acesso ao portal|Frequência|Notas|Infraestrutura|Estágio|Cancelamento|Elogio ou sugestão")
T("Chamado", "o chamado", 214000, "Solicitações de alunos e interessados.", "Um registro por chamado",
  "Gerenciar prazos de atendimento.",
  "id_chamado:BIGINT nr_protocolo:VARCHAR(20) id_aluno?>InovaAcademico.secretaria.Aluno id_assunto_chamado>AssuntoChamado id_colaborador_responsavel?>InovaPessoas.quadro.Colaborador dh_abertura dh_fechamento?[st_chamado=Resolvido] tp_prioridade{Baixa|Média|Alta} st_chamado{Aberto|Em atendimento|Aguardando solicitante|Resolvido} qt_horas_sla:SMALLINT ds_solicitacao")
T("ChamadoMensagem", "a mensagem de chamado", 690000, "Trocas de mensagens de cada chamado.", "Um registro por mensagem",
  "Manter o histórico do atendimento.",
  "id_chamado_mensagem:BIGINT id_chamado>Chamado tp_autor{Solicitante|Atendente|Sistema} tx_mensagem!P dh_envio fl_interna")
T("PesquisaSatisfacao", "a pesquisa de satisfação", 88000, "Respostas sobre a experiência do aluno.", "Um registro por questionário respondido",
  "Calcular NPS e planos de melhoria.",
  "id_pesquisa_satisfacao:BIGINT id_matricula>InovaAcademico.secretaria.Matricula cd_ciclo:CHAR(6) dh_resposta nr_nota_recomendacao:TINYINT nt_docente? nt_material? nt_infraestrutura? nt_secretaria? nt_laboratorio? nt_biblioteca? nt_limpeza? nt_seguranca? nt_acessibilidade? nt_portal? nt_horario? nt_localizacao? nt_custo_beneficio? nt_conteudo? nt_pratica? nt_avaliacoes? nt_comunicacao? nt_coordenacao? nt_cantina? nt_internet? fl_indicaria fl_faria_outro_curso tx_comentario_positivo? tx_comentario_melhoria?")

schema("parceria", "Inteligência de mercado", "Empresas parceiras, convênios e vagas")
T("Empresa", "a empresa parceira", 2600, "Empresas (fictícias) com parceria ativa ou em negociação.", "Um registro por empresa",
  "Gerir convênios, turmas corporativas e estágios.",
  "id_empresa nr_cnpj:CHAR(18) nm_empresa nm_fantasia tp_porte{Micro|Pequena|Média|Grande} id_setor_economico>InovaMercado.emprego.SetorEconomico id_municipio>InovaMercado.territorio.Municipio nm_contato!P ds_email_contato!P fl_estagio fl_aprendizagem dt_cadastro",
  nomes=["Aurora Soluções", "Vértice Labs", "Girassol Alimentos", "Horizonte Log", "Cedro Saúde", "Maré Hotéis", "Orbe Comércio", "Jatobá Indústria", "Farol Digital", "Prisma Azul Energia"])
T("Convenio", "o convênio", 1400, "Instrumentos firmados com empresas.", "Um registro por convênio",
  "Controlar vigência e benefícios.",
  "id_convenio nr_convenio:VARCHAR(20) id_empresa>Empresa tp_convenio{Estágio|Desconto|Turma fechada|Cooperação técnica} dt_assinatura dt_fim_vigencia pc_desconto? vl_anual_estimado?!C st_convenio{Vigente|Em renovação|Encerrado}")
T("VagaOportunidade", "a vaga", 9700, "Oportunidades divulgadas por parceiros.", "Um registro por vaga publicada",
  "Aproximar alunos do mercado.",
  "id_vaga id_empresa>Empresa id_ocupacao>InovaMercado.emprego.Ocupacao nm_vaga tp_vaga{Estágio|Aprendiz|Efetivo|Temporário} qt_posicoes:SMALLINT vl_remuneracao? dt_publicacao dt_encerramento? st_vaga{Aberta|Preenchida|Encerrada}")

# =====================================================================
banco("InovaInfra", "INV-SQL-OPER", "Unidades, ambientes, patrimônio, manutenção e biblioteca.",
      "Gerência de Infraestrutura", "Semanal")
schema("espacos", "Infraestrutura", "Unidades, ambientes e reservas")
L("TipoAmbiente", "o tipo de ambiente", "Sala de aula|Laboratório de informática|Cozinha pedagógica|Oficina|Laboratório de saúde|Auditório|Biblioteca|Estúdio|Ateliê|Sala de reunião")
T("Unidade", "a unidade", len(padrao.UNIDADES), "Unidades de ensino da rede InovaPro (rede fictícia, em municípios reais).", "Um registro por unidade",
  "Dimensão organizacional usada por todos os domínios.",
  "id_unidade cd_unidade nm_unidade sg_unidade:CHAR(3) id_municipio>InovaMercado.territorio.Municipio tp_unidade{Escola|Escola e sede administrativa|Polo} ds_logradouro nr_cep:CHAR(9) qt_area_construida_m2:DECIMAL(10,2) dt_inauguracao fl_ativa",
  nomes=[u[0] for u in padrao.UNIDADES])
T("Ambiente", "o ambiente", 920, "Salas, laboratórios e demais espaços.", "Um registro por ambiente",
  "Alocar turmas e controlar capacidade.",
  "id_ambiente id_unidade>Unidade id_tipo_ambiente>TipoAmbiente cd_ambiente nm_ambiente qt_capacidade:SMALLINT qt_area_m2:DECIMAL(8,2) qt_computadores:SMALLINT? fl_acessivel fl_climatizado st_ambiente{Disponível|Em manutenção|Desativado}")
T("ReservaAmbiente", "a reserva de ambiente", 186000, "Uso programado dos ambientes.", "Um registro por reserva",
  "Evitar conflitos de horário.",
  "id_reserva_ambiente:BIGINT id_ambiente>Ambiente id_turma?>InovaAcademico.secretaria.Turma id_colaborador>InovaPessoas.quadro.Colaborador dt_reserva hr_inicio hr_fim ds_finalidade st_reserva{Confirmada|Pendente|Cancelada}")

schema("patrimonio", "Infraestrutura", "Bens patrimoniais e movimentações")
L("CategoriaBem", "a categoria de bem", "Computador|Mobiliário|Equipamento de cozinha|Ferramenta|Equipamento de saúde|Audiovisual|Veículo|Rede e servidores|Climatização|Instrumento de medição")
T("BemPatrimonial", "o bem patrimonial", 47000, "Equipamentos e mobiliário tombados.", "Um registro por bem",
  "Controlar localização, valor e depreciação.",
  "id_bem_patrimonial nr_tombamento:VARCHAR(15) ds_bem id_categoria_bem>CategoriaBem id_ambiente?>espacos.Ambiente id_fornecedor?>InovaFinanceiro.pagar.Fornecedor dt_aquisicao vl_aquisicao vl_depreciado~round(vl_aquisicao*r*0.8,2) vl_residual~round(vl_aquisicao-vl_depreciado,2) nr_serie:VARCHAR(40)? dt_fim_garantia? st_bem{Em uso|Em estoque|Em manutenção|Baixado}")
T("MovimentacaoBem", "a movimentação de bem", 63000, "Transferências de bens entre ambientes.", "Um registro por movimentação",
  "Rastrear localização.",
  "id_movimentacao_bem id_bem_patrimonial>BemPatrimonial id_ambiente_origem>espacos.Ambiente id_ambiente_destino>espacos.Ambiente id_colaborador_responsavel>InovaPessoas.quadro.Colaborador dh_movimentacao ds_motivo?")

schema("manutencao", "Infraestrutura", "Ordens de serviço e manutenção preventiva", doc="parcial")
T("OrdemServico", "a ordem de serviço", 34500, "Solicitações de manutenção.", "Um registro por ordem",
  "Planejar e medir a manutenção.",
  "id_ordem_servico nr_os:VARCHAR(15) id_ambiente>espacos.Ambiente id_bem_patrimonial?>patrimonio.BemPatrimonial id_fornecedor?>InovaFinanceiro.pagar.Fornecedor tp_manutencao{Preventiva|Corretiva|Predial|Instalação} tp_prioridade{Baixa|Média|Alta|Urgente} dh_abertura dt_prazo dh_conclusao?[st_os=Concluída] vl_custo_estimado? vl_custo_real?[st_os=Concluída] st_os{Aberta|Em execução|Aguardando peça|Concluída} ds_problema tx_solucao?[st_os=Concluída]")
T("PlanoManutencao", "o plano preventivo", 2100, "Rotinas preventivas programadas.", "Um registro por rotina e categoria de bem",
  "Reduzir falhas.",
  "id_plano_manutencao id_categoria_bem>patrimonio.CategoriaBem ds_rotina qt_periodicidade_dias:SMALLINT dt_ultima_execucao? dt_proxima_execucao fl_ativo")
T("ConsumoUtilidade", "o consumo de utilidades", 5200, "Consumo mensal de energia, água e conectividade.", "Um registro por unidade, utilidade e mês",
  "Acompanhar custos e sustentabilidade.",
  "id_consumo_utilidade id_unidade>espacos.Unidade tp_utilidade{Energia|Água|Internet|Gás} cd_competencia:CHAR(7) qt_consumo:DECIMAL(14,3) sg_medida:VARCHAR(10){kWh|m³|GB|kg} vl_fatura dt_leitura")

schema("biblioteca", "Gestão educacional", "Acervo, exemplares e empréstimos")
T("Obra", "a obra", 14200, "Títulos do acervo.", "Um registro por obra",
  "Catalogar e localizar referências.",
  "id_obra nr_isbn:VARCHAR(17)? nm_obra nm_autor nm_editora? an_publicacao tp_obra{Livro|Periódico|E-book|Norma técnica} cd_classificacao",
  nomes=["Fundamentos de Banco de Dados", "Administração na Prática", "Manual de Enfermagem Básica", "Cozinha Essencial", "Logística Aplicada", "Desenho de Interiores", "Segurança em Foco", "Hospitalidade", "Marketing de Conteúdo", "Algoritmos Visuais"])
T("Exemplar", "o exemplar", 39800, "Cópias físicas ou licenças das obras.", "Um registro por exemplar",
  "Controlar disponibilidade.",
  "id_exemplar id_obra>Obra id_unidade>espacos.Unidade cd_exemplar dt_aquisicao st_exemplar{Disponível|Emprestado|Reservado|Extraviado}")
T("Emprestimo", "o empréstimo", 176000, "Empréstimos a alunos.", "Um registro por empréstimo",
  "Acompanhar circulação e atrasos.",
  "id_emprestimo:BIGINT id_exemplar>Exemplar id_aluno>InovaAcademico.secretaria.Aluno dt_emprestimo dt_prevista_devolucao dt_devolucao?[st_emprestimo=Devolvido] st_emprestimo{Devolvido|Em aberto|Atrasado} vl_multa? qt_renovacoes:TINYINT")

# =====================================================================
banco("InovaPlanejamento", "INV-SQL-OPER", "Plano estratégico, metas, projetos e programação de oferta.",
      "Gerência de Planejamento", "Mensal")
schema("estrategia", "Planejamento", "Objetivos, indicadores e metas")
L("Perspectiva", "a perspectiva estratégica", "Aluno|Mercado|Processos|Pessoas|Finanças|Inovação|Sustentabilidade|Qualidade|Expansão|Marca")
T("ObjetivoEstrategico", "o objetivo estratégico", 36, "Objetivos do plano estratégico.", "Um registro por objetivo",
  "Desdobrar a estratégia.",
  "id_objetivo_estrategico cd_objetivo ds_objetivo id_perspectiva>Perspectiva id_colaborador_responsavel>InovaPessoas.quadro.Colaborador an_inicio an_fim~an_inicio+4 st_objetivo{Ativo|Concluído|Revisado}")
T("Indicador", "o indicador", 210, "Indicadores de desempenho e suas regras de cálculo.", "Um registro por indicador",
  "Padronizar a medição.",
  "id_indicador cd_indicador nm_indicador id_objetivo_estrategico>ObjetivoEstrategico ds_formula_calculo ds_fonte_dados sg_unidade_medida:VARCHAR(10){%|R$|un|h|pts} tp_polaridade{Maior melhor|Menor melhor} tp_periodicidade{Mensal|Trimestral|Anual} fl_ativo",
  nomes=["Taxa de evasão", "Taxa de conclusão", "Ocupação de vagas", "Inadimplência", "Conversão de leads", "Satisfação do aluno (NPS)", "Empregabilidade de egressos", "Execução orçamentária", "Horas de capacitação", "Custo por aluno-hora"])
T("MetaIndicador", "a meta", 7600, "Metas e resultados por unidade e período.", "Um registro por indicador, unidade e competência",
  "Comparar previsto e realizado.",
  "id_meta_indicador id_indicador>Indicador id_unidade?>InovaInfra.espacos.Unidade cd_competencia:CHAR(7) vl_meta vl_realizado?~round(vl_meta*(0.6+r*0.7),2) pc_atingimento?~round(100*vl_realizado/vl_meta,2) ds_analise_critica? dh_atualizacao")

schema("oferta", "Planejamento", "Programação anual de turmas", doc="parcial")
T("CicloPlanejamento", "o ciclo de planejamento", 12, "Ciclos de programação da oferta.", "Um registro por ciclo",
  "Delimitar janelas de planejamento.",
  "id_ciclo_planejamento cd_ciclo:CHAR(6) an_referencia dt_abertura dt_fechamento st_ciclo{Aberto|Em análise|Publicado}")
T("OfertaPlanejada", "a oferta planejada", 19800, "Turmas previstas antes da abertura.", "Um registro por curso, unidade, turno e ciclo",
  "Dimensionar vagas, receita e recursos.",
  "id_oferta_planejada id_ciclo_planejamento>CicloPlanejamento id_curso>InovaAcademico.portfolio.Curso id_unidade>InovaInfra.espacos.Unidade id_turno>InovaAcademico.secretaria.Turno id_turma?>InovaAcademico.secretaria.Turma qt_turmas_previstas:TINYINT qt_vagas_previstas:SMALLINT qt_matriculas_previstas:SMALLINT~int(qt_vagas_previstas*r) vl_receita_prevista vl_custo_previsto~round(vl_receita_prevista*(0.5+r*0.4),2) pc_margem_prevista~round(100*(vl_receita_prevista-vl_custo_previsto)/vl_receita_prevista,2) st_oferta{Proposta|Aprovada|Aberta|Cancelada}")
T("ProjetoInstitucional", "o projeto institucional", 140, "Projetos estratégicos em carteira.", "Um registro por projeto",
  "Acompanhar escopo, prazo e investimento.",
  "id_projeto cd_projeto nm_projeto id_objetivo_estrategico>estrategia.ObjetivoEstrategico id_colaborador_gerente>InovaPessoas.quadro.Colaborador dt_inicio dt_fim_previsto vl_orcado vl_executado~round(vl_orcado*r,2) pc_conclusao st_projeto{Iniciação|Execução|Suspenso|Concluído}",
  nomes=["Expansão de laboratórios", "Portal do aluno", "Escola sustentável", "Trilhas digitais", "Modernização da biblioteca", "Laboratório móvel", "Catálogo de dados", "Matrícula on-line", "Programa de mentoria", "Eficiência energética"])

# =====================================================================
banco("InovaMercado", "INV-SQL-ANL", "Dados territoriais, emprego, concorrência e pesquisas. Municípios reais (IBGE); emprego, concorrência e pesquisas são sintéticos.",
      "Núcleo de Inteligência de Mercado", "Mensal")
schema("territorio", "Inteligência de mercado", "Municípios, regiões e indicadores socioeconômicos", "Público")
L("Mesorregiao", "a mesorregião", "Central Mineira|Metropolitana de Belo Horizonte|Triângulo Mineiro/Alto Paranaíba|Zona da Mata|Norte de Minas|Vale do Rio Doce|Sul/Sudoeste de Minas|Oeste de Minas|Noroeste de Minas|Campo das Vertentes|Jequitinhonha|Vale do Mucuri",
  origem="Só os nomes das mesorregiões são dados públicos. Fonte: IBGE, Localidades. Identificadores, códigos, textos de descrição e datas de cadastro são da demonstração.")
T("Municipio", "o município", 853, "Municípios de Minas Gerais, com indicadores territoriais públicos.", "Um registro por município",
  "Dimensão territorial de referência.",
  "id_municipio cd_municipio:CHAR(7) nm_municipio id_mesorregiao>Mesorregiao qt_populacao:INT qt_area_km2:DECIMAL(10,2) vl_pib_per_capita nr_idh:DECIMAL(4,3) fl_possui_unidade",
  origem="Dados públicos. Fontes: IBGE, População residente estimada 2026; Censo Demográfico 2022 (área); PIB dos Municípios 2023; "
         "Ipeadata, IDHM 2010 (PNUD, Ipea e FJP). São da demonstração os identificadores internos (id_municipio e id_mesorregiao) e a coluna fl_possui_unidade.",
  descricoes={"cd_municipio": "Código do município no IBGE (sete dígitos).", "qt_populacao": "População residente estimada em 2026 (IBGE).",
              "qt_area_km2": "Área territorial em km², no Censo 2022 (IBGE).", "vl_pib_per_capita": "PIB per capita de 2023, a preços correntes (IBGE).",
              "nr_idh": "Índice de Desenvolvimento Humano Municipal de 2010 (PNUD, Ipea e FJP).", "fl_possui_unidade": "Indica (1 = sim): município com unidade da InovaPro (rede fictícia)."})
T("PopulacaoFaixaEtaria", "a população por faixa etária", 8530, "População de 14 anos ou mais por município, faixa etária e sexo.", "Um registro por município, ano, faixa e sexo",
  "Estimar público potencial.",
  "id_populacao_faixa_etaria id_municipio>Municipio an_referencia tp_faixa_etaria{14 a 17|18 a 24|25 a 39|40 a 59|60 ou mais} sg_sexo:CHAR(1){F|M} qt_habitantes:INT",
  origem="Dados públicos. Fonte: IBGE, Censo Demográfico 2022, tabela 9514 (população por sexo e idade, somada por faixa). Os identificadores internos são da demonstração.")

schema("emprego", "Inteligência de mercado", "Setores, ocupações e movimentação do emprego", "Público")
L("SetorEconomico", "o setor econômico", "Comércio|Indústria de transformação|Serviços de saúde|Tecnologia|Alojamento e alimentação|Construção|Agropecuária|Transporte e logística|Educação|Serviços administrativos")
T("Ocupacao", "a ocupação", 2600, "Ocupações profissionais de referência.", "Um registro por ocupação",
  "Ligar cursos ao mercado de trabalho.",
  "id_ocupacao cd_ocupacao:CHAR(7) nm_ocupacao ds_atividades? tp_nivel_exigido{Fundamental|Médio|Técnico|Superior}",
  nomes=[o for lista in zip(*padrao.OCUPACOES.values()) for o in lista])
T("CursoOcupacao", "a relação entre curso e ocupação", 1800, "Ocupações atendidas por cada curso.", "Um registro por curso e ocupação",
  "Medir aderência do portfólio.",
  "id_curso*>InovaAcademico.portfolio.Curso id_ocupacao*>Ocupacao pc_aderencia fl_ocupacao_principal")
T("MovimentacaoEmprego", "a movimentação de emprego", 1340000, "Admissões e desligamentos por território e ocupação.", "Um registro por município, ocupação e mês",
  "Identificar demanda por profissionais.",
  "id_movimentacao_emprego:BIGINT id_municipio>territorio.Municipio id_ocupacao>Ocupacao id_setor_economico>SetorEconomico cd_competencia:CHAR(7) qt_admissoes qt_desligamentos qt_saldo~qt_admissoes-qt_desligamentos vl_salario_medio_admissao",
  origem=SINTETICO_TERRITORIAL)

schema("concorrencia", "Inteligência de mercado", "Instituições concorrentes e suas ofertas", doc="parcial")
T("InstituicaoConcorrente", "a instituição concorrente", 310, "Outras ofertantes de educação profissional (fictícias).", "Um registro por instituição",
  "Mapear a concorrência.",
  "id_instituicao_concorrente nm_instituicao id_municipio>territorio.Municipio tp_natureza{Pública|Privada|Comunitária} fl_ead dt_ultima_verificacao",
  nomes=["Instituto Novo Saber (fictício)", "Escola Trilha (fictícia)", "Centro Ofício Vivo (fictício)", "Colégio Técnico Aroeira (fictício)", "Academia Passo Certo (fictícia)", "Instituto Ponte (fictício)", "Escola Bússola (fictícia)", "Centro Formar (fictício)", "Instituto Semear (fictício)", "Escola Atalho (fictícia)"], origem=SINTETICO_TERRITORIAL)
T("OfertaConcorrente", "a oferta concorrente", 4200, "Cursos e preços praticados por concorrentes.", "Um registro por oferta observada",
  "Comparar preço e portfólio.",
  "id_oferta_concorrente id_instituicao_concorrente>InstituicaoConcorrente id_eixo_formativo>InovaAcademico.portfolio.EixoFormativo nm_curso_ofertado qt_carga_horaria:SMALLINT? vl_preco_observado? dt_coleta_preco tp_fonte{Site|Visita|Telefone|Material impresso}",
  origem=SINTETICO_TERRITORIAL)

schema("pesquisa", "Inteligência de mercado", "Pesquisas de demanda e egressos")
T("PesquisaEgresso", "a pesquisa de egresso", 26500, "Situação profissional após a conclusão.", "Um registro por egresso respondente",
  "Medir empregabilidade.",
  "id_pesquisa_egresso id_matricula!U>InovaAcademico.secretaria.Matricula dt_resposta fl_empregado fl_atua_na_area~0|fl_empregado id_ocupacao?[fl_empregado=1]>emprego.Ocupacao vl_renda_atual?!C qt_meses_ate_emprego:TINYINT?[fl_empregado=1] nt_contribuicao_curso")
T("DemandaRegional", "a demanda regional", 8400, "Estimativa de demanda por curso e município.", "Um registro por município, curso e ano",
  "Priorizar a oferta.",
  "id_demanda_regional id_municipio>territorio.Municipio id_curso>InovaAcademico.portfolio.Curso an_referencia qt_interessados_estimados qt_vagas_mercado nr_indice_prioridade:DECIMAL(5,2) tp_nivel_demanda{Baixa|Média|Alta}",
  origem=SINTETICO_TERRITORIAL)

# =====================================================================
banco("InovaPortal", "INV-SQL-OPER", "Ambiente virtual de aprendizagem e controle de acesso dos usuários.",
      "Gerência de Tecnologia", "A cada hora")
schema("ava", "Gestão educacional", "Salas virtuais, conteúdos e entregas")
T("SalaVirtual", "a sala virtual", 98000, "Espaço on-line vinculado a um diário.", "Um registro por diário com sala",
  "Disponibilizar conteúdo e atividades.",
  "id_sala_virtual id_diario!U>InovaAcademico.diario.Diario nm_sala_virtual dt_liberacao dt_encerramento? fl_visivel",
  nomes=["Lógica de Programação", "Banco de Dados", "Rotinas Administrativas", "Biossegurança", "Técnicas de Cozinha", "Cadeia de Suprimentos", "Desenho Técnico", "Legislação Trabalhista", "Atendimento ao Cliente", "Projeto Integrador"])
T("Conteudo", "o conteúdo", 640000, "Materiais publicados nas salas.", "Um registro por material",
  "Organizar o material didático.",
  "id_conteudo:BIGINT id_sala_virtual>SalaVirtual nm_conteudo tp_conteudo{Vídeo|Texto|Apresentação|Link|Quiz} ds_url:VARCHAR(400)? qt_duracao_minutos:SMALLINT? nr_ordem:SMALLINT fl_obrigatorio dh_publicacao")
T("Atividade", "a atividade", 410000, "Tarefas propostas on-line.", "Um registro por atividade",
  "Receber entregas.",
  "id_atividade:BIGINT id_sala_virtual>SalaVirtual id_avaliacao?>InovaAcademico.diario.Avaliacao nm_atividade ds_enunciado dh_abertura dt_prazo nt_maxima")
T("Entrega", "a entrega de atividade", 6200000, "Trabalhos enviados pelos estudantes.", "Um registro por atividade e matrícula",
  "Acompanhar engajamento.",
  "id_atividade*>Atividade id_matricula*>InovaAcademico.secretaria.Matricula dh_envio? nm_arquivo?:VARCHAR(200) nt_atribuida? fl_atrasada st_entrega{Enviada|Corrigida|Devolvida|Pendente}")
T("LogAcessoConteudo", "o acesso a conteúdo", 84000000, "Eventos de navegação nos materiais.", "Um registro por evento de acesso",
  "Analisar uso e risco de evasão.",
  "id_log_acesso_conteudo:BIGINT id_conteudo>Conteudo id_matricula>InovaAcademico.secretaria.Matricula dh_acesso qt_segundos:INT tp_dispositivo{Celular|Computador|Tablet} guid_sessao")

schema("acesso", "Tecnologia e governança de dados", "Usuários, perfis e autenticação", "Confidencial")
T("Usuario", "o usuário", 196000, "Contas de acesso aos sistemas.", "Um registro por conta",
  "Autenticar e autorizar.",
  "id_usuario nm_login:VARCHAR(60)!P id_aluno?>InovaAcademico.secretaria.Aluno id_colaborador?>InovaPessoas.quadro.Colaborador ds_hash_senha:VARBINARY(64)!C fl_mfa fl_bloqueado qt_tentativas_falhas:TINYINT dh_ultimo_acesso? dh_criacao")
L("Perfil", "o perfil de acesso", "Aluno|Docente|Secretaria|Coordenação|Financeiro|Gestor de unidade|Analista de dados|Administrador|Auditor|Atendimento")
T("UsuarioPerfil", "a atribuição de perfil", 231000, "Perfis concedidos a cada usuário.", "Um registro por usuário e perfil",
  "Controlar permissões.",
  "id_usuario*>Usuario id_perfil*>Perfil dt_concessao dt_revogacao? id_usuario_concedente?>Usuario")

# =====================================================================
banco("InovaGovernanca", "INV-SQL-ANL", "Cargas de dados, qualidade, glossário e auditoria.",
      "Núcleo de Dados e Informação", "Diária")
schema("carga", "Tecnologia e governança de dados", "Orquestração de cargas", doc="parcial")
T("Processo", "o processo de carga", 186, "Rotinas de integração cadastradas.", "Um registro por processo",
  "Inventariar as cargas.",
  "id_processo nm_processo ds_processo nm_servidor_origem:VARCHAR(40){INV-SQL-OPER|INV-SQL-ANL} nm_objeto_destino:VARCHAR(128) tp_carga{Completa|Incremental|Snapshot} ds_agendamento_cron:VARCHAR(30){0 1 * * *|0 2 * * *|0 */6 * * *|0 5 * * 1} fl_ativo",
  nomes=["Carga de alunos", "Carga de matrículas", "Carga de turmas", "Carga de recebimentos", "Carga de frequência", "Carga de leads", "Carga de colaboradores", "Carga do orçamento", "Carga de emprego", "Carga de acessos"])
T("Execucao", "a execução de carga", 214000, "Histórico de execuções.", "Um registro por execução",
  "Monitorar falhas e volumes.",
  "id_execucao:BIGINT id_processo>Processo dh_inicio dh_fim? qt_linhas_lidas:BIGINT qt_linhas_gravadas:BIGINT~int(qt_linhas_lidas*(0.9+r*0.1)) qt_linhas_rejeitadas:BIGINT~qt_linhas_lidas-qt_linhas_gravadas st_execucao{Sucesso|Alerta|Falha|Em execução} ds_mensagem_erro?[st_execucao=Falha]")

schema("qualidade", "Tecnologia e governança de dados", "Regras e resultados de qualidade")
L("DimensaoQualidade", "a dimensão de qualidade", "Completude|Unicidade|Validade|Consistência|Acurácia|Atualidade|Integridade referencial|Conformidade|Precisão|Disponibilidade")
T("RegraQualidade", "a regra de qualidade", 540, "Regras aplicadas sobre os dados.", "Um registro por regra",
  "Definir o que é um dado confiável.",
  "id_regra_qualidade cd_regra nm_objeto_avaliado:VARCHAR(256) nm_coluna_avaliada:VARCHAR(128)? id_dimensao_qualidade>DimensaoQualidade ds_regra tx_sql_verificacao:NVARCHAR(MAX) pc_limite_aceitavel tp_severidade{Informativa|Atenção|Crítica} fl_ativa")
T("ResultadoQualidade", "o resultado de qualidade", 196000, "Medições das regras.", "Um registro por regra e execução",
  "Acompanhar a evolução da qualidade.",
  "id_resultado_qualidade:BIGINT id_regra_qualidade>RegraQualidade id_execucao?>carga.Execucao dh_medicao qt_registros_avaliados:BIGINT qt_registros_invalidos:BIGINT~int(qt_registros_avaliados*r*0.05) pc_conformidade~round(100*(qt_registros_avaliados-qt_registros_invalidos)/qt_registros_avaliados,2) fl_aprovado")

schema("auditoria", "Tecnologia e governança de dados", "Trilhas de auditoria e solicitações de titulares", "Confidencial")
T("LogAlteracao", "o registro de auditoria", 31000000, "Alterações em dados sensíveis.", "Um registro por alteração",
  "Rastrear quem mudou o quê.",
  "id_log_alteracao:BIGINT id_usuario>InovaPortal.acesso.Usuario nm_objeto_alterado:VARCHAR(256) nm_coluna_alterada:VARCHAR(128) tp_operacao{INSERT|UPDATE|DELETE} id_registro_alterado:BIGINT ds_valor_anterior?!C ds_valor_novo?!C dh_alteracao guid_transacao")
T("SolicitacaoTitular", "a solicitação do titular", 640, "Pedidos relacionados à LGPD.", "Um registro por solicitação",
  "Cumprir direitos dos titulares.",
  "id_solicitacao_titular nr_protocolo:VARCHAR(20) id_aluno?>InovaAcademico.secretaria.Aluno tp_solicitacao{Acesso|Correção|Exclusão|Portabilidade|Revogação} dt_solicitacao dt_prazo_legal dt_resposta?[st_solicitacao=Respondida] st_solicitacao{Recebida|Em análise|Respondida}")

# =====================================================================
banco("InovaDW", "INV-SQL-ANL", "Staging, modelo dimensional e visões analíticas.",
      "Núcleo de Dados e Informação", "Diária")
schema("stg", "Tecnologia e governança de dados", "Área de preparação das cargas", doc="ausente")
T("AlunoCarga", "o registro de aluno em carga", 4200, "Lote bruto de alunos recebido da origem.", "Um registro por aluno no lote",
  "Área de passagem, sem tratamento.",
  "id_aluno:INT nr_registro_academico:CHAR(10)!P nm_aluno:NVARCHAR(200)!P dt_nascimento!P ds_email_origem:VARCHAR(200)?!P ds_cidade_origem:NVARCHAR(100)? ds_escolaridade_origem:VARCHAR(100)? cd_sistema_origem:VARCHAR(10){SIS01|SIS02} ds_hash_linha:CHAR(32) dh_extracao cd_lote:CHAR(12)")
T("MatriculaCarga", "o registro de matrícula em carga", 9800, "Lote bruto de matrículas.", "Um registro por matrícula no lote",
  "Área de passagem, sem tratamento.",
  "id_matricula:BIGINT id_aluno:INT id_turma:INT ds_situacao_origem:VARCHAR(60)? ds_data_matricula_texto:VARCHAR(30) ds_valor_texto:VARCHAR(30)? cd_sistema_origem:VARCHAR(10){SIS01|SIS02} ds_hash_linha:CHAR(32) dh_extracao cd_lote:CHAR(12)")
T("RecebimentoCarga", "o registro de recebimento em carga", 15300, "Lote bruto de recebimentos.", "Um registro por recebimento no lote",
  "Área de passagem, sem tratamento.",
  "id_recebimento:BIGINT id_parcela:BIGINT ds_valor_texto:VARCHAR(30) ds_data_texto:VARCHAR(30) cd_meio:VARCHAR(10)? tx_json_origem:NVARCHAR(MAX)? dh_extracao cd_lote:CHAR(12)")

schema("dim", "Planejamento", "Dimensões conformadas")
T("DimData", "o dia do calendário", 7305, "Calendário corporativo.", "Um registro por dia", "Padronizar análises temporais.",
  "sk_data:INT* dt_data an_ano:SMALLINT<dt_data.ano nr_semestre:TINYINT<dt_data.semestre nr_trimestre:TINYINT<dt_data.trimestre nr_mes:TINYINT<dt_data.mes nm_mes:VARCHAR(20)<dt_data.nome_mes nm_dia_semana:VARCHAR(20)<dt_data.dia_semana fl_dia_util fl_feriado", dominio="Planejamento")
T("DimAluno", "o aluno na dimensão", 196000, "Perfil analítico pseudonimizado dos alunos, com histórico.", "Um registro por versão do aluno",
  "Analisar perfil sem expor identificação direta.",
  "sk_aluno:INT* id_aluno!U>InovaAcademico.secretaria.Aluno tp_faixa_etaria{14 a 17|18 a 24|25 a 39|40 ou mais} sg_sexo:CHAR(1)<id_aluno.sg_sexo tp_escolaridade<id_aluno.tp_escolaridade dt_inicio_vigencia dt_fim_vigencia? fl_atual", dominio="Matrículas e alunos")
T("DimCurso", "o curso na dimensão", len(padrao.CURSOS), "Cursos com atributos desnormalizados.", "Um registro por curso", "Segmentar indicadores por portfólio.",
  "sk_curso:INT* id_curso!U>InovaAcademico.portfolio.Curso cd_curso:VARCHAR(20)<id_curso.cd_curso nm_curso<id_curso.nm_curso id_eixo_formativo>InovaAcademico.portfolio.EixoFormativo nm_eixo_formativo<id_eixo_formativo.nm_eixo_formativo qt_carga_horaria:SMALLINT<id_curso.qt_carga_horaria fl_atual", dominio="Portfólio de cursos")
T("DimUnidade", "a unidade na dimensão", len(padrao.UNIDADES), "Unidades com território desnormalizado.", "Um registro por unidade", "Segmentar indicadores por território.",
  "sk_unidade:INT* id_unidade!U>InovaInfra.espacos.Unidade nm_unidade<id_unidade.nm_unidade id_municipio>InovaMercado.territorio.Municipio nm_municipio<id_municipio.nm_municipio fl_atual", dominio="Infraestrutura")

schema("fato", "Planejamento", "Tabelas fato")
T("FatoMatricula", "o fato de matrícula", 412000, "Matrículas com chaves dimensionais e medidas.", "Um registro por matrícula",
  "Base dos indicadores de ingresso, conclusão e evasão.",
  "id_matricula:BIGINT*>InovaAcademico.secretaria.Matricula sk_data:INT>dim.DimData sk_aluno:INT>dim.DimAluno sk_curso:INT>dim.DimCurso sk_unidade:INT>dim.DimUnidade qt_matricula:TINYINT{1} fl_concluida fl_evadida~0|(1-fl_concluida) fl_bolsista pc_frequencia md_final? vl_contratado dh_carga", dominio="Matrículas e alunos")
T("FatoReceita", "o fato de receita", 2860000, "Previsto e recebido por parcela.", "Um registro por parcela",
  "Acompanhar receita e inadimplência.",
  "id_parcela:BIGINT*>InovaFinanceiro.receber.Parcela sk_data:INT>dim.DimData sk_curso:INT>dim.DimCurso sk_unidade:INT>dim.DimUnidade vl_previsto vl_recebido~round(vl_previsto*int(r>0.45),2) vl_em_aberto~round(vl_previsto-vl_recebido,2) dh_carga", dominio="Gestão financeira")
T("FatoFrequenciaMensal", "o fato de frequência", 2100000, "Assiduidade consolidada por mês.", "Um registro por matrícula e mês",
  "Sinalizar risco de evasão.",
  "id_matricula:BIGINT*>InovaAcademico.secretaria.Matricula sk_data:INT*>dim.DimData sk_curso:INT>dim.DimCurso sk_unidade:INT>dim.DimUnidade qt_aulas_previstas:SMALLINT qt_presencas:SMALLINT~int(qt_aulas_previstas*(0.5+r*0.5)) pc_frequencia~round(100*qt_presencas/qt_aulas_previstas,2) fl_risco_evasao~int(pc_frequencia<75)", dominio="Gestão educacional")
T("FatoCaptacao", "o fato de captação", 184000, "Funil de captação por dia, campanha e curso.", "Um registro por dia, campanha e curso",
  "Medir conversão e custo por matrícula.",
  "sk_data:INT*>dim.DimData id_campanha*>InovaRelacionamento.captacao.Campanha sk_curso:INT*>dim.DimCurso qt_leads qt_inscricoes~int(qt_leads*r*0.6) qt_matriculas~int(qt_inscricoes*r) vl_investido pc_conversao~round(100*qt_matriculas/qt_leads,2)", dominio="Inteligência de mercado")
T("FatoIndicadorUnidade", "o painel consolidado da unidade", 60 * len(padrao.UNIDADES), "Indicadores mensais consolidados por unidade (tabela larga).", "Um registro por unidade e mês",
  "Alimentar painéis gerenciais sem junções.",
  "sk_data:INT*>dim.DimData sk_unidade:INT*>dim.DimUnidade " +
  " ".join(f"qt_{n}" for n in "leads inscricoes matriculas_novas matriculas_ativas rematriculas concluintes evadidos cancelamentos trancamentos transferencias turmas_abertas turmas_concluidas turmas_canceladas vagas_ofertadas vagas_ocupadas aulas_previstas aulas_ministradas chamados_abertos chamados_resolvidos emprestimos ordens_servico estagios_ativos colaboradores_ativos docentes_ativos certificados_emitidos".split()) + " " +
  " ".join(f"vl_{n}" for n in "receita_prevista receita_recebida inadimplencia descontos bolsas custo_pessoal custo_servicos custo_materiais custo_utilidades custo_manutencao investimento_campanhas orcado realizado".split()) + " " +
  " ".join(f"pc_{n}" for n in "evasao conclusao ocupacao inadimplencia conversao frequencia aprovacao execucao_orcamentaria satisfacao empregabilidade margem".split()) +
  " md_nota_final md_nps dh_carga", dominio="Planejamento")

# =====================================================================
banco("InovaLegado", "INV-SQL-LEG", "Base do sistema acadêmico anterior, mantida somente para consulta.",
      "Gerência de Tecnologia", "Congelada")
schema("dbo", "Matrículas e alunos", "Tabelas herdadas do sistema anterior", doc="ausente")
T("TB_ALU_ANTIGO", "o cadastro legado de aluno", 74000, "Cadastro de alunos do sistema anterior.", "Um registro por aluno migrado",
  "Consulta histórica.",
  "COD_ALU:INT* NOM_ALU:VARCHAR(80)!P DAT_NASC:DATETIME?!P NUM_DOC:VARCHAR(20)?!P END_ALU:VARCHAR(120)?!P CID_ALU:VARCHAR(60)? UF_ALU:CHAR(2)?{MG} FON_RES:VARCHAR(15)?!P FON_CEL:VARCHAR(15)?!P EML_ALU:VARCHAR(80)?!P NOM_MAE:VARCHAR(80)?!P NOM_PAI:VARCHAR(80)?!P SEX_ALU:CHAR(1)?{F|M} EST_CIV:CHAR(1)?{S|C|D|V} ESC_ALU:SMALLINT? PRF_ALU:VARCHAR(40)? DAT_CAD:DATETIME DAT_ALT:DATETIME? USR_CAD:VARCHAR(12) SIT_ALU:CHAR(1){A|I|T} OBS_ALU:TEXT? FOT_ALU:IMAGE? FLG_MIG:BIT ID_ALUNO_NOVO:INT?>InovaAcademico.secretaria.Aluno " +
  " ".join(f"CPL_{i:02d}:VARCHAR(30)?" for i in range(1, 21)))
T("TB_MAT_ANTIGA", "a matrícula legada", 212000, "Matrículas do sistema anterior.", "Um registro por matrícula antiga",
  "Consulta histórica e emissão de segunda via.",
  "NUM_MAT:INT* COD_ALU>TB_ALU_ANTIGO COD_TUR:VARCHAR(15) COD_CUR:VARCHAR(10) DAT_MAT:DATETIME DAT_FIM:DATETIME? VAL_CUR:NUMERIC(10,2)? QTD_PAR:SMALLINT? SIT_MAT:CHAR(2){AT|CO|EV|CA} NOT_FIN:NUMERIC(4,1)? PER_FRE:NUMERIC(5,2)? NUM_CER:VARCHAR(20)? DAT_CER:SMALLDATETIME?")
T("TB_PARAMETROS", "o parâmetro do sistema antigo", 86, "Parâmetros de configuração.", "Um registro por parâmetro", "Referência para interpretar códigos antigos.",
  "COD_PAR:VARCHAR(20)* VAL_PAR:VARCHAR(200)? DES_PAR:VARCHAR(200)? DAT_ALT:DATETIME USR_ALT:VARCHAR(12)")


# =====================================================================
# VIEWS — (alias objeto); junções deduzidas das chaves estrangeiras
# =====================================================================
def _em(nome_banco, nome_schema):
    global _banco, _schema
    _banco = next(b for b in BANCOS if b["nome"] == nome_banco)
    _schema = nome_schema


_em("InovaAcademico", "secretaria")
V("vw_AlunoMatricula", "Matrículas com aluno, turma, curso e situação.", "Um registro por matrícula", "Consulta operacional da secretaria.",
  "Matricula m", "secretaria.Aluno a, Turma t, portfolio.Curso c, SituacaoMatricula s",
  "m.id_matricula m.nr_matricula a.id_aluno a.nm_aluno t.cd_turma c.nm_curso s.nm_situacao_matricula m.dt_matricula m.pc_frequencia_acumulada m.fl_bolsista")
V("vw_OcupacaoTurma", "Vagas, ocupação e turno de cada turma.", "Um registro por turma", "Identificar ociosidade e lotação.",
  "Turma t", "portfolio.Curso c, InovaInfra.espacos.Unidade u, Turno tn",
  "t.id_turma t.cd_turma c.nm_curso u.nm_unidade tn.nm_turno t.dt_inicio t.dt_fim t.qt_vagas t.qt_matriculados t.pc_ocupacao t.st_turma")
V("vw_PendenciaDocumento", "Documentos entregues e sua validação por aluno.", "Um registro por documento", "Cobrar pendências.",
  "DocumentoAluno d", "Aluno a, TipoDocumento td",
  "d.id_documento_aluno a.id_aluno a.nm_aluno td.nm_tipo_documento td.fl_obrigatorio_matricula d.dt_entrega d.dt_validade d.st_documento")
_em("InovaAcademico", "diario")
V("vw_FrequenciaMatricula", "Aulas registradas e presenças por matrícula.", "Um registro por matrícula", "Sinalizar baixa assiduidade.",
  "Frequencia f", "secretaria.Matricula m",
  "m.id_matricula m.nr_matricula count(*):qt_aulas_registradas sum(f.fl_presente):qt_presencas avg(f.fl_presente*100.0):pc_frequencia")
V("vw_BoletimAluno", "Notas por avaliação e matrícula.", "Um registro por avaliação e matrícula", "Emitir boletins.",
  "NotaAvaliacao n", "Avaliacao a, Diario d, portfolio.UnidadeCurricular uc",
  "n.id_matricula uc.nm_unidade_curricular a.nm_avaliacao a.tp_avaliacao a.pc_peso a.nt_maxima n.nt_obtida n.fl_entregue")
V("vw_CargaDocente", "Diários e aulas previstas por docente.", "Um registro por docente", "Acompanhar a distribuição de aulas.",
  "Diario d", "InovaPessoas.quadro.Colaborador c",
  "c.id_colaborador c.nm_colaborador count(*):qt_diarios sum(d.qt_aulas_previstas):qt_aulas_previstas sum(d.qt_aulas_ministradas):qt_aulas_ministradas", "Recursos humanos")
_em("InovaAcademico", "portfolio")
V("vw_CursoVigente", "Portfólio com eixo, segmento, modalidade e nível.", "Um registro por curso", "Alimentar site e balcão.",
  "Curso c", "EixoFormativo e, Segmento sg, Modalidade mo, NivelEnsino n",
  "c.id_curso c.cd_curso c.nm_curso e.nm_eixo_formativo sg.nm_segmento mo.nm_modalidade n.nm_nivel_ensino c.qt_carga_horaria c.vl_referencia c.fl_ativo")

_em("InovaPessoas", "quadro")
V("vw_QuadroAtual", "Colaboradores com cargo e departamento.", "Um registro por colaborador", "Consulta de quadro.",
  "Colaborador c", "Cargo g, Departamento d",
  "c.id_colaborador c.nm_colaborador g.nm_cargo d.nm_departamento c.tp_vinculo c.fl_docente c.dt_admissao c.st_colaborador")
_em("InovaPessoas", "folha")
V("vw_CustoPessoal", "Custo de folha por departamento e competência.", "Um registro por departamento e competência", "Acompanhar custo de pessoal.",
  "FolhaPagamento f", "quadro.Colaborador c, quadro.Departamento d",
  "d.nm_departamento f.cd_competencia count(*):qt_folhas sum(f.vl_liquido):vl_liquido_total sum(f.vl_encargos):vl_encargos_total", "Gestão financeira")

_em("InovaFinanceiro", "receber")
V("vw_PosicaoContrato", "Parcelas e valores por contrato.", "Um registro por contrato", "Atendimento financeiro.",
  "Parcela p", "Contrato c",
  "c.id_contrato c.nr_contrato c.vl_liquido count(*):qt_parcelas_geradas sum(p.vl_parcela):vl_parcelas sum(p.vl_multa+p.vl_juros):vl_encargos max(p.dt_vencimento):dt_ultimo_vencimento")
V("vw_RecebimentoDetalhado", "Recebimentos com parcela e contrato.", "Um registro por recebimento", "Conciliação financeira.",
  "Recebimento r", "Parcela p, Contrato c",
  "r.id_recebimento c.nr_contrato p.nr_parcela p.dt_vencimento r.dt_recebimento p.vl_parcela r.vl_recebido r.tp_meio_pagamento r.fl_conciliado")
_em("InovaFinanceiro", "orcamento")
V("vw_ExecucaoOrcamentaria", "Orçado e realizado por centro de custo e natureza.", "Um registro por linha orçamentária", "Controlar a execução.",
  "Orcamento o", "CentroCusto cc, NaturezaOrcamentaria n",
  "o.id_orcamento cc.nm_centro_custo n.nm_natureza_orcamentaria o.an_exercicio o.vl_orcado o.vl_suplementado o.vl_realizado o.pc_execucao")
_em("InovaFinanceiro", "pagar")
V("vw_ComprasFornecedor", "Pedidos e valores por fornecedor.", "Um registro por fornecedor", "Análise de compras.",
  "PedidoCompra p", "Fornecedor f",
  "f.id_fornecedor f.nm_fornecedor f.tp_porte count(*):qt_pedidos sum(p.vl_total):vl_comprado max(p.dt_pedido):dt_ultimo_pedido")

_em("InovaRelacionamento", "captacao")
V("vw_FunilCampanha", "Leads e inscrições por campanha.", "Um registro por campanha", "Avaliar campanhas.",
  "Campanha c", "Lead l, Inscricao i",
  "c.id_campanha c.nm_campanha c.vl_investido count(distinct(l.id_lead)):qt_leads count(distinct(i.id_inscricao)):qt_inscricoes count(distinct(i.id_matricula)):qt_matriculas")
_em("InovaRelacionamento", "atendimento")
V("vw_ChamadosAssunto", "Volume e prazo de chamados por assunto.", "Um registro por assunto", "Priorizar melhorias.",
  "Chamado c", "AssuntoChamado a",
  "a.id_assunto_chamado a.nm_assunto_chamado count(*):qt_chamados avg(c.qt_horas_sla*1.0):md_horas_sla min(c.dh_abertura):dh_primeira_abertura")
_em("InovaRelacionamento", "parceria")
V("vw_VagasAbertas", "Vagas com empresa, ocupação e município.", "Um registro por vaga", "Divulgar oportunidades.",
  "VagaOportunidade v", "Empresa e, InovaMercado.emprego.Ocupacao o, InovaMercado.territorio.Municipio m",
  "v.id_vaga v.nm_vaga e.nm_fantasia o.nm_ocupacao m.nm_municipio v.tp_vaga v.qt_posicoes v.dt_publicacao v.st_vaga")

_em("InovaInfra", "espacos")
V("vw_CapacidadeUnidade", "Ambientes e capacidade por unidade.", "Um registro por unidade", "Dimensionar oferta.",
  "Ambiente a", "Unidade u",
  "u.id_unidade u.nm_unidade count(*):qt_ambientes sum(a.qt_capacidade):qt_capacidade_total sum(a.qt_area_m2):qt_area_total_m2")
_em("InovaInfra", "patrimonio")
V("vw_InventarioBens", "Bens com categoria e localização.", "Um registro por bem", "Inventário anual.",
  "BemPatrimonial b", "CategoriaBem c, espacos.Ambiente a",
  "b.id_bem_patrimonial b.nr_tombamento b.ds_bem c.nm_categoria_bem a.nm_ambiente b.vl_aquisicao b.vl_residual b.st_bem")
_em("InovaInfra", "biblioteca")
V("vw_EmprestimosObra", "Circulação por obra.", "Um registro por obra", "Apoiar aquisição de acervo.",
  "Emprestimo e", "Exemplar x, Obra o",
  "o.id_obra o.nm_obra o.nm_autor count(*):qt_emprestimos sum(e.qt_renovacoes):qt_renovacoes max(e.dt_emprestimo):dt_ultimo_emprestimo")

_em("InovaPlanejamento", "estrategia")
V("vw_PainelMetas", "Metas e realizados com o objetivo associado.", "Um registro por meta", "Reuniões de acompanhamento.",
  "MetaIndicador m", "Indicador i, ObjetivoEstrategico o",
  "m.id_meta_indicador i.nm_indicador o.cd_objetivo m.cd_competencia m.vl_meta m.vl_realizado m.pc_atingimento")
_em("InovaPlanejamento", "oferta")
V("vw_OfertaPorCurso", "Vagas e receita previstas por curso.", "Um registro por curso", "Consolidar o plano de oferta.",
  "OfertaPlanejada o", "InovaAcademico.portfolio.Curso c",
  "c.id_curso c.nm_curso count(*):qt_ofertas sum(o.qt_vagas_previstas):qt_vagas sum(o.vl_receita_prevista):vl_receita_prevista sum(o.vl_custo_previsto):vl_custo_previsto")

_em("InovaMercado", "emprego")
V("vw_SaldoEmpregoMunicipio", "Admissões, desligamentos e saldo por município.", "Um registro por município", "Priorizar territórios.",
  "MovimentacaoEmprego me", "territorio.Municipio m",
  "m.id_municipio m.nm_municipio sum(me.qt_admissoes):qt_admissoes sum(me.qt_desligamentos):qt_desligamentos sum(me.qt_saldo):qt_saldo avg(me.vl_salario_medio_admissao):vl_salario_medio")
VIEWS[-1]["origem"] = SINTETICO_TERRITORIAL
V("vw_AderenciaCurso", "Ocupações associadas a cada curso.", "Um registro por curso e ocupação", "Revisar o portfólio.",
  "CursoOcupacao co", "InovaAcademico.portfolio.Curso c, Ocupacao o",
  "c.id_curso c.nm_curso o.cd_ocupacao o.nm_ocupacao co.pc_aderencia co.fl_ocupacao_principal", "Portfólio de cursos")

_em("InovaPortal", "ava")
V("vw_EngajamentoMatricula", "Acessos e tempo de estudo por matrícula.", "Um registro por matrícula", "Apoiar ações de permanência.",
  "LogAcessoConteudo l", "InovaAcademico.secretaria.Matricula m",
  "m.id_matricula m.nr_matricula count(*):qt_acessos sum(l.qt_segundos):qt_segundos_total max(l.dh_acesso):dh_ultimo_acesso", "Matrículas e alunos")

_em("InovaGovernanca", "qualidade")
V("vw_ScoreQualidade", "Conformidade média por regra.", "Um registro por regra", "Acompanhar a confiabilidade dos dados.",
  "ResultadoQualidade r", "RegraQualidade g, DimensaoQualidade d",
  "g.id_regra_qualidade g.cd_regra d.nm_dimensao_qualidade g.nm_objeto_avaliado count(*):qt_medicoes avg(r.pc_conformidade):pc_conformidade_media")
_em("InovaGovernanca", "carga")
V("vw_MonitorCarga", "Execuções com o processo correspondente.", "Um registro por execução", "Operação das cargas.",
  "Execucao e", "Processo p",
  "e.id_execucao p.nm_processo p.nm_objeto_destino e.dh_inicio e.dh_fim e.qt_linhas_lidas e.qt_linhas_rejeitadas e.st_execucao")

_em("InovaDW", "mart")
_banco["schemas"]["mart"] = {"descricao": "Visões de consumo analítico", "dominio": "Planejamento", "classe": "Interno",
                             "doc": "completa", "periodicidade": "Diária"}
V("vw_EvasaoCursoUnidade", "Matrículas, conclusões e evasão por curso e unidade.", "Um registro por curso e unidade", "Painel de permanência.",
  "fato.FatoMatricula f", "dim.DimCurso c, dim.DimUnidade u",
  "c.nm_curso u.nm_unidade sum(f.qt_matricula):qt_matriculas sum(f.fl_concluida):qt_concluidas sum(f.fl_evadida):qt_evadidas avg(f.fl_evadida*100.0):pc_evasao", "Matrículas e alunos")
V("vw_ReceitaMensal", "Previsto, recebido e em aberto por mês.", "Um registro por ano e mês", "Fluxo de receita.",
  "fato.FatoReceita f", "dim.DimData d",
  "d.an_ano d.nr_mes sum(f.vl_previsto):vl_previsto sum(f.vl_recebido):vl_recebido sum(f.vl_em_aberto):vl_em_aberto", "Gestão financeira")
V("vw_RiscoEvasao", "Frequência mensal com curso e unidade.", "Um registro por matrícula e mês", "Priorizar contato com alunos em risco.",
  "fato.FatoFrequenciaMensal f", "dim.DimData d, dim.DimCurso c, dim.DimUnidade u",
  "f.id_matricula d.an_ano d.nr_mes c.nm_curso u.nm_unidade f.qt_aulas_previstas f.qt_presencas f.pc_frequencia f.fl_risco_evasao", "Gestão educacional")
V("vw_ConversaoCampanha", "Leads e matrículas por campanha.", "Um registro por campanha", "Retorno do investimento.",
  "fato.FatoCaptacao f", "InovaRelacionamento.captacao.Campanha c",
  "c.id_campanha c.nm_campanha sum(f.qt_leads):qt_leads sum(f.qt_matriculas):qt_matriculas sum(f.vl_investido):vl_investido", "Inteligência de mercado")


# =====================================================================
# GLOSSÁRIO DE NEGÓCIO: termo, definição, objetos ou colunas relacionados
# =====================================================================
GLOSSARIO = [
    ("Evasão", "Saída do aluno antes da conclusão, sem transferência.", "fl_evadida pc_evasao qt_evadidos tp_motivo_saida vw_EvasaoCursoUnidade vw_RiscoEvasao fl_risco_evasao"),
    ("Matrícula", "Vínculo formal de um aluno com uma turma.", "Matricula FatoMatricula TB_MAT_ANTIGA vw_AlunoMatricula"),
    ("Permanência", "Capacidade de manter o aluno ativo até a conclusão.", "pc_frequencia pc_frequencia_acumulada FatoFrequenciaMensal vw_EngajamentoMatricula"),
    ("Assiduidade", "Proporção de aulas com presença.", "Frequencia pc_frequencia qt_presencas vw_FrequenciaMatricula"),
    ("Desempenho escolar", "Resultado do aluno nas avaliações.", "NotaAvaliacao md_final nt_obtida vw_BoletimAluno"),
    ("Ocupação de vagas", "Matriculados divididos pelas vagas ofertadas.", "pc_ocupacao qt_vagas qt_vagas_ocupadas vw_OcupacaoTurma"),
    ("Carga horária", "Total de horas previstas para curso ou unidade curricular.", "qt_carga_horaria"),
    ("Segmento", "Agrupamento de cursos da mesma área de atuação, dentro de um eixo formativo.", "Segmento EixoFormativo id_segmento"),
    ("Itinerário formativo", "Sequência de unidades curriculares de um curso.", "MatrizCurricular MatrizUnidadeCurricular"),
    ("Bolsa integral", "Turma ou vaga custeada pela InovaPro, sem cobrança do aluno.", "fl_aceita_bolsa tp_financiamento fl_bolsista"),
    ("Bolsa", "Desconto concedido sobre o valor do curso.", "ProgramaBolsa fl_bolsista vl_desconto"),
    ("Inadimplência", "Parcelas vencidas e não pagas.", "st_parcela pc_inadimplencia vl_inadimplencia vl_em_aberto Negociacao"),
    ("Receita", "Valores previstos e recebidos pelos serviços educacionais.", "FatoReceita vl_recebido vl_receita_prevista Recebimento"),
    ("Execução orçamentária", "Parte do orçamento já realizada.", "pc_execucao Orcamento vw_ExecucaoOrcamentaria pc_execucao_orcamentaria"),
    ("Custo de pessoal", "Remuneração e encargos dos colaboradores.", "FolhaPagamento vw_CustoPessoal vl_custo_pessoal vl_encargos"),
    ("Headcount", "Quantidade de colaboradores ativos.", "Colaborador vw_QuadroAtual qt_colaboradores_ativos"),
    ("Docente", "Colaborador que ministra aulas.", "fl_docente HabilitacaoDocente vw_CargaDocente"),
    ("Lead", "Pessoa que demonstrou interesse e ainda não se matriculou.", "Lead InteracaoLead qt_leads st_lead"),
    ("Conversão", "Proporção de interessados que se matriculam.", "pc_conversao vw_FunilCampanha vw_ConversaoCampanha FatoCaptacao"),
    ("Egresso", "Aluno que concluiu um curso.", "PesquisaEgresso Certificado qt_concluintes"),
    ("Empregabilidade", "Inserção dos egressos no trabalho.", "fl_empregado fl_atua_na_area PesquisaEgresso pc_empregabilidade"),
    ("Demanda regional", "Procura estimada por formação em um território.", "DemandaRegional MovimentacaoEmprego qt_interessados_estimados"),
    ("Concorrência", "Ofertas de outras escolas de educação profissional.", "InstituicaoConcorrente OfertaConcorrente"),
    ("NPS", "Índice de recomendação apurado por pesquisa.", "nr_nota_recomendacao md_nps PesquisaSatisfacao"),
    ("SLA", "Prazo acordado para atendimento.", "qt_horas_sla vw_ChamadosAssunto"),
    ("Patrimônio", "Bens duráveis controlados pela InovaPro.", "BemPatrimonial MovimentacaoBem vw_InventarioBens"),
    ("Capacidade instalada", "Lugares disponíveis nos ambientes.", "qt_capacidade vw_CapacidadeUnidade Ambiente"),
    ("Meta", "Valor esperado de um indicador em um período.", "MetaIndicador vl_meta pc_atingimento"),
    ("Dado pessoal", "Informação relacionada a pessoa identificada ou identificável (LGPD).", "SolicitacaoTitular fl_consentimento_lgpd nr_cpf"),
    ("Qualidade de dados", "Grau de adequação dos dados às regras definidas.", "RegraQualidade ResultadoQualidade vw_ScoreQualidade"),
    ("Linhagem", "Origem e destino dos dados ao longo das cargas.", "Processo Execucao AlunoCarga MatriculaCarga RecebimentoCarga"),
]


# =====================================================================
# Áreas complementares
# =====================================================================
def _novo_schema(nome_banco, nome, dominio, descricao, classe="Interno", doc="completa"):
    global _banco
    _banco = next(b for b in BANCOS if b["nome"] == nome_banco)
    schema(nome, dominio, descricao, classe, doc)


_em("InovaAcademico", "portfolio")
T("ValorCurso", "o preço do curso", 5200, "Preço de referência por unidade e período.", "Um registro por curso, unidade e início de vigência", "Precificar turmas.",
  "id_valor_curso id_curso>Curso id_unidade>InovaInfra.espacos.Unidade dt_inicio_vigencia dt_fim_vigencia? vl_curso qt_parcelas_maximas:TINYINT pc_desconto_maximo")
T("MaterialDidatico", "o material didático", 1800, "Materiais adotados pelas unidades curriculares.", "Um registro por material", "Planejar kits e compras.",
  "id_material_didatico id_unidade_curricular>UnidadeCurricular nm_material tp_material{Apostila|Kit prático|Livro|Licença digital} vl_custo_unitario fl_incluso_mensalidade")
_em("InovaAcademico", "secretaria")
T("ListaEspera", "a lista de espera", 14800, "Interessados em turmas lotadas.", "Um registro por aluno e turma", "Preencher vagas abertas.",
  "id_lista_espera id_aluno>Aluno id_turma>Turma dh_entrada nr_posicao:SMALLINT st_espera{Aguardando|Convocado|Desistente} dh_convocacao?[st_espera=Convocado]")
T("Transferencia", "a transferência", 9300, "Mudanças de turma ou unidade.", "Um registro por transferência", "Rastrear a movimentação de alunos.",
  "id_transferencia id_matricula>Matricula id_turma_origem>Turma id_turma_destino>Turma dt_solicitacao dt_efetivacao?[st_transferencia=Efetivada] ds_motivo st_transferencia{Solicitada|Efetivada|Negada}")
T("Requerimento", "o requerimento", 58000, "Pedidos formais à secretaria.", "Um registro por requerimento", "Controlar prazos de secretaria.",
  "id_requerimento:BIGINT nr_protocolo:VARCHAR(20) id_aluno>Aluno id_matricula?>Matricula tp_requerimento{Segunda via|Aproveitamento|Trancamento|Revisão de nota|Declaração} dt_solicitacao dt_prazo dt_conclusao?[st_requerimento=Deferido|Indeferido] st_requerimento{Aberto|Em análise|Deferido|Indeferido} vl_taxa? ds_parecer?")
_em("InovaAcademico", "diario")
T("Recuperacao", "a recuperação", 36000, "Planos de recuperação de aprendizagem.", "Um registro por matrícula e diário", "Apoiar quem não atingiu o mínimo.",
  "id_recuperacao id_matricula>secretaria.Matricula id_diario>Diario nt_antes nt_depois? ds_plano dt_inicio dt_fim st_recuperacao{Prevista|Em curso|Concluída}")
T("ConselhoClasse", "o conselho de classe", 7400, "Deliberações pedagógicas por turma.", "Um registro por reunião", "Registrar decisões.",
  "id_conselho_classe id_turma>secretaria.Turma id_colaborador_coordenador>InovaPessoas.quadro.Colaborador dt_reuniao tx_ata:NVARCHAR(MAX) qt_alunos_analisados:SMALLINT st_ata{Rascunho|Assinada}")

_novo_schema("InovaPessoas", "recrutamento", "Recursos humanos", "Processos seletivos internos e externos")
T("RequisicaoVaga", "a requisição de vaga", 2400, "Pedidos de contratação.", "Um registro por requisição", "Aprovar e acompanhar contratações.",
  "id_requisicao_vaga id_cargo>quadro.Cargo id_departamento>quadro.Departamento id_unidade?>InovaInfra.espacos.Unidade id_colaborador_solicitante>quadro.Colaborador qt_posicoes:TINYINT dt_abertura dt_prazo tp_motivo{Substituição|Aumento de quadro|Temporária} st_requisicao{Aberta|Em seleção|Preenchida|Cancelada}")
T("Candidato", "o candidato", 38000, "Pessoas inscritas em processos seletivos.", "Um registro por candidato", "Banco de talentos.",
  "id_candidato nm_candidato!P ds_email!P nr_telefone?!P id_municipio?>InovaMercado.territorio.Municipio tp_titulacao{Médio|Técnico|Graduação|Especialização|Mestrado} fl_banco_talentos fl_consentimento_lgpd dh_cadastro")
T("Candidatura", "a candidatura", 61000, "Participação de candidatos em vagas.", "Um registro por candidato e requisição", "Conduzir a seleção.",
  "id_candidatura id_requisicao_vaga>RequisicaoVaga id_candidato>Candidato dt_inscricao st_candidatura{Triagem|Entrevista|Prova didática|Aprovada|Reprovada} nt_entrevista?!C nt_prova?!C ds_parecer?!C")
_em("InovaPessoas", "quadro")
T("Dependente", "o dependente", 3900, "Dependentes declarados pelos colaboradores.", "Um registro por dependente", "Benefícios e imposto de renda.",
  "id_dependente id_colaborador>Colaborador nm_dependente!P dt_nascimento tp_parentesco{Filho|Cônjuge|Enteado|Pai ou mãe} fl_plano_saude fl_imposto_renda")

_em("InovaFinanceiro", "pagar")
T("ContaBancaria", "a conta bancária", 64, "Contas usadas em recebimentos e pagamentos (valores fictícios).", "Um registro por conta", "Conciliação e tesouraria.",
  "id_conta_bancaria cd_banco:CHAR(3) nr_agencia:VARCHAR(10)!C nr_conta:VARCHAR(20)!C tp_conta{Corrente|Aplicação|Arrecadação} id_unidade?>InovaInfra.espacos.Unidade fl_ativa")
T("MovimentoBancario", "o movimento bancário", 1650000, "Extrato consolidado das contas.", "Um registro por movimento", "Conciliar o caixa.",
  "id_movimento_bancario:BIGINT id_conta_bancaria>ContaBancaria id_titulo_pagar?>TituloPagar dt_movimento tp_movimento{Crédito|Débito} vl_movimento!C ds_historico cd_documento? fl_conciliado")
_em("InovaFinanceiro", "receber")
T("RemessaBancaria", "a remessa bancária", 4100, "Arquivos de cobrança enviados e retornos.", "Um registro por arquivo", "Operar boletos.",
  "id_remessa_bancaria id_conta_bancaria>pagar.ContaBancaria nm_arquivo:VARCHAR(100) dh_envio dh_retorno? qt_titulos vl_total st_remessa{Enviada|Processada|Rejeitada}")
_em("InovaFinanceiro", "contabil")
T("SaldoContaMensal", "o saldo contábil mensal", 182000, "Saldos por conta, centro e competência.", "Um registro por conta, centro de custo e competência", "Fechamento contábil.",
  "id_saldo_conta_mensal:BIGINT id_conta>PlanoContas id_centro_custo?>orcamento.CentroCusto cd_competencia:CHAR(7) vl_saldo_inicial vl_debitos vl_creditos vl_saldo_final~round(vl_saldo_inicial+vl_debitos-vl_creditos,2) fl_fechado")

_novo_schema("InovaInfra", "tecnologia", "Tecnologia e governança de dados", "Ativos, licenças e incidentes de TI")
T("Sistema", "o sistema", 120, "Sistemas corporativos em uso.", "Um registro por sistema", "Inventário de aplicações.",
  "id_sistema sg_sistema:VARCHAR(10) nm_sistema id_departamento_dono>InovaPessoas.quadro.Departamento tp_hospedagem{Local|Nuvem|Híbrida} tp_criticidade{Baixa|Média|Alta} fl_dados_pessoais fl_ativo dt_implantacao",
  nomes=["Gestão acadêmica", "Folha e ponto", "Financeiro integrado", "Portal do aluno", "Ambiente virtual", "Biblioteca", "Compras", "CRM de captação", "Data warehouse", "Service desk"])
T("LicencaSoftware", "a licença de software", 640, "Licenças contratadas.", "Um registro por contrato de licença", "Controlar renovação e uso.",
  "id_licenca_software id_sistema?>Sistema id_fornecedor>InovaFinanceiro.pagar.Fornecedor nm_produto qt_licencas:INT qt_em_uso:INT~int(qt_licencas*r) vl_anual dt_inicio dt_fim st_licenca{Vigente|A renovar|Expirada}")
T("IncidenteTI", "o incidente de TI", 18900, "Falhas e interrupções de serviços.", "Um registro por incidente", "Medir disponibilidade.",
  "id_incidente id_sistema>Sistema id_colaborador_responsavel?>InovaPessoas.quadro.Colaborador dh_abertura dh_resolucao?[st_incidente=Resolvido] tp_severidade{S1|S2|S3|S4} ds_incidente tx_causa_raiz?[st_incidente=Resolvido] qt_minutos_indisponivel:INT st_incidente{Aberto|Mitigado|Resolvido}")

_novo_schema("InovaInfra", "movel", "Infraestrutura", "Unidades móveis e seus atendimentos")
T("Veiculo", "o veículo", 42, "Frota e laboratórios móveis.", "Um registro por veículo", "Gerir a frota.",
  "id_veiculo cd_veiculo nm_veiculo tp_veiculo{Laboratório móvel|Van|Utilitário|Passeio} an_fabricacao:SMALLINT qt_capacidade:SMALLINT st_veiculo{Disponível|Em rota|Em manutenção}")
T("RotaAtendimento", "a rota de atendimento", 980, "Permanência de unidades móveis nos municípios.", "Um registro por veículo, município e período", "Planejar a interiorização.",
  "id_rota_atendimento id_veiculo>Veiculo id_municipio>InovaMercado.territorio.Municipio id_turma?>InovaAcademico.secretaria.Turma dt_inicio dt_fim qt_km_previstos:DECIMAL(9,1) vl_diarias st_rota{Planejada|Em execução|Concluída}")

_em("InovaPlanejamento", "estrategia")
T("PlanoAcao", "o plano de ação", 1300, "Ações para recuperar indicadores.", "Um registro por ação", "Tratar desvios de meta.",
  "id_plano_acao id_meta_indicador>MetaIndicador id_colaborador_responsavel>InovaPessoas.quadro.Colaborador ds_acao dt_inicio dt_prazo dt_conclusao?[st_acao=Concluída] pc_andamento st_acao{Não iniciada|Em andamento|Concluída|Atrasada}")
T("Risco", "o risco", 180, "Riscos corporativos monitorados.", "Um registro por risco", "Gestão de riscos.",
  "id_risco cd_risco ds_risco id_objetivo_estrategico?>ObjetivoEstrategico tp_categoria{Operacional|Financeiro|Legal|Reputacional|Tecnológico} nr_probabilidade:TINYINT nr_impacto:TINYINT nr_severidade:TINYINT~nr_probabilidade*nr_impacto ds_resposta? dt_revisao")

_novo_schema("InovaMercado", "socioeconomico", "Inteligência de mercado", "Indicadores amplos por município", "Público", "parcial")
T("IndicadorMunicipal", "o indicador municipal", 853 * 5, "Painel socioeconômico anual por município (tabela larga).", "Um registro por município e ano", "Caracterizar territórios para estudos de viabilidade.",
  "id_municipio*>territorio.Municipio an_referencia:SMALLINT* " +
  " ".join(f"qt_populacao_{a}_{s}" for a in ("0_13", "14_17", "18_24", "25_39", "40_59", "60_mais") for s in ("urbana", "rural")) + " " +
  " ".join(f"qt_{m}_{s}" for m in ("empregos", "estabelecimentos", "admissoes", "desligamentos") for s in ("comercio", "industria", "servicos", "agropecuaria", "construcao", "saude", "tecnologia", "educacao", "turismo", "transporte")) + " " +
  " ".join(f"qt_matriculas_{n}" for n in ("infantil", "fundamental", "medio", "tecnico", "superior", "eja", "integral", "rural")) + " " +
  " ".join(f"pc_{n}" for n in ("urbanizacao", "alfabetizacao", "ensino_medio_completo", "superior_completo", "desemprego", "informalidade", "saneamento", "internet_banda_larga", "jovens_sem_estudo", "frequencia_escolar")) + " " +
  " ".join(f"vl_{n}" for n in ("pib_agropecuaria", "pib_industria", "pib_servicos", "renda_media", "arrecadacao", "investimento_educacao", "massa_salarial")),
  origem=SINTETICO_TERRITORIAL + " As quantidades e parte dos valores em reais foram dimensionadas a partir da população estimada e do PIB per capita do IBGE, com proporções fictícias.")
_em("InovaMercado", "emprego")
T("SalarioReferencia", "o salário de referência", 46000, "Faixas salariais por ocupação e região.", "Um registro por ocupação, mesorregião e ano", "Informar empregabilidade.",
  "id_salario_referencia id_ocupacao>Ocupacao id_mesorregiao>territorio.Mesorregiao an_referencia vl_minimo vl_mediano~round(vl_minimo*(1.1+r*0.3),2) vl_maximo~round(vl_mediano*(1.2+r*0.4),2) qt_amostra:INT",
  origem=SINTETICO_TERRITORIAL)

_em("InovaLegado", "dbo")
T("TB_FIN_ANTIGO", "o título legado", 640000, "Cobranças do sistema anterior (tabela larga).", "Um registro por título antigo", "Consulta de pendências históricas.",
  "NUM_TIT:INT* NUM_MAT>TB_MAT_ANTIGA DAT_EMI:DATETIME DAT_VEN:DATETIME DAT_PAG:DATETIME? VAL_TIT:NUMERIC(10,2) VAL_PAG:NUMERIC(10,2)? SIT_TIT:CHAR(2){AB|PG|CN} " +
  " ".join(f"VAL_PARC_{i:02d}:NUMERIC(10,2)?" for i in range(1, 37)) + " " +
  " ".join(f"DAT_PARC_{i:02d}:SMALLDATETIME?" for i in range(1, 37)) + " " +
  " ".join(f"SIT_PARC_{i:02d}:CHAR(1)?" + "{P|A|C}" for i in range(1, 37)))

# Colunas de controle, presentes em boa parte das tabelas transacionais
for _t in TABELAS:
    if _t["banco"] in ("InovaDW", "InovaLegado", "InovaMercado") or _t.get("lookup") or _t["linhas"] < 1000:
        continue
    for _nome, _tok in (("dh_cadastro", "dh_cadastro"), ("dh_alteracao", "dh_alteracao?"),
                        ("nm_usuario_alteracao", "nm_usuario_alteracao:VARCHAR(60)?"), ("cd_sistema_origem", "cd_sistema_origem:VARCHAR(10){SGA|ERP|PORTAL|CRM}")):
        if not any(tk.split(":")[0].rstrip("?").split("{")[0] == _nome for tk in _t["spec"].split()):
            _t["spec"] += " " + _tok
