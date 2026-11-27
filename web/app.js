"use strict";

// A página é servida pela própria API (/app), então os caminhos da API são relativos à mesma
// origem e não há problema de CORS.
const TEMPO_LIMITE_MS = 5000;
const TENTATIVAS_AO_CARREGAR = 3;
const ESPERA_ENTRE_TENTATIVAS_MS = 800;
const URL_CVE_PUBLICA = "https://cve.circl.lu/api/cve/";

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
  formCve: document.getElementById("form-cve"),
  resultadoCve: document.getElementById("resultado-cve"),
};

// ------------------------------------------------------------------ comunicação

/** Promise criada à mão: resolve depois de `ms` milissegundos. */
function esperar(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

class ErroHttp extends Error {
  constructor(status, mensagem) {
    super(mensagem);
    this.status = status;
  }
}

/** Extrai a mensagem de erro do corpo devolvido pela API (FastAPI usa `detail`). */
async function mensagemDeErro(resposta) {
  try {
    const { detail } = await resposta.json();
    if (Array.isArray(detail)) {
      return detail.map((erro) => `${erro.loc.at(-1)}: ${erro.msg}`).join("; ");
    }
    return detail || resposta.statusText;
  } catch {
    return `${resposta.status} ${resposta.statusText}`;
  }
}

/**
 * fetch com tempo limite (AbortController) e erros traduzidos para mensagens legíveis.
 * Devolve o JSON da resposta, ou null quando a API responde 204 (sem corpo).
 */
async function requisitar(url, { metodo = "GET", corpo } = {}) {
  const controle = new AbortController();
  const temporizador = setTimeout(() => controle.abort(), TEMPO_LIMITE_MS);
  const opcoes = { method: metodo, signal: controle.signal };
  if (corpo !== undefined) {
    opcoes.headers = { "Content-Type": "application/json" };
    opcoes.body = JSON.stringify(corpo);
  }
  try {
    const resposta = await fetch(url, opcoes);
    if (!resposta.ok) {
      throw new ErroHttp(resposta.status, await mensagemDeErro(resposta));
    }
    return resposta.status === 204 ? null : await resposta.json();
  } catch (erro) {
    if (erro.name === "AbortError") {
      throw new Error("O servidor demorou demais para responder.");
    }
    if (erro instanceof TypeError) {
      throw new Error("Sem conexão com o servidor. Ele está rodando?");
    }
    throw erro;
  } finally {
    clearTimeout(temporizador);
  }
}

/** Repete a operação em falha de rede (ex.: API ainda subindo); erros HTTP não são repetidos. */
async function comNovasTentativas(operacao) {
  for (let tentativa = 1; ; tentativa += 1) {
    try {
      return await operacao();
    } catch (erro) {
      const ultimaTentativa = tentativa === TENTATIVAS_AO_CARREGAR;
      if (erro instanceof ErroHttp || ultimaTentativa) {
        throw erro;
      }
      await esperar(ESPERA_ENTRE_TENTATIVAS_MS * tentativa);
    }
  }
}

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

// ------------------------------------------------------------------ ações

async function carregarAtivos() {
  mostrarMensagem("Carregando ativos…");
  try {
    estado.ativos = await comNovasTentativas(() => requisitar("/ativos"));
    mostrarMensagem("");
    renderizar();
  } catch (erro) {
    elementos.resumo.textContent = "Não foi possível carregar os ativos.";
    mostrarMensagem(erro.message, true);
  }
}

function dadosDoFormulario(form) {
  const valores = Object.fromEntries(new FormData(form));
  const { extra, ...ativo } = valores;
  ativo.id = Number(ativo.id);
  const campoExtra = CAMPO_EXTRA[ativo.tipo];
  if (campoExtra) {
    ativo[campoExtra.campo] = extra;
  }
  return ativo;
}

async function cadastrarAtivo(evento) {
  evento.preventDefault();
  const form = evento.currentTarget;
  try {
    const criado = await requisitar("/ativos", { metodo: "POST", corpo: dadosDoFormulario(form) });
    estado.ativos.push(criado);
    form.reset();
    atualizarCampoExtra();
    mostrarMensagem(`Ativo "${criado.nome}" cadastrado.`);
    renderizar();
  } catch (erro) {
    const prefixo = erro.status === 409 ? "Já cadastrado: " : "Erro ao cadastrar: ";
    mostrarMensagem(prefixo + erro.message, true);
  }
}

async function excluirAtivo(ativo) {
  const qtd = ativo.vulnerabilidades.length;
  if (!window.confirm(`Excluir "${ativo.nome}" e suas ${qtd} vulnerabilidade(s)?`)) {
    return;
  }
  try {
    await requisitar(`/ativos/${ativo.id}`, { metodo: "DELETE" });
    estado.ativos = estado.ativos.filter((outro) => outro.id !== ativo.id);
    mostrarMensagem(`Ativo "${ativo.nome}" excluído.`);
    renderizar();
  } catch (erro) {
    mostrarMensagem(`Erro ao excluir: ${erro.message}`, true);
  }
}

/** Exercício 3 do S3_17: consome uma API pública (CIRCL CVE Search, sem chave). */
async function consultarCve(evento) {
  evento.preventDefault();
  const id = evento.currentTarget.cve.value.trim().toUpperCase();
  elementos.resultadoCve.textContent = "Consultando…";
  try {
    const registro = await requisitar(URL_CVE_PUBLICA + encodeURIComponent(id));
    const descricoes = registro?.containers?.cna?.descriptions ?? [];
    const emIngles = descricoes.find((d) => d.lang.startsWith("en")) ?? descricoes[0];
    elementos.resultadoCve.textContent = emIngles
      ? `${id}: ${emIngles.value}`
      : `${id} não encontrada.`;
  } catch (erro) {
    elementos.resultadoCve.textContent =
      erro.status === 404 ? `${id} não encontrada.` : `Falha na consulta: ${erro.message}`;
  }
}

// ------------------------------------------------------------------ início

elementos.formAtivo.addEventListener("submit", cadastrarAtivo);
elementos.formAtivo.tipo.addEventListener("change", atualizarCampoExtra);
elementos.filtroTipo.addEventListener("change", renderizar);
elementos.filtroTexto.addEventListener("input", renderizar);
elementos.botaoRecarregar.addEventListener("click", carregarAtivos);
elementos.formCve.addEventListener("submit", consultarCve);

atualizarCampoExtra();
carregarAtivos();
