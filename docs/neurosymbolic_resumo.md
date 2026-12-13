# Resumo: Raciocínio em Neurosymbolic AI

Síntese dos slides 1–19 de Tran, Mota & Garcez (2026).

## 1. O que é NeSy AI?

A terceira onda da IA integra aprendizado (redes neurais) e raciocínio
(lógica formal). A motivação: LLMs de propósito geral não oferecem
garantias de correção em domínios críticos.

Lema: "Aprenda um pouco, raciocine um pouco."

## 2. Lógica proposicional como linguagem

- Proposições: variáveis P, Q, R, ... em {0,1} (ou [0,1] em NeSy).
- Conectivos: NOT, AND, OR, IMPLIES, IFF.
- WFF: expressão sintaticamente válida.

## 3. O Sudoku como exemplo de raciocínio

O Sudoku (slides 7–14) é exemplo canônico de raciocínio com restrições:

- Variáveis x[r,c,k] = "célula (r,c) contém o número k".
- Regras R1–R4 (exatamente um valor por célula/linha/coluna/bloco).
- Fatos R5 (tabuleiro inicial).

## 4. Como LTN raciocina

Traduz fórmulas proposicionais para tensores fuzzy:

1. Cada predicado vira um tensor em [0,1].
2. Cada conectivo vira operação fuzzy.
3. SatAgg(KB) em [0,1] mede satisfação.
4. Perda = 1 - SatAgg -> gradiente.

Raciocínio = diferenciação.

## 5. Como LBM raciocina

Traduz cláusulas para termos de energia:

1. Cada cláusula C_i vira phi_i(x) = PROD (1 - val(l)).
2. Energia E(x) = lambda * SUM phi_i(x).
3. Distribuição p(x) proporcional a exp(-E(x)).
4. Inferência por amostragem (SA).

Raciocínio = amostragem de um modelo generativo.

## 6. Como MaxSAT raciocina

O MaxSAT é o "raciocine um pouco" do ciclo NeSy. Ele não aprende nem
amostra: ele analisa a estrutura lógica da KB.

1. Resolve com LTN ou LBM.
2. Identifica cláusulas violadas.
3. Decide quais pistas relaxar.
4. Re-invoca o solver no tabuleiro relaxado.

Raciocínio = análise simbólica + reparo.

## 7. Os três em uma frase

> LTN diferencia a satisfação; LBM amostra dela; MaxSAT raciocina sobre
> a estrutura da KB. Juntos formam o ciclo "aprenda um pouco, raciocine
> um pouco" do NeSy AI.

## 8. Referências

- Tran, Mota & Garcez (2026). Reasoning in Neurosymbolic AI.
- d'Avila Garcez & Lamb (2023). Neurosymbolic AI: The 3rd wave.
- Serafini & Garcez (2016). Logic Tensor Networks. IJCAI.
- Orvalho, Alenyà & Manyà (2026). MaxSAT-Based Feedback for Sudoku. arXiv.
