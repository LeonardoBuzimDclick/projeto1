import xml.etree.ElementTree as ET
from datetime import datetime, timedelta


class LerXML:

    def __init__(self, caminho):
        self.tree = ET.parse(caminho)
        self.root = self.tree.getroot()

        self.ns = {
            "nfe": "http://www.portalfiscal.inf.br/nfe"
        }

    def get_text(self, xpath):
        """Retorna texto do primeiro elemento encontrado ou None."""
        el = self.root.find(xpath, self.ns)
        return el.text.strip() if el is not None and el.text else None

    def get_attr(self, xpath, attr):
        """Retorna atributo do primeiro elemento encontrado ou None."""
        el = self.root.find(xpath, self.ns)
        return el.attrib.get(attr) if el is not None else None

    def get_itens(self):
        """Extrai todos os produtos da NF-e."""

        itens = []

        for det in self.root.findall(".//nfe:det", self.ns):

            prod = det.find("nfe:prod", self.ns)

            if prod is None:
                continue

            def texto(tag):
                el = prod.find(f"nfe:{tag}", self.ns)
                return el.text.strip() if el is not None and el.text else None

            item = {
                "numero_item": det.attrib.get("nItem"),

                "codigo": texto("cProd"),
                "ean": texto("cEAN"),
                "descricao": texto("xProd"),

                "ncm": texto("NCM"),
                "cfop": texto("CFOP"),

                "unidade": texto("uCom"),
                "quantidade": texto("qCom"),

                "valor_unitario": texto("vUnCom"),
                "valor_total": texto("vProd"),

                "ean_tributavel": texto("cEANTrib"),
                "unidade_tributavel": texto("uTrib"),
                "quantidade_tributavel": texto("qTrib"),
                "valor_unitario_tributavel": texto("vUnTrib"),
            }

            itens.append(item)

        return itens

    def encontrar_dados_xml(self):

        # ==========================================================
        # DATAS
        # ==========================================================

        dt_emissao = self.get_text(".//nfe:ide/nfe:dhEmi")

        if dt_emissao:
            try:
                emissao = datetime.fromisoformat(
                    dt_emissao
                ).strftime("%d/%m/%Y")
            except ValueError:
                emissao = None
        else:
            emissao = None

        today_date = datetime.today()

        # ==========================================================
        # ITENS
        # ==========================================================

        itens = self.get_itens()

        # Quantidade de itens/produtos diferentes
        qtde_itens = len(itens)

        # Quantidade física total
        quantidade_total = sum(
            float(item["quantidade"].replace(",", "."))
            for item in itens
            if item["quantidade"]
        )

        # ==========================================================
        # DADOS PRINCIPAIS DA NF
        # ==========================================================

        numero_nf = self.get_text(".//nfe:ide/nfe:nNF")
        serie = self.get_text(".//nfe:ide/nfe:serie")

        chave_nf = self.get_attr(
            ".//nfe:infNFe",
            "Id"
        )

        # Remove "NFe" do início da chave
        if chave_nf and chave_nf.startswith("NFe"):
            chave_nf = chave_nf[3:]

        valor_total = self.get_text(".//nfe:total/nfe:ICMSTot/nfe:vNF")

        # ==========================================================
        # EMITENTE / FORNECEDOR
        # ==========================================================

        cnpj_fornecedor = self.get_text(
            ".//nfe:emit/nfe:CNPJ"
        )

        nome_fornecedor = self.get_text(
            ".//nfe:emit/nfe:xNome"
        )

        inscricao_estadual = self.get_text(
            ".//nfe:emit/nfe:IE"
        )

        logradouro_fornecedor = self.get_text(
            ".//nfe:emit/nfe:enderEmit/nfe:xLgr"
        )

        num_logradouro_fornecedor = self.get_text(
            ".//nfe:emit/nfe:enderEmit/nfe:nro"
        )

        complemento_fornecedor = self.get_text(
            ".//nfe:emit/nfe:enderEmit/nfe:xCpl"
        )

        bairro_fornecedor = self.get_text(
            ".//nfe:emit/nfe:enderEmit/nfe:xBairro"
        )

        cep_fornecedor = self.get_text(
            ".//nfe:emit/nfe:enderEmit/nfe:CEP"
        )

        municipio_fornecedor = self.get_text(
            ".//nfe:emit/nfe:enderEmit/nfe:xMun"
        )

        uf_fornecedor = self.get_text(
            ".//nfe:emit/nfe:enderEmit/nfe:UF"
        )

        telefone_fornecedor = self.get_text(
            ".//nfe:emit/nfe:enderEmit/nfe:fone"
        )

        # NF-e normalmente não possui e-mail do emitente nesse bloco
        email_fornecedor = self.get_text(
            ".//nfe:emit/nfe:email"
        )

        # ==========================================================
        # DESTINATÁRIO / TOMADOR
        # ==========================================================

        cnpj_tomador = self.get_text(
            ".//nfe:dest/nfe:CNPJ"
        )

        nome_tomador = self.get_text(
            ".//nfe:dest/nfe:xNome"
        )

        inscricao_estadual_tomador = self.get_text(
            ".//nfe:dest/nfe:IE"
        )

        email_tomador = self.get_text(
            ".//nfe:dest/nfe:email"
        )

        telefone_tomador = self.get_text(
            ".//nfe:dest/nfe:enderDest/nfe:fone"
        )

        cep_tomador = self.get_text(
            ".//nfe:dest/nfe:enderDest/nfe:CEP"
        )

        logradouro_tomador = self.get_text(
            ".//nfe:dest/nfe:enderDest/nfe:xLgr"
        )

        numero_tomador = self.get_text(
            ".//nfe:dest/nfe:enderDest/nfe:nro"
        )

        complemento_tomador = self.get_text(
            ".//nfe:dest/nfe:enderDest/nfe:xCpl"
        )

        bairro_tomador = self.get_text(
            ".//nfe:dest/nfe:enderDest/nfe:xBairro"
        )

        municipio_tomador = self.get_text(
            ".//nfe:dest/nfe:enderDest/nfe:xMun"
        )

        uf_tomador = self.get_text(
            ".//nfe:dest/nfe:enderDest/nfe:UF"
        )

        # ==========================================================
        # VALORES / IMPOSTOS
        # ==========================================================

        valor_produtos = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vProd"
        )

        valor_frete = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vFrete"
        )

        valor_seguro = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vSeg"
        )

        valor_desconto = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vDesc"
        )

        valor_icms = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vICMS"
        )

        valor_icms_st = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vST"
        )

        valor_ipi = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vIPI"
        )

        valor_pis = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vPIS"
        )

        valor_cofins = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vCOFINS"
        )

        valor_outros = self.get_text(
            ".//nfe:total/nfe:ICMSTot/nfe:vOutro"
        )

        # ==========================================================
        # COBRANÇA
        # ==========================================================

        numero_fatura = self.get_text(
            ".//nfe:cobr/nfe:fat/nfe:nFat"
        )

        valor_fatura = self.get_text(
            ".//nfe:cobr/nfe:fat/nfe:vLiq"
        )

        numero_duplicata = self.get_text(
            ".//nfe:cobr/nfe:dup/nfe:nDup"
        )

        vencimento_xml = self.get_text(
            ".//nfe:cobr/nfe:dup/nfe:dVenc"
        )

        valor_duplicata = self.get_text(
            ".//nfe:cobr/nfe:dup/nfe:vDup"
        )

        # ==========================================================
        # TRANSPORTE
        # ==========================================================

        quantidade_volumes = self.get_text(
            ".//nfe:transp/nfe:vol/nfe:qVol"
        )

        peso_liquido = self.get_text(
            ".//nfe:transp/nfe:vol/nfe:pesoL"
        )

        peso_bruto = self.get_text(
            ".//nfe:transp/nfe:vol/nfe:pesoB"
        )

        # ==========================================================
        # INFORMAÇÕES ADICIONAIS
        # ==========================================================

        informacoes_adicionais = self.get_text(
            ".//nfe:infAdic/nfe:infCpl"
        )

        numero_pedido = self.get_text(
            ".//nfe:compra/nfe:xPed"
        )

        # ==========================================================
        # CÓDIGOS / IDENTIFICAÇÃO
        # ==========================================================

        natureza_operacao = self.get_text(
            ".//nfe:ide/nfe:natOp"
        )

        cfop = (
            itens[0]["cfop"]
            if itens
            else None
        )

        # ==========================================================
        # RETORNO
        # ==========================================================

        dados = {

            # ------------------------------------------------------
            # PRINCIPAIS
            # ------------------------------------------------------

            "check": (
                f"{numero_nf} - "
                f"{cnpj_fornecedor} - "
                f"{valor_total}"
            ),

            "numero_nfe": numero_nf,
            "serie": serie,
            "emissao": emissao,
            "chave_nf": chave_nf,
            "valor_total": valor_total,

            # ------------------------------------------------------
            # FORNECEDOR
            # ------------------------------------------------------

            "cnpj_fornecedor": cnpj_fornecedor,
            "nome_fornecedor": nome_fornecedor,
            "inscricao_estadual": inscricao_estadual,

            "inscricao_municipal": None,

            "cep_fornecedor": cep_fornecedor,
            "logradouro_fornecedor": logradouro_fornecedor,
            "num_logradouro_fornecedor": num_logradouro_fornecedor,
            "bairro_fornecedor": bairro_fornecedor,
            "email_fornecedor": email_fornecedor,

            "complemento_fornecedor": complemento_fornecedor,
            "municipio_fornecedor": municipio_fornecedor,
            "uf_fornecedor": uf_fornecedor,
            "telefone_fornecedor": telefone_fornecedor,

            # ------------------------------------------------------
            # PRODUTOS / ITENS
            # ------------------------------------------------------

            "qtde_itens": qtde_itens,
            "quantidade_total": quantidade_total,
            "itens": itens,

            # Mantidos para compatibilidade com código antigo
            "descricao": (
                itens[0]["descricao"]
                if itens
                else None
            ),

            "valor_unitario": (
                itens[0]["valor_unitario"]
                if itens
                else None
            ),

            "quantidade": (
                itens[0]["quantidade"]
                if itens
                else None
            ),

            "unidade": (
                itens[0]["unidade"]
                if itens
                else None
            ),

            # ------------------------------------------------------
            # DADOS COMERCIAIS
            # ------------------------------------------------------

            "natureza_operacao": natureza_operacao,
            "cfop": cfop,
            "nbs_fornecedor": None,

            # ------------------------------------------------------
            # TOMADOR / CLIENTE
            # ------------------------------------------------------

            "cnpj_tomador": cnpj_tomador,
            "nome_tomador": nome_tomador,
            "email_tomador": email_tomador,
            "telefone_tomador": telefone_tomador,

            "cep_tomador": cep_tomador,
            "logradouro_tomador": logradouro_tomador,
            "numero_tomador": numero_tomador,
            "bairro_tomador": bairro_tomador,
            "complemento_tomador": complemento_tomador,

            "inscricao_estadual_tomador": inscricao_estadual_tomador,
            "municipio_tomador": municipio_tomador,
            "uf_tomador": uf_tomador,

            # ------------------------------------------------------
            # VALORES
            # ------------------------------------------------------

            "valor_produtos": valor_produtos,
            "valor_frete": valor_frete,
            "valor_seguro": valor_seguro,
            "valor_desconto": valor_desconto,

            "valor_iss": None,

            "valor_icms": valor_icms,
            "valor_icms_st": valor_icms_st,
            "valor_ipi": valor_ipi,
            "valor_pis": valor_pis,
            "valor_cofins": valor_cofins,
            "valor_outros": valor_outros,

            "valor_liquido": valor_fatura or valor_total,

            "valor_total_tributos_municipais": None,
            "valor_total_tributos_federais": None,

            # ------------------------------------------------------
            # SERVIÇO
            # ------------------------------------------------------

            "codigo_servico_municipal": None,
            "codigo_servico_nacional": None,
            "codigo_nbs": None,

            # ------------------------------------------------------
            # COBRANÇA
            # ------------------------------------------------------

            "numero_fatura": numero_fatura,
            "numero_duplicata": numero_duplicata,
            "vencimento_xml": vencimento_xml,
            "valor_duplicata": valor_duplicata,

            # ------------------------------------------------------
            # TRANSPORTE
            # ------------------------------------------------------

            "quantidade_volumes": quantidade_volumes,
            "peso_liquido": peso_liquido,
            "peso_bruto": peso_bruto,

            # ------------------------------------------------------
            # OUTROS
            # ------------------------------------------------------

            "numero_dps": None,
            "data_competencia": None,
            "municipio_prestacao": None,
            "municipio_emissao": municipio_fornecedor,

            "numero_pedido": numero_pedido,
            "informacoes_adicionais": informacoes_adicionais,

            # ------------------------------------------------------
            # PADRÕES DO SEU PROCESSO
            # ------------------------------------------------------

            "parcela": "1",
            "condicao_pagamento": "30 DIAS (CARTEIRA)",
            "item_avulso": "Produto",
            "agente": "CARTEIRA",
            "titulo": "DUPLICATA",

            # Mantém como quantidade total da nota
            "quantidade": quantidade_total,
        }

        # Gera item_01, item_02, ... (referência/código do item)
        for i, item_xml in enumerate(itens, start=1):
            chave = f"item_{i:02d}"
            # Prioriza o código do produto (cProd) que é o que o Dealer usa como referência
            dados[chave] = item_xml.get("codigo")

        return dados