import xml.etree.ElementTree as ET
from datetime import datetime
 
NS = {"nfe": "http://www.portalfiscal.inf.br/nfe"}
 
 
class LerXML:
    """Extrai dados de uma NF-e (nfeProc / NFe, modelo 55)."""
 
    def __init__(self, caminho):
        self.root = ET.parse(caminho).getroot()
 
    # ------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------
 
    def texto(self, base, xpath):
        """Texto do primeiro elemento encontrado a partir de `base`, ou None."""
        el = base.find(xpath, NS)
        return el.text.strip() if el is not None and el.text else None
 
    def atributo(self, xpath, attr):
        el = self.root.find(xpath, NS)
        return el.attrib.get(attr) if el is not None else None
 
    # ------------------------------------------------------------
    # Itens
    # ------------------------------------------------------------
 
    def get_itens(self):
        itens = []
        for det in self.root.findall(".//nfe:det", NS):
            prod = det.find("nfe:prod", NS)
            if prod is None:
                continue
            itens.append({
                "numero_item": det.attrib.get("nItem"),
                "codigo": self.texto(prod, "nfe:cProd"),
                "ean": self.texto(prod, "nfe:cEAN"),
                "descricao": self.texto(prod, "nfe:xProd"),
                "ncm": self.texto(prod, "nfe:NCM"),
                "cfop": self.texto(prod, "nfe:CFOP"),
                "unidade": self.texto(prod, "nfe:uCom"),
                "quantidade": self.texto(prod, "nfe:qCom"),
                "valor_unitario": self.texto(prod, "nfe:vUnCom"),
                "valor_total": self.texto(prod, "nfe:vProd"),
            })
        return itens
 
    # ------------------------------------------------------------
    # Extração principal
    # ------------------------------------------------------------
 
    def extrair(self):
        r = self.root
        itens = self.get_itens()
 
        dh_emi = self.texto(r, ".//nfe:ide/nfe:dhEmi")
        emissao = None
        if dh_emi:
            try:
                emissao = datetime.fromisoformat(dh_emi).strftime("%d/%m/%Y")
            except ValueError:
                emissao = None
 
        chave_nf = self.atributo(".//nfe:infNFe", "Id")
        if chave_nf and chave_nf.startswith("NFe"):
            chave_nf = chave_nf[3:]
 
        quantidade_total = sum(
            float(i["quantidade"].replace(",", "."))
            for i in itens if i["quantidade"]
        )
 
        return {
            # Identificação
            "numero_nfe": self.texto(r, ".//nfe:ide/nfe:nNF"),
            "serie": self.texto(r, ".//nfe:ide/nfe:serie"),
            "emissao": emissao,
            "chave_nf": chave_nf,
            "natureza_operacao": self.texto(r, ".//nfe:ide/nfe:natOp"),
 
            # Fornecedor (emitente)
            "cnpj_fornecedor": self.texto(r, ".//nfe:emit/nfe:CNPJ"),
            "nome_fornecedor": self.texto(r, ".//nfe:emit/nfe:xNome"),
            "ie_fornecedor": self.texto(r, ".//nfe:emit/nfe:IE"),
            "logradouro_fornecedor": self.texto(r, ".//nfe:emit/nfe:enderEmit/nfe:xLgr"),
            "numero_fornecedor": self.texto(r, ".//nfe:emit/nfe:enderEmit/nfe:nro"),
            "bairro_fornecedor": self.texto(r, ".//nfe:emit/nfe:enderEmit/nfe:xBairro"),
            "cep_fornecedor": self.texto(r, ".//nfe:emit/nfe:enderEmit/nfe:CEP"),
            "municipio_fornecedor": self.texto(r, ".//nfe:emit/nfe:enderEmit/nfe:xMun"),
            "uf_fornecedor": self.texto(r, ".//nfe:emit/nfe:enderEmit/nfe:UF"),
            "telefone_fornecedor": self.texto(r, ".//nfe:emit/nfe:enderEmit/nfe:fone"),
 
            # Tomador (destinatário)
            "cnpj_tomador": self.texto(r, ".//nfe:dest/nfe:CNPJ"),
            "nome_tomador": self.texto(r, ".//nfe:dest/nfe:xNome"),
            "ie_tomador": self.texto(r, ".//nfe:dest/nfe:IE"),
            "email_tomador": self.texto(r, ".//nfe:dest/nfe:email"),
            "logradouro_tomador": self.texto(r, ".//nfe:dest/nfe:enderDest/nfe:xLgr"),
            "numero_tomador": self.texto(r, ".//nfe:dest/nfe:enderDest/nfe:nro"),
            "bairro_tomador": self.texto(r, ".//nfe:dest/nfe:enderDest/nfe:xBairro"),
            "cep_tomador": self.texto(r, ".//nfe:dest/nfe:enderDest/nfe:CEP"),
            "municipio_tomador": self.texto(r, ".//nfe:dest/nfe:enderDest/nfe:xMun"),
            "uf_tomador": self.texto(r, ".//nfe:dest/nfe:enderDest/nfe:UF"),
            "telefone_tomador": self.texto(r, ".//nfe:dest/nfe:enderDest/nfe:fone"),
 
            # Itens
            "qtde_itens": len(itens),
            "quantidade_total": quantidade_total,
            "itens": itens,
 
            # Totais / impostos
            "valor_produtos": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vProd"),
            "valor_frete": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vFrete"),
            "valor_seguro": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vSeg"),
            "valor_desconto": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vDesc"),
            "valor_icms": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vICMS"),
            "valor_icms_st": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vST"),
            "valor_ipi": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vIPI"),
            "valor_pis": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vPIS"),
            "valor_cofins": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vCOFINS"),
            "valor_outros": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vOutro"),
            "valor_total": self.texto(r, ".//nfe:total/nfe:ICMSTot/nfe:vNF"),
 
            # Cobrança (primeira duplicata/parcela)
            "numero_fatura": self.texto(r, ".//nfe:cobr/nfe:fat/nfe:nFat"),
            "valor_fatura": self.texto(r, ".//nfe:cobr/nfe:fat/nfe:vLiq"),
            "numero_duplicata": self.texto(r, ".//nfe:cobr/nfe:dup/nfe:nDup"),
            "vencimento": self.texto(r, ".//nfe:cobr/nfe:dup/nfe:dVenc"),
            "valor_duplicata": self.texto(r, ".//nfe:cobr/nfe:dup/nfe:vDup"),
 
            # Transporte
            "quantidade_volumes": self.texto(r, ".//nfe:transp/nfe:vol/nfe:qVol"),
            "peso_liquido": self.texto(r, ".//nfe:transp/nfe:vol/nfe:pesoL"),
            "peso_bruto": self.texto(r, ".//nfe:transp/nfe:vol/nfe:pesoB"),
 
            # Outros
            "numero_pedido": self.texto(r, ".//nfe:compra/nfe:xPed"),
            "informacoes_adicionais": self.texto(r, ".//nfe:infAdic/nfe:infCpl"),
        }