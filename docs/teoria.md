# Teoria: Raciocínio em NeSy AI com LTN, LBM e MaxSAT

**Leitura obrigatória** antes de implementar.

## 1. Raciocínio em NeSy AI

NeSy AI integra aprendizado (redes neurais) com raciocínio (lógica formal).
O ciclo é "aprenda um pouco, raciocine um pouco".

Três mecanismos canônicos:

| Mecanismo | Como raciocina | Modelo subjacente |
|---|---|---|
| LTN | Ajusta parâmetros para satisfazer a KB (gradiente) | Rede neural diferenciável |
| LBM | Amostra configurações de baixa energia (SA) | RBM (modelo generativo) |
| MaxSAT | Analisa a KB e relaxa pistas (reparo) | Raciocínio simbólico |

## 2. Sudoku como raciocínio

### Variáveis

Para cada célula (r,c) com r,c em {1..4} e cada valor k em {1..4}:

    x[r,c,k] = "a célula (r,c) contém o número k"

São 64 variáveis booleanas (4x4x4).

### Regras (KB)

R1 (cada célula tem exatamente um número):

    AND_{r,c} [ (OR_k x[r,c,k]) AND AND_{k1<k2} NOT(x[r,c,k1] AND x[r,c,k2]) ]

R2 (cada número 1x por linha): análogo, sobre c.
R3 (cada número 1x por coluna): análogo, sobre r.
R4 (cada número 1x por bloco 2x2): análogo, sobre (dr,dc) dentro do bloco.
R5 (células pré-preenchidas): cláusula unitária x[r,c,k*].

### Contagem (4x4)

- 4 famílias de 16 cláusulas de tamanho 4: 64
- 4 famílias de 16*C(4,2) = 96 cláusulas binárias: 384
- Total: 448
- + uma unitária por célula preenchida (R5)

## 3. LTN: raciocínio por diferenciação

Um tensor (4,4,4) parametriza os 64 graus de verdade.

| Proposicional | LTN | API |
|---|---|---|
| x[r,c,k] em {0,1} | x(r,c,k) em [0,1] | ltn.Predicate |
| NOT φ | 1 - φ | ltn.Not |
| φ AND ψ | t(φ,ψ) | ltn.And |
| φ OR ψ | s(φ,ψ) | ltn.Or |
| FORALL x φ | agregação mínima | ltn.Forall |
| EXISTS x φ | agregação máxima | ltn.Exists |
| AND_i C_i | agregação | ltn.SatAgg |

R1 em LTN:

    at_least = Exists(k, x(r,c,k))
    neq      = Not(eq(k1, k2))
    both     = And(x(r,c,k1), x(r,c,k2))
    at_most  = Forall(k1, Forall(k2, Implies(neq, Not(both))))
    R1       = Forall(r, Forall(c, And(at_least, at_most)))

R2–R4 seguem o mesmo padrão isomórfico:

| Regra | Quantif. externo | Existe sobre | No máximo um sobre |
|---|---|---|---|
| R2 | Forall(r,k) | c | pares (c1,c2) |
| R3 | Forall(c,k) | r | pares (r1,r2) |
| R4 | Forall(b,k) | (dr,dc) no bloco | pares (dr,dc) |

Dica R4: reorganize x_tensor de (4,4,4) para (4,2,2,4) (eixo 0 = bloco).

Perda:

    L = 1 - SatAgg(R1,R2,R3,R4) + lambda * L_prefilled

Extração: argmax_k sigmoid(x_tensor[r,c,k]) para cada célula.

## 4. LBM: raciocínio generativo por amostragem

Um RBM define p(x,h) = (1/Z) exp(-E(x,h)). Amostrar dessa distribuição
gera dados.

LBM estende o RBM:

    E_LBM(x) = lambda * SUM_i phi_i(x)

onde, para cada cláusula C_i:

    phi_i(x) = PROD_{l em C_i} (1 - val_x(l))

Propriedades:
- phi_i(x) = 0 se C_i é satisfeita
- phi_i(x) > 0 se C_i é violada (total ou parcialmente)

A distribuição p(x) proporcional a exp(-E_LBM(x)) concentra massa em
configurações que satisfazem a KB. Amostrar dessa distribuição é raciocinar.

### Simulated annealing

    x <- inicialização (tabuleiro + ruído)
    tau <- tau_init
    best <- x
    para t = 1..N:
        escolha i aleatório
        x' = x; x'[i] = 1 - x[i]
        aceite x' com prob. exp(-(E(x')-E(x)) / tau)
        se E(x) < E(best): best = x
        tau <- max(tau_final, rho * tau)
    retorne best

## 5. MaxSAT: raciocínio simbólico sobre a KB

O MaxSAT (Maximum Satisfiability) é a versão de otimização do SAT: dada
uma fórmula CNF, queremos encontrar uma atribuição que satisfaça o maior
número possível de cláusulas. As regras do Sudoku (R1–R4) são *hard
clauses* (obrigatórias); as pistas iniciais (R5) podem ser tratadas como
*soft clauses* — se o tabuleiro for inconsistente, algumas pistas
precisam ser relaxadas.

### Laço de reparo (versão simples)

    board' = cópia do tabuleiro
    para iter = 0..max_iter:
        s = solver(board')      # LTN ou LBM
        v = count_violations(s, KB)
        registre (iter, v, s)
        se v == 0: retorne (s, iter)
        V = violated_clauses(s, KB)
        C = heuristic(V)        # células a resetar
        para (r,c) em C: board'[r][c] = 0

### Três heurísticas

**degree** — reseta a célula que aparece em mais cláusulas violadas.
Inspirada na heurística de grau para CSP e no constraint weighting de
Morris (1993).

**random** — escolhe célula aleatória entre as violadas (baseline).
Análoga ao random walk de solvers locais.

**greedy** — para cada célula candidata, testa resetá-la e conta violações
restantes; escolhe a que mais reduz. Análoga à seleção gulosa de variáveis
em solvers como SATLike.

### Referências

- Dechter, R. (2003). Constraint Processing. Morgan Kaufmann.
- Morris, P. (1993). The Breakout Method for Escaping from Local Minima. AAAI.
- Selman, B., Kautz, H., & Cohen, B. (1994). Noise Strategies for Improving
  Local Search. AAAI.
- Cai, S., & Lei, Z. (2020). Tailored Local Search Algorithm Design for
  SATLike. AAAI.
- Handbook of Satisfiability, Capítulo 19 (MaxSAT). IOS Press.
- Orvalho, P., Alenyà, G., & Manyà, F. (2026). MaxSAT-Based Feedback for
  Guiding Vision–Language Models in Sudoku. arXiv.

## 6. Comparação (o cerne do trabalho)

| Aspecto | LTN | LBM | MaxSAT |
|---|---|---|---|
| Mecanismo | Gradiente | Amostragem | Análise simbólica |
| Natureza | Otimização | Geração | Reparo |
| Papel | Resolve | Gera | Raciocina sobre a KB |

Perguntas para o ANALISE.md:

1. O LTN converge mais rápido? O LBM encontra soluções melhores?
2. O MaxSAT com degree é melhor que com random? Por quê?
3. Qual das duas formas de raciocínio se beneficia mais do MaxSAT?
4. O LBM consegue gerar soluções a partir de tabuleiro vazio?
