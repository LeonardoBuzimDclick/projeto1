import dclick
import bot
import src
from dclick.email import notificar_email_simples
# from dclick.holmes.webhook import remover_webhook_direto
from adt import extrator_xml, extrair_processos
from src.banco import *
from src.config import get, get_lista

import os
from datetime import datetime
import yagmail 
from time import sleep
import psutil
import pyautogui
import sys
from enum import Enum
import re
import json
from openpyxl import Workbook, load_workbook
import subprocess
import requests

from bot.logger.interfaces import MainLogger

import psutil
import logging
logging.getLogger('cssutils').setLevel(logging.CRITICAL)
logging.getLogger('CSSUTILS').setLevel(logging.CRITICAL)



# NOME_BOT = 'Lançamento_de_Nfs_Terceiros'

# ---------- carregado do config.ini ----------
NOME_BOT = get("geral", "nome_bot", default="Lançamento_de_Nfs_Terceiros")
TOKEN    = get("holmes", "token")

login    = get("email", "login")
password = get("email", "password")
yag      = yagmail.SMTP(user=login, password=password)

LISTAEMAIL  = get_lista("email", "destinatarios_erro")
LISTAEMAIL2 = get_lista("email", "destinatarios_alerta")
# --------------------------------------------

logger = MainLogger(NOME_BOT).inicializar_logger()
baseDirectory = os.getcwd()
excelDirectory = f'{baseDirectory}/adt/relatorios'
screenshotsDirectory = f"{baseDirectory}/adt/prints"
log_filename = datetime.now().strftime("%H_%M_%S")
today = datetime.today().strftime('%Y-%m-%d')

if os.path.exists(f'{excelDirectory}/{today}') == False:
    os.makedirs(f'{excelDirectory}/{today}')

WRITER = f'{excelDirectory}/{today}/{NOME_BOT}__{today}__{log_filename}.xlsx'

'''LISTAEMAIL = ['leonardo.buzim@dclick.com.br', 'suporte@dclick.com.br', 'luis.cavalcante@adtsa.com.br', 'michael.teixeira@dclick.com.br', 'gilberto.junior@dclick.com.br', 'franciscco.junior@dclick.com.br']
LISTAEMAIL2 = ['leonardo.buzim@dclick.com.br', 'suporte@dclick.com.br', 'luis.cavalcante@adtsa.com.br', 'michael.teixeira@dclick.com.br', 'gilberto.junior@dclick.com.br', 'franciscco.junior@dclick.com.br']
login= "suporte@dclick.com.br"
password= "vanxhewjbhhuyoly"
yag = yagmail.SMTP(user=login, password=password)
TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoiNjdlNWFmYTcxYzI3MmJlYTBhMGRlZmJkIiwiaWF0IjoxNzQzMTA1OTU5fQ.YoITYNmT4wutsjwv1i31a34qUcz8_nyyP9CiHzcWSO4"
'''


class Localizadores_menus (Enum):
    """Classe com os Localizadores de todos os menus"""
    ADMINISTRACAO = "//button[normalize-space(.)='Administração']"
    ADMINISTRACAO2 = "button#ext-gen26"
    EMPRESA = "button#ext-gen77"
    PRODUTOS = "//button[normalize-space(.)='Produtos']"
    PRODUTOS2 = "button#ext-gen36"
    INTEGRACAO = "//button[normalize-space(.)='Integração']"
    INTEGRACAO2 = "button#ext-gen39"



class Listas ():

    MAPEAMENTO_DEPARTAMENTOS = {
    "f_i_percentual_do_rateio": "F&I",
    "pecas_percentual_do_rateio": "PECAS",
    "juridico_percentual_do_rateio": "JURIDICO",
    "consorcio_percentual_do_rateio": "CONSORCIO",
    "acessorios_percentual_do_rateio": "ACESSORIOS",
    "venda_direta_percentual_do_rateio": "VENDA DIRETA",
    "administracao_percentual_do_rateio": "ADMINISTRAÇAO",
    "novos_percentual_do_rateio": "VEICULOS NOVOS",
    "seminovos_percentual_do_rateio": "VEICULOS USADOS",
    "assistencia_tecnica_percentual_do_rateio": "ASSISTENCIA TECNICA",
    "funilaria_e_pintura_percentual_do_rateio": "FUNILARIA E PINTURA",
    "administracao_adt_percentual_do_rateio": "ADMINISTRAÇAO - ADT",
    "venda_internet_vdi_percentual_do_rateio": "VENDA INTERNET (VDI)",
    }


