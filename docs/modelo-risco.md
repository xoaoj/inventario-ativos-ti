# Modelo matemático de risco (S3_09 a S3_12)

Código em `risco/` (NumPy), cenário em `risco/cenario.py`, demonstração em
`python -m exemplos.demo_risco` (saída completa em `docs/evidencias/s3-09-12-modelo-risco.txt`),
testes em `tests/test_risco.py`. Dependência: `pip install -r requirements.txt` (numpy).

## O modelo

| Símbolo | Significado | Onde |
|---|---|---|
| **M** (3×4) | matriz de incidência: `M[i][j] = 1` se o equipamento *i* tem a vulnerabilidade *j* | `matrizes.montar_cenario` |
| **v** (4) | nota CVSS de cada vulnerabilidade, pela severidade cadastrada (baixa 2,0; média 5,5; alta 8,0; crítica 9,5 — meio aproximado de cada faixa CVSS v3) | `matrizes.NOTA_CVSS_POR_SEVERIDADE` |
| **b = Mv** (3) | risco próprio: soma das notas das vulnerabilidades de cada equipamento | `matrizes.risco_proprio` |
| **F** (3×3, diagonal) | fator de exposição de cada equipamento | `cenario.FATORES_EXPOSICAO` |
| **A** (3×3) | dependências: `A[i][j]` = parcela do risco efetivo de *j* que passa para *i*, peso em [0, 1) | `cenario.DEPENDENCIAS` |
| **x** (3) | risco efetivo, solução de `x = b + Ax`, isto é, `(I − A)x = b` | `sistemas.resolver_risco_efetivo` |

O cenário vem do inventário de exemplo (`exemplos/dados_exemplo.py`). Linhas de M: `srv-web01`,
`rt-borda`, `nb-financeiro`; o banco `db-clientes` não tem vulnerabilidades e fica fora (seria uma
linha nula, risco 0). Colunas: OpenSSL desatualizado (crítica), SSH com login de root (alta,
presente no servidor **e** no roteador), Senha padrão de fábrica (alta), Disco sem criptografia
(média).

## Resultados (saída real da demonstração)

```
M = [[1 1 0 0]      v = [9.5 8.0 8.0 5.5]      b = Mv = [17.5 16.0 5.5]
     [0 1 1 0]
     [0 0 0 1]]
F = diag(1.5, 1.2, 1.0)      F(Mv) = (FM)v = [26.25 19.2 5.5]
posto(M) = 3   dim núcleo = 1   núcleo gerado por (1, −1, 1, 0) (normalizado: ±0,5774)

A = [[0   0.5 0]     I − A = [[ 1   −0.5 0]     x = [25.5 16.0 13.15]
     [0   0   0]              [ 0    1   0]     (Gauss e numpy.linalg.solve iguais)
     [0.3 0   0]]             [−0.3  0   1]]
det(I − A) = 1   cond(I − A) = 1,7889   estritamente diagonal dominante

A circular (cada linha soma 1): det(I − A) = 0 por Sarrus e cofatores,
numpy.linalg.det = 8,9·10⁻¹⁷ (zero só com tolerância) → sistema impossível com este b

0.1 + 0.2 = 0.30000000000000004   erro absoluto 5,55·10⁻¹⁷   erro relativo 1,85·10⁻¹⁶
0.1 somado 10⁶ vezes = 100000.00000133288 (erro 1,33·10⁻⁶)
[[1,1],[1,1+10⁻¹⁰]]: det = 1·10⁻¹⁰, cond = 4·10¹⁰     10⁻⁵·I (4×4): det = 10⁻²⁰, cond = 1
Hilbert 10×10: cond = 1,6·10¹³; resíduo ‖Ax − b‖: solve 5,7·10⁻¹⁶, inv 4,8·10⁻⁵
```

## Interpretação no problema

- **Dimensões.** M leva um vetor de R⁴ (uma nota por vulnerabilidade) a R³ (um risco por
  equipamento). A imagem é todo o R³ (posto 3): qualquer combinação de riscos dos três
  equipamentos pode ser obtida escolhendo notas.
- **Coluna nula.** Seria uma vulnerabilidade catalogada que não atinge nenhum equipamento: sua nota
  não altera b. Neste cenário não há (todas as colunas têm algum 1).
