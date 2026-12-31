# SQL Server Data Catalog

**[English](#english)** · **[Português](#português)**

**Live demo · Demonstração ao vivo:** <https://jessicamkaufman.github.io/sql-server-data-catalog/>

Backup address, if the first one is unavailable · Endereço alternativo, se o primeiro estiver fora do ar: <https://sql-server-data-catalog.kaufjm.workers.dev/>

![Relationship diagram of a table in the data catalog](docs/capturas/04-relacionamentos.png)

> **Portfolio demo.** InovaPro is a fictional private company. Servers, databases, metadata and records are synthetic. Only the territorial data of Minas Gerais municipalities (names, population, area, GDP per capita and HDI) is public. The app does not connect to any database.
>
> **Demonstração de portfólio.** A InovaPro é uma empresa privada fictícia. Servidores, bancos, metadados e registros são sintéticos. Só os dados territoriais dos municípios de Minas Gerais (nomes, população, área, PIB per capita e IDHM) são públicos. O app não se conecta a nenhum banco de dados.

---

## English

### Purpose

In a company with many databases, a large part of any analysis goes into finding out which data exists, where it is, what each column means and how tables relate. This catalog answers those questions in one searchable page, for analysts, developers and data owners.

**Author: Jessica Marcela Kaufman.** I developed both the original catalog, built for a real institution, and this public demo. The demo keeps the problem and the approach, and replaces all institutional content with a synthetic data ecosystem that I modeled, generated and validated with Python.

**Catalog size:** 11 databases, 38 schemas, 158 tables, 30 views, 2,160 columns, 236 foreign keys, 1,121 example queries and 31 business terms.

### Main features

- **Global search** across objects, columns, descriptions and business terms, ignoring accents.
- **Combinable filters:** database, schema, object type, data type, subject, sensitivity, documentation level and column name.
- **Two navigation trees:** by database and schema, or by business subject.
- **Data sample:** 10 rows per object, as a table or JSON, with foreign keys that lead to the referenced row and a note on the origin of the data.
- **Structure:** types, nullability, keys, descriptions and sensitivity class of every column.
- **Relationships:** navigable diagram with one or two levels, cardinality, cross-database references and view dependencies.
- **SQL queries:** ready-to-copy T-SQL for previews, counts, distributions and joins, plus the `CREATE` script.
- **Business glossary** linked to the objects and columns where each term appears.
- **Exports:** object list and data dictionary in CSV; samples copied as TSV or JSON.

The interface is in Brazilian Portuguese.

### Screenshots

| Object inventory | Data sample |
|---|---|
| ![Object inventory](docs/capturas/01-inventario.png) | ![Data sample](docs/capturas/02-amostra-de-dados.png) |

| Structure | SQL queries |
|---|---|
| ![Structure](docs/capturas/03-estrutura.png) | ![SQL queries](docs/capturas/05-consultas-sql.png) |

| Global search | Combined filters |
|---|---|
| ![Global search](docs/capturas/06-pesquisa-global.png) | ![Combined filters](docs/capturas/07-filtros-combinados.png) |

| Business glossary | Mobile |
|---|---|
| ![Business glossary](docs/capturas/08-glossario.png) | <img src="docs/capturas/09-celular.png" alt="Catalog on a mobile screen" width="260"> |

### Technologies

| | Technologies |
|---|---|
| **This demo: data generation** | Python (standard library only), SQLite, JSON |
| **This demo: application** | HTML, CSS, JavaScript (no frameworks or libraries), SVG |
| **Original solution** | Python, pandas, pyodbc, SQL Server (system catalog views), JSON, JavaScript, Vite |

The demo does not use SQL Server, pandas, pyodbc or Vite. Its T-SQL is displayed for copying, and an equivalent version runs in SQLite during validation.

### Architecture and data flow

**The code in this repository is the demo only.**

**Original solution (institutional, not included here)**

```mermaid
flowchart LR
  A[(SQL Server)] -->|system catalog views, via pyodbc| B[Python and pandas collector]
  B --> C[JSON files: databases, objects, columns, row counts and samples]
  C --> D[Static web page: search, filters, columns and samples]
```

**Public demo (this repository)**

```mermaid
flowchart LR
  M[Declarative model: modelo.py] --> G[Generator: gerar_catalogo.py]
  P[Shared InovaPro standard: padrao_inovapro.py] --> M
  T[Public territorial data: territorio_mg.json] --> R[Business rules: realismo.py]
  R --> G
  G --> S[(In-memory SQLite)]
  S --> V{Validations}
  V -->|all pass| J[js/dados.js]
  V -->|any failure| X[Stops without writing]
  J --> W[Static page: app.js]
```

| | Original solution | Public demo |
|---|---|---|
| Metadata source | SQL Server system catalog views | Declarative model written in Python |
| Content | Databases, objects, columns, estimated rows and samples | The same, plus keys, relationships, descriptions, sensitivity classes, glossary and queries |
| Update | Collector run against the servers | Generator run locally |
| Database connection | Yes, only during collection | None |

### Synthetic metadata: generation and validation

A list of invented tables would not hold up under use: following a key, joining tables or comparing totals would expose contradictions. For that reason the demo is built as a small relational ecosystem and only exported after it proves consistent.

1. **Relational modeling.** `modelo.py` describes each table in a compact notation: columns, types, primary and foreign keys, one-to-one references, value domains, conditional and calculated columns, and sensitivity. Views are declared by their sources, and the joins are derived from the foreign keys.
2. **Automated data generation.** Tables are sorted by dependency and filled from parent to child, with a fixed seed. The same model always produces the same file.
3. **Business coherence.** `realismo.py` aligns each record with the records it references: classes with courses, installments with contracts, certificates with completed enrollments.
4. **Loading into SQLite.** All tables and views are created in an in-memory database.
5. **Validation**, described below.
6. **Front-end file.** Only if everything passes, the generator writes `js/dados.js`, the single file the page reads.

| Validation | What is checked |
|---|---|
| **Data types** | 123,238 values against the declared SQL Server type: range, precision, length, date format and nullability |
| **Structure** | Columns in SQLite identical to the model, for tables and views |
| **Referential integrity** | No orphans in the 236 foreign keys and no repetition in one-to-one references |
| **Business rules** | 26 rules written in SQL, such as: a payment matches its installment, a certificate requires a completed enrollment, a class uses a room in its own unit |
| **Query execution** | The 1,121 queries are translated from T-SQL and run in SQLite; each must return rows |
| **Privacy** | Generated tax IDs must fail the check-digit test; phone numbers, e-mails, postal codes and links must be unusable |

**Limits.** The queries were validated in SQLite, not in SQL Server. Row counts are estimates declared in the model; the generator creates only a subset of rows and exports 10 per object. Some tables are poorly documented on purpose, so that the documentation filter is useful.

### Running the generator and the validations

Requires Python 3.9 or later, with nothing to install. In the project folder:

```
python ferramentas/gerar_catalogo.py
```

Generates the data, runs all validations and writes `js/dados.js`.

```
python ferramentas/gerar_catalogo.py --validar
```

Repeats the whole process without writing and confirms that `js/dados.js` is exactly what the model produces.

```
python ferramentas/baixar_territorio.py
```

Optional: downloads the public territorial data again. This is the only script that uses the internet, and its result is already in the repository.

To change the catalog, edit `ferramentas/modelo.py` (the notation is explained at the top of the file) and run the generator.

### Extracting metadata from SQL Server

This section shows how a catalog like this one can be fed by a real SQL Server. The queries are generic examples based on the documented system views; **the demo does not run them**. They read the current database, so a collector repeats them for each database listed in `sys.databases`. Results are limited to objects the login can see; `VIEW DEFINITION` permission is usually enough.

**Tables and estimated rows** (`sys.tables`, `sys.schemas`, `sys.partitions`)

```sql
SELECT s.name AS schema_name,
       t.name AS table_name,
       SUM(p.rows) AS estimated_rows,
       t.modify_date
FROM sys.tables AS t
JOIN sys.schemas AS s ON s.schema_id = t.schema_id
JOIN sys.partitions AS p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
WHERE t.is_ms_shipped = 0
GROUP BY s.name, t.name, t.modify_date;
```

Index 0 is the heap and 1 is the clustered index, so each row is counted once. Reading the count from metadata avoids a `COUNT(*)` on every table.

**Views and their definitions** (`sys.views`, `sys.sql_modules`)

```sql
SELECT s.name AS schema_name,
       v.name AS view_name,
       m.definition
FROM sys.views AS v
JOIN sys.schemas AS s ON s.schema_id = v.schema_id
LEFT JOIN sys.sql_modules AS m ON m.object_id = v.object_id;
```

**Columns, types and descriptions** (`sys.columns`, `sys.types`, `sys.extended_properties`)

```sql
SELECT OBJECT_SCHEMA_NAME(c.object_id) AS schema_name,
       o.name AS object_name,
       c.column_id,
       c.name AS column_name,
       ty.name AS data_type,
       CASE WHEN ty.name IN ('nchar', 'nvarchar') AND c.max_length > 0
            THEN c.max_length / 2 ELSE c.max_length END AS max_length,
       c.precision,
       c.scale,
       c.is_nullable,
       CAST(ep.value AS NVARCHAR(4000)) AS description
FROM sys.columns AS c
JOIN sys.objects AS o ON o.object_id = c.object_id AND o.type IN ('U', 'V')
JOIN sys.types AS ty ON ty.user_type_id = c.user_type_id
LEFT JOIN sys.extended_properties AS ep
       ON ep.class = 1 AND ep.major_id = c.object_id
      AND ep.minor_id = c.column_id AND ep.name = 'MS_Description'
ORDER BY schema_name, object_name, c.column_id;
```

`max_length` is in bytes: Unicode types use two bytes per character, and `-1` means `MAX`.

**Foreign keys** (`sys.foreign_keys`, `sys.foreign_key_columns`)

```sql
SELECT fk.name AS foreign_key,
       OBJECT_SCHEMA_NAME(fk.parent_object_id) AS source_schema,
       OBJECT_NAME(fk.parent_object_id) AS source_table,
       pc.name AS source_column,
       OBJECT_SCHEMA_NAME(fk.referenced_object_id) AS target_schema,
       OBJECT_NAME(fk.referenced_object_id) AS target_table,
       rc.name AS target_column,
       fk.is_disabled,
       fk.is_not_trusted
FROM sys.foreign_keys AS fk
JOIN sys.foreign_key_columns AS fkc ON fkc.constraint_object_id = fk.object_id
JOIN sys.columns AS pc ON pc.object_id = fkc.parent_object_id AND pc.column_id = fkc.parent_column_id
JOIN sys.columns AS rc ON rc.object_id = fkc.referenced_object_id AND rc.column_id = fkc.referenced_column_id
ORDER BY foreign_key, fkc.constraint_column_id;
```

SQL Server does not declare foreign keys between databases. The catalog calls these links *logical references*, and they have to be documented by people.

**Before publishing a real catalog:** metadata can reveal sensitive information, and samples can contain personal data. Classify the columns, mask or leave out the samples, and restrict access.

### Technical skills

| Area | Where |
|---|---|
| **Data engineering** | Metadata extraction from SQL Server in the original solution; reproducible Python generator and ingestion of public data through APIs in the demo |
| **Data modeling** | Eleven related databases: transactional, staging, dimensional and legacy, with keys, domains and derived views |
| **Data quality** | Validation of types, referential integrity, business rules and queries before export |
| **SQL** | T-SQL generated from the model, business rules in SQL and use of system catalog views |
| **Data governance** | Dictionary, glossary, sensitivity classes, documentation level and origin of the data |
| **Automation** | One command generates, validates and exports everything the page needs |
| **Web development** | Responsive interface without libraries, with global search, navigable diagram and a static build |

### Running locally

Open `index.html` in a browser. No installation is needed.

To use a local address instead, run one of these commands in the project folder and open http://localhost:5174:

```
python -m http.server 5174 --bind 127.0.0.1
```

```
node serve.mjs
```

### Publishing

The site is static and has no build step.

- **Cloudflare Workers:** connect the repository in the Cloudflare dashboard, with no build command and `npx wrangler deploy` as the deploy command. `wrangler.jsonc` defines the project and `.assetsignore` lists what stays out of the site.
- **GitHub Pages:** in Settings › Pages, choose *Deploy from a branch*, `main` and `/ (root)`.

### Project structure

```
index.html                       page
css/tema.css                     InovaPro colors
css/catalogo.css                 layout
js/app.js                        search, filters, trees, tabs, diagram and exports
js/dados.js                      metadata and samples (generated)
ferramentas/modelo.py            declarative model: databases, tables, views and glossary
ferramentas/padrao_inovapro.py   units, segments and courses shared by the InovaPro apps
ferramentas/realismo.py          business coherence between records
ferramentas/gerar_catalogo.py    generation, validation and export
ferramentas/baixar_territorio.py download of public territorial data
ferramentas/territorio_mg.json   853 municipalities of Minas Gerais (public data)
assets/                          logo
docs/capturas/                   screenshots
serve.mjs                        optional local server
wrangler.jsonc, .assetsignore    Cloudflare settings
.nojekyll                        serves the files as they are on GitHub Pages
```

### Data sources

The territorial data was downloaded from the public APIs by `ferramentas/baixar_territorio.py` and is stored in `ferramentas/territorio_mg.json`. All public values are in the `InovaMercado` database, `territorio` schema:

| Table | Columns with public data | Source and reference year |
|---|---|---|
| `Mesorregiao` | `nm_mesorregiao` | IBGE, Localidades |
| `Municipio` | `cd_municipio`, `nm_municipio` and the link to the mesoregion | IBGE, Localidades |
| `Municipio` | `qt_populacao` | IBGE, population estimates 2026 (table 6579) |
| `Municipio` | `qt_area_km2` | IBGE, 2022 Census (table 4714) |
| `Municipio` | `vl_pib_per_capita` | IBGE, Municipal GDP 2023, current prices (indicator 47001) |
| `Municipio` | `nr_idh` | Ipeadata, Municipal HDI 2010 (series ADH_IDHM; UNDP, Ipea and FJP) |
| `PopulacaoFaixaEtaria` | `an_referencia`, `tp_faixa_etaria`, `sg_sexo`, `qt_habitantes` | IBGE, 2022 Census (table 9514), single ages added up into age groups |

The other columns of these tables (internal identifiers, `cd_mesorregiao`, registration dates, status and `fl_possui_unidade`) belong to the demo. Real municipality names also appear in other tables, only as locations.

Everything else is synthetic, including employment, demand, competitors and salaries. `IndicadorMunicipal` and `MovimentacaoEmprego` are **not official statistics**: their values were scaled from the real population, and in the first case also from GDP per capita, using fictional proportions. Each object states its origin in the app.

The unit network, segments and courses are the same as in [Festival Conecta](https://github.com/jessicamkaufman/festival-conecta-dashboard) and PRISMA, other InovaPro portfolio projects.

---

## Português

### Objetivo

Em uma empresa com muitos bancos, boa parte de qualquer análise é gasta descobrindo quais dados existem, onde estão, o que cada coluna significa e como as tabelas se relacionam. Este catálogo responde a essas perguntas em uma só página pesquisável, para analistas, desenvolvedores e responsáveis pelos dados.

**Autoria: Jessica Marcela Kaufman.** Desenvolvi tanto o catálogo original, feito para uma instituição real, quanto esta demonstração pública. A demonstração mantém o problema e a abordagem, e substitui todo o conteúdo institucional por um ecossistema de dados sintético que modelei, gerei e validei com Python.

**Tamanho do catálogo:** 11 bancos, 38 schemas, 158 tabelas, 30 views, 2.160 colunas, 236 chaves estrangeiras, 1.121 consultas de exemplo e 31 termos de negócio.

### Principais funcionalidades

- **Pesquisa global** em objetos, colunas, descrições e termos de negócio, sem distinção de acentos.
- **Filtros combináveis:** banco, schema, tipo de objeto, tipo de dado, assunto, sensibilidade, nível de documentação e nome de coluna.
- **Duas árvores de navegação:** por banco e schema, ou por assunto de negócio.
- **Amostra de dados:** 10 linhas por objeto, em tabela ou JSON, com chaves estrangeiras que levam à linha referenciada e a indicação da origem dos dados.
- **Estrutura:** tipo, nulidade, chaves, descrição e classificação de sensibilidade de cada coluna.
- **Relacionamentos:** diagrama navegável com um ou dois níveis, cardinalidade, referências entre bancos e dependências de views.
- **Consultas SQL:** T-SQL pronto para copiar, com prévias, contagens, distribuições e junções, além do script `CREATE`.
- **Glossário de negócio** ligado aos objetos e às colunas em que cada termo aparece.
- **Exportações:** lista de objetos e dicionário de dados em CSV; amostras copiadas em TSV ou JSON.

### Capturas de tela

As imagens estão na [seção em inglês](#screenshots) e na pasta [`docs/capturas`](docs/capturas).

### Tecnologias

| | Tecnologias |
|---|---|
| **Esta demonstração: geração dos dados** | Python (só a biblioteca padrão), SQLite, JSON |
| **Esta demonstração: aplicação** | HTML, CSS, JavaScript (sem frameworks nem bibliotecas), SVG |
| **Solução original** | Python, pandas, pyodbc, SQL Server (views de catálogo do sistema), JSON, JavaScript, Vite |

A demonstração não usa SQL Server, pandas, pyodbc nem Vite. O T-SQL é exibido para cópia, e uma versão equivalente é executada em SQLite durante a validação.

### Arquitetura e fluxo de dados

**O código deste repositório é só o da demonstração.**

**Solução original (institucional, não incluída aqui)**

```mermaid
flowchart LR
  A[(SQL Server)] -->|views de catálogo do sistema, via pyodbc| B[Coletor em Python e pandas]
  B --> C[Arquivos JSON: bancos, objetos, colunas, contagens e amostras]
  C --> D[Página estática: pesquisa, filtros, colunas e amostras]
```

**Demonstração pública (este repositório)**

```mermaid
flowchart LR
  M[Modelo declarativo: modelo.py] --> G[Gerador: gerar_catalogo.py]
  P[Padrão comum da InovaPro: padrao_inovapro.py] --> M
  T[Dados territoriais públicos: territorio_mg.json] --> R[Regras de negócio: realismo.py]
  R --> G
  G --> S[(SQLite em memória)]
  S --> V{Validações}
  V -->|tudo passou| J[js/dados.js]
  V -->|qualquer falha| X[Interrompe sem gravar]
  J --> W[Página estática: app.js]
```

| | Solução original | Demonstração pública |
|---|---|---|
| Origem dos metadados | Views de catálogo do SQL Server | Modelo declarativo escrito em Python |
| Conteúdo | Bancos, objetos, colunas, linhas estimadas e amostras | O mesmo, mais chaves, relacionamentos, descrições, sensibilidade, glossário e consultas |
| Atualização | Coletor executado nos servidores | Gerador executado localmente |
| Conexão com banco | Sim, só durante a coleta | Nenhuma |

### Metadados sintéticos: geração e validação

Uma lista de tabelas inventadas não resistiria ao uso: seguir uma chave, juntar tabelas ou comparar totais revelaria contradições. Por isso a demonstração é construída como um pequeno ecossistema relacional e só é exportada depois de se provar coerente.

1. **Modelagem relacional.** O `modelo.py` descreve cada tabela em uma notação compacta: colunas, tipos, chaves primárias e estrangeiras, referências um para um, domínios de valores, colunas condicionais e calculadas, e sensibilidade. As views são declaradas pelas suas origens, e as junções são deduzidas das chaves estrangeiras.
2. **Geração automatizada de dados.** As tabelas são ordenadas por dependência e preenchidas do registro-pai para o filho, com semente fixa. O mesmo modelo sempre produz o mesmo arquivo.
3. **Coerência de negócio.** O `realismo.py` ajusta cada registro aos que ele referencia: turmas a cursos, parcelas a contratos, certificados a matrículas concluídas.
4. **Carga em SQLite.** Todas as tabelas e views são criadas em um banco em memória.
5. **Validação**, detalhada abaixo.
6. **Arquivo do frontend.** Só se tudo passar, o gerador grava o `js/dados.js`, único arquivo de dados que a página lê.

| Validação | O que é conferido |
|---|---|
| **Tipos de dados** | 123.238 valores em relação ao tipo SQL Server declarado: faixa, precisão, tamanho, formato de data e nulidade |
| **Estrutura** | Colunas no SQLite idênticas às do modelo, em tabelas e views |
| **Integridade referencial** | Nenhum órfão nas 236 chaves estrangeiras e nenhuma repetição nas referências um para um |
| **Regras de negócio** | 26 regras escritas em SQL, como: o recebimento confere com a parcela, o certificado exige matrícula concluída, a turma usa uma sala da própria unidade |
| **Execução das consultas** | As 1.121 consultas são traduzidas de T-SQL e executadas em SQLite; cada uma precisa retornar linhas |
| **Privacidade** | CPFs e CNPJs gerados precisam falhar no teste dos dígitos verificadores; telefones, e-mails, CEPs e links não podem ser utilizáveis |

**Limites.** As consultas foram validadas em SQLite, não em SQL Server. A quantidade de linhas é uma estimativa declarada no modelo; o gerador cria só uma parte dos registros e exporta 10 por objeto. Algumas tabelas têm documentação incompleta de propósito, para o filtro de documentação ser útil.

### Como executar o gerador e as validações

Requer Python 3.9 ou superior, sem instalar nada. Na pasta do projeto:

```
python ferramentas/gerar_catalogo.py
```

Gera os dados, executa todas as validações e grava o `js/dados.js`.

```
python ferramentas/gerar_catalogo.py --validar
```

Refaz todo o processo sem gravar e confirma que o `js/dados.js` é exatamente o que o modelo produz.

```
python ferramentas/baixar_territorio.py
```

Opcional: baixa novamente os dados territoriais públicos. É o único script que usa a internet, e o resultado já está no repositório.

Para alterar o catálogo, edite o `ferramentas/modelo.py` (a notação está explicada no início do arquivo) e execute o gerador.

### Extração de metadados no SQL Server

Um catálogo como este pode ser alimentado por um SQL Server real. As consultas da [seção em inglês](#extracting-metadata-from-sql-server) são exemplos genéricos, baseados nas views de sistema documentadas; **a demonstração não as executa**.

| Informação | Views de catálogo | Cuidados |
|---|---|---|
| Tabelas e linhas estimadas | `sys.tables`, `sys.schemas`, `sys.partitions` | Filtrar `index_id IN (0, 1)` para contar cada linha uma vez; evita um `COUNT(*)` por tabela |
| Views e definições | `sys.views`, `sys.sql_modules` | A definição vem nula quando a view é criptografada ou o login não tem permissão |
| Colunas e tipos | `sys.columns`, `sys.types` | `max_length` está em bytes: tipos Unicode usam dois por caractere, e `-1` significa `MAX` |
| Descrições | `sys.extended_properties` | Propriedade `MS_Description`, quando preenchida |
| Chaves estrangeiras | `sys.foreign_keys`, `sys.foreign_key_columns` | Conferir `is_disabled` e `is_not_trusted`; uma chave composta ocupa várias linhas |

As consultas leem o banco atual, por isso um coletor as repete para cada banco listado em `sys.databases`. O resultado se limita aos objetos que o login pode ver; em geral, a permissão `VIEW DEFINITION` é suficiente. O SQL Server não declara chaves estrangeiras entre bancos: o catálogo chama essas ligações de *referências lógicas*, e elas precisam ser documentadas por pessoas.

**Antes de publicar um catálogo real:** metadados podem revelar informações sensíveis, e amostras podem conter dados pessoais. Classifique as colunas, mascare ou retire as amostras e restrinja o acesso.

### Competências técnicas aplicadas

| Área | Onde aparece |
|---|---|
| **Engenharia de dados** | Extração de metadados do SQL Server na solução original; gerador reproduzível em Python e ingestão de dados públicos por API na demonstração |
| **Modelagem de dados** | Onze bancos relacionados: transacionais, de staging, dimensional e legado, com chaves, domínios e views derivadas |
| **Qualidade de dados** | Validação de tipos, integridade referencial, regras de negócio e consultas antes da exportação |
| **SQL** | T-SQL gerado a partir do modelo, regras de negócio em SQL e uso das views de catálogo do sistema |
| **Governança de dados** | Dicionário, glossário, classificação de sensibilidade, nível de documentação e origem dos dados |
| **Automação** | Um comando gera, valida e exporta tudo o que a página precisa |
| **Desenvolvimento web** | Interface responsiva sem bibliotecas, com pesquisa global, diagrama navegável e versão estática |

### Como executar localmente

Abra o arquivo `index.html` no navegador. Não é preciso instalar nada.

Para usar um endereço local, execute um destes comandos na pasta do projeto e abra http://localhost:5174:

```
python -m http.server 5174 --bind 127.0.0.1
```

```
node serve.mjs
```

### Publicação

O site é estático e não tem etapa de build.

- **Cloudflare Workers:** conecte o repositório no painel do Cloudflare, sem comando de build e com `npx wrangler deploy` como comando de deploy. O `wrangler.jsonc` define o projeto e o `.assetsignore` lista o que fica fora do site.
- **GitHub Pages:** em Settings › Pages, escolha *Deploy from a branch*, `main` e `/ (root)`.

### Fontes dos dados

Os dados territoriais foram baixados das APIs públicas pelo `ferramentas/baixar_territorio.py` e estão em `ferramentas/territorio_mg.json`. Todos os valores públicos ficam no banco `InovaMercado`, schema `territorio`:

| Tabela | Colunas com dados públicos | Fonte e ano de referência |
|---|---|---|
| `Mesorregiao` | `nm_mesorregiao` | IBGE, Localidades |
| `Municipio` | `cd_municipio`, `nm_municipio` e a ligação com a mesorregião | IBGE, Localidades |
| `Municipio` | `qt_populacao` | IBGE, estimativas da população 2026 (tabela 6579) |
| `Municipio` | `qt_area_km2` | IBGE, Censo 2022 (tabela 4714) |
| `Municipio` | `vl_pib_per_capita` | IBGE, PIB dos Municípios 2023, a preços correntes (indicador 47001) |
| `Municipio` | `nr_idh` | Ipeadata, IDHM 2010 (série ADH_IDHM; PNUD, Ipea e FJP) |
| `PopulacaoFaixaEtaria` | `an_referencia`, `tp_faixa_etaria`, `sg_sexo`, `qt_habitantes` | IBGE, Censo 2022 (tabela 9514), com as idades somadas por faixa |

As demais colunas dessas tabelas (identificadores internos, `cd_mesorregiao`, datas de cadastro, situação e `fl_possui_unidade`) são da demonstração. Nomes de municípios reais também aparecem em outras tabelas, só como localização.

Todo o restante é sintético, inclusive emprego, demanda, concorrentes e salários. `IndicadorMunicipal` e `MovimentacaoEmprego` **não são estatísticas oficiais**: seus valores foram dimensionados a partir da população real e, no primeiro caso, também do PIB per capita, com proporções fictícias. Cada objeto informa a sua origem no app.

A rede de unidades, os segmentos e os cursos são os mesmos do [Festival Conecta](https://github.com/jessicamkaufman/festival-conecta-dashboard) e do PRISMA, outros projetos de portfólio da InovaPro.
