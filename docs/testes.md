# Testes automatizados (S3_07)

```bash
pip install -r requirements-dev.txt
python -m pytest -v --cov=. --cov-report=term-missing   # todos os testes + cobertura
python -m unittest -v tests.test_modelos_unittest       # só os escritos com unittest
```

## Níveis de teste usados

| Nível | Arquivo | Framework | O que verifica |
|---|---|---|---|
| Unitário (domínio) | `tests/test_modelos_unittest.py` | unittest | hierarquia de classes, fábrica, `Inventario` (ids e nomes duplicados, busca, remoção, numeração de vulnerabilidades) |
| Unitário (persistência) | `tests/test_persistencia.py` | pytest (`tmp_path`, `monkeypatch`, `capsys`) | ida e volta JSON, campo `tipo`, arquivo ausente, registro inválido, migração do CSV |
| Funcional (casos de uso) | `tests/test_acoes.py` | pytest, `input()` simulado | CRUD pelo menu com entradas válidas e inválidas |
| Funcional (menu) | `tests/test_menu.py` | pytest | laço principal: opção fora do intervalo, salvar após ação, erro de domínio sem encerrar |

## Casos de teste do CRUD de ativos

| Caso | Entrada | Resultado esperado | Teste |
|---|---|---|---|
| Cadastro válido | dados completos de um notebook | ativo da classe `Notebook` com o sistema operacional | `test_cadastro_valido_de_notebook` |
| Cadastro com entradas inválidas | id em texto, nome vazio, tipo 9 | cada campo é pedido de novo; cadastro conclui | `test_cadastro_repete_perguntas_com_entradas_invalidas` |
| Id duplicado | id 1 já existente | `ValueError` "Já existe" | `test_cadastro_com_id_duplicado_lanca_erro`, `test_id_duplicado_e_rejeitado` |
| Nome duplicado | "SRV01" quando já há "srv01" | `ValueError` | `test_nome_duplicado_e_rejeitado` |
| Vulnerabilidades no cadastro | 1 vulnerabilidade inicial | gravada com id 1 | `test_cadastro_com_vulnerabilidades_iniciais` |
| Atualização parcial | só o responsável preenchido | demais campos mantidos | `test_atualizacao_mantem_campos_em_branco` |
| Troca de tipo | servidor → notebook | nova classe, mesmas vulnerabilidades | `test_atualizacao_troca_o_tipo_preservando_vulnerabilidades` |
| Exclusão | id existente / inexistente | remove / avisa "não encontrado" | `test_exclusao_remove_ativo_e_vulnerabilidades`, `test_exclusao_de_inexistente_avisa` |

## Resultado e cobertura

32 testes passando (10 deles também rodam com `unittest`). Cobertura de 95% das linhas
(`exemplos/` e `tests/` fora da conta). As linhas não cobertas são ramos de mensagem para busca
sem resultado em funções já testadas pelo caminho principal.

Evidências: `docs/evidencias/s3-07-pytest-cobertura.txt` e `docs/evidencias/s3-07-unittest.txt`.

## Defeitos encontrados e corrigidos

| Defeito | Como apareceu | Correção |
|---|---|---|
| Mensagem "Digite um número entre 1 e None" quando só havia mínimo | revisão de código na S3_06; agora coberto por `test_mensagem_de_intervalo_so_com_minimo` | `entrada._descrever_intervalo` |
| Dois ativos podiam ter o mesmo nome/hostname, e o índice `por_nome` passava a apontar só para o último | revisão do `Inventario` na S3_01; agora coberto por `test_nome_duplicado_e_rejeitado` | `Inventario.adicionar` rejeita nome repetido |
| Vulnerabilidades novas cadastradas junto com o ativo receberiam o mesmo id | revisão da numeração na S3_01; agora coberto por `test_vulnerabilidades_recebem_ids_sequenciais_entre_ativos` | `Inventario.adicionar` numera depois de incluir o ativo |
