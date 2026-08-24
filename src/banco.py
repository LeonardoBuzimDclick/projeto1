#from src.infos import *
import bot
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["Controle_NFS_Terceiros"]

recebidas = db["Recebidas"]
lancadas = db["Lançadas"]
nf_erro = db["Erro"]


def lancar_banco_Lancadas(item):
    # NFs finalizadas, lançadas no Holmes
    lancadas.insert_one(item)

def lancar_banco_Erro(item):
    # NFs com erro no lançamento
    nf_erro.insert_one(item)



# def lancar_banco_Recebidas(check, data_modificacao, status, webhook_dados, logger):
def lancar_banco_Recebidas(item):
    # NFProcessoss recebidos pelo webhoook 
    # recebidas.insert_one({'check': check, 'data_modificacao': data_modificacao, 'status': status, 'webhook_dados': webhook_dados})
    recebidas.insert_one(item)





def checar_existencia_banco_acessadas2(check_down, check_down2, registro):
    if "check_down2" not in registro:
        atualizar_item_acessadas(check_down, check_down2)
        existe = None

    elif registro["check_down2"] == check_down2["check_down2"]:
        existe = True

    else:
        existe = None
        
    return existe



def checar_existencia_banco_recebidas(check):
    existe = recebidas.find_one({'check': check}) is not None
    return existe

def checar_atualizacao_item_recebidas(check, data_modificacao, webhook_dados):
    existe = recebidas.find_one({'check': check})

    if existe["data_modificacao"] == data_modificacao and existe["status"] != 'iniciado': 
        return True
    elif existe["data_modificacao"] == data_modificacao and existe["status"] == 'iniciado': 
        return False
    else: 
        atualizar_item_recebidas(check, {"data_modificacao": data_modificacao, 'webhook_dados': webhook_dados})
        return False


def atualizar_item_recebidas(check, novos_dados: dict):
    recebidas.update_one(
        {'check': check},
        {'$set': novos_dados}
    )

def atualizar_item_recebidas_completo(check, item_completo: dict):
    recebidas.replace_one(
        {'check': check},
        item_completo
    )


import pyodbc



def consultar_nota_fiscal(nf, cnpj) -> list[dict]:

    DRIVER, SERVER, UID, PWD, DATABASE, ENCRYPT, TABLE= bot.configfile.obter_opcoes_obrigatorias("dealernet.database", "nome_driver", "server", "uid", "pwd", "database", "encrypt", 'table')

    '''CONN_STRING = (
    f"DRIVER={DRIVER};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    f"UID={UID};"
    f"PWD={PWD};"
    f"Encrypt={Encrypt};"
    )'''

    CONN_STRING = (
        f"DRIVER={DRIVER};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        f"Encrypt={ENCRYPT};"
    )
    
    query = f"""SELECT
            Pessoa.Pessoa_Nome                AS Fornecedor,
            Pessoa.Pessoa_DocIdentificador    AS CNPJ,
            NotaFiscal.NotaFiscal_ValorTotal  AS Valor_NF,
            NotaFiscal.NotaFiscal_DataEmissao AS Data_Emissao,
            NotaFiscal.NotaFiscal_Numero      AS Numero_NF,
            NotaFiscal.NotaFiscal_Codigo      AS Numero_Codigo,
            NotaFiscal.NotaFiscal_Serie       AS Numero_Serie
        FROM dbo.NotaFiscal
        JOIN Pessoa ON Pessoa.Pessoa_Codigo = NotaFiscal.NotaFiscal_PessoaCod
        WHERE NotaFiscal.NotaFiscal_Numero = ?
            and Pessoa.Pessoa_DocIdentificador = ?
    """
    with pyodbc.connect(CONN_STRING, user=UID, password=PWD, timeout=10) as conn:
        cursor = conn.cursor()
        cursor.execute(query, (nf, cnpj))
        colunas = [col[0] for col in cursor.description]
        return [dict(zip(colunas, row)) for row in cursor.fetchall()]
    


def validar_item(item): 
    CAMPOS_OBRIGATORIOS = [ 'valor', 'filial', 'tipo_nf', 'cnpj_emissor', 'centro_de_custo', 'conta_gerencial', 'numero_da_nota', 'data_de_emissao']

    erros = [] 
    for campo in CAMPOS_OBRIGATORIOS: 
        print(item.get(campo))
        if not item.get(campo) or item.get(campo) is None or item.get(campo) == "None": 
            erros.append(campo) 
    
    return erros




'''filtro = {"status": "pendenciado"}

resultados = recebidas.find(filtro)

for doc in resultados:
    try: print(doc['check'], '  |  ', doc['webhook_dados']['id_pro'])
    except: print(doc['check'])'''