def show_exception_and_exit(exc_value):

    # logger.informar(exc_value, exc_info=(exc_type, exc_value, tb )) 
    logger.informar(exc_value) 
    agora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    pyautogui.screenshot().save(f"{screenshotsDirectory}/{agora}.png")

    with open(f'{baseDirectory}\\EMAIL\\emailErro.html', 'r', encoding='utf-8') as fileError:
        templateError = fileError.read()
        htmlError = templateError
        yag.send(to=LISTAEMAIL, subject=f"ERRO - ADTS - Lançamento de NFs - Terceiros",
        contents=htmlError,
        attachments=[WRITER])
    
    logger.informar(f'Error e-mail sent')

    matar_chrome()

    sys.exit(1)




def email_sucesso():


    with open(f'{baseDirectory}\\EMAIL\\emailSucess.html', 'r', encoding='utf-8') as fileError:
        templateError = fileError.read()
        htmlError = templateError
        yag.send(to=LISTAEMAIL, subject=f"Finalizado - ADTS - Lançamento de NFs - Terceiros",
        contents=htmlError,
        attachments=[WRITER])
    
    logger.informar(f'Sucesso e-mail sent')

    sys.exit(0)




def email_alerta(exc_value, empresa):
    try: pyautogui.screenshot().save(f"{screenshotsDirectory}/Alerta_{log_filename}.png")
    except Exception as e:
        logger.informar(f'Erro no Print: {type(e).__name__}: {e}')

    with open(f'{baseDirectory}\\EMAIL\\ALERTA_email.html', 'r', encoding='utf-8') as fileError:
        templateError = fileError.read()
        htmlError = templateError.replace("{ALERTA}", exc_value)
    yag.send(to=LISTAEMAIL2, subject=f"ALERTA - ADTSA - Montadoras - {empresa}", contents=htmlError, attachments=[f"{screenshotsDirectory}/Alerta_{log_filename}.png"])

    logger.informar(f'Alerta e-mail sent')
    

def matar_chrome():
    for p in psutil.process_iter(['name', 'pid']):
        if p.info['name'] in ('chrome.exe', 'undetected_chromedriver.exe'):
            try:
                p.kill()
            except:
                pass



def lista_empresas():
    cnpjs = [
    '41341427000211',
    '41341427000130',
    '09941977001150',
    '09941977001079',
    '09941977000935',
    '09941977000854',
    '09941977000773',
    '09941977000692',
    '09941977000188',
    '00324601000230',
    '00324601000400',
    '00324601000150',
    '22424379000795',
    '22424379000442',
    '22424379000523',
    '22424379000604',
    '22424379000361',
    '22424379000108',
    '11884444000749',
    '11884444000234',
    '11884444000668',
    '11884444000820',
    '11884444000404',
    '11884444000153',
    '48723557000349',
    '48723557000420',
    '48723557000268',
    '48723557000187',
    '11840303000309',
    '11840303000210',
    '11840303000139',
    '49783704000177',
    '48782730000380',
    '48782730000118',
    '59538630000167',
    '23756210000100',
    '10848372000711',
    '10848372000550',
    '10848372000630',
    '10848372000479',
    '10848372000398',
    '10848372000126'
    ]
    return cnpjs



def excel_inicio(nome_arquivo):
    if not os.path.exists(nome_arquivo):
        wb = Workbook()
        wb.save(nome_arquivo)


def criar_e_preencher_excel(
    nome_arquivo,
    titulo,
    linhas,
    cabecalho: list | None = None,
    ):

    """
    Cria o arquivo Excel se não existir,
    cria a aba se não existir (com cabeçalho, se informado),
    e adiciona os dados na aba.
    """

    if os.path.exists(nome_arquivo):
        wb = load_workbook(nome_arquivo)
    else:
        wb = Workbook()
        wb.remove(wb.active)

    if titulo not in wb.sheetnames:
        ws = wb.create_sheet(title=titulo)

        if cabecalho:
            ws.append(cabecalho)
    else:
        ws = wb[titulo]

    linha_excel = []
    for item in linhas:
        if isinstance(item, (list, dict)):
            linha_excel.append(json.dumps(item, ensure_ascii=False, default=str))
        else:
            linha_excel.append(item)

    ws.append(linha_excel)
    #ws.append(str(linhas))

    wb.save(nome_arquivo)




def buscar_erro(navegador, logger, item):
    resultado_final= 'ERRO NO PREENCHIMENTO DEALER: '

    navegador.alterar_timeout(3)
    elementos = navegador.procurar('//span[@id="gxErrorViewer"]') ###
    logger.informar(f"Erro encontrado: {elementos}")

    navegador.alterar_timeout()
    erro = False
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
            erro = True


    if erro is False:
        return True, True 

    else:
        resultado_final = resultado_final.strip().replace('\n', ' ')
        logger.informar(f"resultado_final: {resultado_final}")

        item['resultado_processamento'] = resultado_final


        return navegador, 'erro'
