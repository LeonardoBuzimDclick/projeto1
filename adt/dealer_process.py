from src.infos import *
import functools


def retry(vezes=3, espera=2):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            ultimo_erro = None
            for tentativa in range(1, vezes + 1):
                logger.informar(f"[{func.__name__}] Iniciando tentativa {tentativa}/{vezes}")
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    ultimo_erro = e
                    logger.informar(f"[{func.__name__}] Tentativa {tentativa}/{vezes} falhou: {e}")
                    matar_chrome()
                    if tentativa < vezes:
                        sleep(espera)
            raise RuntimeError(f"[{func.__name__}] Todas as tentativas falharam") from ultimo_erro
        return wrapper
    return decorator



def check_usuario(navegador, filial, clicar = False):

    if clicar is False:
        iframe = navegador.encontrar("//iframe[contains(@src,'WP_Fluxo')]")
        navegador.alterar_frame(iframe)

        navegador.encontrar(f"//table[@id='TABLEMENU']//span[@id='TXTUSUARIOONLINE']").clicar()
    navegador.encontrar(f"input#BTNFILTROSELECAO").clicar()

    context = navegador.encontrar('//html/body/div[4]/div[2]/iframe')
    navegador.alterar_frame(context)

    navegador.encontrar(f"input#BTNDESMARCARTODOS").clicar(); sleep(0.4)

    elemento = navegador.encontrar('select#vDISPONIVEL')
    elemento.select.select_by_visible_text(filial); sleep(0.8)

    navegador.encontrar(f"input#BTNMARCARITEM").clicar(); sleep(0.3)
    navegador.encontrar(f"input#IMGCONFIRMAR").clicar()

    navegador.driver.switch_to.parent_frame()
    sleep(7)

    if clicar is not False:
        try:
            elemento = navegador.encontrar(f"input#vDELETE_0001")
            elemento.aguardar_visibilidade(5)
            elemento.clicar()
            navegador.encontrar(f"textarea#vLOGEVENTO_OBSERVACAO").digitar('ok')
            navegador.encontrar(f"input#IMGCONFIRMA").clicar()
        except:
            pass

        navegador.driver.switch_to.parent_frame(); sleep(2)




