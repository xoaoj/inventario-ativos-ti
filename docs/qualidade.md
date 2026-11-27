# Qualidade de código (S3_06)

Ferramentas configuradas em `pyproject.toml` (black, pylint) e `.flake8`, com linha máxima de 100
caracteres. Instalação: `pip install -r requirements-dev.txt`.

```bash
python -m flake8 .
python -m pylint *.py
python -m black --check .
```

## Resultado

| Ferramenta | Antes | Depois | Evidência |
|---|---|---|---|
| flake8 | 9 avisos (3× E501 linha longa, 6× W292 sem quebra de linha final) | 0 | `evidencias/flake8-antes.txt`, `evidencias/flake8-depois.txt` |
| pylint | nota 8,34/10 (40× docstring ausente, 6× sem quebra final, 3× linha longa) | 10,00/10 | `evidencias/pylint-antes.txt`, `evidencias/pylint-depois.txt` |
| black | 6 arquivos fora do padrão | nenhum | `evidencias/black-antes.txt` (diff), `evidencias/black-depois.txt` |

## Code smells encontrados e refatoração

| Smell | Onde | Correção |
|---|---|---|
| Função longa com duas responsabilidades | `persistencia.carregar` e `salvar` (ativos e vulnerabilidades no mesmo bloco, `try` aninhado) | Extraídas `_carregar_ativos`, `_carregar_vulnerabilidades`, `_ativo_da_linha`, `_vulnerabilidade_da_linha`, `_ler_csv`, `_gravar_csv` |
| Código duplicado | `entrada.ler_severidade` e `ler_status_vulnerabilidade` repetiam o mesmo laço de escolha | Função genérica `_escolher_opcao(titulo, opcoes)` |
| Precedência ambígua e mensagem errada | `entrada.ler_int`: `a and b or c and d`; com só `minimo` informado imprimia "entre 1 e None" | `_fora_do_intervalo` e `_descrever_intervalo` |
| Números mágicos | `buscar_ativo_interativo` comparava com `1` e `2` | Constantes `BUSCA_POR_ID`, `BUSCA_POR_NOME` |
| Texto repetido | "Ativo não encontrado." em 4 funções | Constante `MSG_NAO_ENCONTRADO` |
| `.gitignore` inconsistente | ignorava o próprio `.gitignore` (duas vezes) e não ignorava `dados/`, que o README dizia ser ignorada | Arquivo reorganizado; `dados/` e artefatos de teste ignorados |

### Antes e depois (exemplo)

Antes — `entrada.ler_int`:

```python
if minimo is not None and valor < minimo or maximo is not None and valor > maximo:
    print(f"  ✗ Digite um número entre {minimo} e {maximo}.")
```

Depois:

```python
if _fora_do_intervalo(valor, minimo, maximo):
    print(f"  ✗ Digite um número {_descrever_intervalo(minimo, maximo)}.")
```

## Por que análise estática

flake8 e pylint acham problemas sem executar o programa (estilo, código morto, nomes, complexidade),
e o black elimina discussão de formatação. No CI (S3_08) as três rodam a cada push, então um
problema novo aparece no Pull Request antes de chegar à `main`.
