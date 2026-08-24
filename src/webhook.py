"""Módulo para obter os processos do webhook"""

# std
from typing import Self, Any
from datetime import date, datetime
# externo
import bot, dclick

# class Properties:
#     '''codigo_empresa_nbs: str
#     codigo_filial_nbs: str
#     cnpj_fornecedor: str
#     cnpj_tomador_do_servico: str
#     numero_nota_fiscal: str
#     serie_nota_fiscal: str
#     data_da_emissao: str
#     data_de_entrada_nbs: str
#     iss_base: int | float
#     iss_aliquota: int | float
#     iss_valor: int | float
#     codigo_servicos_prefeitura: str
#     valor_total: int | float
#     responsavel_iss: str
#     observacao_padrao: str
#     contabilizacao_padrao: str
#     tipo_de_pagamento: str
#     natureza_da_despesa_descricao: str
#     vencimento: str
#     codigo_de_natureza_das_retencoes: str | None
#     codigo_de_retencao_irrf: str | None
#     nota_de_servicos: str
#     """`Sim`"""
#     possui_pcc_retido: str
#     """`Sim`"""
#     possui_irrf_retido: str
#     """`Sim`"""
#     irrf_retido_valor: int | float | None
#     csll_retido_valor: int | float
#     cofins_retido_valor: int | float
#     pis_retido_valor: int | float
#     inss_retido_valor: int | float
#     iss_retido_valor: int | float | None'''

#     '''numero_nfe: str
#     serie: str
#     emissao: str
#     chave_nf: str

#     valor_total: int | float

#     cnpj_fornecedor: str
#     inscricao_estadual: str | None
#     inscricao_municipal: str | None

#     cep_fornecedor: str | None
#     logradouro_fornecedor: str | None
#     num_logradouro_fornecedor: str | None
#     bairro_fornecedor: str | None
#     email_fornecedor: str | None

#     nbs_fornecedor: str | None
#     descricao: str | None
#     indicador_presenca: str | None

#     parcela: str
#     qtde_itens: str
#     valor_unitario: int | float

#     data_chegada: str
#     aliquota: str
#     vencimento: str

#     natureza_operacao: str
#     conta_gerencial: str
#     departamento: str
#     grupo_movimento: str
#     condicao_pagamento: str

#     quantidade: str
#     unidade: str
#     item_avulso: str
#     agente: str
#     titulo: str'''


#     chave: str
#     valor: int | float
#     filial: str
#     serie: str
#     tipo_nf: str
#     cpf_cnpj: str
#     fornecedor: str
#     situacao: int | float
#     tem_rateio: str
#     observacao: str | None
#     razao_social: str
#     nfse_servico: str
#     centro_de_custo: str
#     numero_da_nota: str
#     data_de_emissao: str
#     # nfe_produto_consumo: str
#     # nfe_produto_estoque: str
#     nome_fantasia_emissor: str
#     razao_social_emissor: str
#     indicador_de_presenca: str
#     # conta_gerencial_funcionamento: str
#     # natureza_de_operacao_consumo: str
#     # natureza_de_operacao_estoque: str
#     # conta_gerencial_produto_estoque: str
#     natureza_de_operacao_servico: str
#     # conta_gerencial_impostos_e_justica: str


#     # Rateio (percentuais)
#     acessorios: int | None
#     administracao_percentual_do_rateio: int | None ###ADMINISTRAÇÃO
#     administracao_adt_percentual_do_rateio: int | None
#     assistencia_tecnica_percentual_do_rateio: int | None
#     consorcio_percentual_do_rateio: int | None
#     f_i_percentual_do_rateio: int | None
#     funilaria_e_pintura_percentual_do_rateio: int | None
#     juridico_percentual_do_rateio: int | None
#     pecas_percentual_do_rateio: int | None ### PEÇAS
#     novos: int | None
#     seminovos: int | None
#     venda_direta_percentual_do_rateio: int | None
#     venda_internet_vdi_percentual_do_rateio: int | None



#     @property
#     def serie_nf (self) -> str:
#         """Correção `serie_nota_fiscal` para `0` quando vazio"""
#         return self.serie.strip() or "0"

