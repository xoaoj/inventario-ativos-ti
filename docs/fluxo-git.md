# Fluxo Git, Pull Requests e Integração Contínua (S3_08)

## Branches e Pull Requests

Cada entrega da Sprint 3 nasce numa branch de funcionalidade a partir da anterior e chega à `main`
por Pull Request:

| Branch | Card |
|---|---|
| `feature/s3-06-qualidade` | S3_06 — linters, formatação e refatoração |
| `feature/s3-01-orientacao-objetos` | S3_01 — hierarquia de classes e JSON |
| `feature/s3-07-testes` | S3_07 — suíte de testes |
| `feature/s3-08-ci` | S3_08 — este workflow |
| `feature/s3-02-03-05-algoritmos` | S3_02, S3_03, S3_05 |
| `feature/s3-09-12-modelo-risco` | S3_09 a S3_12 |
| `feature/s3-19-api-sqlite` | S3_19 |
| `feature/s3-18-api-docs-testes` | S3_18 |
| `feature/s3-16-17-web` | S3_16, S3_17 |
| `feature/s3-20-estatisticas` | S3_20 |

Mensagens de commit no formato `S3_xx: o que foi feito`. Cada PR descreve o card atendido, como
testar e a evidência; a revisão de código é registrada como comentário no PR antes do merge.

## Integração contínua

`.github/workflows/ci.yml` roda em todo push para `main` e em todo Pull Request, em Python 3.12 e
3.13:

1. `black --check` — formatação;
2. `flake8` — estilo PEP 8;
3. `pylint` — análise estática;
4. `pytest --cov` — testes com cobertura.

Se qualquer etapa falhar, o PR fica marcado com ✗ e não deve ser mergeado. A aba **Actions** do
repositório e a seção **Checks** de cada PR são as evidências da execução automática.

## CI/CD em uma frase

CI (integração contínua) verifica automaticamente cada alteração antes de ela entrar na branch
principal; CD (entrega contínua) seria o passo seguinte, publicar automaticamente o que passou —
aqui o "deploy" ainda é manual (`python inventario.py` / `uvicorn`).
