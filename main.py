import src.infos
from adt.dealer_process import *
# from dclick.holmes.webhook import remover_webhook
import datetime

def main_processamento():

    logger.informar('EXECUTANDO MAIN_PROCESSAMENTO')
    excel_inicio(WRITER)

    lista_webhook = [{
    'id_pro': '6a876ab36045d77007afd409',
    'id_atv': '6a876b28931e6252c15e7348',
    'id_web': 8974,
    'data_modificacao': datetime.datetime(2026,
    8,
    20,
    18,
    1,
    38),
    'data_chegada': '20082026',
    'numero_da_nota': 717222,
    'valor': 740.35,
    'produto_consumo': 'Consumo (Itens de consumo interno)',
    'item_consumo': 'MATERIAL DE CONSUMO',
    'chave': '23260824073694000589550000007172221021578255',
    'filial': 'Silcar - Matriz',
    'serie': '0',
    'tipo_nf': 'NFe - Terceiros',
    'cpf_cnpj': '00324601000150',
    'cnpj_emissor': '24073694000589',
    'fornecedor': 'CIL   COMERCIO DE INFORMATICA LTDA',
    'situacao': None,
    'tem_rateio': 'Não',
    'observacao': 'teste',
    'razao_social': 'MUCURIPE VEIC. COM. E SERVS. LTDA',
    'nfse_servico': None,
    'centro_de_custo': 'TI',
    'data_de_emissao': '2026-08-14T00:00:00.000Z',
    'vencimento': '2026-08-31T00:00:00.000Z',
    'titulo': 'DUPLICATA',
    'nome_fantasia_emissor': 'CIL   COMERCIO DE INFORMATICA LTDA',
    'razao_social_emissor': 'CIL   COMERCIO DE INFORMATICA LTDA',
    'indicador_de_presenca': '2 - Não presencial, pela internet',
    'natureza_de_operacao_servico': 'COMPRA DE MATERIAL DE CONSUMO',
    'conta_gerencial': 'COPA E COZINHA',
    'quantidade_vencimentos': '02',
    'quantidade_itens': None,
    'f_i_percentual_do_rateio': None,
    'pecas_percentual_do_rateio': None,
    'juridico_percentual_do_rateio': None,
    'consorcio_percentual_do_rateio': None,
    'acessorios_percentual_do_rateio': None,
    'venda_direta_percentual_do_rateio': None,
    'administracao_percentual_do_rateio': None,
    'novos_percentual_do_rateio': None,
    'seminovos_percentual_do_rateio': None,
    'assistencia_tecnica_percentual_do_rateio': None,
    'funilaria_e_pintura_percentual_do_rateio': None,
    'administracao_adt_percentual_do_rateio': None,
    'venda_internet_vdi_percentual_do_rateio': None,
    'data_vencimento_1': '31/08/2026',
    'data_vencimento_2': '29/09/2026',
    'item_01': 'MATERIAL DE CONSUMO'
    }]
    
    # sucesso = dealer(item)

    
    # caminho = r'C:\Users\adtsa\Downloads\26260806779994000172550010001220231609089232.xml'
    # xml = extrator_xml.LerXML(str(caminho))
    # dados = xml.encontrar_dados_xml()
    # logger.informar(f"XML lido com sucesso: {dados}")




    # ps1_path = r"C:\dclick\bots\dclick-webhook-notificacao-holmes\scripts\run.ps1" ###GARANTIR WEBHOOK SEMPRE ABERTO
    # subprocess.Popen(["powershell", "-ExecutionPolicy", "Bypass", "-File", ps1_path])

    # lista_webhook = extrair_processos.resgatar_processos_holmes()
    # logger.informar(f'Total de Processos {len(lista_webhook)}: {lista_webhook}')

    # lista_webhook = list(recebidas.find({'webhook_dados.id_pro': "6a03591fea2bd9a55fc39171"}))
    # logger.informar(resultado1)

    for i, item in enumerate(lista_webhook):
        logger.informar(f' ----- INICIANDO PROCESSO {i+1} de {len(lista_webhook)} - {item}')

        # lista = ['6a83385a83d4efcf6a7b195a', '6a8342b00df8b0e410ae4631', '6a83444a8849cc6c3caaf266', '6a83457a62a3dbf04c2eb76d']
        # continue
        # if item['id_pro'] != "6a83385a83d4efcf6a7b195a": continue
        # # if item['id_pro'] not in lista: continue
        if item ['id_pro'] != "6a876ab36045d77007afd409": continue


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
            continue
        # sucesso = True
        # item['codigo_nf'] = '2186330'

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

        else:
            erro = item['erro'] 
            dclick.holmes.assumir_tarefa(item['id_atv'])
            dclick.holmes.tomar_acao_tarefa(item['id_atv'], "Flow_1ra7z8x", [{"id":"ad5838a0-2ebe-11f1-b487-6f6b3620544c", "value": erro}, {'id':"cbe659e0-284d-11f1-8375-ff18f80bc8ce", "value": 'erro'}])
            atualizar_item_recebidas(check, {"status": "pendenciado"})
            
        matar_chrome()


if __name__ == '__main__':
    logger.informar('Starting the robot...')
    sys.excepthook = show_exception_and_exit

    main_processamento()

    email_sucesso()