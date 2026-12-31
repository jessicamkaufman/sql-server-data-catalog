/* Catálogo de Dados SQL Server — demonstração InovaPro (empresa privada fictícia).
 * Aplicação estática: lê window.CATALOGO (js/dados.js). Nenhuma chamada de rede. */
(function () {
  'use strict';

  var C = window.CATALOGO;
  var main = document.getElementById('conteudo');
  var lateral = document.getElementById('lateral');
  var campoBusca = document.getElementById('busca');
  if (!C) { main.innerHTML = '<p class="vazio">Não foi possível carregar js/dados.js.</p>'; return; }

  /* =============== modelo em memória =============== */
  var OBJETOS = C.objetos, OBJ = {}, RELS = [], DEPS = {};
  function norm(s) { return String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }

  OBJETOS.forEach(function (o) {
    var p = o.id.split('.');
    o.banco = p[0]; o.schema = p[1]; o.nome = p[2];
    o.servidor = C.bancos[o.banco].servidor;
    o.cols = o.colunas.map(function (c, i) {
      return { nome: c[0], tipo: c[1], desc: c[2], nulo: !!c[3], pk: !!c[4], fk: c[5], classe: c[6], unica: !!c[7], pos: i + 1,
               base: c[1].split('(')[0], busca: norm(c[0] + ' ' + c[2]) };
    });
    var descritas = o.cols.filter(function (c) { return c.desc; }).length;
    o.pctDoc = Math.round(100 * descritas / o.cols.length);
    o.doc = descritas === o.cols.length && o.negocio && o.finalidade ? 'Completa' : o.pctDoc < 30 ? 'Mínima ou ausente' : 'Parcial';
    o.busca = norm([o.id, o.negocio, o.finalidade, o.grao, o.dominio].join(' '));
    OBJ[o.id] = o;
  });
  OBJETOS.forEach(function (o) {
    o.cols.forEach(function (c) {
      if (!c.fk) return;
      var i = c.fk.lastIndexOf('.'), destino = c.fk.slice(0, i);
      RELS.push({ de: o.id, col: c.nome, para: destino, colPara: c.fk.slice(i + 1), fisica: OBJ[destino].banco === o.banco,
                  opcional: c.nulo, umParaUm: c.unica || (c.pk && o.cols.filter(function (x) { return x.pk; }).length === 1) });
    });
    o.fontes.forEach(function (f) { (DEPS[f] = DEPS[f] || []).push(o.id); });
  });

  var GLOSS = C.glossario.map(function (g) {
    var alvos = [];
    OBJETOS.forEach(function (o) {
      if (g.itens.indexOf(o.nome) >= 0) alvos.push({ o: o, col: null });
      o.cols.forEach(function (c) { if (g.itens.indexOf(c.nome) >= 0) alvos.push({ o: o, col: c }); });
    });
    return { termo: g.termo, definicao: g.definicao, alvos: alvos, busca: norm(g.termo + ' ' + g.definicao) };
  });

  /* =============== estado =============== */
  var FILTROS_VAZIOS = { banco: '', schema: '', tipo: '', tipoDado: '', dominio: '', classe: '', doc: '', coluna: '' };
  var ROTULOS = { banco: 'Banco', schema: 'Schema', tipo: 'Tipo de objeto', tipoDado: 'Tipo de dado', dominio: 'Assunto', classe: 'Classificação', doc: 'Documentação', coluna: 'Contém coluna' };
  var estado = {
    filtros: Object.assign({}, FILTROS_VAZIOS), arvore: 'estrutura', abertos: {}, filtrosAbertos: false,
    ordem: { campo: 'nome', dir: 1 }, escopo: null,
    est: { busca: '', tipo: '', mostrar: '', campo: 'pos', dir: 1 }, amostraModo: 'grade', profundidade: 1, maxColunas: 100
  };
  var rota = { tela: 'catalogo', partes: [] }, objetoAtual = null;

  /* =============== utilidades =============== */
  function esc(v) {
    return String(v === null || v === undefined ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;');
  }
  function num(n) { return Number(n).toLocaleString('pt-BR'); }
  function plural(n, um, varios) { return num(n) + ' ' + (n === 1 ? um : varios); }
  function dataHora(s) { var m = /^(\d{4})-(\d\d)-(\d\d)(?: (\d\d:\d\d))?/.exec(s); return m ? m[3] + '/' + m[2] + '/' + m[1] + (m[4] ? ' ' + m[4] : '') : s; }
  function unicos(a) { return a.filter(function (v, i) { return a.indexOf(v) === i; }).sort(function (x, y) { return x.localeCompare(y, 'pt-BR'); }); }
  function linkO(id, aba, arg) { return '#/o/' + id + (aba ? '/' + aba : '') + (arg !== undefined ? '/' + encodeURIComponent(arg) : ''); }
  function curto(id, banco) { var p = id.split('.'); return p[0] === banco ? p[1] + '.' + p[2] : id; }
  function marcar(texto, termos) {
    if (!termos.length) return esc(texto);
    var base = norm(texto), s = String(texto);
    if (base.length !== s.length) return esc(s);
    var marcas = [];
    termos.forEach(function (t) { for (var i = base.indexOf(t); i >= 0; i = base.indexOf(t, i + t.length)) marcas.push([i, i + t.length]); });
    marcas.sort(function (a, b) { return a[0] - b[0]; });
    var saida = '', fim = 0;
    marcas.forEach(function (m) { if (m[0] >= fim) { saida += esc(s.slice(fim, m[0])) + '<mark>' + esc(s.slice(m[0], m[1])) + '</mark>'; fim = m[1]; } });
    return saida + esc(s.slice(fim));
  }
  var ICONES = {
    TABELA: '<svg class="ico ico--t" viewBox="0 0 16 16" aria-label="Tabela" role="img"><rect x="1.5" y="2.5" width="13" height="11" rx="1.5"/><path d="M1.5 6h13M1.5 9.7h13M6 6v7.5"/></svg>',
    VIEW: '<svg class="ico ico--v" viewBox="0 0 16 16" aria-label="View" role="img"><path d="M1 8s2.6-4.5 7-4.5S15 8 15 8s-2.6 4.5-7 4.5S1 8 1 8z"/><circle cx="8" cy="8" r="2"/></svg>'
  };
  function selo(classe) {
    var k = { 'Público': 'pub', 'Interno': 'int', 'Confidencial': 'conf', 'Dado pessoal': 'pes', 'Pessoal sensível': 'sens' }[classe];
    return '<span class="selo selo--' + k + '">' + esc(classe) + '</span>';
  }
  function seloDoc(o) { return '<span class="selo selo--doc' + (o.doc === 'Completa' ? 'ok' : o.doc === 'Parcial' ? 'par' : 'nao') + '" title="' + o.pctDoc + '% das colunas descritas">' + o.doc + '</span>'; }
  function avisar(msg) {
    var el = document.getElementById('aviso');
    el.textContent = msg; el.classList.add('aviso--on');
    clearTimeout(avisar.t); avisar.t = setTimeout(function () { el.classList.remove('aviso--on'); }, 2200);
  }
  function copiar(texto, rotulo) {
    var ok = function () { avisar((rotulo || 'Conteúdo') + ' copiado.'); };
    function alternativa() {
      var t = document.createElement('textarea'); t.value = texto; document.body.appendChild(t); t.select();
      var feito = false; try { feito = document.execCommand('copy'); } catch (e) { feito = false; }
      t.remove(); if (feito) ok(); else avisar('Não foi possível copiar.');
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(texto).then(ok, alternativa); else alternativa();
  }
  function baixarCsv(nome, linhas) {
    var txt = '\ufeff' + linhas.map(function (l) {
      return l.map(function (v) { return '"' + String(v === null || v === undefined ? '' : v).replace(/"/g, '""') + '"'; }).join(';');
    }).join('\r\n');
    var url = URL.createObjectURL(new Blob([txt], { type: 'text/csv;charset=utf-8' }));
    var a = document.createElement('a'); a.href = url; a.download = nome; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    avisar('Arquivo gerado: ' + nome);
  }

  /* =============== filtros =============== */
  function passa(o, ignorar) {
    var f = estado.filtros;
    if (f.banco && ignorar !== 'banco' && o.banco !== f.banco) return false;
    if (f.schema && ignorar !== 'schema' && o.banco + '.' + o.schema !== f.schema) return false;
    if (f.tipo && o.tipo !== f.tipo) return false;
    if (f.dominio && o.dominio !== f.dominio) return false;
    if (f.classe && o.classe !== f.classe) return false;
    if (f.doc && o.doc !== f.doc) return false;
    if (f.tipoDado && !o.cols.some(function (c) { return c.base === f.tipoDado; })) return false;
    if (f.coluna) { var q = norm(f.coluna.trim()); if (q && !o.cols.some(function (c) { return norm(c.nome).indexOf(q) >= 0; })) return false; }
    return true;
  }
  function filtrados() { return OBJETOS.filter(function (o) { return passa(o); }); }
  function nFiltros() { return Object.keys(estado.filtros).filter(function (k) { return estado.filtros[k]; }).length; }

  var PRINCIPAIS = ['banco', 'schema', 'tipo'];   // sempre visíveis, em todas as telas
  function htmlFiltros(principais) {
    var f = estado.filtros;
    function sel(k, valores, todos) {
      return '<label>' + ROTULOS[k] + '<select data-filtro="' + k + '"><option value="">' + todos + '</option>' + valores.map(function (v) {
        return '<option value="' + esc(v) + '"' + (f[k] === v ? ' selected' : '') + '>' + esc(v === 'TABELA' ? 'Tabela' : v === 'VIEW' ? 'View' : v) + '</option>';
      }).join('') + '</select></label>';
    }
    var todasCols = [];
    OBJETOS.forEach(function (o) { o.cols.forEach(function (c) { todasCols.push(c); }); });
    var dos = OBJETOS.filter(function (o) { return !f.banco || o.banco === f.banco; });
    if (principais) return sel('banco', unicos(OBJETOS.map(function (o) { return o.banco; })), 'Todos') +
      sel('schema', unicos(dos.map(function (o) { return o.banco + '.' + o.schema; })), 'Todos') +
      sel('tipo', ['TABELA', 'VIEW'], 'Todos');
    return '<div class="filtros">' +
      sel('tipoDado', unicos(todasCols.map(function (c) { return c.base; })), 'Qualquer') +
      sel('dominio', unicos(OBJETOS.map(function (o) { return o.dominio; })), 'Todos') +
      sel('classe', ['Público', 'Interno', 'Confidencial', 'Dado pessoal', 'Pessoal sensível'], 'Todas') +
      sel('doc', ['Completa', 'Parcial', 'Mínima ou ausente'], 'Qualquer') +
      '<label>' + ROTULOS.coluna + '<input type="search" data-filtro="coluna" list="lista-colunas" value="' + esc(f.coluna) + '" placeholder="ex.: id_aluno" autocomplete="off">' +
      '<datalist id="lista-colunas">' + unicos(todasCols.map(function (c) { return c.nome; })).map(function (n) { return '<option value="' + esc(n) + '">'; }).join('') + '</datalist></label></div>';
  }
  function htmlChips() {
    var f = estado.filtros;
    var chips = Object.keys(f).filter(function (k) { return f[k]; }).map(function (k) {
      var v = f[k] === 'TABELA' ? 'Tabela' : f[k] === 'VIEW' ? 'View' : f[k];
      return '<button type="button" class="chip" data-limpar="' + k + '" title="Remover este filtro">' + ROTULOS[k] + ': <b>' + esc(v) + '</b> ×</button>';
    }).join('');
    return chips ? chips + '<button type="button" class="link" data-limpar="*">Restaurar todos</button>' : '';
  }
  function barraFiltros() {
    var ocultos = Object.keys(estado.filtros).filter(function (k) { return estado.filtros[k] && PRINCIPAIS.indexOf(k) < 0; }).length;
    var chips = htmlChips();
    return '<div class="barra-filtros">' + htmlFiltros(true) + '<button type="button" class="btn-sec" data-acao="filtros" aria-expanded="' + estado.filtrosAbertos + '">Mais filtros' +
      (ocultos ? ' <span class="conta">' + ocultos + '</span>' : '') + '</button></div>' +
      (estado.filtrosAbertos ? htmlFiltros() : '') + (chips ? '<div class="chips">' + chips + '</div>' : '');
  }

  /* =============== árvore lateral =============== */
  function no(chave, nivel, rotulo, qt, href, ativo, filhos, icone) {
    var aberto = !!estado.abertos[chave];
    return '<li><div class="no no--' + nivel + (ativo ? ' no--on' : '') + '">' +
      '<button type="button" class="seta" data-abrir="' + esc(chave) + '" aria-expanded="' + aberto + '" aria-label="' + (aberto ? 'Recolher ' : 'Expandir ') + esc(rotulo) + '">' + (aberto ? '▾' : '▸') + '</button>' +
      '<a href="' + href + '" data-no="' + esc(chave) + '">' + (icone || '') + '<span>' + esc(rotulo) + '</span></a><em>' + qt + '</em></div>' +
      (aberto ? '<ul>' + filhos() + '</ul>' : '') + '</li>';
  }
  function folha(o, rotulo) {
    var on = objetoAtual && objetoAtual.id === o.id;
    return '<li><a class="folha' + (on ? ' folha--on' : '') + '" href="' + linkO(o.id) + '"' + (on ? ' aria-current="page"' : '') + ' title="' + esc(o.id) + '">' + ICONES[o.tipo] + '<span>' + esc(rotulo || o.nome) + '</span></a></li>';
  }
  function agrupar(lista, fn) {
    var m = {}, chaves = [];
    lista.forEach(function (o) { var k = fn(o); if (!m[k]) { m[k] = []; chaves.push(k); } m[k].push(o); });
    return chaves.sort(function (a, b) { return a.localeCompare(b, 'pt-BR'); }).map(function (k) { return [k, m[k]]; });
  }
  function porTipo(lista, prefixo) {
    return ['TABELA', 'VIEW'].map(function (t) {
      var itens = lista.filter(function (o) { return o.tipo === t; }).sort(function (a, b) { return a.nome.localeCompare(b.nome, 'pt-BR'); });
      return itens.length ? '<li class="rotulo">' + (t === 'VIEW' ? 'Views' : 'Tabelas') + ' (' + itens.length + ')</li>' + itens.map(function (o) { return folha(o, prefixo ? o.schema + '.' + o.nome : ''); }).join('') : '';
    }).join('');
  }
  function desenharArvore() {
    var rolagem = lateral.querySelector('.arvore') ? lateral.querySelector('.arvore').scrollTop : 0;
    var lista = filtrados(), e = estado.escopo;
    var html;
    if (estado.arvore === 'estrutura') {
      html = agrupar(lista, function (o) { return o.banco; }).map(function (b) {
        return no('b:' + b[0], 'banco', b[0], b[1].length, '#/catalogo/' + b[0], e === b[0], function () {
          return agrupar(b[1], function (o) { return o.schema; }).map(function (s) {
            var k = b[0] + '.' + s[0];
            return no('s:' + k, 'schema', s[0], s[1].length, '#/catalogo/' + b[0] + '/' + s[0], e === k, function () { return porTipo(s[1]); });
          }).join('');
        });
      }).join('');
    } else {
      html = agrupar(lista, function (o) { return o.dominio; }).map(function (d) {
        return no('d:' + d[0], 'banco', d[0], d[1].length, '#/dominio/' + encodeURIComponent(d[0]), e === 'dom:' + d[0], function () {
          return agrupar(d[1], function (o) { return o.banco; }).map(function (b) {
            return no('db:' + d[0] + ':' + b[0], 'schema', b[0], b[1].length, '#/dominio/' + encodeURIComponent(d[0]), false, function () { return porTipo(b[1], true); });
          }).join('');
        });
      }).join('');
    }
    lateral.innerHTML = '<div class="modo" role="group" aria-label="Organização da árvore">' +
      [['estrutura', 'Por banco'], ['dominio', 'Por assunto']].map(function (m) {
        return '<button type="button" data-arvore="' + m[0] + '" aria-pressed="' + (estado.arvore === m[0]) + '">' + m[1] + '</button>';
      }).join('') + '<button type="button" class="recolher" data-acao="recolher" title="Recolher tudo">⤒</button></div>' +
      '<p class="dica">' + (estado.arvore === 'dominio' ? 'Os mesmos objetos agrupados por assunto (matrículas, financeiro, RH…), não importa em qual banco estejam.' : 'Onde cada objeto está gravado: banco, schema, tabela ou view.') + ' Clique no nome para abrir ou recolher.</p>' +
      '<a class="todos' + (!e && rota.tela === 'catalogo' ? ' todos--on' : '') + '" href="#/catalogo">Todos os objetos <em>' + lista.length + '</em></a>' +
      '<ul class="arvore">' + (html || '<li class="vazio">Nenhum objeto com os filtros atuais.</li>') + '</ul>' +
      '<p class="rodape">Data de referência da demonstração: ' + dataHora(C.coleta.slice(0, 10)) + '<br>Demonstração de portfólio · A InovaPro é uma empresa fictícia · Metadados e registros sintéticos; dados territoriais do IBGE e do Ipeadata.</p>';
    lateral.querySelector('.arvore').scrollTop = rolagem;
  }
  function revelarAtual() {
    var el = lateral.querySelector('.folha--on');
    if (!el) return;
    var cx = lateral.querySelector('.arvore'), r = el.getBoundingClientRect(), c = cx.getBoundingClientRect();
    if (r.top < c.top || r.bottom > c.bottom) cx.scrollTop += r.top - c.top - c.height / 3;
  }

  /* =============== inventário =============== */
  var COLUNAS_INV = [
    ['nome', 'Objeto'], ['banco', 'Banco'], ['schema', 'Schema'], ['tipo', 'Tipo'], ['dominio', 'Assunto'],
    ['ncols', 'Colunas'], ['linhas', 'Linhas (est.)'], ['atualizado', 'Atualizado'], ['classe', 'Classificação'], ['doc', 'Documentação']
  ];
  function breadcrumbs(itens) {
    return '<nav class="trilha" aria-label="Localização"><ol>' + itens.map(function (i) {
      return '<li>' + (i[1] ? '<a href="' + i[1] + '">' + esc(i[0]) + '</a>' : '<span aria-current="page">' + esc(i[0]) + '</span>') + '</li>';
    }).join('') + '</ol></nav>';
  }
  function listaEscopo() {
    var e = estado.escopo;
    return filtrados().filter(function (o) {
      if (!e) return true;
      if (e.indexOf('dom:') === 0) return o.dominio === e.slice(4);
      return o.banco === e || o.banco + '.' + o.schema === e;
    });
  }
  function telaCatalogo() {
    var e = estado.escopo, lista = listaEscopo(), titulo = 'Todos os objetos', trilha = [['Catálogo']], sub = 'Clique no nome de uma tabela ou view para ver 10 linhas de amostra e, nas outras abas, colunas, relacionamentos e consultas SQL.';
    if (e && e.indexOf('dom:') === 0) {
      titulo = e.slice(4); trilha = [['Catálogo', '#/catalogo'], ['Assuntos'], [titulo]];
      sub = 'Assunto · objetos de ' + plural(unicos(lista.map(function (o) { return o.banco; })).length, 'banco', 'bancos');
    } else if (e) {
      var p = e.split('.'), b = C.bancos[p[0]];
      titulo = e; trilha = [['Catálogo', '#/catalogo'], [p[0], p[1] ? '#/catalogo/' + p[0] : null]];
      if (p[1]) trilha.push([p[1]]);
      sub = (p[1] ? b.schemas[p[1]] : b.descricao) + ' · Servidor ' + b.servidor + ' · ' + b.area;
    }
    var k = estado.ordem.campo, d = estado.ordem.dir;
    lista.sort(function (a, b) {
      var x = k === 'ncols' ? a.cols.length : a[k], y = k === 'ncols' ? b.cols.length : b[k];
      return d * (typeof x === 'number' ? x - y : String(x).localeCompare(String(y), 'pt-BR')) || a.id.localeCompare(b.id);
    });
    var tabs = lista.filter(function (o) { return o.tipo === 'TABELA'; }).length;
    var ncol = lista.reduce(function (s, o) { return s + o.cols.length; }, 0);
    return breadcrumbs(trilha) + '<div class="cab"><h1 tabindex="-1">' + esc(titulo) + '</h1>' + (sub ? '<p>' + esc(sub) + '</p>' : '') + '</div>' +
      barraFiltros() +
      '<div class="ferramentas"><p class="status"><b>' + plural(lista.length, 'objeto', 'objetos') + '</b> · ' + plural(tabs, 'tabela', 'tabelas') + ' · ' + plural(lista.length - tabs, 'view', 'views') + ' · ' +
      plural(ncol, 'coluna', 'colunas') + ' · ' + plural(unicos(lista.map(function (o) { return o.banco; })).length, 'banco', 'bancos') + '</p>' +
      '<button type="button" class="btn-sec" data-acao="csv-lista">Exportar lista (CSV)</button></div>' +
      (lista.length ? '<div class="grade grade--inv" tabindex="0"><table><thead><tr>' + COLUNAS_INV.map(function (c) {
        return '<th scope="col"' + (c[0] === k ? ' aria-sort="' + (d > 0 ? 'ascending' : 'descending') + '"' : '') + '><button type="button" data-ordenar="' + c[0] + '">' + c[1] + (c[0] === k ? (d > 0 ? ' ↑' : ' ↓') : '') + '</button></th>';
      }).join('') + '</tr></thead><tbody>' + lista.map(function (o) {
        return '<tr><td><a class="nome" href="' + linkO(o.id) + '">' + ICONES[o.tipo] + esc(o.nome) + '</a></td><td>' + esc(o.banco) + '</td><td>' + esc(o.schema) + '</td><td>' +
          (o.tipo === 'VIEW' ? 'View' : 'Tabela') + '</td><td>' + esc(o.dominio) + '</td><td class="n">' + o.cols.length + '</td><td class="n">' + num(o.linhas) + '</td><td>' +
          dataHora(o.atualizado) + '</td><td>' + selo(o.classe) + '</td><td>' + seloDoc(o) + '</td></tr>';
      }).join('') + '</tbody></table></div>' : '<p class="vazio">Os filtros ativos escondem todos os objetos desta lista. <button type="button" class="btn-sec" data-limpar="*">Limpar filtros</button></p>');
  }

  /* =============== pesquisa global =============== */
  function pesquisar(q) {
    var termos = norm(q).split(/\s+/).filter(Boolean);
    var res = { termos: termos, gloss: [], objetos: [], colunas: [] };
    if (!termos.length) return res;
    var tem = function (texto) { return termos.every(function (t) { return texto.indexOf(t) >= 0; }); };
    res.gloss = GLOSS.filter(function (g) { return tem(g.busca); }).map(function (g) {
      return { g: g, alvos: g.alvos.filter(function (a) { return passa(a.o); }) };
    });
    filtrados().forEach(function (o) {
      if (tem(o.busca)) {
        var nome = norm(o.nome), peso = termos.length === 1 && nome === termos[0] ? 0 : tem(nome) ? 1 : tem(norm(o.id)) ? 2 : 3;
        res.objetos.push({ o: o, peso: peso });
      }
      var id = norm(o.id);
      o.cols.forEach(function (c) {
        // ao menos um termo na própria coluna; os demais podem estar no nome do objeto
        if (termos.some(function (t) { return c.busca.indexOf(t) >= 0; }) && termos.every(function (t) { return c.busca.indexOf(t) >= 0 || id.indexOf(t) >= 0; })) {
          var n = norm(c.nome);
          res.colunas.push({ o: o, c: c, peso: n === termos.join('_') || n === termos[0] ? 0 : tem(n) ? 1 : 2 });
        }
      });
    });
    var ordem = function (a, b) { return a.peso - b.peso || a.o.id.localeCompare(b.o.id); };
    res.objetos.sort(ordem); res.colunas.sort(ordem);
    return res;
  }
  function caminho(o) { return '<td>' + esc(o.banco) + '</td><td>' + esc(o.schema) + '</td>'; }
  function telaBusca(q) {
    var r = pesquisar(q), t = r.termos;
    var html = breadcrumbs([['Catálogo', '#/catalogo'], ['Pesquisa']]) + '<div class="cab"><h1>Resultados para “' + esc(q) + '”</h1></div>' + barraFiltros();
    if (!t.length) return html + '<p class="vazio">Digite um nome, uma descrição ou um termo de negócio.</p>';
    html += '<p class="status"><b>' + plural(r.objetos.length, 'objeto', 'objetos') + '</b> · <b>' + plural(r.colunas.length, 'coluna', 'colunas') + '</b> · ' + plural(r.gloss.length, 'termo de negócio', 'termos de negócio') + '</p>';
    if (r.gloss.length) {
      html += '<h2>Termos de negócio</h2><ul class="termos">' + r.gloss.map(function (x) {
        return '<li><b>' + marcar(x.g.termo, t) + '</b> — ' + esc(x.g.definicao) + '<div class="alvos">' + htmlAlvos(x.alvos, 14, x.g.termo) + '</div></li>';
      }).join('') + '</ul>';
    }
    if (r.objetos.length) {
      html += '<h2>Tabelas e views</h2><div class="grade grade--res" tabindex="0"><table><thead><tr><th>Banco</th><th>Schema</th><th>Objeto</th><th>Assunto</th><th>Descrição</th></tr></thead><tbody>' +
        r.objetos.map(function (x) {
          var o = x.o;
          return '<tr>' + caminho(o) + '<td><a class="nome" href="' + linkO(o.id) + '">' + ICONES[o.tipo] + marcar(o.nome, t) + '</a></td><td>' + esc(o.dominio) + '</td><td class="desc">' + (o.negocio ? marcar(o.negocio, t) : '<i class="falta">sem descrição</i>') + '</td></tr>';
        }).join('') + '</tbody></table></div>';
    }
    if (r.colunas.length) {
      html += '<h2>Colunas</h2><div class="grade grade--res" tabindex="0"><table><thead><tr><th>Banco</th><th>Schema</th><th>Objeto</th><th>Coluna</th><th>Tipo</th><th>Descrição</th></tr></thead><tbody>' +
        r.colunas.slice(0, estado.maxColunas).map(function (x) {
          return '<tr>' + caminho(x.o) + '<td><a class="nome" href="' + linkO(x.o.id) + '">' + ICONES[x.o.tipo] + esc(x.o.nome) + '</a></td><td class="mono"><a href="' + linkO(x.o.id, 'estrutura', x.c.nome) + '">' + marcar(x.c.nome, t) + '</a></td><td class="mono">' + x.c.tipo + '</td><td class="desc">' +
            (x.c.desc ? marcar(x.c.desc, t) : '<i class="falta">sem descrição</i>') + '</td></tr>';
        }).join('') + '</tbody></table></div>';
      if (r.colunas.length > estado.maxColunas) html += '<p><button type="button" class="btn-sec" data-acao="mais">Mostrar mais (' + num(r.colunas.length - estado.maxColunas) + ' restantes)</button></p>';
    }
    if (!r.gloss.length && !r.objetos.length && !r.colunas.length) html += '<p class="vazio">Nada encontrado. Confira a grafia ou remova filtros.</p>';
    return html;
  }
  function htmlAlvos(alvos, max, termo) {
    var html = alvos.slice(0, max).map(function (a) {
      return '<a class="alvo" href="' + (a.col ? linkO(a.o.id, 'estrutura', a.col.nome) : linkO(a.o.id)) + '">' + ICONES[a.o.tipo] + esc(a.o.schema + '.' + a.o.nome) + (a.col ? '<b>.' + esc(a.col.nome) + '</b>' : '') + '</a>';
    }).join('');
    if (!alvos.length) return '<span class="falta">nenhum objeto com os filtros atuais</span>';
    return html + (alvos.length > max ? '<a class="alvo alvo--mais" href="#/glossario/' + encodeURIComponent(termo) + '">+' + (alvos.length - max) + ' no glossário</a>' : '');
  }
  function telaGlossario(termo) {
    var lista = termo ? GLOSS.filter(function (g) { return g.termo === termo; }) : GLOSS.slice().sort(function (a, b) { return a.termo.localeCompare(b.termo, 'pt-BR'); });
    return breadcrumbs([['Catálogo', '#/catalogo'], ['Glossário', termo ? '#/glossario' : null]].concat(termo ? [[termo]] : [])) +
      '<div class="cab"><h1 tabindex="-1">Glossário de negócio</h1><p>' + plural(GLOSS.length, 'termo', 'termos') + ' ligados a objetos e colunas.</p></div>' +
      '<div class="grade grade--gloss" tabindex="0"><table><thead><tr><th>Termo</th><th>Definição</th><th>Onde está nos dados</th></tr></thead><tbody>' + lista.map(function (g) {
        return '<tr><td><b>' + esc(g.termo) + '</b></td><td class="desc">' + esc(g.definicao) + '</td><td class="desc"><div class="alvos">' + htmlAlvos(g.alvos, termo ? 999 : 6, g.termo) + '</div></td></tr>';
      }).join('') + '</tbody></table></div>';
  }

  /* =============== objeto =============== */
  var ABAS = [['amostra', 'Amostra de dados'], ['estrutura', 'Estrutura'], ['visao', 'Visão geral'], ['relacoes', 'Relacionamentos e dependências'], ['sql', 'Consultas SQL']];
  function saidas(id) { return RELS.filter(function (r) { return r.de === id; }); }
  function entradas(id) { return RELS.filter(function (r) { return r.para === id; }); }
  function linkObj(id, banco, aba) { var o = OBJ[id]; return '<a class="nome" href="' + linkO(id, aba) + '" title="' + esc(id) + '">' + ICONES[o.tipo] + esc(curto(id, banco)) + '</a>'; }

  function telaObjeto(o, aba, arg) {
    var nrel = saidas(o.id).length + entradas(o.id).length + o.fontes.length + (DEPS[o.id] || []).length;
    var contagem = { estrutura: o.cols.length, amostra: o.amostra.length, relacoes: nrel, sql: o.consultas.length + 1 };
    var corpo = { visao: abaVisao, estrutura: abaEstrutura, amostra: abaAmostra, relacoes: abaRelacoes, sql: abaSql }[aba](o, arg);
    return barraFiltros() + breadcrumbs([['Catálogo', '#/catalogo'], [o.banco, '#/catalogo/' + o.banco], [o.schema, '#/catalogo/' + o.banco + '/' + o.schema], [o.nome]]) +
      '<div class="obj-cab"><h1 tabindex="-1">' + ICONES[o.tipo] + '<span class="mono"><i>' + esc(o.banco) + '.' + esc(o.schema) + '.</i>' + esc(o.nome) + '</span></h1>' +
      '<button type="button" class="btn-mini" data-acao="copiar-nome">Copiar nome</button><span class="selo selo--' + (o.tipo === 'VIEW' ? 'view' : 'tab') + '">' + (o.tipo === 'VIEW' ? 'View' : 'Tabela') + '</span>' + selo(o.classe) + seloDoc(o) + '</div>' +
      '<p class="obj-desc">' + (o.negocio ? esc(o.negocio) : '<i class="falta">Sem descrição de negócio.</i>') + '</p>' +
      '<dl class="fatos"><div><dt>Linhas (estimativa)</dt><dd>' + num(o.linhas) + '</dd></div><div><dt>Colunas</dt><dd>' + o.cols.length + '</dd></div><div><dt>Atualizado em</dt><dd>' + dataHora(o.atualizado) +
      '</dd></div><div><dt>Periodicidade</dt><dd>' + o.periodicidade + '</dd></div><div><dt>Assunto</dt><dd><a href="#/dominio/' + encodeURIComponent(o.dominio) + '">' + esc(o.dominio) + '</a></dd></div></dl>' +
      '<nav class="abas" aria-label="Documentação do objeto">' + ABAS.map(function (a) {
        return '<a href="' + linkO(o.id, a[0]) + '"' + (a[0] === aba ? ' aria-current="page"' : '') + '>' + a[1] + (contagem[a[0]] !== undefined ? ' <em>' + contagem[a[0]] + '</em>' : '') + '</a>';
      }).join('') + '</nav><div class="aba">' + corpo + '</div>';
  }

  function abaVisao(o) {
    var b = C.bancos[o.banco];
    var termos = GLOSS.filter(function (g) { return g.alvos.some(function (a) { return a.o === o; }); });
    var chaves = o.cols.filter(function (c) { return c.pk; }).map(function (c) { return c.nome; });
    var falta = '<i class="falta">não documentado</i>';
    function lin(t, v) { return '<tr><th scope="row">' + t + '</th><td>' + v + '</td></tr>'; }
    var ligados = unicos(saidas(o.id).map(function (r) { return r.para; }).concat(entradas(o.id).map(function (r) { return r.de; }), o.fontes, DEPS[o.id] || [])).filter(function (i) { return i !== o.id; });
    return '<div class="duas"><table class="ficha"><tbody>' +
      lin('Descrição de negócio', o.negocio ? esc(o.negocio) : falta) + lin('Descrição técnica', esc(o.tecnica)) + lin('Origem dos dados', esc(o.origem)) +
      lin('Finalidade', o.finalidade ? esc(o.finalidade) : falta) + lin('Granularidade', esc(o.grao)) +
      lin('Chave primária', chaves.length ? '<span class="mono">' + chaves.join(', ') + '</span>' : (o.tipo === 'VIEW' ? 'Não se aplica a views' : 'Não declarada')) +
      lin('Assunto', esc(o.dominio)) + lin('Área responsável', esc(b.area)) + lin('Servidor', '<span class="mono">' + b.servidor + '</span>') +
      lin('Schema', esc(b.schemas[o.schema])) + lin('Documentação', o.pctDoc + '% das colunas descritas') +
      (o.notas.length ? lin('Observações da coleta', o.notas.map(esc).join('<br>')) : '') + '</tbody></table>' +
      '<div><h3>Termos de negócio</h3>' + (termos.length ? '<div class="alvos">' + termos.map(function (g) { return '<a class="alvo" href="#/glossario/' + encodeURIComponent(g.termo) + '" title="' + esc(g.definicao) + '">' + esc(g.termo) + '</a>'; }).join('') + '</div>' : '<p class="falta">Nenhum termo associado.</p>') +
      '<h3>Objetos relacionados</h3>' + (ligados.length ? '<ul class="ligados">' + ligados.map(function (i) { return '<li>' + linkObj(i, o.banco) + '</li>'; }).join('') + '</ul>' : '<p class="falta">Nenhum relacionamento declarado.</p>') + '</div></div>';
  }

  /* ---------- estrutura ---------- */
  function colunasVisiveis(o) {
    var e = estado.est, termos = norm(e.busca).split(/\s+/).filter(Boolean);
    var lista = o.cols.filter(function (c) {
      if (e.tipo && c.base !== e.tipo) return false;
      if (e.mostrar === 'chaves' && !c.pk && !c.fk) return false;
      if (e.mostrar === 'nulas' && !c.nulo) return false;
      if (e.mostrar === 'sensiveis' && ['Confidencial', 'Dado pessoal', 'Pessoal sensível'].indexOf(c.classe) < 0) return false;
      if (e.mostrar === 'semdesc' && c.desc) return false;
      var t = c.busca + ' ' + norm(c.tipo);
      return termos.every(function (x) { return t.indexOf(x) >= 0; });
    });
    var k = e.campo;
    return lista.sort(function (a, b) { return e.dir * (k === 'pos' ? a.pos - b.pos : a[k].localeCompare(b[k], 'pt-BR')); });
  }
  function htmlEstrutura(o, destaque) {
    var lista = colunasVisiveis(o), termos = norm(estado.est.busca).split(/\s+/).filter(Boolean);
    var cab = [['pos', '#'], ['nome', 'Coluna'], ['tipo', 'Tipo SQL'], [null, 'Nulo'], [null, 'Chave'], [null, 'Descrição'], [null, 'Classificação']];
    return '<p class="status">' + lista.length + ' de ' + o.cols.length + ' colunas</p>' + (lista.length ?
      '<div class="grade grade--est" tabindex="0"><table><thead><tr>' + cab.map(function (c) {
        return '<th scope="col">' + (c[0] ? '<button type="button" data-ordcol="' + c[0] + '">' + c[1] + (estado.est.campo === c[0] ? (estado.est.dir > 0 ? ' ↑' : ' ↓') : '') + '</button>' : c[1]) + '</th>';
      }).join('') + '</tr></thead><tbody>' + lista.map(function (c) {
        var chave = c.pk ? '<span class="selo selo--pk">PK</span> ' : '';
        if (c.fk) { var i = c.fk.lastIndexOf('.'), alvo = c.fk.slice(0, i); chave += '<a class="selo selo--fk" href="' + linkO(alvo, 'estrutura', c.fk.slice(i + 1)) + '" title="' + esc(c.fk) + '">FK → ' + esc(curto(alvo, o.banco)) + '</a>'; }
        return '<tr' + (c.nome === destaque ? ' class="destaque"' : '') + '><td class="n">' + c.pos + '</td><td class="mono"><b>' + marcar(c.nome, termos) + '</b></td><td class="mono">' + c.tipo + '</td><td>' + (c.nulo ? 'NULL' : '<b>NOT NULL</b>') + '</td><td>' + chave +
          '</td><td class="desc">' + (c.desc ? marcar(c.desc, termos) : '<i class="falta">sem descrição</i>') + '</td><td>' + selo(c.classe) + '</td></tr>';
      }).join('') + '</tbody></table></div>' : '<p class="vazio">Nenhuma coluna atende à busca.</p>');
  }
  function abaEstrutura(o, destaque) {
    var e = estado.est;
    function sel(k, rotulo, ops) {
      return '<label>' + rotulo + '<select data-est="' + k + '">' + ops.map(function (x) { return '<option value="' + x[0] + '"' + (e[k] === x[0] ? ' selected' : '') + '>' + x[1] + '</option>'; }).join('') + '</select></label>';
    }
    return '<div class="ferramentas"><label class="largo">Pesquisar coluna<input type="search" data-est="busca" value="' + esc(e.busca) + '" placeholder="nome, descrição ou tipo" autocomplete="off"></label>' +
      sel('tipo', 'Tipo de dado', [['', 'Todos']].concat(unicos(o.cols.map(function (c) { return c.base; })).map(function (t) { return [t, t]; }))) +
      sel('mostrar', 'Mostrar', [['', 'Todas as colunas'], ['chaves', 'Somente chaves'], ['nulas', 'Aceitam NULL'], ['sensiveis', 'Sensíveis'], ['semdesc', 'Sem descrição']]) +
      '<span class="espaco"></span><button type="button" class="btn-sec" data-acao="copiar-colunas">Copiar nomes</button><button type="button" class="btn-sec" data-acao="csv-dic">Exportar dicionário (CSV)</button></div>' +
      '<div id="estrutura">' + htmlEstrutura(o, destaque) + '</div>';
  }

  /* ---------- amostra ---------- */
  function amostraObjetos(o) {
    return o.amostra.map(function (l) { var r = {}; o.cols.forEach(function (c, i) { r[c.nome] = c.tipo === 'BIT' && l[i] !== null ? !!l[i] : l[i]; }); return r; });
  }
  function abaAmostra(o, destaque) {
    var linha = destaque === undefined ? -1 : Number(destaque);
    var cab = '<div class="ferramentas"><div class="modo" role="group" aria-label="Formato"><button type="button" data-modo="grade" aria-pressed="' + (estado.amostraModo === 'grade') + '">Tabela</button><button type="button" data-modo="json" aria-pressed="' + (estado.amostraModo === 'json') + '">JSON</button></div>' +
      (estado.amostraModo === 'grade' ? '<label>Ir para a coluna<input type="search" id="ir-coluna" list="cols-amostra" autocomplete="off" placeholder="nome"></label><datalist id="cols-amostra">' + o.cols.map(function (c) { return '<option value="' + c.nome + '">'; }).join('') + '</datalist>' : '') +
      '<p class="nota"><b>' + o.amostra.length + ' linhas</b> · ' + o.cols.length + ' colunas</p>' +
      '<span class="espaco"></span><button type="button" class="btn-sec" data-acao="copiar-tsv">Copiar para planilha (TSV)</button><button type="button" class="btn-sec" data-acao="copiar-json">Copiar JSON</button></div><p class="origem">' + esc(o.origem) + '</p>';
    if (estado.amostraModo === 'json') return cab + '<pre tabindex="0"><code>' + esc(JSON.stringify(amostraObjetos(o), null, 2)) + '</code></pre>';
    return cab + '<div class="grade grade--amostra" tabindex="0"><table><thead><tr><th class="fixa">#</th>' + o.cols.map(function (c) {
      return '<th scope="col" data-col="' + c.nome + '"><span class="mono">' + c.nome + '</span><small>' + c.tipo + (c.pk ? ' · PK' : c.fk ? ' · FK' : '') + '</small></th>';
    }).join('') + '</tr></thead><tbody>' + o.amostra.map(function (l, n) {
      return '<tr' + (n === linha ? ' class="destaque"' : '') + '><td class="fixa n">' + (n + 1) + '</td>' + l.map(function (v, i) {
        var c = o.cols[i];
        if (v === null) return '<td class="nulo">NULL</td>';
        var classe = /^(INT|BIGINT|SMALLINT|TINYINT|DECIMAL|NUMERIC)/.test(c.tipo) ? ' class="n"' : '';
        if (c.fk) {
          var p = c.fk.lastIndexOf('.'), alvo = OBJ[c.fk.slice(0, p)], ic = alvo.cols.map(function (x) { return x.nome; }).indexOf(c.fk.slice(p + 1));
          var idx = alvo.amostra.map(function (r) { return r[ic]; }).indexOf(v);
          return '<td' + classe + '><a href="' + (idx >= 0 ? linkO(alvo.id, 'amostra', idx) : linkO(alvo.id, 'amostra')) + '" title="' + esc(alvo.id) + (idx >= 0 ? '' : ' (fora da amostra)') + '">' + esc(v) + '</a></td>';
        }
        return '<td' + classe + ' data-valor title="' + esc(v) + '">' + esc(v) + '</td>';
      }).join('') + '</tr>';
    }).join('') + '</tbody></table></div>';
  }

  /* ---------- relacionamentos ---------- */
  function card(r) { return (r.umParaUm ? '1' : 'N') + ' : ' + (r.opcional ? '0..1' : '1'); }
  function diagrama(o) {
    var prof = estado.profundidade;
    function viz(ids, lado) {
      var saida = [];
      ids.forEach(function (id) {
        var l = lado < 0 ? saidas(id).map(function (r) { return { id: r.para, de: id, rot: r.col, tipo: r.fisica ? 'fk' : 'logica' }; }).concat(OBJ[id].fontes.map(function (f) { return { id: f, de: id, rot: 'origem da view', tipo: 'view' }; }))
          : entradas(id).map(function (r) { return { id: r.de, de: id, rot: r.col, tipo: r.fisica ? 'fk' : 'logica' }; }).concat((DEPS[id] || []).map(function (v) { return { id: v, de: id, rot: 'view dependente', tipo: 'view' }; }));
        l.forEach(function (x) { if (x.id !== o.id) saida.push(x); });
      });
      return saida;
    }
    var colunas = {}, onde = {}, arestas = [];
    colunas[0] = [o.id]; onde[o.id] = 0;
    [-1, 1].forEach(function (lado) {
      var frente = [o.id];
      for (var n = 1; n <= prof; n++) {
        var prox = [];
        viz(frente, lado).forEach(function (x) {
          if (onde[x.id] === undefined) { onde[x.id] = lado * n; (colunas[lado * n] = colunas[lado * n] || []).push(x.id); prox.push(x.id); }
          if (onde[x.id] === lado * n) arestas.push({ a: lado < 0 ? x.id : x.de, b: lado < 0 ? x.de : x.id, rot: x.rot, tipo: x.tipo });
        });
        frente = prox;
      }
    });
    var niveis = Object.keys(colunas).map(Number).sort(function (a, b) { return a - b; });
    var W = 190, H = 34, PX = 270, PY = 44, pos = {};
    var alt = Math.max.apply(null, niveis.map(function (n) { return colunas[n].length; })) * PY + 12;
    var larg = (niveis.length - 1) * PX + W + 16;
    niveis.forEach(function (n, i) { colunas[n].forEach(function (id, j) { pos[id] = { x: 8 + i * PX, y: (alt - colunas[n].length * PY) / 2 + j * PY + 5 }; }); });
    var linhas = arestas.map(function (e) {
      var a = pos[e.a], b = pos[e.b], x1 = a.x + W, y1 = a.y + H / 2, x2 = b.x, y2 = b.y + H / 2, m = (x1 + x2) / 2;
      return '<path class="liga liga--' + e.tipo + '" data-a="' + e.a + '" data-b="' + e.b + '" d="M' + x1 + ' ' + y1 + 'C' + m + ' ' + y1 + ' ' + m + ' ' + y2 + ' ' + x2 + ' ' + y2 + '"><title>' + esc(curto(e.a, o.banco) + ' — ' + curto(e.b, o.banco) + ': ' + e.rot) + '</title></path>';
    }).join('');
    var caixas = Object.keys(pos).map(function (id) {
      var p = pos[id], x = OBJ[id], nome = x.nome.length > 25 ? x.nome.slice(0, 24) + '…' : x.nome;
      return '<a class="caixa' + (id === o.id ? ' caixa--atual' : '') + (x.tipo === 'VIEW' ? ' caixa--view' : '') + '" data-id="' + id + '" href="' + linkO(id, 'relacoes') + '"><title>' + esc(id) + '</title><rect x="' + p.x + '" y="' + p.y + '" width="' + W + '" height="' + H + '" rx="5"/>' +
        '<text x="' + (p.x + 9) + '" y="' + (p.y + 14) + '" class="c-n">' + esc(nome) + '</text><text x="' + (p.x + 9) + '" y="' + (p.y + 27) + '" class="c-s">' + esc(x.banco + '.' + x.schema) + '</text></a>';
    }).join('');
    return '<div class="diagrama" tabindex="0"><svg width="' + larg + '" height="' + alt + '" viewBox="0 0 ' + larg + ' ' + alt + '" role="group" aria-label="Diagrama de relacionamentos de ' + esc(o.nome) + '">' + linhas + caixas + '</svg></div>';
  }
  function tabela(cab, linhas) {
    return '<div class="grade" tabindex="0"><table><thead><tr>' + cab.map(function (c) { return '<th scope="col">' + c + '</th>'; }).join('') + '</tr></thead><tbody>' +
      linhas.map(function (l) { return '<tr>' + l.map(function (v) { return '<td>' + v + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
  }
  function abaRelacoes(o) {
    var s = saidas(o.id), e = entradas(o.id), dep = DEPS[o.id] || [];
    if (!s.length && !e.length && !o.fontes.length && !dep.length) return '<p class="vazio">Este objeto não tem chaves estrangeiras nem dependências registradas.</p>';
    var mono = function (t) { return '<span class="mono">' + esc(t) + '</span>'; };
    var html = '<div class="ferramentas"><div class="modo" role="group" aria-label="Profundidade do diagrama"><button type="button" data-prof="1" aria-pressed="' + (estado.profundidade === 1) + '">Vizinhos diretos</button><button type="button" data-prof="2" aria-pressed="' + (estado.profundidade === 2) + '">Dois níveis</button></div>' +
      '<p class="nota legenda"><i class="l-fk"></i>chave no mesmo banco <i class="l-logica"></i>referência lógica entre bancos <i class="l-view"></i>dependência de view · Referenciados e origens à esquerda. Clique em uma caixa para navegar.</p></div>' + diagrama(o);
    var pks = o.cols.filter(function (c) { return c.pk; });
    if (o.tipo === 'TABELA') html += '<h3>Chave primária</h3><p>' + (pks.length ? pks.map(function (c) { return mono(c.nome + ' ' + c.tipo); }).join(', ') : '<span class="falta">Não declarada</span>') + '</p>';
    if (s.length) html += '<h3>Chaves estrangeiras — este objeto referencia (' + s.length + ')</h3>' + tabela(['Coluna de origem', 'Objeto de destino', 'Coluna de destino', 'Cardinalidade', 'Natureza', 'Condição de junção'], s.map(function (r) {
      return [mono(r.col), linkObj(r.para, o.banco), mono(r.colPara), card(r), r.fisica ? 'Declarada' : 'Lógica', mono(OBJ[r.para].nome + '.' + r.colPara + ' = ' + o.nome + '.' + r.col)];
    }));
    if (e.length) html += '<h3>Referenciado por (' + e.length + ')</h3>' + tabela(['Objeto de origem', 'Coluna de origem', 'Coluna de destino', 'Cardinalidade', 'Natureza'], e.map(function (r) {
      return [linkObj(r.de, o.banco), mono(r.col), mono(r.colPara), card(r), r.fisica ? 'Declarada' : 'Lógica'];
    }));
    if (o.fontes.length) html += '<h3>Depende de (objetos de origem da view)</h3>' + tabela(['Objeto', 'Tipo', 'Assunto'], o.fontes.map(function (i) { return [linkObj(i, o.banco), 'Tabela', esc(OBJ[i].dominio)]; }));
    if (dep.length) html += '<h3>Views que dependem deste objeto (' + dep.length + ')</h3>' + tabela(['View (destino)', 'Assunto'], dep.map(function (i) { return [linkObj(i, o.banco), esc(OBJ[i].dominio)]; }));
    return html;
  }

  /* ---------- SQL ---------- */
  var PALAVRAS = /\b(SELECT|TOP|FROM|WHERE|INNER JOIN|LEFT JOIN|ON|AS|AND|GROUP BY|ORDER BY|COUNT_BIG|COUNT|SUM|AVG|MIN|MAX|CAST|ROUND|DISTINCT|DESC|CREATE|TABLE|VIEW|PRIMARY KEY|FOREIGN KEY|REFERENCES|CONSTRAINT|NOT NULL|NULL|USE|GO)\b/g;
  function realcar(sql) {
    return esc(sql).split('\n').map(function (l) {
      if (l.indexOf('--') === 0) return '<i>' + l + '</i>';
      return l.split(/(N?&#039;.*?&#039;)/).map(function (p, i) { return i % 2 ? '<em>' + p + '</em>' : p.replace(PALAVRAS, '<b>$1</b>'); }).join('');
    }).join('\n');
  }
  function ddl(o) {
    var p = o.schema + '.' + o.nome;
    if (o.tipo === 'VIEW') return 'USE ' + o.banco + ';\nGO\nCREATE VIEW ' + p + '\nAS\n' + o.definicao + ';';
    var larg = Math.max.apply(null, o.cols.map(function (c) { return c.nome.length; }));
    var linhas = o.cols.map(function (c) { return '    ' + (c.nome + new Array(larg + 1).join(' ')).slice(0, larg) + '  ' + c.tipo + (c.nulo ? ' NULL' : ' NOT NULL'); });
    var pk = o.cols.filter(function (c) { return c.pk; }).map(function (c) { return c.nome; });
    if (pk.length) linhas.push('    CONSTRAINT PK_' + o.nome + ' PRIMARY KEY (' + pk.join(', ') + ')');
    var logicas = [];
    saidas(o.id).forEach(function (r) {
      var d = OBJ[r.para];
      if (r.fisica) linhas.push('    CONSTRAINT FK_' + o.nome + '_' + r.col + ' FOREIGN KEY (' + r.col + ')\n        REFERENCES ' + d.schema + '.' + d.nome + ' (' + r.colPara + ')');
      else logicas.push('-- Referência lógica: ' + r.col + ' -> ' + r.para + '.' + r.colPara);
    });
    return 'USE ' + o.banco + ';\nGO\n' + (logicas.length ? logicas.join('\n') + '\n' : '') + 'CREATE TABLE ' + p + ' (\n' + linhas.join(',\n') + '\n);';
  }
  function abaSql(o) {
    var lista = o.consultas.concat([[o.tipo === 'VIEW' ? 'Definição da view' : 'Script CREATE TABLE', ddl(o)]]);
    return '<p class="nota">Scripts T-SQL para copiar. Este catálogo não executa consultas nem se conecta a um servidor.</p>' +
      '<div class="sql-indice">' + lista.map(function (q, i) { return '<button type="button" class="alvo" data-ir-sql="' + i + '">' + esc(q[0]) + '</button>'; }).join('') + '</div>' +
      lista.map(function (q, i) {
        return '<section class="sql" id="sql-' + i + '"><header><h3>' + esc(q[0]) + '</h3><button type="button" class="btn-mini" data-acao="copiar-sql">Copiar</button></header><pre tabindex="0"><code>' + realcar(q[1]) + '</code></pre></section>';
      }).join('');
  }

  /* =============== roteamento =============== */
  function interpretar() {
    var h = location.hash.replace(/^#\/?/, '');
    var p = h.split('/').map(function (x) { try { return decodeURIComponent(x); } catch (e) { return x; } });
    return { tela: p[0] || 'catalogo', partes: p.slice(1) };
  }
  function desenhar(navegando) {
    var anterior = objetoAtual;
    rota = interpretar(); objetoAtual = null;
    var html, titulo = 'Catálogo';
    if (rota.tela === 'o' && OBJ[rota.partes[0]]) {
      var o = OBJ[rota.partes[0]], aba = ABAS.some(function (a) { return a[0] === rota.partes[1]; }) ? rota.partes[1] : 'amostra', arg = rota.partes[2];
      objetoAtual = o;
      if (!anterior || anterior.id !== o.id) estado.est = { busca: '', tipo: '', mostrar: '', campo: 'pos', dir: 1 };
      else if (aba === 'estrutura' && arg !== undefined) { estado.est.busca = ''; estado.est.tipo = ''; estado.est.mostrar = ''; }
      estado.escopo = null;
      if (navegando) {
        estado.abertos['b:' + o.banco] = estado.abertos['s:' + o.banco + '.' + o.schema] = true;
        estado.abertos['d:' + o.dominio] = estado.abertos['db:' + o.dominio + ':' + o.banco] = true;
      }
      html = telaObjeto(o, aba, arg); titulo = o.nome;
    } else if (rota.tela === 'busca') {
      var q = rota.partes.join('/');
      if (document.activeElement !== campoBusca) campoBusca.value = q;
      html = telaBusca(q); titulo = 'Pesquisa: ' + q;
    } else if (rota.tela === 'glossario') {
      estado.escopo = null; html = telaGlossario(rota.partes[0]); titulo = 'Glossário';
    } else {
      estado.escopo = null;
      if (rota.tela === 'dominio') estado.escopo = 'dom:' + rota.partes[0];
      else if (rota.partes[0] && C.bancos[rota.partes[0]]) {
        estado.escopo = rota.partes[0] + (rota.partes[1] ? '.' + rota.partes[1] : '');
        estado.abertos['b:' + rota.partes[0]] = true;
        if (rota.partes[1]) estado.abertos['s:' + estado.escopo] = true;
        if (navegando) {   // abrir um banco ou schema descarta filtro de outro local
          var f = estado.filtros;
          if (f.banco && f.banco !== rota.partes[0]) f.banco = '';
          if (f.schema && (f.schema + '.').indexOf(estado.escopo + '.') !== 0) f.schema = '';
        }
      }
      html = telaCatalogo(); titulo = estado.escopo ? estado.escopo.replace('dom:', '') : 'Todos os objetos';
      if (rota.tela === 'o') html = '<p class="vazio">Objeto não encontrado: ' + esc(rota.partes[0]) + '</p>' + html;
    }
    if (rota.tela !== 'busca') campoBusca.value = '';
    main.innerHTML = html;
    centralizarDiagrama();
    document.title = titulo + ' · Catálogo de Dados SQL Server · InovaPro (fictícia)';
    desenharArvore();
    if (navegando) {
      fecharMenu();
      var destaque = main.querySelector('tr.destaque');
      if (rota.tela !== 'busca') main.scrollTop = 0;
      if (destaque) destaque.scrollIntoView({ block: 'center', inline: 'nearest' });
    }
    if (objetoAtual && (!anterior || anterior.id !== objetoAtual.id)) revelarAtual();
  }
  function centralizarDiagrama() {   // o objeto atual sempre visível, mesmo em tabelas muito referenciadas
    var caixa = main.querySelector('.caixa--atual rect'), area = main.querySelector('.diagrama');
    if (!caixa || !area) return;
    area.scrollTop = Number(caixa.getAttribute('y')) - area.clientHeight / 2 + 20;
    area.scrollLeft = Number(caixa.getAttribute('x')) - area.clientWidth / 2 + 95;
  }
  function redesenhar() {
    var topo = main.scrollTop, ativo = document.activeElement, chave = null, pos = null;
    if (ativo && main.contains(ativo)) {
      ['data-filtro', 'data-acao', 'data-modo', 'data-prof', 'data-ordenar'].some(function (a) {
        if (ativo.hasAttribute(a)) { chave = '[' + a + '="' + ativo.getAttribute(a) + '"]'; return true; } return false;
      });
      if (ativo.type === 'search') pos = ativo.selectionStart;
    }
    desenhar(false);
    main.scrollTop = topo;
    var el = chave && main.querySelector(chave);
    if (el) { el.focus({ preventScroll: true }); if (pos !== null && el.setSelectionRange) el.setSelectionRange(pos, pos); }
  }

  /* =============== eventos =============== */
  function fecharMenu() { document.body.classList.remove('menu-aberto'); document.getElementById('menu-btn').setAttribute('aria-expanded', 'false'); }
  document.getElementById('menu-btn').addEventListener('click', function () {
    var aberto = document.body.classList.toggle('menu-aberto'); this.setAttribute('aria-expanded', String(aberto));
  });

  var espera;
  function irBusca(q) {
    var destino = q.trim() ? '#/busca/' + encodeURIComponent(q) : '#/catalogo';
    estado.maxColunas = 100;
    if (rota.tela === 'busca') { history.replaceState(null, '', destino); desenhar(false); main.scrollTop = 0; }
    else if (q.trim()) location.hash = destino;
  }
  campoBusca.addEventListener('input', function () { clearTimeout(espera); espera = setTimeout(function () { irBusca(campoBusca.value); }, 160); });
  document.getElementById('form-busca').addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(espera); irBusca(campoBusca.value); });

  function mudarFiltro(k, v) {
    estado.filtros[k] = v;
    if (k === 'banco') estado.filtros.schema = '';
  }
  function aposFiltrar(k, v) {
    var esc0 = estado.escopo;
    var outroLocal = v && rota.tela === 'catalogo' && esc0 && ((k === 'banco' && esc0.split('.')[0] !== v) || (k === 'schema' && (v + '.').indexOf(esc0 + '.') !== 0));
    if (rota.tela === 'o' || outroLocal) { history.pushState(null, '', '#/catalogo'); redesenhar(); main.scrollTop = 0; }
    else redesenhar();
  }
  main.addEventListener('change', function (e) {
    var k = e.target.getAttribute('data-filtro');
    if (k) { if (k !== 'coluna') { mudarFiltro(k, e.target.value); aposFiltrar(k, e.target.value); } return; }
    var c = e.target.getAttribute('data-est');
    if (c && c !== 'busca') { estado.est[c] = e.target.value; document.getElementById('estrutura').innerHTML = htmlEstrutura(objetoAtual); }
  });
  var esperaCol;
  main.addEventListener('input', function (e) {
    if (e.target.getAttribute('data-est') === 'busca') { estado.est.busca = e.target.value; document.getElementById('estrutura').innerHTML = htmlEstrutura(objetoAtual); }
    if (e.target.getAttribute('data-filtro') === 'coluna') {
      var v = e.target.value; clearTimeout(esperaCol);
      esperaCol = setTimeout(function () { mudarFiltro('coluna', v); aposFiltrar('coluna', v); }, 250);
    }
    if (e.target.id === 'ir-coluna') {
      var q = norm(e.target.value), grade = main.querySelector('.grade--amostra');
      grade.querySelectorAll('.alvo-col').forEach(function (x) { x.classList.remove('alvo-col'); });
      if (!q) return;
      var th = Array.prototype.filter.call(grade.querySelectorAll('th[data-col]'), function (x) { return norm(x.getAttribute('data-col')).indexOf(q) >= 0; });
      var exata = th.filter(function (x) { return norm(x.getAttribute('data-col')) === q; })[0] || th[0];
      if (!exata) return;
      var i = exata.cellIndex;
      grade.querySelectorAll('tr').forEach(function (tr) { tr.cells[i].classList.add('alvo-col'); });
      grade.scrollLeft = exata.offsetLeft - 80;
    }
  });

  function clique(e) {
    var el = e.target.closest('button, [data-valor]');
    if (!el) return;
    var d = el.dataset, o = objetoAtual;
    if (d.abrir) {
      estado.abertos[d.abrir] = !estado.abertos[d.abrir]; desenharArvore();
      var b = lateral.querySelector('[data-abrir="' + d.abrir + '"]'); if (b) b.focus({ preventScroll: true });
    } else if (d.arvore) { estado.arvore = d.arvore; desenharArvore(); lateral.querySelector('[data-arvore="' + d.arvore + '"]').focus(); }
    else if (d.limpar) {
      if (d.limpar === '*') estado.filtros = Object.assign({}, FILTROS_VAZIOS); else mudarFiltro(d.limpar, '');
      redesenhar();
    } else if (d.ordenar) {
      estado.ordem = { campo: d.ordenar, dir: estado.ordem.campo === d.ordenar ? -estado.ordem.dir : 1 }; redesenhar();
    } else if (d.ordcol) {
      estado.est.dir = estado.est.campo === d.ordcol ? -estado.est.dir : 1; estado.est.campo = d.ordcol;
      document.getElementById('estrutura').innerHTML = htmlEstrutura(o);
    } else if (d.modo) { estado.amostraModo = d.modo; redesenhar(); }
    else if (d.prof) { estado.profundidade = Number(d.prof); redesenhar(); }
    else if (d.irSql !== undefined) { document.getElementById('sql-' + d.irSql).scrollIntoView({ block: 'start', behavior: 'smooth' }); }
    else if (el.hasAttribute('data-valor')) copiar(el.textContent, 'Valor');
    else if (d.acao === 'filtros') { estado.filtrosAbertos = !estado.filtrosAbertos; redesenhar(); }
    else if (d.acao === 'recolher') { estado.abertos = {}; desenharArvore(); }
    else if (d.acao === 'mais') { estado.maxColunas += 200; redesenhar(); }
    else if (d.acao === 'copiar-nome') copiar(o.id, 'Nome completo');
    else if (d.acao === 'copiar-sql') copiar(el.closest('.sql').querySelector('code').textContent, 'SQL');
    else if (d.acao === 'copiar-colunas') copiar(colunasVisiveis(o).map(function (c) { return c.nome; }).join(',\n'), 'Lista de colunas');
    else if (d.acao === 'copiar-json') copiar(JSON.stringify(amostraObjetos(o), null, 2), 'JSON');
    else if (d.acao === 'copiar-tsv') copiar([o.cols.map(function (c) { return c.nome; })].concat(o.amostra).map(function (l) {
      return l.map(function (v) { return v === null ? 'NULL' : String(v).replace(/[\t\r\n]+/g, ' '); }).join('\t');
    }).join('\n'), 'Amostra');
    else if (d.acao === 'csv-dic') baixarCsv('dicionario_' + o.id + '.csv', [['posicao', 'coluna', 'tipo', 'aceita_nulo', 'chave_primaria', 'referencia', 'classificacao', 'descricao']].concat(o.cols.map(function (c) {
      return [c.pos, c.nome, c.tipo, c.nulo ? 'Sim' : 'Não', c.pk ? 'Sim' : 'Não', c.fk, c.classe, c.desc];
    })));
    else if (d.acao === 'csv-lista') baixarCsv('objetos_catalogo.csv', [['banco', 'schema', 'objeto', 'tipo', 'dominio', 'colunas', 'linhas_estimadas', 'atualizado', 'classificacao', 'documentacao']].concat(listaEscopo().map(function (x) {
      return [x.banco, x.schema, x.nome, x.tipo, x.dominio, x.cols.length, x.linhas, x.atualizado, x.classe, x.doc];
    })));
  }
  main.addEventListener('click', clique);
  lateral.addEventListener('click', function (e) {
    clique(e);
    var a = e.target.closest('a[data-no]');   // clicar no nome abre; clicar de novo recolhe
    if (!a) return;
    var k = a.dataset.no, abrir = !estado.abertos[k];
    estado.abertos[k] = abrir;
    if (!abrir) e.preventDefault();
    if (!abrir || a.getAttribute('href') === location.hash) {
      desenharArvore();
      var novo = lateral.querySelector('a[data-no="' + k + '"]'); if (novo) novo.focus({ preventScroll: true });
    }
  });

  /* destaque das ligações ao passar sobre uma caixa do diagrama */
  function realce(e) {
    var caixa = e.target.closest && e.target.closest('.caixa');
    main.querySelectorAll('.liga--on').forEach(function (x) { x.classList.remove('liga--on'); });
    if (!caixa) return;
    var id = caixa.getAttribute('data-id');
    main.querySelectorAll('.liga[data-a="' + id + '"], .liga[data-b="' + id + '"]').forEach(function (x) { x.classList.add('liga--on'); });
  }
  main.addEventListener('mouseover', realce);
  main.addEventListener('focusin', realce);

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      fecharMenu();
      if (document.activeElement === campoBusca && rota.tela === 'busca') { campoBusca.value = ''; location.hash = '#/catalogo'; }
    }
    if (e.key === '/' && !/^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement.tagName)) { e.preventDefault(); campoBusca.focus(); campoBusca.select(); }
  });
  document.querySelector('.skip').addEventListener('click', function (e) { e.preventDefault(); main.focus(); });
  window.addEventListener('hashchange', function () { desenhar(true); });
  desenhar(false);
})();
