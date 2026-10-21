import src.infos
from adt.dealer_process import *
# from dclick.holmes.webhook import remover_webhook
import datetime
import runner
from runner import Transaction


def main_processamento(lista_webhook: list, transaction: Transaction):

    logger.informar('EXECUTANDO MAIN_PROCESSAMENTO')
    excel_inicio(WRITER)
    
    ps1_path = r"C:\dclick\bots\dclick-webhook-notificacao-holmes\scripts\run.ps1" ###GARANTIR WEBHOOK SEMPRE ABERTO
    subprocess.Popen(["powershell", "-ExecutionPolicy", "Bypass", "-File", ps1_path])

    # logger.informar(f'Total de Processos {len(lista_webhook)}')

    # lista_webhook = list(recebidas.find({'webhook_dados.id_pro': "6a03591fea2bd9a55fc39171"}))
    # logger.informar(resultado1)

    for i, item in enumerate(lista_webhook):
        logger.informar(f' ----- INICIANDO PROCESSO {i+1} de {len(lista_webhook)} - {item}')
        # if item['produto_consumo'] != 'Consumo (Itens de consumo interno)': continue

        numero_nf = item["numero_da_nota"]
        cnpj = str(item["cnpj_emissor"]).replace('.', '').replace('-', '').replace('/', '')
        valor = str(f'{item["valor"]:.2f}')

        check = f'{numero_nf} - {cnpj} - {valor}'
        logger.informar(f'{check}')
        item['check'] = check

        if not checar_existencia_banco_recebidas(item['check']):
            lancar_banco_Recebidas(item)
            logger.informar(f"Nota Fiscal salva na coleção 'Recebidas' - {item}")


        sucesso = dealer(item)
        if sucesso == 'proxima':
            matar_chrome()

            transaction.addItem(status=runner.TransactionItemStatus.ERROR, value={"ID": item['id_pro'], 'CNPJ': cnpj, 'Empresa': item['fornecedor'], 'Número da nota': item['numero_da_nota']}, message=f'Navegador não encontrado')
            continue

        if sucesso is True:
            resultado = consultar_nota_fiscal(numero_nf, cnpj)
            logger.informar(resultado)
            item_encontrado = next((item_res for item_res in resultado if str(item_res["Numero_Codigo"]) == str(item['codigo_nf'])), None)

            if item_encontrado:
                dclick.holmes.assumir_tarefa(item['id_atv'])
                dclick.holmes.tomar_acao_tarefa(item['id_atv'], "Flow_06upot2", [{"id":"cbe659e0-284d-11f1-8375-ff18f80bc8ce", "value": item['codigo_nf']}])
                # remover_webhook(item['id_web']) ###

                atualizar_item_recebidas(check, {"status": "finalizado"})
                lancar_banco_Lancadas(item)
                logger.informar(f"Nota Fiscal salva na coleção 'Lançadas' - {item}")
                transaction.addItem(status=runner.TransactionItemStatus.SUCCESS, value={"ID": item['id_pro'], 'CNPJ': cnpj, 'Empresa': item['fornecedor'], 'Número da nota': item['numero_da_nota']},)

            else:
                erro = 'NF LANÇADA, MAS CÓDIGO NÃO CONSTA NO BANCO DEALER'
                dclick.holmes.assumir_tarefa(item['id_atv'])
                dclick.holmes.tomar_acao_tarefa(item['id_atv'], "Flow_1ra7z8x", [{"id":"ad5838a0-2ebe-11f1-b487-6f6b3620544c", "value": "NF LANÇADA MAS CÓDIGO NÃO CONSTA NO BANCO DEALER"}, {'id':"cbe659e0-284d-11f1-8375-ff18f80bc8ce", "value": item['codigo_nf']}])
                atualizar_item_recebidas(check, {"status": "pendenciado"})

                item['erro'] = erro
                lancar_banco_Erro(item)
                atualizar_item_recebidas(check, {"status": "finalizado"})
                logger.informar(erro)
                atualizar_item_recebidas_completo(item['check'], item)
                criar_e_preencher_excel(WRITER, 'ERRO', [item['check'], 'Consultar Código de lançamento no Banco', item['id_pro'], 'Lançada, erro na finalização', f'Codigo gerado no lançamento {item['codigo_nf']} não encontrado no banco', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])

                transaction.addItem(status=runner.TransactionItemStatus.ERROR, value={"ID": item['id_pro'], 'CNPJ': cnpj, 'Empresa': item['fornecedor'], 'Número da nota': item['numero_da_nota']}, message=f'ERRO: {erro}')

        else:
            erro = item['erro']
            dclick.holmes.assumir_tarefa(item['id_atv'])
            dclick.holmes.tomar_acao_tarefa(item['id_atv'], "Flow_1ra7z8x", [{"id":"ad5838a0-2ebe-11f1-b487-6f6b3620544c", "value": erro}, {'id':"cbe659e0-284d-11f1-8375-ff18f80bc8ce", "value": 'erro'}])
            atualizar_item_recebidas(check, {"status": "pendenciado"})
            transaction.addItem(status=runner.TransactionItemStatus.ERROR, value={"ID": item['id_pro'], 'CNPJ': cnpj, 'Empresa': item['fornecedor'], 'Número da nota': item['numero_da_nota']}, message=f'ERRO: {erro}')

        logger.informar(f' ----- FINALIZANDO PROCESSO {i+1} de {len(lista_webhook)}')
        matar_chrome()




if __name__ == '__main__':
    logger.informar('Starting the robot...')
    lista_webhook = extrair_processos.resgatar_processos_holmes()

    transaction = runner.create_transaction(key='resgate_processo_holmes', label='Resgate de Processos do Holmes', status=runner.TransactionStatus.RUNNING, total_items=len(lista_webhook))

    # sys.excepthook = show_exception_and_exit

    try:
        main_processamento(lista_webhook, transaction)
        transaction.finish(status=runner.FinalTransactionStatus.SUCCESS, total_items=len(lista_webhook))
    except Exception as e:
        transaction.finish(status=runner.FinalTransactionStatus.FAILED, message=e, total_items=len(lista_webhook))
        show_exception_and_exit(e)


    email_sucesso()