# @retry(vezes=3, espera=10)
def dealer(item):

    navegador, empresa = login_dealer(item['cpf_cnpj'])
    if navegador == 'erro':
        # processo(doc, dados_xml, modo, empresa, '000000', check, item) ###
        raise

    sucesso = True
    cod_lancamento = 000000

    navegador, resposta = processo_nf(navegador, item)
    atualizar_item_recebidas_completo(item['check'], item)
    
    if resposta == 'proxima':
        criar_e_preencher_excel(WRITER, 'INTERROMPIDO', [item['check'], 'Processar NF', item['id_pro'], 'INTERROMPIDA', 'NF não encontrada na etapa de Processar NF', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        return resposta

    elif resposta == 'erro':
        item['codigo_nf'] = cod_lancamento
        item['erro'] = item['resultado_processamento']
        atualizar_item_recebidas(item['check'], {'status': 'erro', 'resposta': item['resultado_processamento']})
        criar_e_preencher_excel(WRITER, 'ERRO', [item['check'], 'Processar NF', item['id_pro'], 'Erro ao Processar NF', f'Alerta Dealer: {item['resultado_processamento']}', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        return False

    elif resposta == 'excecao':
        item['codigo_nf'] = cod_lancamento
        item['erro'] = item['resultado_processamento']
        atualizar_item_recebidas(item['check'], {'status': 'excecao', 'resposta': item['resultado_processamento']})
        criar_e_preencher_excel(WRITER, 'INTERROMPIDO', [item['check'], 'Processar NF', item['id_pro'], 'Exceção ao Processar NF', f'Alerta Dealer: {item['resultado_processamento']}', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        email_alerta(f'Informações NF: {item['check']}\nProcesso:{item['id_pro']}\nALERTA:{item['resultado_processamento']}', item['filial'])
        return False

    elif resposta == 'tratada':
        criar_e_preencher_excel(WRITER, 'SUCESSO', [item['check'], 'Processar NF', item['id_pro'], 'Processada anteriormente. Tentando seguir', f'Botão "Processar" não disponível para acessar NF', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])

    else:
        criar_e_preencher_excel(WRITER, 'SUCESSO', [item['check'], 'Processar NF', item['id_pro'], 'Processada', f'Mensagem Dealer: {item['resultado_processamento']}', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        pass

    #-----------------------------------------------------

    navegador, resposta = lancamento_nf(navegador, item)
    atualizar_item_recebidas_completo(item['check'], item)

    if resposta == 'erro':
        item['codigo_nf'] = cod_lancamento
        item['erro'] = item['resultado_processamento']
        atualizar_item_recebidas(item['check'], {'status': 'erro', 'resposta': item['resultado_processamento']})
        criar_e_preencher_excel(WRITER, 'ERRO', [item['check'], 'Lançamento NF', item['id_pro'], 'Erro ao Processar NF', f'Alerta Dealer: {item['resultado_processamento']}', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        return False

    elif resposta == 'tratada':
        criar_e_preencher_excel(WRITER, 'SUCESSO', [item['check'], 'Lançar NF', item['id_pro'], 'Lançada anteriormente. Tentando seguir', f'Status de NF já "Emitida"', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])

    else:
        criar_e_preencher_excel(WRITER, 'SUCESSO', [item['check'], 'Lançamento NF', item['id_pro'], 'Lançada', f'Mensagem Dealer: {item['resultado_processamento']}', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])

    #-----------------------------------------------------

    '''navegador, resposta  = confirmar_nf(navegador, item)
    atualizar_item_recebidas_completo(item['check'], item)

    # if resposta == 'proxima':
    #     criar_e_preencher_excel(WRITER, 'INTERROMPIDO', [item['check'], 'Confirmar NF', item['id_pro'], 'INTERROMPIDA', 'NF não encontrada na etapa de Confirmar NF', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
    #     return

    if resposta == 'erro':
        item['erro'] = item['resultado_confirmar']
        atualizar_item_recebidas(item['check'], {'status': 'erro', 'resposta': item['resultado_confirmar']})
        criar_e_preencher_excel(WRITER, 'ERRO', [item['check'], 'Confirmar NF', item['id_pro'], 'Erro ao Confirmar NF', f'Alerta Dealer: {item['resultado_confirmar']}', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        return False

    elif resposta == 'nenhuma':
        item['erro'] = item['resultado_confirmar']
        atualizar_item_recebidas(item['check'], {'status': 'interrompida', 'resposta': item['resultado_confirmar']})
        criar_e_preencher_excel(WRITER, 'INTERROMPIDA', [item['check'], 'Confirmar NF', item['id_pro'], 'Interrompido', item['resultado_confirmar'], item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        return False

    else:
        criar_e_preencher_excel(WRITER, 'SUCESSO', [item['check'], 'Confirmar NF', item['id_pro'], 'Confirmada', f'Mensagem Dealer: {item['resultado_confirmar']}', item], ['CHECK', 'ETAPA', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])'''


    return sucesso




def login_dealer(cnpj):

    navegador = bot.navegador.Chrome(60)
    dclick.dealernet.login(navegador, 'JARVIS.DCLICK2', 'Adtsa2025!@#1')

    navegador.focar_aba(titulo='DealerNet WF')

    logger.informar(f"Empresa buscada {cnpj}") ###

    nome_empresa_xpath, nome_filial_xpath = separar_empresa_filial(cnpj)
    logger.informar(f"Empresa encontrada {nome_empresa_xpath} - {nome_filial_xpath}") ###

    if nome_empresa_xpath == 'erro':
        erro = f"Erro: CNPJ não mapeado no Delaer: {cnpj}"
        logger.informar(erro)
        navegador.driver.quit()
        navegador.driver.service.stop()
        return 'erro', erro

    check_usuario(navegador, nome_filial_xpath)
    check_usuario(navegador, nome_filial_xpath, True)

    navegador.focar_aba(titulo='DealerNet WF')

    if cnpj != '41341427000130':
        try:
            elemento = navegador.encontrar('//button[@id="ext-gen83"]')
            elemento.clicar(); sleep(3)

            elemento = navegador.encontrar(f"//span[normalize-space(.)='{nome_empresa_xpath}']")
            elemento.hover(); sleep(1)
            elemento = navegador.encontrar(f"//span[normalize-space(.)='{nome_filial_xpath}']")
            elemento.clicar(); sleep(4)


        except:
            erro = f"Erro: Empresa / Filial nao encontrada: {nome_filial_xpath}"
            logger.informar(erro)
            navegador.driver.quit()
            navegador.driver.service.stop()
            return 'erro', erro



    return navegador , nome_empresa_xpath




def processo_nf(navegador, item):

    if item['produto_consumo'] == 'Consumo (Itens de consumo interno)':
        return processo_nf_avulso(navegador, item)

    elif item['produto_consumo'] ==  'Estoque (Itens de estoque para revender)':
        return processo_nf_produto(navegador, item)
    
    else:
        logger.informar("Produto Consumo não mapeado")
        item['resultado_processamento'] = "Produto Consumo não mapeado"
        return navegador, 'erro'


def processo_nf_avulso(navegador, item):

    dclick.dealernet.menus.selecionar_opcao_menu(navegador, ["XML - Importação", "Nota Fiscal de Item Avulso"], Localizadores_menus.INTEGRACAO)

    navegador = selec_nf_dealer_cadastro(navegador, item, True)
    if navegador == None:
        logger.informar('Avançando para próxima NF')
        # criar_e_preencher_excel(WRITER, 'ERRO', [check, modo, 'SERA REPROCESSADA', 'INTERROMPIDA', 'ERRO: NF NÃO ENCONTRADA NO DEALER', dados_xml], ['CHECK', 'MODALIDADE', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        return navegador, 'proxima'

    sleep(2)

    '''# navegador.encontrar("input#vITEMAVULSO_CODIGO").digitar('TEste')
    navegador.encontrar("//img[@id='PROMPT_ITEMAVULSO_CODIGO']").clicar()
    context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
    navegador.alterar_frame(context); sleep(1)

    elemento = navegador.encontrar('input#vITEMAVULSO_DESCRICAO')
    logger.informar(f"Preenchendo - Item do produro")
    elemento.clicar(); sleep(0.3)
    elemento.digitar('teste'); sleep(1)

    try:
        navegador.encontrar("input#vLINKSELECTION_0001").aguardar_visibilidade(6)
        elemento = navegador.encontrar("input#vLINKSELECTION_0001")
        logger.informar(f"Selecionando codigo XML {valor_item}")
        elemento.clicar(); sleep(0.3)
    except:
        erro = f'Erro: Codigo XML não disponível para seleção: {valor_item}'
        item['erro'] = erro
        matar_chrome()
        return erro, False

    # navegador.encontrar("input#vCONTAGERENCIAL_CODIGO").digitar('TEste')
    navegador.encontrar("//img[@id='PROMPT_CONTAGERENCIAL_CODIGO_CONTAGERENCIAL_DESCRICAO']").clicar()
    context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
    navegador.alterar_frame(context); sleep(1)

    elemento = navegador.encontrar('input#vCONTAGERENCIAL_IDENTIFICADOR')
    logger.informar(f"Preenchendo - Item do produro")
    elemento.clicar(); sleep(0.3)
    elemento.digitar('teste'); sleep(1)

    try:
        navegador.encontrar("input#vLINKSELECTION_0001").aguardar_visibilidade(6)
        elemento = navegador.encontrar("input#vLINKSELECTION_0001")
        logger.informar(f"Selecionando codigo XML {valor_item}")
        elemento.clicar(); sleep(0.3)
    except:
        erro = f'Erro: Codigo XML não disponível para seleção: {valor_item}'
        item['erro'] = erro
        matar_chrome()
        return erro, False

    navegador.encontrar("input#vSELVEICULO_CHASSI").digitar('TEste')

    navegador.encontrar('select#vDEPARTAMENTO_CODIGO').select.select_by_visible_text('PECAS'); sleep(0.5)


    navegador.encontrar("select#vDEPARTAMENTO_CODIGO").digitar('TEste')'''

    navegador, resposta = linhas_item_avulso(navegador, item)
    navegador.alterar_timeout()
    if resposta == 'erro':
        return navegador, 'erro'

    elemento = navegador.encontrar("input#BTNCONFIRMAR")
    logger.informar(f"Clicando Confirmar")
    elemento.hover(); sleep(0.3)
    elemento.clicar()

    try:
        navegador.encontrar('input#BTNPROCESSAR').aguardar_clicavel(120);sleep(3)
        logger.informar(f"Clicando Processar")
        navegador.encontrar('input#BTNPROCESSAR').clicar()
        
    except:
        logger.informar(f'NF já tratada. Sem botão de Processar')
        item['resultado_processamento'] = 'NF já tratada. Sem botão de Processar'
        # matar_chrome()
        return navegador, "tratada"

    navegador.encontrar('select#vNOTAFISCAL_GRUPOMOVIMENTO').select.select_by_visible_text("Compra")

    try:
        navegador.encontrar('select#vPESSOA_TIPOPESSOA').select.select_by_visible_text("Transportadora")
    except:
        elemento = navegador.encontrar("//table[@id='TABLEMAIN']//span[@id='gxErrorViewer'][.//div[text()]]")
        #elemento.aguardar_visibilidade(15)
        resultado_final = elemento.texto
        logger.informar(f"Feedback final2: { resultado_final }")
        erro = f'Erro: {resultado_final}'

        item['resultado_processamento'] = erro

        # matar_chrome()

        return navegador, "erro"

    navegador.encontrar('input#NATOPE').clicar()
    frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
    navegador.alterar_frame(frame)
    navegador.encontrar('select#vNOTAFISCAL_NATUREZAOPERACAOCOD').select.select_by_visible_text("COMPRA DE MATERIAL DE CONSUMO")
    navegador.encontrar('input#CONFIRMAR').clicar()

    navegador.driver.switch_to.parent_frame(); sleep(0.5)
    # frame = navegador.encontrar("") #1
    #navegador.alterar_frame("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")

    navegador.encontrar('input#TIPODOC').clicar()
    frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
    navegador.alterar_frame(frame)
    navegador.encontrar('select#vNOTAFISCAL_TIPODOCUMENTOCOD').select.select_by_visible_text("NF-E - NOTA FISCAL ELETRONICA")
    navegador.encontrar('input#CONFIRMAR').clicar()

    navegador.driver.switch_to.parent_frame(); sleep(0.5)

    navegador.encontrar("img#IMGPROMPTCG").clicar()
    frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
    navegador.alterar_frame(frame)

    logger.informar(f"Selecionando Conta Gerencial")
    navegador.encontrar('input#vCONTAGERENCIAL_DESCRICAO').digitar(item['conta_gerencial']); sleep(3)

    try:
        elemento = navegador.encontrar('input#vLINKSELECTION_0001')
        logger.informar(f"Clicando Conta Gerencial")
        elemento.clicar(); sleep(1)
    except:
        logger.informar(f"Conta Gerencial não localizada: {item['conta_gerencial']}")
        item['erro'] = f"Conta Gerencial não localizada: {item['conta_gerencial']}"
        return navegador, 'erro'

    # navegador.driver.switch_to.parent_frame()

    navegador.driver.switch_to.default_content(); sleep(1)
    # bot.teclado.apertar("tab")
    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
    navegador.alterar_frame(context)


    navegador.encontrar('select#vNOTAFISCAL_DEPARTAMENTOCOD').select.select_by_visible_text("PECAS")

    navegador.encontrar('select#vNOTAFISCAL_CONDICAOPAGAMENTOCOD').select.select_by_visible_text("PARCELAS VARIADAS OUTRAS")

    navegador.encontrar('select#vAGENTECOBRADOR_CODIGO').select.select_by_visible_text("CARTEIRA")

    # navegador.encontrar('select#vTRIBUTOICMSST').select.select_by_visible_text("123 ICMS ST - COMPRA PECAS")
    # navegador.encontrar('select#vTRIBUTOICMSNORMAL').select.select_by_visible_text("147 ICMS NORMAL - COMPRA PECAS")

    # try: 
    #     navegador.alterar_timeout(5)
    #     navegador.encontrar('select#vNOTAFISCALITEM_ESTOQUECOD').select.select_by_visible_text("PE - PEÇAS E ACESSÓRIOS")
    # except: pass
    # navegador.alterar_timeout()

    # navegador.encontrar('input#vFLAGTODOS').clicar()
    caixa = navegador.encontrar('input#vISUTILIZAREGRATRIBUTOICMSPISCOFINS')
    if not caixa.selecionado:
        caixa.clicar()


    navegador.encontrar('input#IMGPROCESSAR').clicar() ###
    sleep(5)

    elemento = navegador.encontrar("//table[@id='TABLE1']//span[@id='gxErrorViewer'][.//div[text()]]")
    #elemento.aguardar_visibilidade(15)
    resultado_final = elemento.texto
    logger.informar(f"Feedback final Cadastro: { resultado_final }")

    item['resultado_processamento'] = resultado_final

    if "Empresa não Aceita lançamento de Nota Fiscal de Compra sem Pedido" in resultado_final or "Erro na emissão da nota fiscal" in resultado_final or 'Erro:' in resultado_final:
        return navegador, "excecao"

    else: 
        return navegador, 'sucesso'


    pass


def linhas_item_avulso(navegador, item):

    # sleep(30)
    dados_nf = recuperar_doc_process(
        item['id_pro'],
        numero_nf=item['numero_da_nota'],
        cnpj_fornecedor=item['cnpj_emissor'],
    )


    linhas = navegador.procurar("//table[@id='GridintxmlContainerTbl']//tbody/tr")
    navegador.alterar_timeout(20)
    
    for i, linha in enumerate(linhas):
        logger.informar(f'Linha Item Avulso {i+1} de {len(linhas)}')

        # chave_item = f"item_{i+1:02d}" #Foi solicitado extrair o xml mas chegaram a conclusão que o xml não serviria
        chave_item = f"item_01"
        valor_item = dados_nf.get(chave_item)

        if valor_item is None:
            logger.alertar(f"Linha {i+1} não possui Item correspondente no Dealer. Verificar Items Avulso enviados no Processo")
            item['resultado_processamento'] = f"Linha {i+1} não possui Item correspondente no Dealer. Verificar Items Avulso enviados no Processo"
            return navegador, 'erro'
            

        btn_update = linha.encontrar(".//input[contains(@id,'UPDATE_')]")

        codigo_nf = linha.encontrar(".//span[contains(@id,'VEICULONOTAFISCAL_CODIGO')]").texto
        integracao_xml_nf_codigo = linha.encontrar(".//span[contains(@id,'INTEGRACAOXMLNF_CODIGO')]").texto
        integracao_xml_nf_item_codigo = linha.encontrar(".//span[contains(@id,'INTEGRACAOXMLNFITEMAVULSO_CODIGO')]").texto
        btn_rateio = linha.encontrar(".//input[contains(@id,'RATEIO_')]")
        codigo_xml = linha.encontrar(".//span[contains(@id,'PRODUTOCODXML')]").texto
        codigo_item_avulso = linha.encontrar(".//input[contains(@id,'ITEMAVULSOCOD')]")
        codigo_item_avulso_select = linha.encontrar(".//input[contains(@id,'vPROMPT_')]")
        btn_prompt_item = linha.encontrar(".//input[contains(@id,'PROMPT_')]")
        descricao_item_avulso = linha.encontrar(".//span[contains(@id,'ITEMAVULSODESC')]").texto
        produto_xml = linha.encontrar(".//span[contains(@id,'PRODUTOXML')]").texto
        codigo_ncm = linha.encontrar(".//input[contains(@id,'NCMCOD')]")
        btn_prompt_ncm = linha.encontrar(".//input[contains(@id,'PROMPTNCM')]")
        descricao_ncm = linha.encontrar(".//span[contains(@id,'NCMDES')]").texto
        chassi = linha.encontrar(".//input[contains(@id,'CHASSI')]")
        btn_prompt_chassi = linha.encontrar(".//input[contains(@id,'PROMPTCHASSI')]")
        pedido = linha.encontrar(".//span[contains(@id,'PEDIDOCOMPRA_CODIGO')]").texto
        pedido_item = linha.encontrar(".//span[contains(@id,'PEDIDOCOMPRAITEM_CODIGO')]").texto
        status = linha.encontrar(".//img[contains(@id,'BTPROCESSAR')]")
        conta_gerencial = linha.encontrar(".//input[contains(@id,'CONTAGERENCIALCOD')]")
        btn_prompt_conta = linha.encontrar(".//input[contains(@id,'PROMPTCONTA')]")
        descricao_conta = linha.encontrar(".//span[contains(@id,'CONTAGERENCIALDESCRICAO')]").texto
        departamento = linha.encontrar(".//select[contains(@id,'DEPARTAMENTOCOD')]")

        logger.informar(f"Cod Item Localizado: {codigo_item_avulso.atributos["value"]}")

        # if int(codigo_item_avulso.atributos["value"]) == 0:
        if True:
            logger.informar(f"Abrindo Codigo de Item")
            codigo_item_avulso_select.hover()
            codigo_item_avulso_select.clicar()
            # codigo_item_avulso.limpar()

            frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
            navegador.alterar_frame(frame)

            logger.informar(f"Selecionando Codigo Item")
            # navegador.encontrar('input#vITEMAVULSO_DESCRICAOAUX').digitar(valor_item); sleep(3)
            navegador.encontrar('input#vITEMAVULSO_DESCRICAOAUX').digitar(item['item_consumo']); sleep(3) # adaptado padronizado

            try:
                elemento = navegador.encontrar('input#vLINKSELECTION_0001')
                logger.informar(f"Clicando Codigo Item")
                elemento.clicar(); sleep(1)
            except:
                logger.informar(f"Codigo Item não localizado: {valor_item}")
                item['erro'] = f"Codigo Item não localizado: {valor_item}"
                return navegador, 'erro'

            # navegador.driver.switch_to.parent_frame()

            navegador.driver.switch_to.default_content(); sleep(0.5)
            # bot.teclado.apertar("tab")
            context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
            navegador.alterar_frame(context)

            btn_prompt_conta.clicar()
            frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
            navegador.alterar_frame(frame)

            logger.informar(f"Selecionando Conta Gerencial")
            navegador.encontrar('input#vCONTAGERENCIAL_DESCRICAO_OUT').digitar(item['conta_gerencial']); sleep(3)

            try:
                elemento = navegador.encontrar('input#vLINKSELECTION_0001')
                logger.informar(f"Clicando Conta Gerencial")
                elemento.clicar(); sleep(1)
            except:
                logger.informar(f"Conta Gerencial não localizada: {item['conta_gerencial']}")
                item['erro'] = f"Conta Gerencial não localizada: {item['conta_gerencial']}"
                item['resultado_processamento'] = item['erro']
                return navegador, 'erro'

            # navegador.driver.switch_to.parent_frame()

            navegador.driver.switch_to.default_content(); sleep(1)
            # bot.teclado.apertar("tab")
            context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
            navegador.alterar_frame(context)

            departamento_selec = de_para_holmes(item["centro_de_custo"])

            departamento.select.select_by_visible_text(departamento_selec); sleep(0.5)


        # btn_update.clicar()
        # resposta, navegador = selec_item_avulso(navegador, item)
        # if "Erro:" in resposta:
        #     item['erro'] = resposta
        #     return navegador, 'erro'

    return navegador, 'sucesso'

def selec_item_avulso(navegador, valor_item):
    navegador.encontrar('//input[@id="PROMPPRODUTO"]').clicar()

    context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
    navegador.alterar_frame(context); sleep(1)

    elemento = navegador.encontrar('input#vITEMAVULSO_DESCRICAOAUX')
    logger.informar(f"Preenchendo - Item do produro")
    elemento.clicar(); sleep(0.3)
    elemento.digitar('Teste'); sleep(1)

    try:
        navegador.encontrar("input#vLINKSELECTION_0001").aguardar_visibilidade(6)
        elemento = navegador.encontrar("input#vLINKSELECTION_0001")
        logger.informar(f"Selecionando codigo XML {valor_item}")
        elemento.clicar(); sleep(0.3)
    except:
        erro = f'Erro: Codigo XML não disponível para seleção: {valor_item}'
        # matar_chrome()
        return erro, navegador

    navegador.driver.switch_to.default_content(); sleep(1)
    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
    navegador.alterar_frame(context); sleep(1)

    navegador.encontrar('//input[@id="TRN_ENTER"]').clicar()

    elemento = navegador.encontrar("//table[@id='TABLEMAIN']//span[@id='gxErrorViewer'][.//div[text()]]")
    #elemento.aguardar_visibilidade(15)
    resultado_final = elemento.texto
    logger.informar(f"Feedback associação pedido XML: { resultado_final }")

    # navegador.voltar()
    navegador.encontrar('input#TRN_CANCEL').clicar()
    sleep(2)
    return 'continuar', navegador


def processo_nf_produto(navegador, item):

    dclick.dealernet.menus.selecionar_opcao_menu(navegador, ["XML - Importação", "Nota Fiscal de Produto"], Localizadores_menus.INTEGRACAO)

    navegador = selec_nf_dealer_cadastro(navegador, item, True)
    if navegador == None:
        logger.informar('Avançando para próxima NF')
        # criar_e_preencher_excel(WRITER, 'ERRO', [check, modo, 'SERA REPROCESSADA', 'INTERROMPIDA', 'ERRO: NF NÃO ENCONTRADA NO DEALER', dados_xml], ['CHECK', 'MODALIDADE', 'ID_PROCESSO', 'STATUS', 'MOTIVO', 'DADOS NF'])
        return navegador, 'proxima'

    sleep(2)
    # return navegador, 'sucesso'

    linhas = navegador.procurar("//table[@id='GridintxmlContainerTbl']//tbody/tr")
    total_linhas = len(linhas)
    logger.informar(total_linhas)

    cont = 0
    while True:
        cont +=1
        if cont > total_linhas+1:
            break

        retorno, navegador_ret = linhas_pedido(navegador, item)
        navegador = navegador_ret
        # retorno = 'fim' ###

        if retorno == 'fim':
            break
        elif 'Erro:' in retorno:
            item['resultado_processamento'] = retorno
            return navegador, 'erro'
        else:
            continue

    try:
        navegador.encontrar('input#BTNPROCESSAR').aguardar_clicavel(10)
        navegador.encontrar('input#BTNPROCESSAR').clicar()
    except:
        logger.informar(f'NF já tratada. Sem botão de Processar')
        item['resultado_processamento'] = 'NF já tratada. Sem botão de Processar'
        # matar_chrome()
        return navegador, "tratada"

    navegador.encontrar('select#vNOTAFISCAL_GRUPOMOVIMENTO').select.select_by_visible_text("Compra")

    try:
        navegador.encontrar('select#vPESSOA_TIPOPESSOA').select.select_by_visible_text("Jurídica")
    except:
        elemento = navegador.encontrar("//table[@id='TABLEMAIN']//span[@id='gxErrorViewer'][.//div[text()]]")
        #elemento.aguardar_visibilidade(15)
        resultado_final = elemento.texto
        logger.informar(f"Feedback final2: { resultado_final }")
        erro = f'Erro: {resultado_final}'

        item['resultado_processamento'] = erro

        # matar_chrome()

        return navegador, "erro"

    navegador.encontrar('input#NATOPE').clicar()
    frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
    navegador.alterar_frame(frame)
    navegador.encontrar('select#vNOTAFISCAL_NATUREZAOPERACAOCOD').select.select_by_visible_text("COMPRA DE PECAS")
    navegador.encontrar('input#CONFIRMAR').clicar()

    navegador.driver.switch_to.parent_frame(); sleep(0.5)
    # frame = navegador.encontrar("") #1
    #navegador.alterar_frame("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")

    navegador.encontrar('input#TIPODOC').clicar()
    frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
    navegador.alterar_frame(frame)
    navegador.encontrar('select#vNOTAFISCAL_TIPODOCUMENTOCOD').select.select_by_visible_text("NF-E - NOTA FISCAL ELETRONICA")
    navegador.encontrar('input#CONFIRMAR').clicar()

    navegador.driver.switch_to.parent_frame(); sleep(0.5)

    navegador.encontrar('input#vNOTAFISCAL_CONTAGERENCIALCOD').limpar()
    navegador.encontrar('input#vNOTAFISCAL_CONTAGERENCIALCOD').digitar('66')

    navegador.encontrar('select#vNOTAFISCAL_DEPARTAMENTOCOD').select.select_by_visible_text("PECAS")

    navegador.encontrar('select#vNOTAFISCALITEM_ESTOQUECOD').select.select_by_visible_text("PE - PEÇAS E ACESSÓRIOS")

    navegador.encontrar('select#vNOTAFISCAL_CONDICAOPAGAMENTOCOD').select.select_by_visible_text("PECAS FABRICA")

    navegador.encontrar('select#vAGENTECOBRADOR_CODIGO').select.select_by_visible_text("CARTEIRA")

    navegador.encontrar('select#vTRIBUTOICMSST').select.select_by_visible_text("123 ICMS ST - COMPRA PECAS")
    navegador.encontrar('select#vTRIBUTOICMSNORMAL').select.select_by_visible_text("147 ICMS NORMAL - COMPRA PECAS")

    navegador.encontrar('input#vFLAGTODOS').clicar()
    caixa = navegador.encontrar('input#vISUTILIZAREGRATRIBUTOICMSPISCOFINS')
    if caixa.selecionado:
        caixa.clicar()

    

    navegador.encontrar('input#IMGPROCESSAR').clicar() ###

    elemento = navegador.encontrar("//table[@id='TABLE1']//span[@id='gxErrorViewer'][.//div[text()]]")
    #elemento.aguardar_visibilidade(15)
    resultado_final = elemento.texto
    logger.informar(f"Feedback final Cadastro: { resultado_final }")

    item['resultado_processamento'] = resultado_final

    if "Empresa não Aceita lançamento de Nota Fiscal de Compra sem Pedido" in resultado_final or 'Erro:' in resultado_final:
        return navegador, "excecao"

    else: return navegador, 'sucesso'




def lancamento_nf(navegador, item):

    navegador, resultado = selec_nf_dealer_lancamento(navegador, item['numero_da_nota'], item['valor'], item['produto_consumo'], item)
    if resultado == None:
        logger.informar(f'Nenhum resultado encontrado na etapa Confirmar NF')
        item['resultado_lancamento'] = 'Nenhum resultado encontrado na etapa Lançar NF'
        return navegador, 'erro'

    if resultado == 'tratada':
        logger.informar(f'Nenhum resultado encontrado na etapa Confirmar NF')
        item['resultado_lancamento'] = 'Status de NF já "Emitida"'
        return navegador, 'tratada'

    if resultado == 'erro':
        return navegador, 'erro'



    navegador.encontrar("input#vNOTAFISCAL_DATACHEGADA").limpar()
    # navegador.encontrar("input#vNOTAFISCAL_DATACHEGADA").clicar()
    sleep(0.3)
    # navegador.encontrar("input#vNOTAFISCAL_DATACHEGADA").digitar(item['data_chegada'])

    navegador.encontrar("input#vNOTAFISCAL_DATAMOVIMENTO").limpar()
    # navegador.encontrar("input#vNOTAFISCAL_DATAMOVIMENTO").clicar()
    # sleep(0.3)
    # navegador.encontrar("input#vNOTAFISCAL_DATAMOVIMENTO").digitar(item['data_chegada'])

    campo_obs = navegador.encontrar("textarea#vNOTAFISCAL_OBSERVACAO")
    obs = campo_obs.texto

    if 'PROCESSO HOLMES:' not in obs:
        campo_obs.limpar()
        campo_obs.digitar(f'PROCESSO HOLMES: {item['id_pro']}\n\n{obs}')
        logger.informar(f'Obs recriada: \nPROCESSO HOLMES: {item['id_pro']}\n\n{obs}')


    if int(item['quantidade_vencimentos'])>1:

        elemento = navegador.encontrar('input#PARCELA')
        logger.informar(f"Clicando Parcelas")
        elemento.hover(); sleep(1)
        elemento.clicar(); sleep(2)

        frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
        navegador.alterar_frame(frame); sleep(1)

        if len(navegador.procurar("//table[@id='GridparcelaContainerTbl']/tbody/tr")) > 1:
            logger.informar('Parcelas já lançadas')

        for i in range(1, int(item['quantidade_vencimentos'])+1):
            if i>1:
                elemento = navegador.encontrar('input#INSERT') ####
                logger.informar(f"clicando inserir")
                elemento.clicar(); sleep(2)

            elemento = navegador.encontrar('input#vTITULO_DATAVENCIMENTO_000'+str(i)) ####
            logger.informar(f"Escrevendo Vencimento - {item[f"data_vencimento_{i}"]}")
            elemento.clicar(); sleep(0.3)
            elemento.digitar(item[f"data_vencimento_{i}"])

            valor_parcela = f"{float(item['valor']) / int(item['quantidade_vencimentos']):.2f}"
            logger.informar(f'Valor da Parcela {i} a ser digitado {valor_parcela}')

            if i != int(item['quantidade_vencimentos']):
                elemento = navegador.encontrar("input#vTITULO_VALOR_000"+str(i)) ####
                logger.informar(valor_parcela)
                elemento.limpar(); sleep(0.3)
                elemento.clicar(); sleep(0.3)
                elemento.digitar(valor_parcela)

            elemento = navegador.encontrar("select#vTITULO_TIPOTITULOCOD_000"+str(i))
            logger.informar(f"Escrevendo Tipo Titulo - {item["titulo"]}")
            elemento.select.select_by_visible_text(item["titulo"])

        elemento = navegador.encontrar("input#BTNCONFIRMAR")
        logger.informar(f"Clicando Confirmar Parcelas")
        elemento.hover(); sleep(1)
        elemento.clicar(); sleep(5)

        navegador.driver.switch_to.parent_frame(); sleep(2)
        # navegador.alterar_frame("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe"); sleep(1)
        bot.teclado.apertar("tab"); sleep(2)


    """elemento = navegador.encontrar('input#CONFIRMA')
    logger.informar(f"Clicando Confirmar")
    elemento.clicar()

    try:
        resultado_final = 'Mensagem Final Dealer:'

        try:
            "Buscando mensagem de alerta"
            elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELRETENCOESContainer_ConfirmPanel']/div[2]")
            elemento.aguardar_visibilidade(15)
            logger.informar(f"Resultado final: { elemento.texto }")
            resultado_final += f'\n{elemento.texto}'

            elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELRETENCOESContainer_ConfirmPanel']/div[3]/span/button") ###
            logger.informar(f"Clicando Confirmar")
            elemento.clicar()
        except:
            pass
        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELContainer_ConfirmPanel']/div[2]")
        elemento.aguardar_visibilidade(25)
        logger.informar(f"Resultado final: { elemento.texto }")
        resultado_final += f'\n{elemento.texto}'

        codigo_nf = re.search(r'(?<=Nota Fiscal código )\d+(?= e número)', resultado_final).group()
        item['codigo_nf'] = codigo_nf

        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELContainer_ConfirmPanel']/div[3]/span/button") ###
        logger.informar(f"Clicando Confirmar")
        elemento.clicar()

        logger.informar(f"resultado_final: {resultado_final}")
        item['resultado_lancamento'] = resultado_final
        pass
        return navegador, 'sucesso'


    except:
        resultado_final= 'MENSAGEM NA FINALIZAÇÃO DO DEALER: '

        elementos = navegador.procurar('//span[@id="gxErrorViewer"]') ###
        # logger.informar(f"{elementos}")

        for i, elem in enumerate(elementos, 1):
            logger.informar(f"--- Elemento erro {i} ---")

            divs = elem.procurar(".//div")
            if not divs:
                logger.informar("Nenhuma mensagem de erro encontrada.")
                continue

            for j, div in enumerate(divs, 1):
                texto = div.texto
                logger.informar(f"Mensagem {i}-{j}: {texto}")
                resultado_final += f'\n{texto}'

        logger.informar(f"resultado_final: {resultado_final}")

        resultado_final = resultado_final.strip().replace('\n', ' ')
        item['resultado_lancamento'] = resultado_final
        return navegador, 'erro'"""

    
    lista_rateio = obter_departamentos_com_rateio(item)
    logger.informar(f"{lista_rateio}")

    if lista_rateio:
        elemento = navegador.encontrar("input#RATEIO") ###
        logger.informar(f"Clicando Rateio")
        elemento.clicar(); sleep(1)

        for i, rateio_lan in enumerate(lista_rateio):

            elemento = navegador.encontrar("input#IMGINSERT") ###
            logger.informar(f"Clicando INSERIR")
            elemento.clicar(); sleep(2)

            if i != len(lista_rateio) - 1:
                elemento = navegador.encontrar("input#vNOTAFISCALRATEIODEP_PERCENTUAL")
                logger.informar(f"Digitando Valor rateio - {rateio_lan["valor"]}")
                elemento.limpar(); sleep(0.3)
                elemento.clicar(); sleep(0.3)
                elemento.digitar(str(rateio_lan["valor"]).replace('.',','))
            else:
                elemento = navegador.encontrar("input#vNOTAFISCALRATEIODEP_PERCENTUAL")
                logger.informar(f"Ultimo Rateio, preenchendo valor automatico - {rateio_lan["valor"]}")
                elemento.hover(); sleep(0.3)

            elemento = navegador.encontrar("select#vNOTAFISCALRATEIODEP_DEPARTAMENTOCOD"); sleep(0.2)
            # for opcao in elemento.select.options:
            #     print(repr(opcao.text))
            logger.informar(f"selecionando Departamento rateio - {rateio_lan["texto_select"]}")
            elemento.clicar(); sleep(0.1)
            try: elemento.select.select_by_visible_text(rateio_lan["texto_select"]); sleep(10)
            except:
                erro = f'Departamento {rateio_lan["texto_select"]} não disponível em Rateio.'

                item['resultado_processamento'] = erro

                return navegador, 'erro'


            elemento = navegador.encontrar("input#CONFIRMAR")
            logger.informar(f"Clicando Confirmar")
            elemento.clicar(); sleep(1)

            navegador.alterar_timeout(3)
            erros = navegador.procurar('span#gxErrorViewer div')
            if erros:
                textos = 'ERRO NO LANÇAMENTO DO RATEIO:'
                textos += " | ".join([erro.texto for erro in erros])
                logger.informar(f'Erros na tela: {textos}')

                elemento = navegador.encontrar("input#FECHAR")
                logger.informar(f"Clicando Fechar")
                elemento.clicar(); sleep(3)

                item['resultado_processamento'] = textos

                navegador.alterar_timeout()
                return navegador, 'erro'
            navegador.alterar_timeout()

            pass

        elemento = navegador.encontrar("input#FECHAR")
        logger.informar(f"Clicando Fechar")
        elemento.clicar(); sleep(3)


    elemento = navegador.encontrar("input#CONFIRMA") ###
    logger.informar(f"Clicando Confirmar")
    elemento.clicar(); sleep(3)

    # try:
    resultado_final = 'Mensagem Final Dealer:'

    try:
        navegador.alterar_timeout(10)
        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELRETENCOESContainer_ConfirmPanel']/div[2]")
        texto_alerta = elemento.texto
        if texto_alerta:
            logger.informar(f"Resultado final: { elemento.texto }")
            resultado_final += f'\nALERTA {elemento.texto}\n'

            elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELRETENCOESContainer_ConfirmPanel']/div[3]/span/button") ###
            logger.informar(f"Clicando Confirmar")
            elemento.clicar()
    except:
        pass

        navegador.alterar_timeout()
    elementos = navegador.procurar('//span[@id="gxErrorViewer"]') ###
    # logger.informar(f"{elementos}")

    resultado_final = ''
    for i, elem in enumerate(elementos, 1):
        navegador.alterar_timeout(10)
        logger.informar(f"--- Elemento erro {i} ---")

        divs = elem.procurar(".//div")
        if not divs:
            logger.informar("Nenhuma mensagem de erro encontrada.")
            continue

        for j, div in enumerate(divs, 1):
            texto = div.texto
            if texto:
                logger.informar(f"Mensagem {i}-{j}: {texto}")
                resultado_final += f'\n{texto}\n'
    
    if resultado_final.strip():
        item['resultado_processamento'] = resultado_final
        return navegador, 'erro'    

    
    navegador.alterar_timeout()

    try:
        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELContainer_ConfirmPanel']/div[2]")
        elemento.aguardar_visibilidade(25)
        resultado_final += f'\n{elemento.texto}'

        codigo_nf = re.search(r'(?<=Nota Fiscal código )\d+(?= e número)', resultado_final).group()
        item['codigo_nf'] = codigo_nf

        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELContainer_ConfirmPanel']/div[3]/span/button") ###
        logger.informar(f"Clicando Confirmar")
        elemento.clicar()

        item['resultado_processamento'] += resultado_final

    except: pass

    logger.informar(f"resultado_final: {resultado_final}")

    resultado_final = resultado_final.strip().replace('\n', '  -  ')
    item['resultado_processamento'] = resultado_final

    if 'erro' in resultado_final.lower() or 'alerta' in resultado_final.lower(): return navegador, 'erro'
    else: return navegador, "sucesso"



def recuperar_doc_process(id_process, baixar=False, numero_nf=None, cnpj_fornecedor=None):
    caminho = f"C:\\dclick\\bots\\bot-lancamento-nfs-pecas-terceiros\\downloads\\{id_process}.xml"

    # Cache hit — só lê, não baixa de novo
    if os.path.exists(caminho) and os.path.getsize(caminho) > 0:
        logger.informar(f"[recuperar_doc_process] XML já em disco: {caminho}")
        if baixar: return caminho
        return _ler_xml(caminho)

    # Cache miss — descobre o document_id
    documento_id = _resolver_document_id(id_process, numero_nf, cnpj_fornecedor)
    if not documento_id:
        logger.informar(f"[recuperar_doc_process] Nenhum XML localizável para {id_process}")
        return None

    url = acessar_documento(documento_id)
    baixar_documento(caminho, url)

    if baixar: return caminho
    return _ler_xml(caminho)


def _ler_xml(caminho):
    xml = extrator_xml.LerXML(str(caminho))
    dados = xml.encontrar_dados_xml()
    logger.informar(f"XML lido com sucesso: {dados}")
    return dados


def _resolver_document_id(id_process, numero_nf=None, cnpj_fornecedor=None):
    # 1) XML anexado ao processo
    try:
        url = f"https://app-api.holmesdoc.io/v1/processes/{id_process}/documents"
        r = requests.get(url, headers={"api_token": TOKEN, "Content-Type": "application/json"})
        r.raise_for_status()
        for doc in r.json().get("documents", []):
            if doc.get("file_name", "").lower().endswith(".xml"):
                logger.informar(f"[processo] XML: {doc['document_id']}")
                return doc["document_id"]
    except Exception as e:
        logger.informar(f"[processo] Falha listando docs: {e}")

    # 2) Fallback: busca por NF + CNPJ
    if numero_nf and cnpj_fornecedor:
        logger.informar(f"[fallback] Buscando NF={numero_nf} / CNPJ={cnpj_fornecedor}")
        doc = encontrar_documento(str(numero_nf), limpar_cnpj(cnpj_fornecedor))
        if doc:
            logger.informar(
                f"[fallback] IDs do doc: "
                f"document_id={doc.get('document_id')} | "
                f"document_version_id={doc.get('document_version_id')} | "
                f"id={doc.get('id')}"
            )
            # /v1/documents/{id} espera o document_id
            doc_id = (
                doc.get("document_id")
                or doc.get("document_version_id")
                or doc.get("id")
            )
            logger.informar(f"[fallback] XML via search: {doc_id}")
            return doc_id

    return None



'''def recuperar_doc_process(id_process, baixar = False):

    url = f'https://app-api.holmesdoc.io/v1/processes/{id_process}/documents'

    headers = {
        "api_token": TOKEN,
        "Content-Type": "application/json"
    }


    response = requests.get(url, headers=headers)
    response.raise_for_status()
    dados = response.json()
    logger.informar(dados)

    documento_id = dados["documents"][0]["document_id"]
    logger.informar(documento_id)

    for documento in dados["documents"]:  # MUDOU
        nome = documento.get("file_name", "")  # MUDOU

        if nome.lower().endswith(".xml"):  # MUDOU
            documento_id = documento["document_id"]  # MUDOU
            logger.informar(documento_id)

            return tratar_documento(id_process, documento_id, baixar)




def tratar_documento(id_process, id_doc, baixar):
    caminho = f"C:\\dclick\\bots\\bot-lancamento-nfs-pecas-terceiros\\downloads\\{id_process}.xml"

    url = acessar_documento(id_doc)
    baixar_documento(caminho, url)

    if baixar is True: return caminho

    xml = extrator_xml.LerXML(str(caminho))
    dados = xml.encontrar_dados_xml()
    logger.informar(f"XML lido com sucesso: {dados}")

    return dados'''


def acessar_documento(id_doc):
    url = f'https://app-api.holmesdoc.io/v1/documents/{id_doc}'

    headers = {
        "api_token": TOKEN,
        "Content-Type": "application/json"
    }

    response = requests.get(url, headers=headers)
    response.raise_for_status()
    data = response.json()
    logger.informar(data)

    return data.get("url")


def baixar_documento(caminho, url):
    response = requests.get(url)
    response.raise_for_status()

    logger.informar(f"Status download: {response.status_code}")
    logger.informar(f"Content-Type: {response.headers.get('Content-Type')}")

    with open(caminho, "wb") as f:
        f.write(response.content)



def buscar_documento_por_nf(numero_nf: str) -> list[dict]:
    url = "https://app-api.holmesdoc.io/v2/search"
    headers = {"api_token": TOKEN, "Content-Type": "application/json"}
    body = {
        "query": {
            "from": 0, "size": 50, "context": "document",
            "sort": "updated_at", "order": "desc",
            "groups": [{
                "match_all": True,
                "terms": [{"value": numero_nf, "type": "match_phrase", "field": "_content"}],
            }],
        },
        "trash": False, "deleted_by_me": False,
    }
    response = requests.post(url, json=body, headers=headers)
    response.raise_for_status()
    return response.json().get("docs", [])


def get_prop(doc: dict, chave: str) -> str | None:
    for prop in doc.get("props", []):
        if prop["key"] == chave:
            return prop["value"]
    return None


def limpar_cnpj(cnpj) -> str:
    return "".join(filter(str.isdigit, str(cnpj)))


def validar_documento(doc: dict, cnpj_esperado: str) -> bool:
    cnpj = (
        get_prop(doc, "cnpj_emitter")
        or get_prop(doc, "cnpj")
        or get_prop(doc, "14426fb0-0d02-11f1-883f-d3ae28fd94bb")
    )
    return limpar_cnpj(cnpj) == cnpj_esperado if cnpj else False


def encontrar_documento(numero_nf: str, cnpj_esperado: str) -> dict | None:
    docs = buscar_documento_por_nf(numero_nf)
    logger.informar(f"[fallback] NF {numero_nf}: {len(docs)} doc(s) retornado(s) pelo search")
    for i, doc in enumerate(docs):
        logger.informar(f"[fallback] doc[{i}] keys={list(doc.keys())}")
        logger.informar(f"[fallback] doc[{i}] props={doc.get('props')}")
        logger.informar(f"[fallback] doc[{i}] id={doc.get('id') or doc.get('document_id') or doc.get('_id')}")
        logger.informar(f"[fallback] doc[{i}] file_name={doc.get('file_name')}")
        logger.informar(f"[fallback] doc[{i}] chave={doc.get('chave') or doc.get('access_key') or doc.get('nfe_key')}")
        if validar_documento(doc, cnpj_esperado):
            return doc
    return None



def lancamento_nf_comp(navegador, item):

    dados_nf = recuperar_doc_process(item['id_pro']) ### retorno modificado para utilização em outro local

    navegador.atualizar()

    if item['produto_consumo'] == 'Consumo (Itens de consumo interno)':
        dclick.dealernet.menus.selecionar_opcao_menu(navegador, ["Nota Fiscal", "NF Entrada Item Avulso"], Localizadores_menus.PRODUTOS)
        logger.informar('"Nota Fiscal", "NF Entrada Item Avulso" Selecionados em Produtos')

    elif item['produto_consumo'] ==  'Estoque (Itens de estoque para revender)':
        dclick.dealernet.menus.selecionar_opcao_menu(navegador, ["Nota Fiscal", "NF Entrada Produto"], Localizadores_menus.PRODUTOS)
        logger.informar('"Nota Fiscal", "NF Entrada Produto" Selecionados em Produtos')

    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
    navegador.alterar_frame(context)


    #-------------------------
    #sleep(9999)
    elemento = navegador.encontrar("input#INSERT") #@
    logger.informar(f"Clicando Inserir")
    elemento.clicar()

    elemento = navegador.encontrar("input#vNOTAFISCAL_SERIE") #@
    logger.informar(f"Preenchendo - Serie")
    elemento.limpar()
    elemento.digitar(dados_nf["serie"])

    elemento = navegador.encontrar("input#vNOTAFISCAL_NUMERO")#@
    logger.informar(f"Preenchendo - NF")
    elemento.limpar()
    elemento.digitar(dados_nf["numero_nfe"])

    hoje = datetime.now().strftime('%d%m%Y')

    '''elemento = navegador.encontrar(Localizadores.INPUT_DATA_MOVIMENTO) ###
    logger.informar(f"Preenchendo - Movimento")
    elemento.clicar(); sleep(0.3)
    #elemento.digitar(dados_nf["movimento"])###
    elemento.digitar(hoje)'''


    # elemento = navegador.encontrar("input#vNOTAFISCAL_DATACHEGADA") ###
    # logger.informar(f"Preenchendo - Data de Chegada")
    # elemento.clicar(); sleep(0.3)
    # # elemento.digitar(dados_nf["data_chegada"])
    # elemento.digitar(hoje)


    elemento = navegador.encontrar("//img[@id='IMGPROMPTPESSOA']")
    logger.informar(f"Preenchendo '{dados_nf["cnpj_fornecedor"]}' - Pessoa") #@
    elemento.clicar(); sleep(1)
    logger.informar(f"Abrindo janela pessoa")


    context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
    navegador.alterar_frame(context)

    elemento = navegador.encontrar("input#vPESSOA_DOCIDENTIFICADORF")
    logger.informar(f"Preenchendo - CNPJ")
    elemento.clicar(); sleep(0.3)
    elemento.digitar(dados_nf["cnpj_fornecedor"])

    elemento = navegador.encontrar("input#IMGCONSULTAR")
    logger.informar(f"Clicando Consultar")
    elemento.clicar(); sleep(0.3)

    try:
        elemento = navegador.encontrar("input#vLINKSELECTION_0001")
        logger.informar(f"Selecionando Fornecedor")
        elemento.clicar(); sleep(0.3)

    except:
        resultado_final= f'Erro na seleção de Pessoa (fornecedor), opção não disponível: {dados_nf["cnpj_fornecedor"]}'

        elementos = navegador.procurar("input#vLINKSELECTION_0001") ###
        logger.informar(f"Erro selecionando Fornecedor")

        for i, elem in enumerate(elementos, 1):
            logger.informar(f"--- Elemento {i} ---")

            divs = elem.procurar(".//div")
            if not divs:
                logger.informar("Nenhuma <div> encontrada.")
                continue

            for j, div in enumerate(divs, 1):
                texto = div.texto.strip()
                logger.informar(f"Div {j}: {texto}")
                resultado_final += f'\n{texto}'

        logger.informar(f"resultado_final: {resultado_final}")

        item['resultado_processamento'] = resultado_final

        return navegador, 'erro'

    navegador.driver.switch_to.default_content(); sleep(1)
    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
    navegador.alterar_frame(context); sleep(2)


    elemento = navegador.encontrar("input#NATOPE") #@
    logger.informar(f"Abrindo Natureza Operação")
    elemento.clicar(); sleep(1)

    context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
    navegador.alterar_frame(context)

    #opcao = dados_nf["natureza_operacao"]
    elemento = navegador.encontrar("select#vNOTAFISCAL_NATUREZAOPERACAOCOD")
    elemento.select.select_by_visible_text(item["natureza_de_operacao_servico"])
    # select = Select(elemento)
    # assert opcao in (opcao.text.upper() for opcao in select.options), f"Opção '{ opcao }' não encontrada"
    # select.select_by_visible_text(opcao); sleep(0.3)

    elemento = navegador.encontrar("input#CONFIRMAR")
    elemento.clicar(); sleep(2)

    navegador.driver.switch_to.default_content()
    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
    navegador.alterar_frame(context); sleep(0.5)



    elemento = navegador.encontrar("input#TIPODOC") #@
    logger.informar(f"Tipo de Documento Operação")
    elemento.clicar(); sleep(0.5)

    context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
    navegador.alterar_frame(context)

    #opcao = dados_nf["natureza_operacao"]
    elemento = navegador.encontrar("select#vNOTAFISCAL_TIPODOCUMENTOCOD")
    try: elemento.select.select_by_visible_text('NF-E - NOTA FISCAL ELETRONICA')
    except:
        #elemento.select.select_by_visible_text('NF-E - NOTA FISCAL ELETRONICA')
        resultado_final = 'Opção "NF-E - NOTA FISCAL ELETRONICA" não encontrada em tipo de documento'
        logger.informar(f"resultado_final: {resultado_final}")

        item['resultado_processamento'] = resultado_final

        return navegador, 'erro'


    elemento = navegador.encontrar("input#CONFIRMAR")
    elemento.clicar()

    navegador.driver.switch_to.default_content(); sleep(1)
    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
    navegador.alterar_frame(context); sleep(2)


    try:
        clicou = False
        logger.informar(f"Buscando //img[@id='IMGPROMPTCG']")

        navegador.encontrar("//img[@id='IMGPROMPTCG']").aguardar_visibilidade(3)

        navegador.encontrar("//img[@id='IMGPROMPTCG']").clicar(); sleep(1)
        logger.informar(f"Abrindo janela Conta Gerencial")
        clicou = True
    except: pass

    if clicou is True:
        context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
        navegador.alterar_frame(context); sleep(1)

        elemento = navegador.encontrar("input#vCONTAGERENCIAL_DESCRICAO") #####
        logger.informar(f"Preenchendo '{item["conta_gerencial"]}' - Conta Gerencial")
        elemento.clicar(); sleep(0.3)
        elemento.digitar(item["conta_gerencial"]); sleep(1)

        try:
            elemento = navegador.encontrar("input#vLINKSELECTION_0001")
            logger.informar(f"Selecionando Conta Gerencial")
            elemento.clicar(); sleep(2)

        except:
            erro = f'Conta Gerencial {item["conta_gerencial"]} não disponível para seleção.'

            item['resultado_processamento'] = erro

            return navegador, 'erro'

        navegador.driver.switch_to.default_content(); sleep(0.3)
        context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
        navegador.alterar_frame(context); sleep(0.3)


        elemento1 = navegador.encontrar("input#vNOTAFISCAL_CONTAGERENCIALCOD") #@
        # elemento1.digitar(Keys.TAB)
        elemento1.hover()
        bot.teclado.apertar("tab") ###


    '''elemento = navegador.encontrar(Localizadores.SELECT_GRUPO_MOVIMENTO) ###
    logger.informar(f"Selecionando '{dados_nf["grupo_movimento"]}' em Grupo Movimento")
    elemento.clicar()
    elemento.digitar(dados_nf["grupo_movimento"])
    bot.teclado.apertar("tab"); sleep(0.5)'''

    logger.informar(f"Buscando Departamento")

    departamento = de_para_holmes(item["centro_de_custo"])

    elemento = navegador.encontrar("select#vNOTAFISCAL_DEPARTAMENTOCOD")  #@
    logger.informar(f"Selecionando '{departamento}' em Departamento")
    try:
        elemento.select.select_by_visible_text(departamento.upper())
    except:
        # elemento.clicar()
        # elemento.digitar(departamento)
        resultado_final = f'Departamento não disponível para seleção no Dealer: {departamento.upper()}'

        logger.informar(f"resultado_final: {resultado_final}")

        item['resultado_processamento'] = resultado_final

        return navegador, 'erro'

    elemento = navegador.encontrar("select#vNOTAFISCAL_INDICADORPRESENCA") #@
    logger.informar(f"Selecionando '{item["indicador_de_presenca"]}' em Indicador de PResença")
    try:
        elemento.select.select_by_visible_text(item["indicador_de_presenca"])
        logger.informar(f"Indicador de Presença SELECIONADO")

    except:
        elemento.clicar()
        elemento.digitar(item["indicador_de_presenca"]); sleep(0.3)
        #bot.teclado.apertar("tab"); sleep(0.3)
        logger.informar(f"Indicador de Presença DIGITADO")


    try:
        elementoc = navegador.encontrar("input#vNOTAFISCAL_CODIGOVERIFICACAO") #@
        logger.informar(f"Preenchendo - Chave")
        elementoc.hover(); sleep(0.3)
        elementoc.limpar(); sleep(0.3)
        elementoc.clicar(); sleep(0.3)
        elementoc.digitar(dados_nf["chave_nf"])
    except:
        elementoc = navegador.encontrar("input#vNOTAFISCAL_CHAVENFE") #@
        logger.informar(f"Preenchendo - Chave")
        elementoc.hover(); sleep(0.3)
        elementoc.limpar(); sleep(0.3)
        elementoc.clicar(); sleep(0.3)
        elementoc.digitar(dados_nf["chave_nf"])

    elementod = navegador.encontrar("input#vNOTAFISCAL_DATAEMISSAOD") #@
    logger.informar(f"Preenchendo - Data de Emissão {dados_nf["emissao"]}"); sleep(0.3)
    elementod.clicar(); sleep(0.5)
    elementod.digitar(dados_nf["emissao"])
    #bot.teclado.apertar("tab"); sleep(1)

    # condicao = "PARCELAS VARIADAS OUTRAS" if int(item['quantidade_vencimentos']) > 1 else dados_nf["condicao_pagamento"] #### solicitado tornar padrão
    condicao = "PARCELAS VARIADAS OUTRAS"

    elemento0 = navegador.encontrar("select#vNOTAFISCAL_CONDICAOPAGAMENTOCOD") #@
    logger.informar(f"Selecionando '{condicao}' em Condição de Pagamento")
    elemento0.clicar(); sleep(0.5)
    elemento0.digitar(condicao)
    bot.teclado.apertar("tab")
    bot.teclado.apertar("tab"); sleep(3)

    elemento1 = navegador.encontrar("input#vNOTAFISCAL_VALORTOTALDIGITADO") #@
    logger.informar(f"Preenchendo '{dados_nf["valor_total"]}' - Valor Total")
    elemento1.clicar(); sleep(0.5)
    elemento1.limpar(); sleep(0.5)
    elemento1.digitar(dados_nf["valor_total"]); sleep(0.2)
    #bot.teclado.apertar("tab"); sleep(0.5)

    elemento2 = navegador.encontrar("select#vAGENTECOBRADOR_CODIGO") ####
    logger.informar(f"Escrevendo Agente - {dados_nf["agente"]}")
    try: 
        elemento2.hover()
        elemento2.clicar(); sleep(0.3)
    except: 
        logger.informar('erro ao clicar')
        dados_nf, resultado_final = buscar_erro(navegador, logger, dados_nf)
        if resultado_final == 'erro':
            return dados_nf, resultado_final
    elemento2.digitar(dados_nf["agente"])
    bot.teclado.apertar("tab")


    # ---------------------------------------------


    if item['produto_consumo'] == 'Consumo (Itens de consumo interno)':
        navegador, resposta = item_avulso(navegador, dados_nf, item)
        if resposta == 'erro':
            return navegador, 'erro'

    elif item['produto_consumo'] == 'Estoque (Itens de estoque para revender)':
        navegador, resposta = item_produto(navegador, dados_nf, item)
        if resposta == 'erro':
            return navegador, 'erro'

    navegador.driver.switch_to.parent_frame(); sleep(2)
    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
    navegador.alterar_frame(context); sleep(1)


    descricao = str(re.sub(r'\s+', ' ', dados_nf["descricao"][:120]).strip())
    descricao = descricao.replace("chr(36)", "$")
    descricao_limpa = descricao.replace(r'\n', ' ')
    for c in '''\/*?:"'<>|''':
        descricao_limpa = descricao_limpa.replace(c, '')
    descricao_limpa = f'PROCESSO HOLMES: {item["id_pro"]} \n\n{descricao_limpa}'

    elemento = navegador.encontrar("textarea#vNOTAFISCAL_OBSERVACAO")
    logger.informar(f"Escrevendo Observação - {descricao_limpa}")
    #elemento.clicar()
    elemento.digitar(f'{descricao_limpa}')


    if int(item['quantidade_vencimentos'])>1:

        elemento = navegador.encontrar("input#PARCELA")
        logger.informar(f"Clicando Parcelas")
        elemento.hover(); sleep(1)
        elemento.clicar(); sleep(2)


        context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
        navegador.alterar_frame(context); sleep(1)
        bot.teclado.apertar("tab")

        for i in range(1, int(item['quantidade_vencimentos'])+1):
            if i>1:
                elemento = navegador.encontrar("input#INSERT") ####
                logger.informar(f"clicando inserir")
                elemento.clicar(); sleep(2)

            elemento = navegador.encontrar("input#vTITULO_DATAVENCIMENTO_000"+str(i)) ####
            logger.informar(f"Escrevendo Vencimento - {item[f"data_vencimento_{i}"]}")
            elemento.clicar(); sleep(0.3)
            elemento.digitar(item[f"data_vencimento_{i}"])
            bot.teclado.apertar("tab"); sleep(1)

            elemento = navegador.encontrar("input#vTITULO_VALOR_000"+str(i)) ####
            logger.informar(f"Escrevendo valor - {float(item["valor"])/int(item['quantidade_vencimentos'])}")
            elemento.limpar(); sleep(0.3)
            elemento.clicar(); sleep(0.3)
            elemento.digitar(f"{float(item['valor']) / int(item['quantidade_vencimentos']):.2f}")
            bot.teclado.apertar("tab"); sleep(1)

            elemento = navegador.encontrar("select#vTITULO_TIPOTITULOCOD_000"+str(i))
            logger.informar(f"Escrevendo Tipo Titulo - {dados_nf["titulo"]}")
            elemento.select.select_by_visible_text(dados_nf["titulo"])
            bot.teclado.apertar("tab"); sleep(1)

        elemento = navegador.encontrar("input#BTNCONFIRMAR")
        logger.informar(f"Clicando Confirmar")
        elemento.hover(); sleep(1)
        elemento.clicar(); sleep(3)

        navegador.driver.switch_to.parent_frame(); sleep(2)
        #navegador.alterar_frame("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe"); sleep(1)
        bot.teclado.apertar("tab"); sleep(2)

        # navegador.driver.switch_to.parent_frame(); sleep(2)
        # iframes = navegador.procurar("//iframe")
        # for iframe in iframes:
        #     navegador.alterar_frame(None)
        #     navegador.alterar_frame(iframe)

    else:
        '''elemento = navegador.encontrar(Localizadores.INPUT_VENCIMENTO_PARCELA) ####
        logger.informar(f"Escrevendo Vencimento - {dados_nf["vencimento"]}")
        elemento.clicar(); sleep(0.3)
        elemento.digitar(dados_nf["vencimento"])
        bot.teclado.apertar("tab"); sleep(1)

        elemento = navegador.encontrar(Localizadores.SELECT_TIPO_TITULO)
        logger.informar(f"Escrevendo Tipo Titulo - {dados_nf["titulo"]}")
        elemento.select.select_by_visible_text(dados_nf["titulo"])'''

        pass


    #navegador.driver.switch_to.parent_frame(); sleep(5) ###
    #navegador.alterar_frame("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe"); sleep(1)
    #bot.teclado.apertar("tab"); sleep(2)

    #return True, True###


    lista_rateio = obter_departamentos_com_rateio(item)
    logger.informar(f"{lista_rateio}")

    if lista_rateio:
        elemento = navegador.encontrar("input#RATEIO") ###
        logger.informar(f"Clicando Rateio")
        elemento.clicar(); sleep(1)

        for i, rateio_lan in enumerate(lista_rateio):

            elemento = navegador.encontrar("input#IMGINSERT") ###
            logger.informar(f"Clicando INSERIR")
            elemento.clicar(); sleep(2)

            if i != len(lista_rateio) - 1:
                elemento = navegador.encontrar("input#vNOTAFISCALRATEIODEP_PERCENTUAL")
                logger.informar(f"Digitando Valor rateio - {rateio_lan["valor"]}")
                elemento.limpar(); sleep(0.3)
                elemento.clicar(); sleep(0.3)
                elemento.digitar(str(rateio_lan["valor"]).replace('.',','))
            else:
                elemento = navegador.encontrar("input#vNOTAFISCALRATEIODEP_PERCENTUAL")
                logger.informar(f"Ultimo Rateio, preenchendo valor automatico - {rateio_lan["valor"]}")
                elemento.hover(); sleep(0.3)

            elemento = navegador.encontrar("select#vNOTAFISCALRATEIODEP_DEPARTAMENTOCOD"); sleep(0.2)
            # for opcao in elemento.select.options:
            #     print(repr(opcao.text))
            logger.informar(f"selecionando Departamento rateio - {rateio_lan["texto_select"]}")
            elemento.clicar(); sleep(0.1)
            try: elemento.select.select_by_visible_text(rateio_lan["texto_select"]); sleep(10)
            except:
                erro = f'Departamento {rateio_lan["texto_select"]} não disponível em Rateio.'

                item['resultado_processamento'] = erro

                return navegador, 'erro'


            elemento = navegador.encontrar("input#CONFIRMAR")
            logger.informar(f"Clicando Confirmar")
            elemento.clicar(); sleep(1)

            navegador.alterar_timeout(3)
            erros = navegador.procurar('span#gxErrorViewer div')
            if erros:
                textos = 'ERRO NO LANÇAMENTO DO RATEIO:'
                textos += " | ".join([erro.texto for erro in erros])
                logger.informar(f'Erros na tela: {textos}')

                elemento = navegador.encontrar("input#FECHAR")
                logger.informar(f"Clicando Fechar")
                elemento.clicar(); sleep(3)

                item['resultado_processamento'] = textos

                navegador.alterar_timeout()
                return navegador, 'erro'
            navegador.alterar_timeout()

            pass

        elemento = navegador.encontrar("input#FECHAR")
        logger.informar(f"Clicando Fechar")
        elemento.clicar(); sleep(3)


    elemento = navegador.encontrar("input#CONFIRMA") ###
    logger.informar(f"Clicando Confirmar")
    elemento.clicar(); sleep(3)

    # try:
    resultado_final = 'Mensagem Final Dealer:'

    try:
        navegador.alterar_timeout(10)
        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELRETENCOESContainer_ConfirmPanel']/div[2]")
        logger.informar(f"Resultado final: { elemento.texto }")
        resultado_final += f'\nALERTA - {elemento.texto}\n'

        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELRETENCOESContainer_ConfirmPanel']/div[3]/span/button") ###
        logger.informar(f"Clicando Confirmar")
        elemento.clicar()
    except:
        pass

        '''navegador.alterar_timeout(20)
        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELContainer_ConfirmPanel']/div[2]")
        logger.informar(f"Resultado final: { elemento.texto }")
        resultado_final += f'\n{elemento.texto}'

        codigo_nf = re.search(r'(?<=Nota Fiscal código )\d+(?= e número)', resultado_final).group()
        dados_nf['codigo_nf'] = codigo_nf

        elemento = navegador.encontrar("//div[@id='DVELOP_CONFIRMPANELContainer_ConfirmPanel']/div[3]/span/button") ###
        logger.informar(f"Clicando Confirmar")
        elemento.clicar()
        navegador.alterar_timeout()

        logger.informar(f"resultado_final: {resultado_final}")

        item['resultado_processamento'] = resultado_final

        return navegador, 'erro'

    except:'''
        
    navegador.alterar_timeout()
    elementos = navegador.procurar('//span[@id="gxErrorViewer"]') ###
    # logger.informar(f"{elementos}")

    for i, elem in enumerate(elementos, 1):
        logger.informar(f"--- Elemento erro {i} ---")

        divs = elem.procurar(".//div")
        if not divs:
            logger.informar("Nenhuma mensagem de erro encontrada.")
            continue

        for j, div in enumerate(divs, 1):
            texto = div.texto
            logger.informar(f"Mensagem {i}-{j}: {texto}")
            resultado_final += f'\n{texto}'

    logger.informar(f"resultado_final: {resultado_final}")

    resultado_final = resultado_final.strip().replace('\n', ' ')
    item['resultado_processamento'] = resultado_final

    if 'erro' in resultado_final.lower() or 'alerta' in resultado_final.lower(): return navegador, 'erro'
    else: return navegador, "sucesso"



def selec_item_dealer(navegador, item):
    tentativas = 0
    sucesso = False
    while not sucesso and tentativas < 4:
        try:

            if item['produto_consumo'] == 'Consumo (Itens de consumo interno)':
                logger.informar(f"Clicando Itens")
                elemento = navegador.encontrar("input#ITEMAVULSO")
            if item['produto_consumo'] == 'Estoque (Itens de estoque para revender)':
                logger.informar(f"Clicando Produtos")
                elemento = navegador.encontrar("input#PRODUTO")
            elemento.hover()
            sleep(0.2)
            elemento.clicar()

            navegador.driver.switch_to.parent_frame(); sleep(2)
            context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
            navegador.alterar_frame(context); sleep(3)
            bot.teclado.apertar("tab"); sleep(0.5)

            if item['produto_consumo'] == 'Consumo (Itens de consumo interno)': navegador.encontrar("//img[@id='IMGPROMPT']").aguardar_visibilidade(6)
            if item['produto_consumo'] == 'Estoque (Itens de estoque para revender)': navegador.encontrar("input#vNOTAFISCALITEM_PRODUTOREFERENCIA").aguardar_visibilidade(6)

            logger.informar(f"Janela Item Avulso / Produto aberta")
            sucesso = True

        except:
            tentativas += 1
            sleep(5)

    if sucesso is False:
        try:
            return buscar_erro(navegador, logger, item)
        except: pass

    return True, True




def item_avulso(navegador, dados_nf, item):

    for item_avulso_nf in dados_nf['itens']:

        # quantidade_total = 0
        # descricoes = []

        # for item_nf in dados_nf['itens']:
        #     quantidade_total += float(item_nf['quantidade'])
        #     descricoes.append(item_nf['descricao'])

        # descricoes = '\n'.join(descricoes)

        retorno, resposta = selec_item_dealer(navegador, item)
        if resposta == 'erro':
            return navegador, 'erro'

        elemento = navegador.encontrar("//img[@id='IMGPROMPT']")
        elemento.clicar(); sleep(1)
        logger.informar(f"Abrindo janela Item Avulso")

        context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
        navegador.alterar_frame(context); sleep(2)

        elemento = navegador.encontrar("input#vITEMAVULSO_DESCRICAO") #@ ### VERIFICAR
        logger.informar(f"Preenchendo Item Avulso: '{item["item_consumo"]}'")
        elemento.clicar()
        elemento.digitar(item["item_consumo"])

        elemento = navegador.encontrar("//input[@value='P' and @name='vITEMAVULSO_TIPO']") ###
        logger.informar(f"Selecionando Tipo Serviço")
        elemento.clicar(); sleep(0.8)

        linhas = navegador.procurar("#GridContainerDiv tbody tr")
        for linha in linhas:
            item_nom = linha.encontrar("[id^='span_ITEMAVULSO_DESCRICAO_']").texto.strip()
            if item_nom.lower().strip() == item["item_consumo"].lower().strip():
                linha.encontrar("[id^='vLINKSELECTION_']").clicar()
                sleep(2)
                break
        # elemento = navegador.encontrar("input#vLINKSELECTION_0001")
        # elemento.clicar(); sleep(2)
        logger.informar(f"Selecionando Item Avulso")

        navegador.driver.switch_to.default_content()
        context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
        navegador.alterar_frame(context); sleep(0.8)
        bot.teclado.apertar("tab")

        # elemento = navegador.encontrar("input#CONFIRMAR") #@
        # logger.informar(f"Clicando Confirmar")
        # elemento.clicar(); sleep(2)

        '''navegador.encontrar('img#IMGPROMPTCG').clicar()

        frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
        navegador.alterar_frame(frame)

        logger.informar(f"Selecionando Conta Gerencial: {item['conta_gerencial']}")
        navegador.encontrar('input#vCONTAGERENCIAL_DESCRICAO').limpar()
        navegador.encontrar('input#vCONTAGERENCIAL_DESCRICAO').digitar(item['conta_gerencial']); sleep(2)

        try:
            elemento = navegador.encontrar('input#vLINKSELECTION_0001')
            elemento.hover(); sleep(0.5)
            logger.informar(f"Clicando Conta Gerencial")
            elemento.clicar()
        except:
            logger.informar(f"Conta Gerencial não localizada: {item['conta_gerencial']}")
            item['erro'] = f"Conta Gerencial não localizada: {item['conta_gerencial']}"
            return navegador, 'erro'

        # navegador.driver.switch_to.parent_frame()

        navegador.driver.switch_to.default_content(); sleep(1)
        # bot.teclado.apertar("tab")
        context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
        navegador.alterar_frame(context)'''



        try:

            descricao = item_avulso_nf['descricao'].replace("chr(36)", "$")
            descricao_limpa = descricao.replace(r'\n', ' ')
            descricao_limpa = str(re.sub(r'\s+', ' ', descricao_limpa[:120]).strip())
            for c in '''\/*?:"'<>|''':
                descricao_limpa = descricao_limpa.replace(c, '')
            sleep(1)
            elemento = navegador.encontrar('//textarea[@name="vNOTAFISCALITEM_OBSERVACAO"]')
            logger.informar(f"Escrevendo Descrição - {descricao_limpa}")
            #logger.informar(f"Escrevendo Descrição - {item["id_pro"]}")
            elemento.limpar()
            elemento.clicar()
            elemento.digitar(str(descricao_limpa))
            #elemento.digitar(f'PROCESSO HOLMES: {item["id_pro"]}')

        except:
            resultado_final= 'ERRO AO CERREGAR DEALER'

            elementos = navegador.procurar('//span[@id="gxErrorViewer"]') ###
            logger.informar(f"{elementos}")

            for i, elem in enumerate(elementos, 1):
                logger.informar(f"--- Elemento {i} ---")

                divs = elem.procurar(".//div")
                if not divs:
                    logger.informar("Nenhuma <div> encontrada.")
                    continue

                for j, div in enumerate(divs, 1):
                    texto = div.texto
                    logger.informar(f"Div {j}: {texto}")
                    resultado_final += f'\n{texto}'

            logger.informar(f"resultado_final: {resultado_final}")

            item['resultado_processamento'] = resultado_final

            return navegador, 'erro'

        '''if dados_nf["nbs_fornecedor"] != None:
            nbs_formatado = f"{dados_nf["nbs_fornecedor"][0]}.{dados_nf["nbs_fornecedor"][1:5]}.{dados_nf["nbs_fornecedor"][5:7]}.{dados_nf["nbs_fornecedor"][7:9]}"

            try:
                elemento = navegador.encontrar(Localizadores.LINK_SELEC_NBS)
                elemento.clicar(); sleep(2)
                logger.informar(f"Abrindo janela NBS")

                context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
                navegador.alterar_frame(context); sleep(2)

                elemento = navegador.encontrar(Localizadores.INPUT_NBS) #@ ### VERIFICAR
                logger.informar(f"Preenchendo '{dados_nf["nbs_fornecedor"]}' - NBS")
                elemento.clicar()
                elemento.digitar(dados_nf["nbs_fornecedor"]); sleep(1)

                # elemento = navegador.encontrar(Localizadores.BTN_TIPO_SERVICO) ###
                # logger.informar(f"Selecionando Tipo Serviço")
                # elemento.clicar(); sleep(0.8)

                try:
                    elemento = navegador.encontrar("input#vLINKSELECTION_0001")
                    elemento.clicar(); sleep(2)
                    logger.informar(f"Selecionando Item Avulso")
                except:

                    erro = f'NBS {dados_nf["nbs_fornecedor"]} não disponível para seleção.'

                    dados_nf['resultado'] = erro

                    logger.informar(f"Encerrando Navegador")
                    navegador.driver.quit()
                    navegador.driver.service.stop()

                    return dados_nf, erro


                navegador.driver.switch_to.default_content()
                context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
                navegador.alterar_frame(context); sleep(0.8)
                bot.teclado.apertar("tab")

            except:

                elemento = navegador.encontrar(Localizadores.SELECT_NBS) #@
                # except: elemento = navegador.encontrar(Localizadores.SELECT_NBS) #@
                logger.informar(f"Selecionando '{dados_nf["nbs_fornecedor"]}' em NBS")
                elemento.clicar()
                #elemento.digitar(dados_nf["nbs_fornecedor"]) ###
                elemento.digitar(nbs_formatado) ###
                bot.teclado.apertar("tab"); sleep(1)'''

        navegador.encontrar("select#vNOTAFISCALITEM_PROCEDENCIACOD").select.select_by_visible_text('0-NACIONAL, EXCETO AS INDICADAS NOS CÓDIGOS 3 A 5'); sleep(0.5)

        elemento = navegador.encontrar("input#vNOTAFISCALITEM_QTDE") #@
        logger.informar(f"Escrevendo Quantidade - {item_avulso_nf['quantidade']}")
        elemento.limpar()
        elemento.digitar(item_avulso_nf['quantidade'])
        bot.teclado.apertar("tab"); sleep(0.5)

        elemento = navegador.encontrar("input#vNOTAFISCALITEM_VALORUNITARIO") #@
        logger.informar(f"Escrevendo Valor Unitário - {item_avulso_nf["valor_unitario"]}")
        elemento.limpar()
        elemento.digitar(item_avulso_nf["valor_unitario"])
        bot.teclado.apertar("tab"); sleep(1)

        elemento = navegador.encontrar("select#vNOTAFISCALITEM_UNIDADECOD") #@
        try: elemento.select.select_by_visible_text('UNIDADE'); sleep(0.5)
        except:
            #elemento.limpar()
            elemento.clicar()
            elemento.digitar("UNIDADE")
            # elemento.digitar(item_avulso_nf["unidade"])
            bot.teclado.apertar("tab"); sleep(1)
        logger.informar(f"Escrevendo Unidade - UNIDADE")


        elemento = navegador.encontrar("input#CONFIRMAR") ###
        logger.informar(f"Clicando Confirmar")
        elemento.hover(); sleep(0.6)
        elemento.clicar(); sleep(3)

    return navegador, True

def item_produto(navegador, dados_nf, item):

    retorno, resposta = selec_item_dealer(navegador, item)
    if resposta == 'erro':
        return navegador, 'erro'

    itens_xml = dados_nf["itens"]
    logger.informar(itens_xml)

    for i, item_xml in enumerate(itens_xml, start=1):

        referencia_item = item.get(f"item_{i:02d}")

        print("ITEM:", i)
        print("Referência:", referencia_item)
        print("Descrição:", item_xml["descricao"])
        print("Quantidade:", item_xml["quantidade"])
        print("Valor unitário:", item_xml["valor_unitario"])
        print("Valor total:", item_xml["valor_total"])

        navegador.encontrar('input#vNOTAFISCALITEM_PRODUTOREFERENCIA').clicar()
        navegador.encontrar('input#vNOTAFISCALITEM_PRODUTOREFERENCIA').digitar(referencia_item)
        bot.teclado.apertar("tab");sleep(0.5)

        navegador.encontrar('input#vNOTAFISCALITEM_QTDE').limpar()
        navegador.encontrar('input#vNOTAFISCALITEM_QTDE').digitar(int(float(item_xml["quantidade"])))

        navegador.encontrar('input#vNOTAFISCALITEM_VALORUNITARIO').limpar()
        navegador.encontrar('input#vNOTAFISCALITEM_VALORUNITARIO').digitar(float(item_xml["valor_unitario"]))

        navegador.encontrar('img#IMGPROMPTCG').clicar()

        frame = navegador.encontrar('//html/body/div[4]/div[2]/iframe') #2
        navegador.alterar_frame(frame)

        logger.informar(f"Selecionando Conta Gerencial: {item['conta_gerencial']}")
        navegador.encontrar('input#vCONTAGERENCIAL_DESCRICAO').limpar()
        navegador.encontrar('input#vCONTAGERENCIAL_DESCRICAO').digitar(item['conta_gerencial']); sleep(1)

        try:
            elemento = navegador.encontrar('input#vLINKSELECTION_0001')
            logger.informar(f"Clicando Conta Gerencial")
            elemento.clicar(); sleep(1)
        except:
            logger.informar(f"Conta Gerencial não localizada: {item['conta_gerencial']}")
            item['erro'] = f"Conta Gerencial não localizada: {item['conta_gerencial']}"
            return navegador, 'erro'

        # navegador.driver.switch_to.parent_frame()

        navegador.driver.switch_to.default_content(); sleep(1)
        # bot.teclado.apertar("tab")
        context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
        navegador.alterar_frame(context)

        navegador.encontrar('input#CONFIRMAR').clicar()

        try:
            erros = navegador.procurar('span#gxErrorViewer div')
            if erros:
                textos = f'ERRO NA SELEÇÃO DA REFERÊNCIA DO PRODUTO {referencia_item}:'
                textos += " | ".join([erro.texto for erro in erros])
                logger.informar(f'Erros na tela: {textos}')

                item['resultado_processamento'] = textos

                return navegador, 'erro'
        except:
            pass

        pass
    navegador.encontrar('input#TRN_CANCEL').clicar()

    return navegador, "sucesso"






def obter_departamentos_com_rateio(dados: dict):
    resultado = []

    for chave, texto_select in Listas.MAPEAMENTO_DEPARTAMENTOS.items():
        valor = dados.get(chave)

        if valor is None:
            continue

        try:
            valor_float = float(valor)
        except (ValueError, TypeError):
            continue

        if valor_float > 0:
            resultado.append({
                "campo": chave,
                "texto_select": texto_select,
                "valor": valor_float
            })

    return resultado




def de_para_holmes(valor: str) -> str:
    mapa = {
        "ADM": "ADMINISTRAÇAO",
        "Consórcio": "CONSORCIO",
        "Auditoria": "ADMINISTRAÇAO - ADT",
        "Marketing": "ADMINISTRAÇAO",
        "Novos": "VEICULOS NOVOS",
        "Venda Direta": "VENDA DIRETA",
        "Implemento": "PECAS",
        "Terceiros": "ADMINISTRAÇAO",
        "Montadora": "VEICULOS NOVOS",
        "Terceiros GWM": "VEICULOS NOVOS",
        "BDC": "ADMINISTRAÇAO",
        "Compras de Peças": "ADMINISTRAÇAO",
        "Funilaria": "FUNILARIA E PINTURA",
        "Seguro": "VEICULOS NOVOS",
        "Financeiro": "ADMINISTRAÇAO - ADT",
        "Jurídico": "ADMINISTRAÇAO",
        "RH": "ADMINISTRAÇAO",
        "Contabilidade": "ADMINISTRAÇAO - ADT",
        "DP": "ADMINISTRAÇAO - ADT",
        "Fiscal": "ADMINISTRAÇAO - ADT",
        "TI": "ADMINISTRAÇAO",
        "Seminovos": "VEICULOS USADOS",
        "F&I": "F&I",
        "Despacho": "ADMINISTRAÇAO",
        "Fornecedor": "ADMINISTRAÇAO",
        "Acessórios": "ACESSORIOS",
        "Oficina": "ASSISTENCIA TECNICA",
        "Peças": "PECAS",
        "Controladoria": "ADMINISTRAÇAO",
        "Qualidade": "ADMINISTRAÇAO",
        "Repasse": "VEICULOS USADOS",
        "Superintendência": "ADMINISTRAÇAO",
        "Diretoria": "ADMINISTRAÇAO",
        "Manutenção": "ADMINISTRAÇAO",
        "Veiculos Seminovos Vera Cruz": "VEICULOS USADOS",
    }

    return mapa.get(valor, valor)








def confirmar_nf(navegador, item):

    navegador.atualizar()

    dclick.dealernet.menus.selecionar_opcao_menu(navegador, ["Fluxo"], Localizadores_menus.ADMINISTRACAO)

    sleep(5)
    '''iframes = navegador.procurar("//iframe")
    for iframe in iframes:
        attrs = iframe.atributos
        logger.informar(attrs)
    for iframe in iframes:

        sleep(0.2)
        try:
            navegador.encontrar("//input[contains(@id,'vWORKFLOWSUBJECTF')]").aguardar_visibilidade(5)
            elemento = navegador.encontrar("//input[contains(@id,'vWORKFLOWSUBJECTF')]")
            elemento.digitar(f'%{item['numero_da_nota']}')
            logger.informar('foi')


        except Exception as e:
            logger.informar(e)
            # navegador.alterar_frame(None)
            navegador.driver.switch_to.parent_frame()
            navegador.alterar_frame(iframe)'''

    navegador.driver.switch_to.parent_frame()
    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
    navegador.alterar_frame(context)

    # navegador.encontrar("//input[contains(@id,'vWORKFLOWSUBJECTF')]").digitar(f'29425')
    navegador.encontrar("//input[contains(@id,'vWORKFLOWSUBJECTF')]").digitar(f'%{item['numero_da_nota']}')


    nome_empresa_xpath, nome_filial_xpath = separar_empresa_filial(item['cpf_cnpj'])
    logger.informar(f"Empresa encontrada {nome_filial_xpath}") ###

    sleep(1)
    iframes = navegador.procurar("//iframe")
    for i, iframe in enumerate(iframes):
        sleep(1)
        logger.informar(i)
        # navegador.alterar_frame(None)
        try:
            navegador.encontrar("//span[contains(., 'Nota Fiscal de Entrada')]/ancestor::tr[1]//input[@title='Seleciona Fluxo']").clicar()
            break
        except: navegador.alterar_frame(iframe)

    navegador.encontrar("//a[normalize-space(.)='Atualizar']").clicar()

    try:
        linhas = navegador.procurar('//table[@id="W0038GridContainerTbl"]//tbody//tr')
        logger.informar(f'Linhas: {len(linhas)}')
    except:
        logger.informar(f'Nenhum resultado encontrado na etapa Confirmar NF')
        item['resultado_confirmar'] = 'Nenhum resultado encontrado na etapa Confirmar NF'
        return navegador, 'nenhuma'

    if not linhas:  # ou len(linhas) == 0
        logger.informar('Nenhum resultado encontrado na etapa Confirmar NF')
        item['resultado_confirmar'] = 'Nenhum resultado encontrado na etapa Confirmar NF'
        return navegador, 'nenhuma'


    for linha in linhas:
        empresa_linha = linha.encontrar(".//td//span[contains(@id,'vEMPRESA_NOMEFANTASIAG')]").texto
        # empresa_linha = empresa_linha_elem.texto
        logger.informar(empresa_linha)

        if empresa_linha.strip() == nome_filial_xpath.strip():
            linha.encontrar(
                ".//td//span[@title='Executar a Tarefa']"
            ).clicar()
            break

    navegador.encontrar('input#IMAGEMMARCARTODOS').clicar()
    navegador.encontrar('input#BCONFIRMAR').clicar()
    navegador.encontrar('input#IMGFINALIZA').clicar()

    navegador.encontrar("//div[@id='DVELOP_CONFIRMFINALIZARContainer_ConfirmPanel']//button[text()='Sim']").clicar()

    item['resultado_confirmar'] = 'NF Confirmada'

    return navegador, 'sucesso'




def importar_xml(navegador, item):
    caminho = recuperar_doc_process(
        item['id_pro'], baixar=True,
        numero_nf=item['numero_da_nota'],
        cnpj_fornecedor=item['cnpj_emissor'],
    )
    logger.informar(f'Arquivo salvo em: {caminho}')

    navegador.encontrar('input#IMAGE1').clicar()
    navegador.encontrar('input#IMAGE2').clicar()

    
    context = navegador.encontrar('//html/body/div[4]/div[2]/iframe')
    navegador.alterar_frame(context)

    logger.informar(navegador.encontrar('input[type="file"]').atributos)

    input_arquivo = navegador.encontrar('input[type="file"]')  # ajuste o seletor se houver mais de um
    input_arquivo.digitar(caminho)

    navegador.driver.switch_to.parent_frame(); sleep(0.3)

    navegador.encontrar('input#TRN_ENTER').aguardar_clicavel(30); sleep(0.3)
    navegador.encontrar('input#TRN_ENTER').clicar()
    navegador.encontrar('input#TRN_CANCEL').clicar()

    return selec_nf_dealer_cadastro(navegador, item, False)
    pass




def selec_nf_dealer_cadastro(navegador, item, importar = False):


    try:
        navegador.alterar_timeout(10)
        context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
        navegador.alterar_frame(context)
    except: pass
    navegador.alterar_timeout()


    navegador.encontrar('input#vINTEGRACAOXMLNF_NUMERONF').limpar()
    navegador.encontrar('input#vINTEGRACAOXMLNF_NUMERONF').digitar(item['numero_da_nota'])

    navegador.encontrar('input#vINTEGRACAOXMLNF_DATAEMISSAOINICIAL').limpar()

    tabela = navegador.encontrar("#GridxmlContainerTbl")
    with tabela.aguardar_staleness():
        navegador.encontrar('input#IMAGE2').clicar()

    encontrada = False
    total_pag = int(navegador.encontrar("#span_vTOTALPAG").texto)
    atual_pag = int(navegador.encontrar("#span_vPAGINA_NUM02").texto)

    while atual_pag <= total_pag:

        total_pag = int(navegador.encontrar("#span_vTOTALPAG").texto)
        atual_pag = int(navegador.encontrar("#span_vPAGINA_NUM02").texto)
        #if atual_pag >= total_pag: break

        logger.informar(f'Pagina {atual_pag} de {total_pag}')

        navegador.alterar_timeout(10)
        linhas = navegador.procurar("//table[@id='GridxmlContainerTbl']//tbody/tr")
        logger.informar(f'Resultado encontrado em página {len(linhas)}')
        if int(len(linhas)) == 0:
            navegador.alterar_timeout()
            if importar is False:
                erro = f'Erro: Nenhum resultado de NF encontrado'
                logger.informar(erro)
                # matar_chrome()

                return None
            else:
                return importar_xml(navegador, item)
        navegador.alterar_timeout()


        for i, linha in enumerate(linhas):
            logger.informar(f'Linha {i}')

            codigo     = linha.encontrar(".//span[contains(@id,'_CODIGO_')]").texto
            cliente    = linha.encontrar(".//span[contains(@id,'_CLIENTE_')]").texto
            data       = linha.encontrar(".//span[contains(@id,'_DATAEMISSAO_')]").texto
            numero_nf  = linha.encontrar(".//span[contains(@id,'_NUMERONF_')]").texto
            usuario    = linha.encontrar(".//span[contains(@id,'_NOME_')]").texto
            valor      = linha.encontrar(".//span[contains(@id,'_VALORNOTA_')]").texto
            status     = linha.encontrar(".//span[contains(@id,'_STATUS_')]").texto

            btn        = linha.encontrar(".//img[contains(@id,'vBTPROCESSAR')]")
            atributos = btn.atributos
            #logger.informar(atributos)

            dados = {
                "codigo":          codigo,
                "cliente":         cliente,
                "data":            data,
                "numero_nf":       numero_nf,
                "usuario":         usuario,
                "valor":           valor,
                "status":          status,
                "status_processar": atributos.get("title", ""),
            }
            logger.informar(dados)

            # if round(float(valor.replace('.', '').replace(',', '.')), 2) == round(float(valor_nf), 2): ### COMPARAR VALOR
            if int(numero_nf) == int(item['numero_da_nota']) and round(float(valor.replace('.', '').replace(',', '.')), 2) == round(float(item['valor']), 2):
                linha.encontrar(".//img[contains(@id,'vBTITENS_')]").clicar()
                encontrada = True
                return navegador

        if total_pag == atual_pag:
            break

        tabela = navegador.encontrar("#GridxmlContainerTbl")
        with tabela.aguardar_staleness():
            navegador.encontrar("#IMGPAGENEXT").clicar()
            logger.informar('Clicando proxima pagina')

    if encontrada is False:
        return importar_xml(navegador, item)

    pass




def selec_nf_dealer_lancamento(navegador, nf, valor_nf, produto_consumo, item):

    navegador.atualizar()

    if produto_consumo == 'Consumo (Itens de consumo interno)':
        dclick.dealernet.menus.selecionar_opcao_menu(navegador, ["Nota Fiscal", "NF Entrada Item Avulso"], Localizadores_menus.PRODUTOS)
        logger.informar('"Nota Fiscal", "NF Entrada Item Avulso" Selecionados em Produtos')

    elif produto_consumo ==  'Estoque (Itens de estoque para revender)':
        dclick.dealernet.menus.selecionar_opcao_menu(navegador, ["Nota Fiscal", "NF Entrada Produto"], Localizadores_menus.PRODUTOS)
        logger.informar('"Nota Fiscal", "NF Entrada Produto" Selecionados em Produtos')


    context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe") #1
    navegador.alterar_frame(context)

    navegador.encontrar('input#vNOTAFISCAL_NUMERO').limpar()
    navegador.encontrar('//input[@id="vNOTAFISCAL_NUMERO"]').digitar(nf)
    sleep(1)
    navegador.encontrar('input#IMGREFRESH').clicar(); sleep(2)

    try:
        linhas = navegador.procurar("//table[@id='GridContainerTbl']//tbody/tr")
    except:
        logger.informar("Nenhum resultado encontrado")
        return navegador, None

    logger.informar(f"Resultado encontrado em página: {len(linhas)}")

    if len(linhas) == 0:
        erro = "Erro: Nenhum resultado de NF encontrado"
        logger.informar(erro)
        # matar_chrome()
        return navegador, None


    for i, linha in enumerate(linhas):
        logger.informar(f"Linha {i}")


        codigo     = linha.encontrar(".//span[contains(@id,'NOTAFISCAL_CODIGO_')]").texto.strip()
        numero_nf  = linha.encontrar(".//span[contains(@id,'NOTAFISCAL_NUMERO_')]").texto.strip()
        serie      = linha.encontrar(".//span[contains(@id,'NOTAFISCAL_SERIE_')]").texto.strip()
        grupo      = linha.encontrar(".//span[contains(@id,'NOTAFISCAL_GRUPOMOVIMENTO_')]").texto.strip()
        emissao    = linha.encontrar(".//span[contains(@id,'NOTAFISCAL_DATAEMISSAO_')]").texto.strip()
        movimento  = linha.encontrar(".//span[contains(@id,'NOTAFISCAL_DATAMOVIMENTO_')]").texto.strip()
        pessoa     = linha.encontrar(".//span[contains(@id,'NOTAFISCAL_PESSOANOM_')]").texto.strip()
        valor      = linha.encontrar(".//span[contains(@id,'VALORTOTAL_')]").texto.strip()
        status     = linha.encontrar(".//span[contains(@id,'NOTAFISCAL_STATUS_')]").texto.strip()

        btn_xml = linha.encontrar(".//input[contains(@id,'vXML_')]")
        editar  = linha.encontrar(".//input[contains(@id,'vUPDATE_')]")

        dados = {
            "codigo": codigo,
            "numero_nf": numero_nf,
            "serie": serie,
            "grupo": grupo,
            "emissao": emissao,
            "movimento": movimento,
            "pessoa": pessoa,
            "valor": valor,
            "status": status,
        }

        logger.informar(dados)

        logger.informar(f'Comparando {int(nf)} com {int(numero_nf)}  &  {round(float(valor_nf), 2)} com {round(float(valor.replace('.', '').replace(',', '.')), 2)}')

        if int(numero_nf) == int(nf) and round(float(valor.replace('.', '').replace(',', '.')), 2) == round(float(valor_nf), 2):
            if status=='Emitida':
                logger.informar('NF já emitida')
                # return navegador, "tratada" ###
                editar.clicar()
                navegador, retorno = buscar_erro_entrada_nf(navegador, item)
                if retorno == 'erro':
                    return navegador, 'erro'
                return navegador, True
            elif status == 'Cancelada':
                logger.informar('NF cancelada')
                return navegador, None

    return navegador, None

    pass


def buscar_erro_entrada_nf(navegador, item):
    navegador.alterar_timeout(3)
    erros = navegador.procurar('span#gxErrorViewer div')
    if erros:
        textos = 'ERRO AO ACESSAR NF:'
        textos += " | ".join([erro.texto for erro in erros])
        logger.informar(f'Erros na tela: {textos}')

        elemento = navegador.encontrar("input#FECHAR")
        logger.informar(f"Clicando Fechar")
        elemento.clicar(); sleep(3)

        item['resultado_processamento'] = textos

        navegador.alterar_timeout()
        return navegador, 'erro'
    navegador.alterar_timeout()
    return navegador, True




def linhas_pedido(navegador, item):

    linhas = navegador.procurar("//table[@id='GridintxmlContainerTbl']//tbody/tr")

    cont = 0
    for i, linha in enumerate(linhas):
        logger.informar(f'Linha {i}')

        chave_item = f"item_{i+1:02d}"  # i começa em 0, então +1 pra bater com item_01, item_02...
        valor_item = item.get(chave_item)

        if valor_item is None:
            logger.alertar(f"Linha {i} não possui '{chave_item}' correspondente no item | Ignorando")
            retorno = f"Erro: Linha {i+1} não possui Item correspondente no Dealar. Verificar Items Avulso enviados no Processo"
            return retorno, navegador

        codigo_xml = linha.encontrar(".//span[contains(@id,'PRODUTOCODXML')]").texto
        codigo     = linha.encontrar(".//span[contains(@id,'PRODUTOCOD_')]").texto
        produto    = linha.encontrar(".//span[contains(@id,'PRODUTOXML')]").texto
        pedido_descrito = produto.split()[-1]
        #pedido_descrito = 'RA0307'
        referencia = linha.encontrar(".//span[contains(@id,'REFERENCIA')]").texto
        quantidade = linha.encontrar(".//span[contains(@id,'_QTD_')]").texto

        if not referencia: ###correto
            linha.encontrar(".//input[contains(@id,'vUPDATE_')]").clicar()
            navegador.encontrar('//input[@id="PROMPPRODUTO"]').clicar()

            context = navegador.encontrar("//html/body/div[4]/div[2]/iframe")
            navegador.alterar_frame(context); sleep(1)

            elemento = navegador.encontrar('input#vPRODUTOMARCA_REFERENCIA')
            logger.informar(f"Preenchendo - Item do produro")
            elemento.clicar(); sleep(0.3)
            elemento.digitar(valor_item); sleep(1)

            try:
                navegador.encontrar("input#vLINKSELECTION_0001").aguardar_visibilidade(6)
                elemento = navegador.encontrar("input#vLINKSELECTION_0001")
                logger.informar(f"Selecionando codigo XML {valor_item}")
                elemento.clicar(); sleep(0.3)
            except:
                erro = f'Erro: Codigo XML não disponível para seleção: {valor_item}'
                # item['erro'] = erro
                # matar_chrome()
                return erro, False

            navegador.driver.switch_to.default_content(); sleep(1)
            context = navegador.encontrar("//html/body/div[2]/div[3]/div[2]/div[1]/div/div/div/iframe")
            navegador.alterar_frame(context); sleep(1)

            navegador.encontrar('//input[@id="TRN_ENTER"]').clicar()

            elemento = navegador.encontrar("//table[@id='TABLEMAIN']//span[@id='gxErrorViewer'][.//div[text()]]")
            #elemento.aguardar_visibilidade(15)
            resultado_final = elemento.texto
            logger.informar(f"Feedback associação pedido XML: { resultado_final }")

            # navegador.voltar()
            navegador.encontrar('input#TRN_CANCEL').clicar()
            sleep(2)
            return 'continuar', navegador

        try:
            elemento = linha.encontrar(".//select[contains(@id,'PEDIDOCOMPRACOD')]")
            selecionado = False
            for opcao in elemento.select.options:
                logger.informar(opcao.text)
                # if pedido_descrito in opcao.text:
                if valor_item in opcao.text:
                    opcao.click()
                    selecionado = True
                    pedido_encontrado = opcao.text
                    break

            if selecionado is False:
                for opcao in elemento.select.options:
                    logger.informar(opcao.text)
                    if 'Selecione' not in opcao.text:
                        opcao.click()
                        pedido_encontrado = opcao.text
                        break
        
        except:
            n_pedido_encontrado = linha.encontrar(".//span[contains(@id,'PEDIDOCOMPRACOD')]")
            n_pedido_encontrado.aguardar_visibilidade(5)
            pedido_encontrado = n_pedido_encontrado.texto
        
        btn = linha.encontrar(".//img[contains(@id,'vBTPROCESSAR')]")
        status = btn.atributos.get("title", "")

        dados = {
            "codigo_xml": codigo_xml.strip(),
            "codigo": codigo.strip(),
            "produto": produto.strip(),
            "referencia": referencia.strip(),
            "quantidade": quantidade.strip(),
            "pedido": pedido_encontrado.strip(),
            "status": status
        }

        logger.informar(dados)


    return 'fim', navegador




def resgatar_processos_holmes():
    NOME_BOT = 'Lançamento_de_Nfs_de_Serviço_no_Dealer'

    processos = src.ProcessoWebhook.obter_processos_servico()
    #processos = [[processo.holmes.id, processo.webhook.id_webhook] for processo in processos]
    # processos = [
    #     processos_webhook(processo)
    # for processo in processos]

    processos = [
        resultado
        for processo in processos
        if (resultado := processos_webhook(processo)) is not None
    ]

    # bot.logger.informar(f"Encontrado '{len(processos)}' processos(s) de serviço: {processos}")
    # if not processos: return dclick.email.notificar_email_simples(
    #     NOME_BOT, "sucesso",
    #     "Fluxo executado com sucesso",
    #     "Nenhum processo encontrado"
    # )


    return processos




def separar_empresa_filial(cnpj, busca = None):

    mapa = {
        # ================= MULTIMARCAS =================
        '41513802000182': ('MULTIMARCAS', 'ADTSA AUTO CENTER'),
        '41513802000263': ('MULTIMARCAS', 'TM LATIN AMERICA SA'),

        # ================= RENAULT =================
        '09941977000188': ('RENAULT', 'REGENCE - AV NORTE'),
        '09941977000773': ('RENAULT', 'REGENCE - CURADO'),
        '09941977000854': ('RENAULT', 'REGENCE - CAXANGA'),
        '09941977000935': ('RENAULT', 'REGENCE - MINUTO'),
        '09941977001079': ('RENAULT', 'REGENCE - DUNAS'),
        '09941977001150': ('RENAULT', 'REGENCE - FATIMA'),
        '09941977001230': ('RENAULT', 'REGENCE - MACEIO'),
        '09941977001311': ('RENAULT', 'REGENCE - WS'),
        '09941977000692': ('RENAULT', 'REGENCE - CARUARU'),

        # ================= CITROEN =================
        '11884444000153': ('CITROEN', 'PIGALLE - PIEDADE'),
        '11884444000315': ('CITROEN', 'PIGALLE - CARUARU (BAIXADA)'),
        '11884444000404': ('CITROEN', 'PIGALLE - AFOGADOS'),
        '11884444000587': ('CITROEN', 'PIGALLE - ALDEOTA (BAIXADA)'),
        '11884444000668': ('CITROEN', 'PIGALLE - W SOARES'),
        '11884444000820': ('CITROEN', 'PIGALLE - IMBIRIBEIRA'),
        '11884444000234': ('CITROEN', 'PIGALLE - CURADO'),

        # ================= PEUGEOT =================
        '22424379000795': ('PEUGEOT', 'PGLE - CURADO'),
        '22424379000280': ('PEUGEOT', 'PGLE - CARUARU (BAIXADA)'),
        '22424379000108': ('PEUGEOT', 'PGLE - PIEDADE'),
        '22424379000361': ('PEUGEOT', 'PGLE - AFOGADOS'),
        '22424379000523': ('PEUGEOT', 'PGLE - W SOARES'),
        '22424379000604': ('PEUGEOT', 'PGLE - IMBIRIBEIRA'),

        # ================= NEW HOLLAND =================
        '48723557000268': ('NEW HOLLAND', 'NOVO MUNDO NH - MACEIO'),

        # ================= MAN =================
        '11840303000139': ('MAN', 'NOVO MUNDO - JABOATAO'),
        '11840303000210': ('MAN', 'NOVO MUNDO - MACEIO'),
        '11840303000309': ('MAN', 'NOVO MUNDO - ARAPIRACA'),
        '11840303000562': ('MAN', 'NOVO MUNDO - CARUARU'),

        # ================= GM =================
        '00324601000150': ('GM', 'SILCAR - SANTOS DUMONT'),
        '00324601000230': ('GM', 'SILCAR - DEPÓSITO'),
        '00324601000400': ('GM', 'SILCAR - DOMINGOS'),
        '00324601000583': ('GM', 'SILCAR - SOBRAL'),

        # ================= FORD =================
        '49783704000177': ('FORD', 'MICHIGAN - JUAZEIRO'),

        # ================= VOLKSWAGEN =================
        '10848372000711': ('VOLKSWAGEN', 'MEIRA LINS - CARPINA'),
        '10848372000126': ('VOLKSWAGEN', 'MEIRA LINS - IMBIRIBEIRA'),
        '10848372000398': ('VOLKSWAGEN', 'MEIRA LINS - PINA'),
        '10848372000479': ('VOLKSWAGEN', 'MEIRA LINS - PIEDADE'),
        '10848372000550': ('VOLKSWAGEN', 'MEIRA LINS - CURADO'),
        '10848372000630': ('VOLKSWAGEN', 'MEIRA LINS - DUMONT'),

        # ================= HONDA =================
        '59538630000167': ('HONDA', 'ORIENTAL - SALVADOR'),

        # ================= OUTRAS =================
        '23756210000100': ('OUTRAS', 'LUSITANA - SEGUROS'),
        '41341427000211': ('OUTRAS', 'ADTSA DESPACHO - CE'),
        '41341427000130': ('OUTRAS', 'ADTSA DESPACHO - PE'),

        # ================= OMODA / JAECOO =================
        '48723557000187': ('OMODA | JAECOO', 'AUTO - IMBIRIBEIRA'),

        # ================= OUTRAS (GWM cai aqui) =================
        '48782730000118': ('GWM', 'ASIA - IMBIRIBEIRA'),
    }

    if busca is not None:
        for cnpj_mapa, dados in mapa.items():
            empresa, filial = dados

            if filial.strip().upper() == busca.strip().upper():
                return cnpj_mapa

        return None

    try:
        return mapa[cnpj]
    except KeyError:
        return ('erro', 'erro')
        #raise ValueError(f"CNPJ não mapeado: {cnpj}")
