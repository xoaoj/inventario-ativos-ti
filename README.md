# Inventário de Ativos de TI e Vulnerabilidades

Sistema em Python para cadastrar equipamentos de TI e suas vulnerabilidades e estimar o risco de
cada equipamento, com persistência em JSON, menu de terminal e API REST em container Docker.
Trabalho individual da disciplina de Cibersegurança (UFU, 2026/2 — Trabalho 02, Sprints 3 a 5).

## Trabalho 02 — requisitos e onde estão

| Nº | Requisito (peso) | Onde |
|---|---|---|
| 1 | Cada equipamento é um objeto de uma classe (20%) | `modelos.py`: classe abstrata `Ativo` e as subclasses `Notebook`, `Servidor`, `Roteador`, `AtivoGenerico` |
| 2 | Persistência em JSON, um array de objetos (20%) | `persistencia.py` → `dados/inventario.json`; vulnerabilidades e dependências aninhadas em cada equipamento |
| 3 | Execução em container, 24 h num servidor (45%) | `Dockerfile`, `compose.yaml` (volume, reinício automático, healthcheck em `/saude`) |
| 4 | Risco próprio e efetivo pelo modelo linear, verificando a invertibilidade (15%) | `risco/analise.py`; menu 10 e 11; `GET /riscos` e `PUT /ativos/{id}/dependencias/{origem}` |

**Modelo de risco.** M (incidência equipamento × vulnerabilidade), v (nota CVSS pela severidade),
b = Mv (risco próprio), A (dependências, A_ij = fração do risco de j transmitida a i, A_ii = 0) e
x = b + Ax ⇔ (I − A)x = b (risco efetivo). Antes de resolver, a aplicação calcula det(I − A),
compara com zero usando tolerância e confere o número de condição; se I − A não for invertível,
avisa o usuário e não mostra o risco efetivo. O cadastro só aceita frações em [0, 1) com soma
por linha menor que 1, o que torna I − A estritamente diagonal dominante. Validação à mão do
cenário de 3 equipamentos: `docs/modelo-risco.md`; teste automático:
`tests/test_risco_integrado.py`.

## Executar em container (requisito 3)

```bash
git clone https://github.com/xoaoj/inventario-ativos-ti.git
cd inventario-ativos-ti
docker compose up -d --build      # API em http://<servidor>:8000 (docs em /docs)
docker compose ps                 # deve mostrar "(healthy)"
docker compose logs -f            # acompanhar o funcionamento
docker compose exec inventario python inventario.py   # menu, sobre o mesmo JSON
```

O menu interativo termina sem um terminal ligado, então o processo contínuo do container é a API
(`uvicorn`, escutando em `0.0.0.0:8000`), que usa o mesmo domínio e o mesmo JSON do menu. O
volume `dados` mantém o JSON entre `down`/`up` e rebuilds; `restart: unless-stopped` religa o
container se o processo cair ou o servidor reiniciar. Evidência: `docs/evidencias/t2-docker.txt`.

**No servidor da disciplina** (`10.0.99.150`, acesso pela rede da UFU):

```bash
ssh <matricula>@10.0.99.150
git clone https://github.com/xoaoj/inventario-ativos-ti.git && cd inventario-ativos-ti
docker compose up -d --build
docker compose ps && curl http://127.0.0.1:8000/saude
```

## Executar sem container

Pré-requisito: Python 3.10+.

```bash
pip install -r requirements.txt          # numpy (modelo de risco), fastapi, uvicorn
python inventario.py                     # menu
uvicorn api.app:app --reload             # API
```

As ferramentas de desenvolvimento (testes e linters) estão em `requirements-dev.txt`.

Ao rodar, o programa cria a pasta `dados/` (ignorada pelo git) com `dados/inventario.json`: uma
lista de ativos, cada um com o campo `tipo` (qual classe recriar) e suas vulnerabilidades
aninhadas. O arquivo é regravado depois de cada ação bem-sucedida no menu e recarregado na próxima
execução. Uma base CSV da Sprint 2 (`dados/ativos.txt` e `dados/vulnerabilidades.txt`) é migrada
automaticamente na primeira execução.

## Menu

