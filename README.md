# BattleShipGame-CS

Protótipo académico de um jogo de Batalha Naval com verificação de estado através de provas de conhecimento nulo (**zk-SNARK**) em **ZoKrates** e verificador **Solidity**.

## Estrutura do repositório

| Caminho | Descrição |
| --- | --- |
| `Battleship.py` | Script Python interativo para posicionar a frota num tabuleiro 10x10 e gerar o vetor plano de 100 posições (`0`/`1`). |
| `range.py` | Script auxiliar mínimo de teste (`range(5)`). |
| `commitement.zok` | Circuito ZoKrates de compromisso SHA-256 (`sha256Padded`) sobre um vetor `u8[100]` (corresponde a `abi.json`, `proof.json`, `verification.key` e `verifier.sol`). |
| `proofs.zok` | Esboço incompleto de circuito ZoKrates (sem corpo de função). |
| `zokFiles/test.zok` | Circuito ZoKrates que valida o posicionamento da frota (limites, orientações e colisões) e calcula o hash SHA-256 do tabuleiro + `nonce`. |
| `zokFiles/test2.zok` | Circuito ZoKrates de transição de jogada: recebe `(hit, nonce, fleet, x, y)`, verifica o impacto na célula `(x, y)` e devolve os hashes antes e depois da jogada. |
| `zokFiles/test3.zok` | Circuito ZoKrates que verifica se ainda existe pelo menos uma célula ocupada (`1`) em `fleet`. |
| `abi.json`, `proof.json`, `verification.key`, `verifier.sol` | Artefactos gerados pelo ZoKrates (esquema Groth16 / curva `bn128`) para o circuito `commitement.zok`, incluindo o contrato verificador em Solidity (`pragma solidity ^0.8.0`). |
| `out.r1cs`, `out.wtns`, `proving.key`, `witness` | Artefactos binários intermédios do ZoKrates (ver *Limitações conhecidas* abaixo). |
| `Slides-A.pdf`, `zkNARK1.pdf` | Documentos PDF de apoio teórico sobre zk-SNARKs e o contexto académico do projeto. |
| `1stExecutionQuestions/` | Enunciados e exames de referência (`Exam1WithAnswers.pdf`, `Exam2.pdf`, `Exam3.pdf`, `questions.pdf`). |
| `Battleship.pdf` | Ficheiro PDF de referência (ver *Limitações conhecidas* abaixo). |
| `tests/test_battleship.py` | Testes unitários em `unittest` para a lógica de colocação e validação de entradas em `Battleship.py`. |

## Como funciona a ligação entre Python, ZoKrates e Solidity

1. **Inicialização do tabuleiro (`Battleship.py`)**
   - Constrói um tabuleiro `10x10` com 7 navios (18 células no total):
     - Carrier (5), Battleship (4), Destroyer (3), 2x Cruiser (2), 2x Submarine (1).
   - No script Python, as coordenadas são introduzidas de `1` a `10` e convertidas para índices `0` a `9`, com orientações `u` (cima), `d` (baixo), `l` (esquerda) e `r` (direita).
   - No final, imprime a matriz 10x10 e o vetor plano de 100 elementos (`board_vec`), compatível com `u8[100]` usado nos circuitos ZoKrates.

2. **Circuitos ZoKrates (`commitement.zok` e `zokFiles/`)**
   - `zokFiles/test.zok` representa cada navio como `u32[3] = [linha, coluna, orientação]` (índices `0..9`), onde a orientação é codificada como: `1` = cima, `2` = direita, `3` = baixo, `4` = esquerda. Valida limites e colisões e gera o compromisso `sha256Padded` dos 100 bytes do tabuleiro + 1 byte de `nonce`.
   - `zokFiles/test2.zok` recebe `(hit, nonce, fleet, x, y)`, valida que `(x, y)` está dentro do tabuleiro `10x10` e `hit` em `{0, 1}`, aplica `fleet[10*y + x] - hit == 0` e devolve os hashes SHA-256 anterior e seguinte.
   - `zokFiles/test3.zok` verifica se ainda existe alguma célula com valor `1` na frota.
   - `commitement.zok` calcula o hash `sha256Padded` de um tabuleiro `u8[100]` e corresponde aos artefactos `abi.json`, `proof.json`, `verification.key` e `verifier.sol`.

3. **Verificador Solidity (`verifier.sol`)**
   - Contrato gerado pelo ZoKrates (`Pairing` + `Verifier`) para verificar provas Groth16 (`bn128`) em cadeia.

## Execução e testes

### Executar o gerador de tabuleiro (Linux, macOS e Windows)

Requer Python 3:

```bash
python3 Battleship.py
```

### Executar os testes unitários

```bash
python3 -m unittest discover -s tests -v
```

### Compilar circuitos ZoKrates (opcional, requer ZoKrates ou Docker)

Com o CLI do [ZoKrates](https://zokrates.github.io/) instalado (ou via contentor `zokrates/zokrates`):

```bash
zokrates compile -i commitement.zok
zokrates compile -i zokFiles/test.zok
zokrates compile -i zokFiles/test2.zok
zokrates compile -i zokFiles/test3.zok
```

## Limitações conhecidas

- **Parâmetros públicos nos circuitos ZoKrates**: em `commitement.zok` e `zokFiles/*.zok`, os parâmetros de entrada não têm o qualificador `private`. Num jogo real de Batalha Naval, as posições dos navios, a `fleet` e o `nonce` devem ser marcados como `private` para não ficarem expostos nos inputs públicos da prova (alterar esta assinatura requer recompilar os circuitos e regenerar as chaves/verificador).
- **Compromisso em falta em `zokFiles/test3.zok`**: o circuito verifica apenas se existe um `1` em `fleet`, sem validar o hash SHA-256 face ao estado comprometido do tabuleiro (o `import "hashes/sha256/sha256Padded"` está atualmente sem uso).
- **Aritmética com `-1` em `u32` em `zokFiles/test.zok`**: as variáveis `sxc`/`syc` atribuem `-1` a `u32` e há comparações `< 0` em inteiros sem sinal; convém validar e ajustar aquando da recompilação com uma versão atual do ZoKrates.
- **Ficheiros incompletos ou truncados**: `proofs.zok` está incompleto (apenas assinatura sem corpo); os ficheiros binários `Battleship.pdf` (45 bytes), `out.r1cs` (84 bytes), `out.wtns` (19 bytes), `proving.key` (7 bytes) e `witness` (16 bytes) encontram-se truncados/corrompidos e precisam de ser regenerados ou substituídos caso sejam necessários.
