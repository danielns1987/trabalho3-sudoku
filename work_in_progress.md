### WORK IN PROGRESS


> Claude recebe o progresso do trabalho e implementa o LTN.  
  
# Meu prompt (Daniel):

Comece lendo o Enunciado do trabalho.  
A parte inicial já começou a ser implementada, tanto a Knowledge Base (KB) quanto o LBM Solver. Mando em anexo também os códigos implementados, e também um arquivo que registra a parte do trabalho já realizada.  
  
O que eu preciso é que você ajude a implementar o LTN Solver. Mando em anexo também o arquivo, mas que por ora está em esboço.  
Analise o que foi implementado, e indique os próximos passos.  
  
# Resposta do Claude:  
Vou conferir os arquivos anexados no ambiente para depois escrever o LTN Solver e testá-lo contra a sua KB.

As fórmulas estão corretas (R3 reage à grade inválida). O problema é que o `Exists` com pMean de p=2 dá só 0,5 para uma célula one-hot (√(1/4)), então vou testar p maiores e lr maior.

O `ltn_solver.py` está pronto e funcional. No seu exemplo de 4 pistas ele converge em 50 iterações (cerca de 1 s) e chega à mesma solução que a LBM.

Troque o seu `sudoku/ltn_solver.py` pelo arquivo enviado.

### O que testei

- **Fórmulas:** avaliei R1–R4 numa grade válida e numa inválida, e R3 reagiu à inválida como esperado. 

- **Aleatórios:** em 20 tabuleiros aleatórios por nível, o LTN resolveu 20/20 com 8 pistas, 20/20 com 5 e 20/20 com 3. A LBM resolveu 20/20, 20/20 e 19/20. 

- **Tempo:** o LTN leva em média 0,3 a 0,9 s por tabuleiro, contra milissegundos da LBM. 

- **Tabuleiro inconsistente:** `solve` roda sem travar e devolve violações, o que o laço MaxSAT vai precisar. 

### O que o arquivo contém

- **R2, R3 e R4** seguem o mesmo padrão do R1 que veio no template. 

- **`ltn_loss`** devolve `(loss, sat)`, com `L = 1 − SatAgg(R1..R4) + λ·prefilled`. 

- **`extract_solution`** usa o argmax e preserva as pistas. 

- **`solve`** devolve `board`, `sat`, `iters`, `converged` e `trace`. Acrescentei `n_viol`, `viol_by_rule` (violações por regra, que responde à pergunta 5 do §7.1), `time` e `restarts`. O trace tem o formato `(iter, loss, sat, n_viol)`. 

### Divergências do template

1. **Operadores:** o `ltn.Not`, `ltn.And` e os demais que o template usa não existem no LTNtorch. Defini `Not`, `And`, `Implies`, `Exists`, `Forall` e `eq` no próprio arquivo, e `compute_R1` ficou igual, só sem o prefixo `ltn.`. 

2. **Pacote:** instale `LTNtorch`, não `ltn`. O `ltn` do PyPI é a versão TensorFlow e tem o mesmo nome de módulo. Confira o `requirements.txt` da equipe. 

3. **Indexação:** `x` e `x_block` usam `.squeeze(-1)` nos índices, porque o LTN entrega os argumentos com uma dimensão extra. 

4. **Hiperparâmetros:** `lr` passou de 1e-2 para 0,1, e o p do `Forall` passou de 2 para 4. Com p=2 o treino travava num mínimo local (R1 satisfeita, R2–R4 violadas). Com p≥6 voltou a travar com poucas pistas. 

5. **Reinícios:** `solve` tem 3 tentativas com sementes seguintes, igual à LBM. 

A `sat` final fica perto de 0,4 mesmo com o tabuleiro correto. O `Exists` com pMean dá menos que 1 numa célula one-hot, então o critério de convergência é `n_viol == 0` no tabuleiro decodificado. No relatório, vale explicar por que a `sat` não chega a 1.

### Próximos passos

Seguindo o estado do `sudoku_fia.pdf`:

1. **`maxsat_repair.py`** (20%): as 3 heurísticas (degree, random, greedy) e o laço de reparo. Você precisa recriar a KB com `build_kb(board_relaxado)` a cada iteração, e o `solver_fn` pode ser `ltn_solver.solve` ou `LBM.solve`. Posso fazer este arquivo em seguida. 

2. **`experiments.py`** (15%): benchmark de 30 tabuleiros (3 dificuldades × 10) rodando LTN e LBM com a mesma semente, mais as métricas e as tabelas do §7.1. O `viol_by_rule` de LTN e LBM já alimenta a pergunta 5, e para a LBM dá para usar `rule_of_clause` sobre as cláusulas violadas. 

3. **`docs/ANALISE.md`** (≥1200 palavras) com as 5 perguntas, os 3 rastros completos e o README.



> Gerando o runbook da etapa presente do trabalho

# Prompt (Daniel)
Gere um documento pdf, semelhante àquele que enviei antes, que registre o passo em que estamos no trabalho.

# Resposta (Claude)
Vou gerar o runbook atualizado em PDF, no mesmo formato do anterior, com o estado atual do projeto.

O runbook atualizado está em runbook_estado_atual.pdf (7 páginas), com o mesmo formato do anterior: resumo, índice, status, decisões técnicas, reprodução do ambiente, validações, próximos passos, comandos rápidos e contato. Conferi o layout renderizando uma página e pesquisando glifos quebrados no texto.

Status: KB, LBM e LTN estão implementados e validados, o que dá 55% da nota. Faltam MaxSAT (20%), experimentos com rastros (15%) e apresentação (10%).
LTN: o documento explica as escolhas que divergem do template: operadores definidos no próprio arquivo, LTNtorch em vez de ltn, lr=0,1, p do Forall igual a 4, reinícios, e por que a sat final fica perto de 0,4.
Evidências: incluí o teste do exemplo de 4 pistas e a comparação em 20 tabuleiros aleatórios por nível. O LTN resolveu 20/20 em todos os níveis e a LBM 20/20, 20/20 e 19/20. Esses tabuleiros não são o benchmark oficial, e o PDF avisa isso.
Próximos passos: o PDF aponta que LTN e LBM só devolvem a contagem de violações. O MaxSAT precisa dos índices das cláusulas violadas, então vale criar uma função comum para isso antes das heurísticas. Há também um calendário sugerido até 17/12, que é só uma proposta minha.

O PDF alerta que o venv da equipe usa Python 3.14.6, e eu testei o LTN com Python 3.13 e torch 2.15. Se o LTNtorch falhar nessa versão, o caminho é recriar o venv com Python 3.12 ou 3.13.