```
1 - cadastrar            cadastra um ativo (com opção de já cadastrar vulnerabilidades iniciais)
2 - consultar             busca por id ou nome/hostname
3 - atualizar             responsável, setor, tipo, descrição e o campo específico do tipo
4 - excluir                remove o ativo e suas vulnerabilidades
5 - cadastrar vulnerabilidade   adiciona vulnerabilidade a um ativo já existente
6 - ver vulnerabilidades   lista as vulnerabilidades de um ativo
7 - listar todos           exibe todos os ativos (polimorfismo) e o total por classe
8 - relatórios             filtra por tipo, ordena (algoritmos próprios) e busca binária por id
9 - fila de tratamento     atende as vulnerabilidades abertas em ordem FIFO
10 - riscos                risco próprio e efetivo de cada equipamento (verifica invertibilidade)
11 - dependência           quanto do risco de um equipamento passa para outro (em %)
0 - sair
```

## Estrutura do código

| Arquivo | Responsabilidade |
|---|---|
| `modelos.py` | Enums (`TipoAtivo`, `Severidade`, `StatusVulnerabilidade`), classe abstrata `Ativo` com as subclasses `Notebook`, `Servidor`, `Roteador`, `AtivoGenerico` (ver `docs/orientacao-objetos.md`), `Vulnerabilidade` e a classe `Inventario` (armazenamento em memória + índices). |
| `entrada.py` | Funções de leitura de input com validação (`ler_int`, `ler_nao_vazio`, `ler_tipo_ativo`, `ler_vulnerabilidade`, etc.). Concentra toda a interação com o terminal que envolve validação/retry. |
| `acoes_ativo.py` | Casos de uso de ativo: cadastrar, consultar, atualizar, excluir, e a busca interativa reutilizada pelos outros módulos. |
| `acoes_vulnerabilidade.py` | Casos de uso de vulnerabilidade: cadastrar avulsa, listar. |
| `persistencia.py` | Leitura/escrita de `dados/inventario.json` (migra a base CSV antiga automaticamente). |
| `risco/analise.py`, `acoes_risco.py` | Requisito 4: monta M, v e A dos dados salvos, verifica I − A e calcula o risco próprio e o efetivo (menu 10 e 11). |
| `api/` | API REST (FastAPI) sobre o mesmo domínio e o mesmo JSON; é o processo que roda no container. `api/registro.py` (S4_18) registra cada requisição com status e tempo em `docker compose logs`. |
| `risco/grafo.py` | S4_10: as dependências viram um grafo; DFS acha dependência circular (mostrada no menu 10 e em `/riscos`) e BFS lista quem herda o risco de um equipamento (menu 11 e `GET /ativos/{id}/afetados`). |
| `inventario.py` | Ponto de entrada: monta o menu, despacha para as ações e trata erros de domínio (`ValueError`, `KeyError`) sem derrubar o programa. |

