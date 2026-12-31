"""
Padrão comum aos aplicativos da InovaPro (empresa privada FICTÍCIA de educação profissional).

Rede de unidades, eixos, segmentos, tipos de curso e portfólio são os mesmos do Festival Conecta
e do PRISMA, outros projetos do portfólio. Os municípios são reais; a rede e a oferta são inventadas.
"""

# 34 municípios com unidade, por população
SEDES = [
    "Belo Horizonte", "Uberlândia", "Contagem", "Juiz de Fora", "Montes Claros", "Betim", "Uberaba", "Governador Valadares", "Divinópolis",
    "Ipatinga", "Poços de Caldas", "Patos de Minas", "Pouso Alegre", "Varginha", "Teófilo Otoni", "Conselheiro Lafaiete", "Barbacena", "Araguari",
    "Araxá", "Passos", "Nova Serrana", "Lavras", "Coronel Fabriciano", "Muriaé", "Ubá", "Ituiutaba", "Itaúna", "Paracatu", "Itajubá",
    "São João del Rei", "Patrocínio", "Caratinga", "Janaúba", "Januária",
]
# Belo Horizonte tem três unidades; os demais municípios, uma: 36 no total
UNIDADES = [(f"InovaPro Belo Horizonte {zona}", "Belo Horizonte") for zona in ("Central", "Sul", "Leste")] + \
           [(f"InovaPro {m}", m) for m in SEDES[1:]]
SIGLAS = ("BHC BHS BHL UDI CTG JDF MOC BET URA GVR DIV IPA PCD PAM PAL VGA TOT CLF BAR AGR AXA PAS NVS LAV CFB MUR UBA ITU "
          "ITN PTU ITJ SJR PTC CRT JNB JNR").split()
assert len(set(SIGLAS)) == len(UNIDADES) == 36

# segmento -> (eixo, ambiente predominante)
SEGMENTOS = {
    "Tecnologia da Informação": ("Informação e Comunicação", "Laboratório de informática"),
    "Gestão": ("Gestão e Negócios", "Laboratório de informática"),
    "Saúde": ("Ambiente e Saúde", "Laboratório de saúde"),
    "Gastronomia": ("Turismo, Hospitalidade e Lazer", "Cozinha pedagógica"),
    "Moda": ("Produção Cultural e Design", "Ateliê de moda"),
    "Beleza": ("Ambiente e Saúde", "Salão pedagógico"),
    "Hospedagem": ("Turismo, Hospitalidade e Lazer", "Ambiente de hospedagem"),
    "Comércio": ("Gestão e Negócios", "Sala convencional"),
    "Produção de Alimentos": ("Produção Alimentícia", "Laboratório de panificação e confeitaria"),
    "Turismo": ("Turismo, Hospitalidade e Lazer", "Sala convencional"),
    "Design": ("Produção Cultural e Design", "Laboratório de informática"),
}
# Os seis primeiros têm oferta; os demais são eixos do Catálogo Nacional de Cursos Técnicos sem oferta na InovaPro
EIXOS = ["Gestão e Negócios", "Ambiente e Saúde", "Informação e Comunicação", "Turismo, Hospitalidade e Lazer",
         "Produção Alimentícia", "Produção Cultural e Design",
         "Controle e Processos Industriais", "Infraestrutura", "Recursos Naturais", "Segurança"]
EIXOS_COM_OFERTA = 6

TIPOS = {"H": "Habilitação Técnica de Nível Médio", "Q": "Qualificação Profissional", "A": "Aprendizagem",
         "F": "Aperfeiçoamento", "E": "Especialização Técnica", "P": "Palestra", "O": "Oficina", "M": "Minicurso", "C": "Curso rápido"}

