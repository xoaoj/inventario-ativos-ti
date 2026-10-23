"use strict";

// S3_16: dados simulados em memória (arrays e objetos JS). A S3_17 troca esta fonte pela API.
const ATIVOS_SIMULADOS = [
  {
    id: 1, tipo: "SERVIDOR", nome: "srv-web01", responsavel: "Ana", setor: "Datacenter",
    endereco_ip: "10.0.0.10",
    vulnerabilidades: [
      { id: 1, descricao: "OpenSSL desatualizado", severidade: "critica", status: "aberta" },
      { id: 2, descricao: "SSH com login de root", severidade: "alta", status: "aberta" },
    ],
  },
  {
    id: 2, tipo: "ROTEADOR", nome: "rt-borda", responsavel: "Bruno", setor: "Rede",
    versao_firmware: "1.2.0",
    vulnerabilidades: [
      { id: 3, descricao: "Senha padrão de fábrica", severidade: "alta", status: "aberta" },
    ],
  },
  {
    id: 3, tipo: "NOTEBOOK", nome: "nb-financeiro", responsavel: "Carla", setor: "Financeiro",
    sistema_operacional: "Windows 11",
    vulnerabilidades: [
      { id: 4, descricao: "Disco sem criptografia", severidade: "media", status: "corrigida" },
    ],
  },
  {
    id: 4, tipo: "BANCO_DE_DADOS", nome: "db-clientes", responsavel: "Ana", setor: "Datacenter",
    vulnerabilidades: [],
  },
];

const ROTULOS_TIPO = {
  NOTEBOOK: "Notebook",
  SERVIDOR: "Servidor",
  ROTEADOR: "Roteador",
  SOFTWARE_LICENCIADO: "Software licenciado",
  APLICACAO_WEB: "Aplicação web",
  BANCO_DE_DADOS: "Banco de dados",
};

// campo específico de cada subclasse no backend -> rótulo exibido
const CAMPO_EXTRA = {
  NOTEBOOK: { campo: "sistema_operacional", rotulo: "Sistema operacional" },
  SERVIDOR: { campo: "endereco_ip", rotulo: "Endereço IP" },
  ROTEADOR: { campo: "versao_firmware", rotulo: "Firmware" },
};

const estado = { ativos: [] };

const elementos = {
  resumo: document.getElementById("resumo"),
  mensagem: document.getElementById("mensagem"),
  grade: document.getElementById("grade-ativos"),
  modelo: document.getElementById("modelo-cartao"),
  formAtivo: document.getElementById("form-ativo"),
  rotuloExtra: document.getElementById("rotulo-extra"),
  textoExtra: document.getElementById("texto-extra"),
  filtroTipo: document.getElementById("filtro-tipo"),
  filtroTexto: document.getElementById("filtro-texto"),
  botaoRecarregar: document.getElementById("botao-recarregar"),
};

// ------------------------------------------------------------------ tela

function mostrarMensagem(texto, ehErro = false) {
  elementos.mensagem.textContent = texto;
  elementos.mensagem.classList.toggle("erro", ehErro);
  elementos.mensagem.hidden = !texto;
}

/** Ativos que passam nos filtros de tipo e de texto (arrays: filter). */
function ativosFiltrados() {
  const tipo = elementos.filtroTipo.value;
  const texto = elementos.filtroTexto.value.trim().toLowerCase();
  return estado.ativos.filter((ativo) => {
    const tipoConfere = !tipo || ativo.tipo === tipo;
    const textoConfere =
      !texto ||
      ativo.nome.toLowerCase().includes(texto) ||
      ativo.responsavel.toLowerCase().includes(texto);
    return tipoConfere && textoConfere;
  });
}

function adicionarDado(lista, termo, valor) {
  const dt = document.createElement("dt");
  const dd = document.createElement("dd");
  dt.textContent = termo;
  dd.textContent = valor || "—";
  lista.append(dt, dd);
}

