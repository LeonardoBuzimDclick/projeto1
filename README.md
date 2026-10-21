# Bot Lançamento de NFs de Peças / Terceiros

Automação que consome processos do HolmesDoc, faz login no DealerNet, importa o
XML da NF, lança a nota como entrada e devolve o código do lançamento ao Holmes.
Roda em loop, um item por vez, com transação individual por processo.

## Fluxo

1. busca os processos pendentes no Holmes;
2. monta o `check` (`nf - cnpj_emissor - valor`) e pula o que já existe em `recebidas`;
3. faz login no DealerNet com a filial do item;
4. importa o XML da NF (ou usa o cache em `downloads/{id_pro}.xml`);
5. processa a NF como `Consumo` (Item Avulso) ou `Estoque` (Produto);
6. lança a NF como entrada, com parcelas e rateio quando aplicável;
7. confirma e captura o `codigo_nf`;
8. consulta o código no banco do Dealer;
9. atualiza Holmes, grava em `lancadas`/`erro` e registra no Excel.

## Execução

```powershell
python main.py