# nome|tipo e carga horária
PROFISSIONAL = {
    "Gestão": [
        "Técnico em Administração|H1000", "Técnico em Contabilidade|H800", "Técnico em Recursos Humanos|H800", "Técnico em Logística|H800",
        "Assistente Administrativo|Q160", "Assistente Financeiro|Q160", "Assistente de Recursos Humanos|Q160", "Assistente de Logística|Q160",
        "Aprendizagem Profissional de Qualificação em Serviços Administrativos|A480", "Aprendizagem Profissional Técnica em Logística|A800",
        "Diversidade e Inclusão no Trabalho|Q160", "Gestão de Resíduos e Reciclagem|Q160",
        "Empreendedorismo e Inovação|Q160", "Inteligência Artificial na Análise de Crédito|Q160",
        "Rotinas de Departamento Pessoal|F40", "Gestão Financeira|F40", "Práticas Contábeis|F40", "Custos e Formação de Preços|F30",
    ],
    "Comércio": [
        "Vendedor|Q160", "Operador de Caixa|Q160", "Inteligência Artificial no Varejo|Q160", "Inovação em Canais de Venda|Q160",
        "Libras para Iniciantes|Q160", "Estoquista|Q160", "Promotor de Vendas|Q160",
        "Aprendizagem Profissional de Qualificação em Serviços de Vendas|A480",
        "Aprendizagem Profissional de Qualificação em Operações de Varejo|A480", "Loja Virtual e Comércio Eletrônico|F30",
        "Técnicas de Negociação em Vendas|F20", "Marketing Digital na Prática|F30",
    ],
    "Saúde": [
        "Técnico em Enfermagem|H1200", "Técnico em Farmácia|H1200", "Técnico em Nutrição e Dietética|H1200", "Técnico em Estética|H1200",
        "Cuidador de Idoso|Q160", "Atendente de Farmácia|Q240", "Agente Comunitário de Saúde|Q240", "Primeiros Socorros|F20",
        "Cuidados com Feridas e Curativos|F30", "Administração Segura de Medicamentos|F20",
        "Especialização Técnica em Enfermagem do Trabalho|E320", "Especialização Técnica de Enfermagem em Urgência e Emergência|E320",
    ],
    "Beleza": [
        "Cabeleireiro|Q240", "Barbeiro|Q200", "Manicure e Pedicure|Q160", "Maquiador|Q160", "Depilador|Q160",
        "Visagismo e Imagem Pessoal|F30", "Maquiagem Avançada|F30", "Cuidados e Tratamentos Capilares|F40",
    ],
    "Tecnologia da Informação": [
        "Técnico em Desenvolvimento de Sistemas|H1200", "Técnico em Redes de Computadores|H1000", "Técnico em Informática|H1200",
        "Programador Web|Q200", "Introdução ao Aprendizado de Máquina|Q160", "Administrador de Redes|Q200", "Operador de Computador|Q160",
        "Aprendizagem Profissional Técnica em Informática|A800", "Painéis e Análise de Dados|F40", "Desenvolvimento de Aplicações Web|F60",
        "Introdução à Segurança Digital|F40", "Lógica de Programação|F40",
    ],
    "Gastronomia": [
        "Cozinheiro|Q240", "Garçom|Q160", "Barista|Q160", "Bartender|Q160", "Pizzaiolo|Q160", "Higiene e Segurança dos Alimentos|F20",
        "Cozinha Regional Mineira|F30", "Introdução ao Serviço de Vinhos|F40", "Planejamento e Custo de Cardápios|F20",
    ],
    "Turismo": [
        "Condutor de Atrativos Naturais|Q200", "Condutor de Turismo de Aventura|Q200", "Criação de Roteiros de Viagem|F30", "Turismo Receptivo|F20",
        "Agenciamento de Viagens|F30", "Ecoturismo e Turismo Cultural|F30",
    ],
    "Hospedagem": [
        "Camareira(o) de Hotel|Q160", "Recepcionista de Hotel|Q160", "Governança em Hotelaria|F30",
        "Administração Hoteleira|F40",
    ],
    "Produção de Alimentos": [
        "Confeiteiro|Q240", "Produção de Pães Artesanais|F20", "Chocolataria Artesanal|F20", "Bolos e Tortas para Iniciantes|F20",
        "Técnicas de Pizzaria|F20", "Massas Frescas Artesanais|F20",
    ],
    "Moda": [
        "Técnico em Produção de Moda|H800", "Costureiro|Q200", "Modelista|Q200", "Moda, Inovação e Tendências|Q160",
        "Costura de Malhas|F40", "Modelagem Digital de Vestuário|F40", "Consultoria de Imagem|F30",
    ],
    "Design": [
        "Web Designer|Q200", "Vitrinista|Q160", "Comunicação Digital para Marcas|F30",
    ],
}
EXTENSAO = {
    "Tecnologia da Informação": [
        "Introdução à Lógica de Programação|C12", "Análise de Dados com Planilhas|C16", "Introdução a SQL|C12",
        "Desenvolvimento Web para Iniciantes|C20", "Manutenção de Computadores|C16", "Redes para Iniciantes|M8",
        "Inteligência Artificial no Trabalho|P2", "Segurança Digital|P2",
    ],
    "Gestão": [
        "Rotinas Administrativas na Prática|C20", "Folha de Pagamento para Iniciantes|C12", "Educação Financeira|O4", "Oratória|O3",
        "Liderança de Equipes|P2", "Empreendedorismo na Prática|P2",
    ],
    "Comércio": [
        "Atendimento ao Cliente|M8", "Técnicas de Vendas|M6", "Marketing de Conteúdo|P2",
    ],
    "Saúde": [
        "Noções de Primeiros Socorros|M8", "Cuidados Básicos com a Pessoa Idosa|C20", "Recepção em Serviços de Saúde|C12",
        "Boas Práticas em Farmácia|M6", "Saúde e Bem-Estar no Trabalho|P2",
    ],
    "Beleza": [
        "Design de Sobrancelhas|O4", "Maquiagem para o Dia a Dia|C12", "Corte e Escova|C16", "Esmaltação e Cuidados com as Unhas|C16",
        "Cuidados com a Pele|O3",
    ],
    "Gastronomia": [
        "Cozinha Regional|O4", "Métodos de Preparo de Café|M6", "Boas Práticas de Manipulação|M6",
    ],
    "Produção de Alimentos": [
        "Panificação Artesanal|O4", "Confeitaria Básica|M8",
    ],
    "Design": [
        "Fotografia com Celular|O4", "Design para Redes Sociais|M8", "Produção de Vídeos Curtos|O4",
    ],
    "Turismo": [
        "Organização de Eventos|M8", "Guiamento Local|M6",
    ],
    "Hospedagem": [
        "Recepção em Hotelaria|C12", "Carreiras em Hotelaria|P2",
    ],
    "Moda": [
        "Costura Básica|C16", "Customização de Roupas|O4", "Estilo e Imagem Pessoal|P2",
    ],
}

