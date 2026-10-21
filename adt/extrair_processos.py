import src
import bot, dclick
from src.webhook import ProcessoWebhook
from src.infos import *
from datetime import datetime

def resgatar_processos_holmes():

    processos = ProcessoWebhook.obter_processos_servico()
    #processos = [[processo.holmes.id, processo.webhook.id_webhook] for processo in processos]
    # processos = [
    #     processos_webhook(processo)
    # for processo in processos]
    # print(f'---- Processos Brutos: {processos}')
    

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



def processos_webhook(linha_webhook):   

    id = linha_webhook.holmes.id
    id_web =  linha_webhook.webhook.id_webhook
    dados = linha_webhook.properties
    data_modificacao =  linha_webhook.webhook.atualizado_em
    data_chegada = linha_webhook.webhook.criado_em.strftime("%d%m%Y")

    # print('DADOS PROCESSO - WEBHOOK', id, dados)

    atividade_rpa = linha_webhook.holmes.obter_atividade(lambda a: a.name == "RPA" and a.status.lower().strip() == "opened")
    if not atividade_rpa:
        return None
    id_atv = atividade_rpa.id
    # id_atv =  linha_webhook.atividade_aberta.id

    resultado = {
    "id_pro": id,
    "id_atv": id_atv,
    "id_web": id_web,
    "data_modificacao": data_modificacao,
    "data_chegada": data_chegada,
    "numero_da_nota": dados.get("Número da Nota"),
    "valor": dados.get("Valor"),
    "produto_consumo": dados.get("NFe - Produto Consumo"),
    "item_consumo": dados.get("Item 01 - Item Consumo"),

    "chave": dados.get("Chave"),
    "filial": dados.get("Filial"),
    "serie": dados.get("Série"),
    "tipo_nf": dados.get("Tipo NF"),
    "cpf_cnpj": dados.get("CPF / CNPJ"),
    "cnpj_emissor": dados.get("CNPJ Emissor"),
    "fornecedor": dados.get("Fornecedor"),
    "situacao": dados.get("Situação"),
    "tem_rateio": dados.get("Tem Rateio?"),
    "observacao": dados.get("Observação"),
    "razao_social": dados.get("Razão Social"),
    "nfse_servico": dados.get("NFSe -Serviço"),
    "centro_de_custo": dados.get("Centro de Custo"),
    "data_de_emissao": dados.get("Data de Emissão"),
    "vencimento": dados.get("Data de Vencimento 1"),
    "titulo": "DUPLICATA", # PADRAO

    "nome_fantasia_emissor": dados.get("Nome Fantasia emissor"),
    "razao_social_emissor": dados.get("Razão social emissor"),
    "indicador_de_presenca": dados.get("Indicador de presença"),
    "natureza_de_operacao_servico": dados.get("Natureza de Operação - Consumo") or dados.get("Natureza de Operação - Produto Terceiro"),

    "conta_gerencial": next((valor for chave, valor in dados.items() if "conta gerencial" in chave.lower()), None),

    "quantidade_vencimentos": dados.get("Quantidade de Vencimentos"),
    "quantidade_itens": dados.get("QTD de Itens na Nota"),

    # RATEIO
    "f_i_percentual_do_rateio": dados.get("F&I (Percentual do Rateio %)"),
    "pecas_percentual_do_rateio": dados.get("PECAS (Percentual do Rateio %)"),
    "juridico_percentual_do_rateio": dados.get("JURIDICO (Percentual do Rateio %)"),
    "consorcio_percentual_do_rateio": dados.get("CONSORCIO (Percentual do Rateio %)"),
    "acessorios_percentual_do_rateio": dados.get("ACESSORIOS (Percentual do Rateio %)"),
    "venda_direta_percentual_do_rateio": dados.get("VENDA DIRETA (Percentual do Rateio %)"),
    "administracao_percentual_do_rateio": dados.get("ADMINISTRAÇAO (Percentual do Rateio %)"),
    "novos_percentual_do_rateio": dados.get("VEICULOS NOVOS (Percentual do Rateio %)"),
    "seminovos_percentual_do_rateio": dados.get("VEICULOS USADOS (Percentual do Rateio %)"),
    "assistencia_tecnica_percentual_do_rateio": dados.get("ASSISTENCIA TECNICA (Percentual do Rateio %)"),
    "funilaria_e_pintura_percentual_do_rateio": dados.get("FUNILARIA E PINTURA (Percentual do Rateio %)"),
    "administracao_adt_percentual_do_rateio": dados.get("ADMINISTRAÇAO - ADT (Percentual do Rateio %)"),
    "venda_internet_vdi_percentual_do_rateio": dados.get("VENDA INTERNET (VDI) (Percentual do Rateio %)"),
    }

    quantidade = int(dados.get("Quantidade de Vencimentos", 0))
    for i in range(1, quantidade + 1):
        chave_origem = f"Data de Vencimento {i}"
        chave_destino = f"data_vencimento_{i}"

        data_iso = dados.get(chave_origem)

        if data_iso:
            data_formatada = datetime.strptime(data_iso, "%Y-%m-%dT%H:%M:%S.%fZ").strftime("%d/%m/%Y")
            resultado[chave_destino] = data_formatada
        else:
            resultado[chave_destino] = None

    quantidade_itens = int(
        dados.get("QTD de Itens na Nota")
        or dados.get("QTD de Itens Consumo")
        or 0
    )

    for i in range(1, quantidade_itens + 1):

        # Tenta primeiro a referência do DealerNet
        chave_origem = f"Item {i:02d} - Referencia do item no DealerNet. "
        print('chave_')
        valor_item = dados.get(chave_origem)

        # Se não encontrou, tenta Item Consumo
        if not valor_item:
            chave_origem = f"Item {i:02d} - Item Consumo"
            valor_item = dados.get(chave_origem)

        chave_destino = f"item_{i:02d}"

        resultado[chave_destino] = valor_item


    #logger.informar(f'{resultado}')

    return resultado