#     @property
#     def data_emissao (self) -> date:
#         """Parse `data_da_emissao` para `date`"""
#         return datetime.fromisoformat(self.emissao).date()

#     @property
#     def data_entrada (self) -> date:
#         """Parse `data_de_entrada_nbs` para `date`"""
#         return datetime.fromisoformat(self.data_chegada).date()

#     @property
#     def data_vencimento (self) -> date:
#         """Parse `vencimento` para `date`"""
#         return datetime.fromisoformat(self.vencimento).date()

#     '''def possui_valor_retido (self) -> bool:
#         """Checar se algum dos campos `..._retido_valor > 0`"""
#         return any(
#             campo > 0.0
#             for campo in (
#                 self.iss_retido_valor or 0,
#                 self.pis_retido_valor,
#                 self.csll_retido_valor,
#                 self.inss_retido_valor,
#                 self.cofins_retido_valor,
#             )
#         )'''

#     '''def possui_imposto_retido (self) -> bool:
#         """Checar se algum dos campos `possui_..._retido == "Sim"`"""
#         return any(
#             campo.lower().strip() == "sim"
#             for campo in (
#                 self.possui_pcc_retido,
#                 self.possui_irrf_retido,
#             )
#         )'''


class ProcessoWebhook (dclick.holmes.webhook.ProcessoWebhook[dict[str, Any]]):
    """Representação de um processo de serviço no Webhook"""

    NOME_ACAO_ERRO = "Erro"
    NOME_ACAO_SUCESSO = "Sucesso"

    NOME_PROPRIEDADE_MOTIVO_ERRO = "Motivo Erro"
    NOME_PROPRIEDADE_CONTROLE_NBS = "Observação"

    #ID_USUARIO, NOME_TAREFA = bot.configfile.obter_opcoes_obrigatorias("holmes", "id_usuario", "nome_tarefa") ####
    NOME_TAREFA, ID_USUARIO = bot.configfile.obter_opcoes_obrigatorias("holmes", "nome_tarefa", "id_usuario")

    def __init__ (self, processo: dclick.holmes.webhook.ProcessoWebhook[dict[str, Any]]) -> None:
        self.__dict__.update(processo.__dict__)

    @property
    def id_acao_sucesso (self) -> str:
        """Consultar o ID da ação de sucesso da tarefa aberta"""
        tarefa = self.tarefa_aberta
        try: return tarefa.obter_acao(lambda a: a.name == self.NOME_ACAO_SUCESSO).id
        except Exception:
            raise AssertionError(f"{self!r} não possui na tarefa aberta a ação de sucesso")

    @property
    def id_propriedade_controle_nbs (self) -> str:
        """Consultar o ID da propriedade `Controle NBS` na tarefa aberta"""
        tarefa = self.tarefa_aberta
        propriedade = tarefa.obter_propriedade(lambda p: p.name == self.NOME_PROPRIEDADE_CONTROLE_NBS)
        assert propriedade, f"{self!r} não possui na tarefa aberta a propriedade 'Controle NBS'"
        return propriedade.id

    def encaminhar_tarefa_holmes_sucesso (self, numero_controle: str) -> Self: ####"id": self.id_propriedade_controle_nbs, = ID DO CAMPO OBSRVAÇÃO |VALUE = AS VARIAVEISA SE ATULAIZAR
        """Encaminhar a `self.tarefa_aberta` para ação de sucesso
        - Preenchido o campo `Controle NBS`"""
        return self.encaminhar_tarefa(
            self.id_acao_sucesso,
            [{
                "id": self.id_propriedade_controle_nbs,
                "value": numero_controle,
            }]
        )

    @property
    def id_acao_erro (self) -> str:
        """Consultar o ID da ação de erro da tarefa aberta"""
        tarefa = self.tarefa_aberta
        try: return tarefa.obter_acao(lambda a: a.name == self.NOME_ACAO_ERRO).id
        except Exception:
            raise AssertionError(f"{self!r} não possui na tarefa aberta a ação de erro")

    @property
    def id_propriedade_motivo_erro (self) -> str:
        """Consultar o ID da propriedade `Motivo Erro` na tarefa aberta"""
        tarefa = self.tarefa_aberta
        propriedade = tarefa.obter_propriedade(lambda p: p.name == self.NOME_PROPRIEDADE_MOTIVO_ERRO)
        assert propriedade, f"{self!r} não possui na tarefa aberta a propriedade 'Motivo Erro'"
        return propriedade.id

    def encaminhar_tarefa_holmes_erro (self, motivo_erro: str) -> Self:
        """Encaminhar a `self.tarefa_aberta` para ação de erro
        - Preenchido o campo `Motivo Erro`"""
        return self.encaminhar_tarefa(
            self.id_acao_erro,
            [{
                "id": self.id_propriedade_motivo_erro,
                "value": motivo_erro,
            }]
        )

    def condicao_para_processamento (self) -> bool:
        """Realizar a checagem se o processo pode ser processado
        - Checar se o processo está aberto. Remover do webhook não esteja
        - Ignorar caso não possua a tarefa `NOME_TAREFA` aberta
        - Ignorar caso não esteja atribuído ao usuário `ID_USUARIO`"""
        if not self.processo_em_aberto:
            bot.logger.alertar(f"{self!r} não possui o status aberto | Status '{self.holmes.status}' | Removendo do webhook")
            self.remover_webhook()
            return False

        '''try: assert self.atividade_aberta.name == self.NOME_TAREFA, f"Tarefa em aberto do {self!r} não é a Esperada({self.NOME_TAREFA}) | Ignorando"
        except AssertionError as erro:
            bot.logger.alertar(str(erro))
            return False'''

        '''if not self.tarefa_atribuida_a(self.ID_USUARIO):
            bot.logger.alertar(f"{self!r} não possui a tarefa atribuída ao usuário '{self.ID_USUARIO}' | {self.author!r} | Ignorando")
            return False''' ####

        return True

    @staticmethod
    def obter_processos_servico (limite: int = 1000) -> list["ProcessoWebhook"]:
        """Obter os Processos de Serviço no Webhook que devem ser processados"""
        processos = list[ProcessoWebhook]()
        processos_erro = list[ProcessoWebhook]()

        query = dclick.holmes.webhook.QueryProcessosWebhook(
            #"properties.Nota de Serviços ilike 'sim'",
            #"properties.Tipo NF ilike 'NFSe - Serviço'",
            "properties.Tipo NF = 'NFe - Terceiros'"
            # "properties is not null",
            # Properties
        )

        query2 = dclick.holmes.webhook.QueryProcessosWebhook(
            #"properties.Nota de Serviços ilike 'sim'",
            #"properties.Tipo NF ilike 'NFSe - Serviço'",
            "properties.Tipo NF = 'NFe - Terceiros'"
            # "properties is null",
            #Properties
        )

        # Procurar pelos processos
        # Checar se deve ser processado
        # processos_encontrados = query.procurar(limite)
        # bot.logger.alertar(f'PROCESSOS ENCONTRADOS: {processos_encontrados}')

        for processo in query.procurar(limite):
            pw = ProcessoWebhook(processo)
            if pw.condicao_para_processamento():
                processos.append(pw)

        for processo in query2.procurar(limite):
            pw = ProcessoWebhook(processo)
            if pw not in processos:
                processos_erro.append(pw)
            

        # bot.logger.alertar(f'processos: {processos}')
        # bot.logger.alertar(f'processos_erro: {processos_erro}')
        

        # Erro ao realizar o parse das propriedades da tarefa
        # O usuário precisa corrigir manualmente
        # for processo, mensagem_erro in query.itens_webhook_com_properties_invalida:
        #     pw = ProcessoWebhook(processo) # type: ignore
        #     if pw.condicao_para_processamento():
        #         pw.encaminhar_tarefa_holmes_erro(mensagem_erro)
        #     bot.estruturas.Resultado(pw.remover_webhook)

        return processos

__all__ = ["ProcessoWebhook"]