# cursos que abrem o catálogo: um de cada área, para a amostra ser variada
DESTAQUES = ["Técnico em Desenvolvimento de Sistemas", "Técnico em Administração", "Técnico em Enfermagem", "Cozinheiro",
             "Painéis e Análise de Dados", "Técnico em Logística", "Técnico em Produção de Moda", "Cabeleireiro",
             "Recepcionista de Hotel", "Cuidador de Idoso", "Confeiteiro", "Vitrinista", "Condutor de Atrativos Naturais", "Vendedor"]


def _ler(catalogo):
    """Intercala os segmentos, para as primeiras linhas não serem todas da mesma área."""
    filas = [[(c.split("|")[0], seg, c.split("|")[1][0], int(c.split("|")[1][1:])) for c in cursos] for seg, cursos in catalogo.items()]
    return [fila[i] for i in range(max(map(len, filas))) for fila in filas if i < len(fila)]


# (nome, segmento, letra do tipo, carga horária): primeiro os profissionais, depois os de extensão
CURSOS = sorted(_ler(PROFISSIONAL), key=lambda c: DESTAQUES.index(c[0]) if c[0] in DESTAQUES else 99) + _ler(EXTENSAO)
assert len({c[0] for c in CURSOS}) == len(CURSOS) and all(c[1] in SEGMENTOS for c in CURSOS)

# ocupações de referência por segmento
OCUPACOES = {
    "Tecnologia da Informação": ["Programador de sistemas", "Analista de dados", "Técnico de redes"],
    "Gestão": ["Assistente administrativo", "Assistente de logística", "Assistente financeiro"],
    "Saúde": ["Técnico de enfermagem", "Cuidador de idosos", "Atendente de farmácia"],
    "Gastronomia": ["Cozinheiro", "Garçom", "Barista"],
    "Moda": ["Costureiro", "Modelista de roupas", "Assistente de produção de moda"],
    "Beleza": ["Cabeleireiro", "Barbeiro", "Maquiador"],
    "Hospedagem": ["Recepcionista de hotel", "Camareiro de hotel", "Supervisor de hospedagem"],
    "Comércio": ["Vendedor de varejo", "Operador de caixa", "Repositor de mercadorias"],
    "Produção de Alimentos": ["Confeiteiro", "Padeiro", "Auxiliar de produção de alimentos"],
    "Turismo": ["Condutor de turismo", "Agente de viagens", "Organizador de eventos"],
    "Design": ["Designer gráfico", "Vitrinista", "Editor de mídias digitais"],
}