## Sprint 3

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest --cov=.            # testes + cobertura
uvicorn api.app:app --reload        # API REST em /docs e interface web em /app
```

| Card | Onde | Documentação |
|---|---|---|
| S3_01 Orientação a objetos | `modelos.py`, `persistencia.py`, `exemplos/demo_poo.py` | `docs/orientacao-objetos.md` |
| S3_02 Recursão e funções de alta ordem | `algoritmos/recursao.py`, `relatorios.py` | `docs/complexidade.md` |
| S3_03 Filas e listas encadeadas | `estruturas/` | `docs/complexidade.md` |
| S3_04 Complexidade | `exemplos/benchmark.py` | `docs/complexidade.md` |
| S3_05 Busca e ordenação | `algoritmos/ordenacao.py`, `algoritmos/busca.py` | `docs/complexidade.md` |
| S3_06 Qualidade | `pyproject.toml`, `.flake8` | `docs/qualidade.md` |
| S3_07 Testes | `tests/` | `docs/testes.md` |
| S3_08 CI | `.github/workflows/ci.yml` | `docs/fluxo-git.md` |
| S3_09–S3_12 Modelo de risco (NumPy) | `risco/`, `exemplos/demo_risco.py` | `docs/modelo-risco.md` |
| S3_13/S3_14 Lógica (conferência) | `logica/` | `docs/logica.md` |
| S3_16/S3_17 Interface web | `web/` | `docs/web.md` |
| S3_18 API REST e Postman | `api/`, `docs/postman/` | `docs/api.md` |
| S3_19 Banco SQLite | `banco/schema.sql`, `repositorio.py` | `docs/banco.md` |
| S3_20 Estatísticas, segurança e LGPD | `estatisticas.py` | `docs/seguranca-lgpd.md` |

Evidências de execução de cada card ficam em `docs/evidencias/`.

## Requisitos do Trabalho 01 (continuam valendo)

Baseado em `Avaliacao_Sprints_1_e_2_versao_2_0_2026_2` (Tabela 1).

1. **Menu textual com tratamento de erros (10%)** — `inventario.py` mostra o menu e despacha por
   dicionário (`ACOES`); opção inexistente é tratada sem crashar. `entrada.ler_int` rejeita texto
   não-numérico e valores fora do intervalo; `entrada.ler_nao_vazio` rejeita campos vazios.
2. **Enum de tipos de ativo com código inteiro (10%)** — `modelos.TipoAtivo`, 6 categorias
   (notebook, servidor, roteador, software licenciado, aplicação web, banco de dados), cada uma
   com um `int` (`.value`) como código.
3. **Cadastro completo + lista inicial de vulnerabilidades (10%)** — `acoes_ativo.cadastrar_ativo`
   pede id, nome/hostname, responsável, setor/localização, tipo e, opcionalmente, uma lista de
   vulnerabilidades iniciais (loop de "cadastrar outra?"), tudo gravado em
   `dados/inventario.json` via `persistencia.salvar`.
4. **Busca por id ou nome (10%)** — `acoes_ativo.buscar_ativo_interativo` + `imprimir_ativo`,
   reaproveitado por consulta, atualização, exclusão e ações de vulnerabilidade.
5. **Atualização (10%)** — `acoes_ativo.atualizar_ativo` permite trocar responsável, setor,
   descrição e tipo, mantendo o valor atual se o campo for deixado em branco.
6. **Exclusão remove vulnerabilidades associadas (10%)** — `acoes_ativo.excluir_ativo` remove o
   ativo de `Inventario.ativos`; como as vulnerabilidades vivem dentro do próprio `Ativo`, elas
   somem junto na próxima gravação (não sobra registro órfão no JSON).
7. **Cadastro de vulnerabilidade a qualquer momento (10%)** — opção 5 do menu
   (`acoes_vulnerabilidade.cadastrar_vulnerabilidade`), com descrição, categoria, severidade
   (baixa/média/alta/crítica) e status (aberta/em tratamento/corrigida/aceita como risco), via
   `entrada.ler_vulnerabilidade` — a mesma função usada no cadastro inicial do ativo (requisito 3),
   evitando duplicar a lógica de leitura.
8. **Visualização de vulnerabilidades (5%)** — opção 6, `acoes_vulnerabilidade.ver_vulnerabilidades`,
   com mensagem específica quando o ativo não tem nenhuma.
9. **Uso de dicionário para otimizar busca (10%)** — `Inventario` mantém dois `dict`:
   `ativos: dict[int, Ativo]` (busca por id em O(1)) e `por_nome: dict[str, int]` (índice
   hostname → id, também O(1)).
10. **Repositório com mais de 2 branches e merge (15%)** — histórico do repositório tem 3 branches
    de feature (`feature/gravacao`, `feature/crud-ativos`, `feature/vulnerabilidades`) e uma branch
    `refactor/clean-code-r3`, cada uma integrada em `main` via merge/PR.

## Decisões de design

- **JSON com campo `tipo`** (Sprint 3) no lugar do CSV da Sprint 2: guarda objetos de subclasses
  diferentes e aninha as vulnerabilidades no ativo, o que preserva o vínculo sem chave estrangeira.
  A base CSV antiga é migrada na primeira execução.
- **Vulnerabilidade tem id numerado pelo `Inventario`** (Sprint 3): a API REST precisa endereçar
  uma vulnerabilidade isolada (`/ativos/{id}/vulnerabilidades/{id}`); ela continua existindo só
  dentro de um ativo (composição).
- **`por_nome` guarda o nome em minúsculo**: busca por hostname fica case-insensitive sem precisar
  normalizar em cada chamada.
- **Erros de domínio (`ValueError`, `KeyError`) são capturados em `inventario.py`**, não dentro de
  cada ação — assim cada função de ação fica livre de try/except repetido e o loop principal nunca
  cai por uma exceção esperada (id duplicado, tipo inválido, etc.).