- **Núcleo.** São as notas que produzem risco zero em todos os equipamentos: múltiplos de
  (1, −1, 1, 0). Todo vetor não nulo do núcleo tem nota negativa, e nota CVSS é sempre ≥ 0; logo,
  nenhuma combinação real de severidades zera o risco — só zerar todas as notas.
- **F diagonal.** Multiplicar por F só reescala cada linha; por isso F(Mv) = (FM)v (produto de
  matrizes é associativo), e dá no mesmo aplicar a exposição antes ou depois.
- **Risco efetivo.** O servidor herda metade do risco efetivo do roteador e o notebook herda 30%
  do servidor: x = (25,5; 16; 13,15). Como cada linha de A soma menos que 1, I − A é estritamente
  diagonal dominante e, portanto, invertível — o sistema sempre tem solução única.
- **I − A singular.** Na dependência circular cada equipamento repassa 100% do risco recebido
  (linhas somando 1), então (I − A)(1, 1, 1) = 0: o risco "circula" sem amortecer e não existe um
  risco efetivo único (aqui, nenhum). Mesmo com todos os pesos < 1, a soma por linha é o que
  importa.
- **Determinante × número de condição.** O determinante calculado em ponto flutuante quase nunca
  dá exatamente 0 (8,9·10⁻¹⁷ no cenário circular), por isso a singularidade é testada com
  tolerância (`numpy.isclose`). E determinante pequeno não significa problema: 10⁻⁵·I tem
  det = 10⁻²⁰ e é perfeita (cond = 1), enquanto [[1,1],[1,1+10⁻¹⁰]] tem det maior e é quase
  singular (cond = 4·10¹⁰). O número de condição mede quanto um erro nos dados se amplifica na
  solução; o do cenário de risco (1,79) é ótimo.
- **solve × inv.** `numpy.linalg.solve` resolve por fatoração LU sem formar a inversa; calcular
  `inv(A)` e multiplicar faz mais operações e acumula mais erro. Na matriz de Hilbert 10×10 o
  resíduo com `inv` foi 10¹¹ vezes maior.

## Para o aluno resolver à mão

O card pede estas contas no papel, com as etapas; o código serve para conferir o resultado.

1. **S3_09 — b = Mv.** Multiplique M por v = (9,5; 8; 8; 5,5) linha a linha. Esperado
   (17,5; 16; 5,5). Depois F·b com F = diag(1,5; 1,2; 1) e (FM)·v: os dois dão (26,25; 19,2; 5,5).
2. **S3_09 — núcleo e imagem de M.** Resolva Mx = 0: x₁ + x₂ = 0, x₂ + x₃ = 0, x₄ = 0. Esperado
   x = t(1, −1, 1, 0); imagem = R³. Faça também núcleo e imagem da projeção [[1,0],[0,0]]
   (núcleo: eixo y; imagem: eixo x).
3. **S3_09 — transformações.** Aplique rotação de 90°, reflexão no eixo x e escala (2, 3) a
   vetores do plano; mostre que T(x) = x + (1, 0) não é linear (T(0) ≠ 0).
4. **S3_10 — sistema do risco efetivo.** Escreva as equações e escalone:
   - x₁ − 0,5x₂ = 17,5
   - x₂ = 16
   - −0,3x₁ + x₃ = 5,5

   L₃ ← L₃ + 0,3·L₁ dá −0,15x₂ + x₃ = 10,75; com x₂ = 16, x₃ = 13,15 e x₁ = 25,5.
   Classifique: sistema possível e determinado.
5. **S3_11 — determinantes.** det [[2,1],[1,1]] = 1 e inversa [[1,−1],[−1,2]] (verifique o
   produto = I). Sarrus em I − A do cenário: diagonais descendentes 1, ascendentes 0, det = 1.
   Sarrus em I − A circular, [[1,−0,6,−0,4],[−0,6,1,−0,4],[−0,5,−0,5,1]]: descendentes
   1 − 0,12 − 0,12 = 0,76, ascendentes 0,2 + 0,2 + 0,36 = 0,76, det = 0. Repita uma delas por
   cofatores. Explique a dominância diagonal: |1| > soma da linha de A quando ela é < 1.
6. **S3_12.** Calcule à mão o erro absoluto e relativo de 0,1 + 0,2 e de π truncado e
   arredondado com 4 casas; compare com a saída da demonstração.