/** Monta o cartão de um ativo. Usa textContent (nunca innerHTML) para não executar HTML vindo dos dados. */
function criarCartao(ativo) {
  const cartao = elementos.modelo.content.firstElementChild.cloneNode(true);
  cartao.querySelector(".cartao-nome").textContent = `#${ativo.id} ${ativo.nome}`;
  cartao.querySelector(".etiqueta-tipo").textContent = ROTULOS_TIPO[ativo.tipo];

  const dados = cartao.querySelector(".cartao-dados");
  adicionarDado(dados, "Responsável", ativo.responsavel);
  adicionarDado(dados, "Setor", ativo.setor);
  const extra = CAMPO_EXTRA[ativo.tipo];
  if (extra) {
    adicionarDado(dados, extra.rotulo, ativo[extra.campo]);
  }

  const lista = cartao.querySelector(".vulnerabilidades");
  const itens = ativo.vulnerabilidades.map((vuln) => {
    const item = document.createElement("li");
    item.className = `sev-${vuln.severidade}`;
    item.textContent = `${vuln.descricao} — ${vuln.severidade} (${vuln.status})`;
    return item;
  });
  lista.append(...itens);

  cartao.querySelector(".botao-excluir").addEventListener("click", () => excluirAtivo(ativo));
  return cartao;
}

function renderizar() {
  const visiveis = ativosFiltrados();
  elementos.grade.replaceChildren(...visiveis.map(criarCartao));

  const abertas = estado.ativos
    .flatMap((ativo) => ativo.vulnerabilidades)
    .filter((vuln) => vuln.status === "aberta").length;
  elementos.resumo.textContent =
    `${estado.ativos.length} ativo(s), ${abertas} vulnerabilidade(s) aberta(s)` +
    ` — exibindo ${visiveis.length}`;
  if (estado.ativos.length === 0) {
    mostrarMensagem("Nenhum ativo cadastrado ainda.");
  }
}

function atualizarCampoExtra() {
  const extra = CAMPO_EXTRA[elementos.formAtivo.tipo.value];
  elementos.rotuloExtra.hidden = !extra;
  if (extra) {
    elementos.textoExtra.textContent = extra.rotulo;
  }
}

// ------------------------------------------------------------------ ações (em memória)

function carregarAtivos() {
  estado.ativos = ATIVOS_SIMULADOS.map((ativo) => ({ ...ativo })); // cópia: "recarregar" desfaz
  mostrarMensagem("");
  renderizar();
}

function dadosDoFormulario(form) {
  const valores = Object.fromEntries(new FormData(form));
  const { extra, ...ativo } = valores;
  ativo.id = Number(ativo.id);
  const campoExtra = CAMPO_EXTRA[ativo.tipo];
  if (campoExtra) {
    ativo[campoExtra.campo] = extra;
  }
  return { ...ativo, vulnerabilidades: [] };
}

function cadastrarAtivo(evento) {
  evento.preventDefault();
  const form = evento.currentTarget;
  const ativo = dadosDoFormulario(form);
  if (!ativo.id || !ativo.nome || estado.ativos.some((outro) => outro.id === ativo.id)) {
    mostrarMensagem("Informe um id novo e o nome do ativo.", true);
    return;
  }
  estado.ativos.push(ativo);
  form.reset();
  atualizarCampoExtra();
  mostrarMensagem(`Ativo "${ativo.nome}" cadastrado.`);
  renderizar();
}

function excluirAtivo(ativo) {
  estado.ativos = estado.ativos.filter((outro) => outro.id !== ativo.id);
  mostrarMensagem(`Ativo "${ativo.nome}" excluído.`);
  renderizar();
}

// ------------------------------------------------------------------ início

elementos.formAtivo.addEventListener("submit", cadastrarAtivo);
elementos.formAtivo.tipo.addEventListener("change", atualizarCampoExtra);
elementos.filtroTipo.addEventListener("change", renderizar);
elementos.filtroTexto.addEventListener("input", renderizar);
elementos.botaoRecarregar.addEventListener("click", carregarAtivos);

atualizarCampoExtra();
carregarAtivos();
