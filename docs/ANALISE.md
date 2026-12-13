# Análise Crítica — Trabalho 3

**Equipe:** [nomes]
**Repositório:** [link]

> Preencha (>= 1200 palavras). Indique quem escreveu qual seção.

## 1. Contexto e abordagens (150 palavras) — por [nome]

Explique em suas palavras:
- por que o Sudoku é um problema de raciocínio (não de busca cega);
- como LTN, LBM e MaxSAT implementam esse raciocínio;
- por que o LBM é chamado de generativo.

## 2. Resultados (300 palavras + tabelas) — por [nome]

### 2.1 Tabuleiros fáceis (10)

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | | | |
| LBM | | | |
| LTN + MaxSAT(degree) | | | |
| LBM + MaxSAT(degree) | | | |

### 2.2 Tabuleiros médios (10) — idem
### 2.3 Tabuleiros difíceis (10) — idem

### 2.4 Heurísticas do MaxSAT

| Heurística | Nº médio de reparos | Tempo médio (s) |
|---|---|---|
| degree | | |
| random | | |
| greedy | | |

## 3. Discussão (500 palavras) — por [nome]

### 3.1 Comparação direta LTN × LBM

Para cada tabuleiro do benchmark, compare as soluções produzidas pelos
dois métodos. Responda:

1. **Solução idêntica?** Para cada tabuleiro, LTN e LBM chegaram ao
   *mesmo* tabuleiro final? Se não, quantas células diferem?
2. **Qual chegou primeiro?** Em média, qual método convergiu em menos
   tempo? Isso muda com a dificuldade?
3. **Estabilidade:** rodando 3 vezes com sementes diferentes, as
   soluções do LTN variam? E as do LBM?
4. **Qualidade:** quando ambos resolvem, as soluções são igualmente
   válidas? Quando um falha, o outro também falha no mesmo tabuleiro?
5. **Padrão de erro:** quando LTN falha, ele tende a violar quais
   regras (R1, R2, R3 ou R4)? E o LBM?

### 3.2 Discussão geral

6. Quando LTN foi melhor? Por quê?
7. Quando LBM foi melhor? Por quê?
8. Qual heurística do MaxSAT teve melhor desempenho? Por quê?
9. Qual dos dois métodos se beneficia mais do MaxSAT?
10. O LBM gerou soluções a partir do vazio? O que isso ilustra?
11. Limitações de cada abordagem.


## 4. Trace de resolução (obrigatório)

Mostre pelo menos 3 casos completos com:
- tabuleiro inicial;
- trace do LTN ou LBM (sat/energia por iteração);
- trace do MaxSAT (violações + células resetadas por iteração);
- solução final e número total de reparos.

## 5. Referências consultadas

- [artigos, blogs, LLMs, Stack Overflow, etc.]
