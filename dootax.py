import os
import base64
import datetime
import json
import requests
import oracledb

# Configurações globais
oracledb.init_oracle_client(lib_dir=r"C:\instantclient-basic-windows.x64-23.5.0.24.07\instantclient_23_5")
LOG_DIR = r"C:\dootax\log"
XML_DIR = r"C:\dootax\xml"
EXECUTION_LOG_FILE = os.path.join(LOG_DIR, "execution_log.json")
DAILY_LOG_FILE_TEMPLATE = os.path.join(LOG_DIR, "{date}_daily_log.json")
API_URL = ""
#IMPORTANTE VERIFICAR SE É APENAS UM LINK PARA TODOS 
SENT_FILES_LOG = os.path.join(LOG_DIR, "sent_files.log")

# Função para conectar ao Oracle
def conectar_oracle():
    try:
        conn = oracledb.connect(user="", password="", dsn="") 
        return conn, None
    except Exception as e:
        return None, f"Erro ao conectar: {e}"

# Função para buscar empresas que utilizam Dootax
def buscar_empresas(connection):
    query = """
    SELECT EMPRESA_APOLLO, REVENDA_APOLLO, URL_DOOTAX, ALIAS_DOOTAX, TOKEN_DOOTAX, CONTABIL_LIBERADO 
    FROM 
    WHERE USA_DOOTAX = 'S'
    AND CONTABIL_LIBERADO = 'S'
  
    """

    # Caso queira testar com uma empresa adicione:
    # AND EMPRESA_APOLLO = 5
    # AND REVENDA_APOLLO = 3


    try:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return [
                {
                    "EMPRESA_APOLLO": row[0],
                    "REVENDA_APOLLO": row[1],
                    "URL_DOOTAX": row[2],
                    "ALIAS_DOOTAX": row[3],
                    "TOKEN_DOOTAX": row[4],
                }
                for row in cursor
            ], None
    except Exception as e:
        return None, f"Erro ao buscar empresas: {e}"

# AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')

def buscar_notas_difal(connection, empresa, revenda, last_execution_time):
    # Definir as queries de acordo com as condições
    if empresa == 1 and revenda != 1:
        query = """
        SELECT
            fmc.DTA_PROCESSAMENTO,
            fmc.EMPRESA,
            fmc.REVENDA,
            fmn.XML_NFE,
            fmc.NUMERO_NOTA_FISCAL,
            fmc.VAL_ICMS_PARTIL_UF_DEST,
            fmc.NFE_CHAVE_ACESSO,
            fmc.UF_CLIENTE,
            fmc.TIPO_TRANSACAO
        FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
        WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
          AND fmc.VAL_ICMS_PARTIL_UF_DEST > 0
          AND fmc.EMPRESA = 1 AND fmc.REVENDA <> 1
          AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
          AND fmc.EMPRESA = fmn.EMPRESA 
          AND fmc.REVENDA = fmn.REVENDA 
          AND fmc.SERIE_NOTA_FISCAL = fmn.SERIE_NOTA_FISCAL 
          AND fmc.CONTADOR = fmn.CONTADOR 
          AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')
        """
    elif empresa == 1 and revenda == 1:
        query = """
        SELECT
            fmc.DTA_PROCESSAMENTO,
            fmc.EMPRESA,
            fmc.REVENDA,
            fmn.XML_NFE,
            fmc.NUMERO_NOTA_FISCAL,
            fmc.VAL_ICMS_PARTIL_UF_DEST,
            fmc.NFE_CHAVE_ACESSO,
            fmc.UF_CLIENTE,
            fmc.TIPO_TRANSACAO
        FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
        WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
          AND fmc.VAL_ICMS_PARTIL_UF_DEST > 0
          AND fmc.EMPRESA = 1 AND fmc.REVENDA = 1 AND fmc.UF_CLIENTE NOT IN ('BA', 'MG', 'RJ', 'RS', 'SC', 'SP')
          AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
          AND fmc.EMPRESA = fmn.EMPRESA 
          AND fmc.REVENDA = fmn.REVENDA 
          AND fmc.SERIE_NOTA_FISCAL = fmn.SERIE_NOTA_FISCAL 
          AND fmc.CONTADOR = fmn.CONTADOR 
          AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')

        """
    elif empresa == 5 and revenda in [1, 2]:
        query = """
        SELECT
            fmc.DTA_PROCESSAMENTO,
            fmc.EMPRESA,
            fmc.REVENDA,
            fmn.XML_NFE,
            fmc.NUMERO_NOTA_FISCAL,
            fmc.VAL_ICMS_PARTIL_UF_DEST,
            fmc.NFE_CHAVE_ACESSO,
            fmc.UF_CLIENTE,
            fmc.TIPO_TRANSACAO
        FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
        WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
          AND fmc.VAL_ICMS_PARTIL_UF_DEST > 0
          AND fmc.EMPRESA = 5 AND fmc.REVENDA IN (1, 2)
          AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
          AND fmc.EMPRESA = fmn.EMPRESA 
          AND fmc.REVENDA = fmn.REVENDA 
          AND fmc.SERIE_NOTA_FISCAL = fmn.SERIE_NOTA_FISCAL 
          AND fmc.CONTADOR = fmn.CONTADOR 
          AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')

        """
    elif empresa == 5 and revenda == 3:
        query = """
        SELECT
            fmc.DTA_PROCESSAMENTO,
            fmc.EMPRESA,
            fmc.REVENDA,
            fmn.XML_NFE,
            fmc.NUMERO_NOTA_FISCAL,
            fmc.VAL_ICMS_PARTIL_UF_DEST,
            fmc.NFE_CHAVE_ACESSO,
            fmc.UF_CLIENTE,
            fmc.TIPO_TRANSACAO
        FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
        WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
          AND fmc.VAL_ICMS_PARTIL_UF_DEST > 0
          AND fmc.EMPRESA = 5 AND fmc.REVENDA = 3 AND fmc.UF_CLIENTE <> 'SP'
          AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
          AND fmc.EMPRESA = fmn.EMPRESA 
          AND fmc.REVENDA = fmn.REVENDA 
          AND fmc.SERIE_NOTA_FISCAL = fmn.SERIE_NOTA_FISCAL 
          AND fmc.CONTADOR = fmn.CONTADOR 
          AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')

        """
    elif empresa == 50 and revenda != 2:
        query = """
        SELECT
            fmc.DTA_PROCESSAMENTO,
            fmc.EMPRESA,
            fmc.REVENDA,
            fmn.XML_NFE,
            fmc.NUMERO_NOTA_FISCAL,
            fmc.VAL_ICMS_PARTIL_UF_DEST,
            fmc.NFE_CHAVE_ACESSO,
            fmc.UF_CLIENTE,
            fmc.TIPO_TRANSACAO
        FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
        WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
          AND fmc.VAL_ICMS_PARTIL_UF_DEST > 0
          AND fmc.EMPRESA = 50 AND fmc.REVENDA <> 2
          AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
          AND fmc.EMPRESA = fmn.EMPRESA 
          AND fmc.REVENDA = fmn.REVENDA 
          AND fmc.SERIE_NOTA_FISCAL = fmn.SERIE_NOTA_FISCAL 
          AND fmc.CONTADOR = fmn.CONTADOR 
          AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')

        """
    elif empresa == 50 and revenda == 2:
        query = """
        SELECT
            fmc.DTA_PROCESSAMENTO,
            fmc.EMPRESA,
            fmc.REVENDA,
            fmn.XML_NFE,
            fmc.NUMERO_NOTA_FISCAL,
            fmc.VAL_ICMS_PARTIL_UF_DEST,
            fmc.NFE_CHAVE_ACESSO,
            fmc.UF_CLIENTE,
            fmc.TIPO_TRANSACAO
        FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
        WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
          AND fmc.VAL_ICMS_PARTIL_UF_DEST > 0
          AND fmc.EMPRESA = 50 AND fmc.REVENDA = 2 AND fmc.UF_CLIENTE NOT IN ('SP', 'SC')
          AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
          AND fmc.EMPRESA = fmn.EMPRESA 
          AND fmc.REVENDA = fmn.REVENDA 
          AND fmc.SERIE_NOTA_FISCAL = fmn.SERIE_NOTA_FISCAL 
          AND fmc.CONTADOR = fmn.CONTADOR 
          AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')

        """
    else:
        query = """
        SELECT
            fmc.DTA_PROCESSAMENTO,
            fmc.EMPRESA,
            fmc.REVENDA,
            fmn.XML_NFE,
            fmc.NUMERO_NOTA_FISCAL,
            fmc.VAL_ICMS_PARTIL_UF_DEST,
            fmc.NFE_CHAVE_ACESSO,
            fmc.UF_CLIENTE,
            fmc.TIPO_TRANSACAO
        FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
        WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
          AND fmc.VAL_ICMS_PARTIL_UF_DEST > 0
          AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
          AND fmc.EMPRESA = fmn.EMPRESA 
          AND fmc.REVENDA = fmn.REVENDA 
          AND fmc.SERIE_NOTA_FISCAL = fmn.SERIE_NOTA_FISCAL 
          AND fmc.CONTADOR = fmn.CONTADOR 
          AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')

        """

    try:
        with connection.cursor() as cursor:
            cursor.execute(query, {"last_execution_time": last_execution_time})
            return [
                {
                    "DATA_PROCESSAMENTO": row[0],
                    "EMPRESA": row[1],
                    "REVENDA": row[2],
                    "XML_NFE": row[3].read(),
                    "NUMERO_NOTA_FISCAL": row[4],
                }
                for row in cursor
            ], None
    except Exception as e:
        return None, f"Erro ao buscar notas Difal: {e}"

# Função para salvar os arquivos XML
def salvar_xml_difal(notas):
    os.makedirs(XML_DIR, exist_ok=True)
    arquivos = []
    for nota in notas:
        nome_arquivo = f"{nota['EMPRESA']}_{nota['REVENDA']}_{nota['NUMERO_NOTA_FISCAL']}.xml"
        caminho = os.path.join(XML_DIR, nome_arquivo)
        with open(caminho, "wb") as file:
            file.write(nota["XML_NFE"])
        arquivos.append(caminho)
    return arquivos


def buscar_notas_icms(connection, empresa, revenda, last_execution_time):
    # Definir as queries de acordo com as condições
    if empresa == 1 and revenda != 1:
        query = """
        SELECT
    fmc.DTA_PROCESSAMENTO,
    fmc.EMPRESA,
    fmc.REVENDA,
    fmn.XML_NFE,
    fmc.NUMERO_NOTA_FISCAL,
    fmc.VAL_ICMS_RETIDO,
    fmc.NFE_CHAVE_ACESSO,
    fmc.UF_CLIENTE,
    fmc.TIPO_TRANSACAO
        FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
        WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
    AND fmc.VAL_ICMS_RETIDO > 0
    AND fmc.EMPRESA = 1 AND fmc.REVENDA <> 1       
    AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
    AND fmc.EMPRESA = FMN.EMPRESA 
    AND fmc.REVENDA = FMN.REVENDA 
    AND FMC.SERIE_NOTA_FISCAL = FMN.SERIE_NOTA_FISCAL 
    AND FMC.CONTADOR = FMN.CONTADOR 
    AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')

        """
    elif empresa == 1 and revenda == 1:
        query = """
    SELECT
        fmc.DTA_PROCESSAMENTO,
        fmc.EMPRESA,
        fmc.REVENDA,
        fmn.XML_NFE,
        fmc.NUMERO_NOTA_FISCAL,
        fmc.VAL_ICMS_RETIDO,
        fmc.NFE_CHAVE_ACESSO,
        fmc.UF_CLIENTE,
        fmc.TIPO_TRANSACAO
    FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
    WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
        AND fmc.VAL_ICMS_RETIDO > 0
        AND fmc.EMPRESA = 1 AND fmc.REVENDA = 1 AND fmc.UF_CLIENTE NOT IN ('BA', 'MG', 'RJ', 'RS', 'SC', 'SP')
        AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
        AND fmc.EMPRESA = FMN.EMPRESA 
        AND fmc.REVENDA = FMN.REVENDA 
        AND FMC.SERIE_NOTA_FISCAL = FMN.SERIE_NOTA_FISCAL 
        AND FMC.CONTADOR = FMN.CONTADOR 
        AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')
        """
    elif empresa == 5 and revenda in [1, 2]:
        query = """
    SELECT
        fmc.DTA_PROCESSAMENTO,
        fmc.EMPRESA,
        fmc.REVENDA,
        fmn.XML_NFE,
        fmc.NUMERO_NOTA_FISCAL,
        fmc.VAL_ICMS_RETIDO,
        fmc.NFE_CHAVE_ACESSO,
        fmc.UF_CLIENTE,
        fmc.TIPO_TRANSACAO
    FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
    WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
        AND fmc.VAL_ICMS_RETIDO > 0
        AND fmc.EMPRESA = 5 AND fmc.REVENDA IN (1, 2)
        AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
        AND fmc.EMPRESA = FMN.EMPRESA 
        AND fmc.REVENDA = FMN.REVENDA 
        AND FMC.SERIE_NOTA_FISCAL = FMN.SERIE_NOTA_FISCAL 
        AND FMC.CONTADOR = FMN.CONTADOR 
        AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')
        """
    elif empresa == 5 and revenda == 3:
        query = """
    SELECT
        fmc.DTA_PROCESSAMENTO,
        fmc.EMPRESA,
        fmc.REVENDA,
        fmn.XML_NFE,
        fmc.NUMERO_NOTA_FISCAL,
        fmc.VAL_ICMS_RETIDO,
        fmc.NFE_CHAVE_ACESSO,
        fmc.UF_CLIENTE,
        fmc.TIPO_TRANSACAO
    FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
    WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
        AND fmc.VAL_ICMS_RETIDO > 0
        AND fmc.EMPRESA = 5 AND fmc.REVENDA = 3 AND fmc.UF_CLIENTE <> 'SP'
        AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
        AND fmc.EMPRESA = FMN.EMPRESA 
        AND fmc.REVENDA = FMN.REVENDA 
        AND FMC.SERIE_NOTA_FISCAL = FMN.SERIE_NOTA_FISCAL 
        AND FMC.CONTADOR = FMN.CONTADOR 
        AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')
        """
    elif empresa == 50 and revenda != 2:
        query = """
    SELECT
        fmc.DTA_PROCESSAMENTO,
        fmc.EMPRESA,
        fmc.REVENDA,
        fmn.XML_NFE,
        fmc.NUMERO_NOTA_FISCAL,
        fmc.VAL_ICMS_RETIDO,
        fmc.NFE_CHAVE_ACESSO,
        fmc.UF_CLIENTE,
        fmc.TIPO_TRANSACAO
    FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
    WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
        AND fmc.VAL_ICMS_RETIDO > 0
        AND fmc.EMPRESA = 50 AND fmc.REVENDA <> 2       
        AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
        AND fmc.EMPRESA = FMN.EMPRESA 
        AND fmc.REVENDA = FMN.REVENDA 
        AND FMC.SERIE_NOTA_FISCAL = FMN.SERIE_NOTA_FISCAL 
        AND FMC.CONTADOR = FMN.CONTADOR 
        AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')
        """
    elif empresa == 50 and revenda == 2:
        query = """
    SELECT
        fmc.DTA_PROCESSAMENTO,
        fmc.EMPRESA,
        fmc.REVENDA,
        fmn.XML_NFE,
        fmc.NUMERO_NOTA_FISCAL,
        fmc.VAL_ICMS_RETIDO,
        fmc.NFE_CHAVE_ACESSO,
        fmc.UF_CLIENTE,
        fmc.TIPO_TRANSACAO
    FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
    WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
        AND fmc.VAL_ICMS_RETIDO > 0
        AND fmc.EMPRESA = 50 AND fmc.REVENDA = 2 AND fmc.UF_CLIENTE NOT IN ('SP', 'SC')
        AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
        AND fmc.EMPRESA = FMN.EMPRESA 
        AND fmc.REVENDA = FMN.REVENDA 
        AND FMC.SERIE_NOTA_FISCAL = FMN.SERIE_NOTA_FISCAL 
        AND FMC.CONTADOR = FMN.CONTADOR 
        AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')
        """
    else:
            query = """
    SELECT
        fmc.DTA_PROCESSAMENTO,
        fmc.EMPRESA,
        fmc.REVENDA,
        fmn.XML_NFE,
        fmc.NUMERO_NOTA_FISCAL,
        fmc.VAL_ICMS_RETIDO,
        fmc.NFE_CHAVE_ACESSO,
        fmc.UF_CLIENTE,
        fmc.TIPO_TRANSACAO
    FROM FAT_MOVIMENTO_CAPA fmc, FAT_MOVIMENTO_NFE fmn 
    WHERE fmc.TIPO_TRANSACAO IN ('P21', 'E21')
        AND fmc.VAL_ICMS_RETIDO > 0
        AND fmc.EMPRESA NOT IN (1, 5, 50) OR fmc.REVENDA NOT IN (1, 3, 2)
        AND fmc.NUMERO_NOTA_FISCAL = fmn.NUMERO_NOTA_FISCAL 
        AND fmc.EMPRESA = FMN.EMPRESA 
        AND fmc.REVENDA = FMN.REVENDA 
        AND FMC.SERIE_NOTA_FISCAL = FMN.SERIE_NOTA_FISCAL 
        AND FMC.CONTADOR = FMN.CONTADOR 
        AND fmc.DTA_PROCESSAMENTO > TO_DATE(:last_execution_time, 'YYYY-MM-DD HH24:MI:SS')
        """

    try:
        with connection.cursor() as cursor:
            cursor.execute(query, {"last_execution_time": last_execution_time})
            return [
                {
                    "DATA_PROCESSAMENTO": row[0],
                    "EMPRESA": row[1],
                    "REVENDA": row[2],
                    "XML_NFE": row[3].read(),
                    "NUMERO_NOTA_FISCAL": row[4],
                }
                for row in cursor
            ], None
    except Exception as e:
        return None, f"Erro ao buscar notas Difal: {e}"
    
# Função para salvar os arquivos XML
def salvar_xml_icms(notas):
    os.makedirs(XML_DIR, exist_ok=True)
    arquivos = []
    for nota in notas:
        nome_arquivo = f"{nota['EMPRESA']}_{nota['REVENDA']}_{nota['NUMERO_NOTA_FISCAL']}.xml"
        caminho = os.path.join(XML_DIR, nome_arquivo)
        with open(caminho, "wb") as file:
            file.write(nota["XML_NFE"])
        arquivos.append(caminho)
    return arquivos


# Função para enviar os arquivos para a API
def enviar_para_api(arquivos, empresa):
    """Envia os arquivos para a API e registra os logs."""

    def read_sent_files():
        """Lê os arquivos já enviados do log."""
        if not os.path.exists(SENT_FILES_LOG):
            return set()
        try:
            with open(SENT_FILES_LOG, "r") as log_file:
                return set(log_file.read().splitlines())
        except Exception as e:
            print(f"Erro ao ler o log de arquivos enviados: {e}")
            return set()

    sent_files = read_sent_files()
    arquivos_a_enviar = [arquivo for arquivo in arquivos if os.path.basename(arquivo) not in sent_files]

    if not arquivos_a_enviar:
        print("Nenhum arquivo novo para enviar.")
        return

    novos_enviados = []

    for arquivo in arquivos_a_enviar:
        try:
            with open(arquivo, "rb") as file:
                conteudo = file.read()
        except Exception as e:
            print(f"Erro ao ler o arquivo '{arquivo}': {e}")
            continue

        conteudo_base64 = base64.b64encode(conteudo).decode("utf-8")
        nome_arquivo = os.path.basename(arquivo)

        corpo = {
            "filename": nome_arquivo,
            "content": conteudo_base64
        }

        headers = {
            "Content-Type": "application/json",
            "oauth-token": empresa["TOKEN_DOOTAX"],
            "tenant-alias": empresa["ALIAS_DOOTAX"]
        }

        try:
            response = requests.post(API_URL, json=corpo, headers=headers)

            if response.status_code == 200:
                print(f"Arquivo '{nome_arquivo}' enviado com sucesso!")
                novos_enviados.append(nome_arquivo)
            else:
                print(f"Erro ao enviar '{nome_arquivo}': {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Erro ao enviar '{nome_arquivo}': {e}")

    if novos_enviados:
        try:
            with open(SENT_FILES_LOG, "a") as log_file:
                for arquivo_enviado in novos_enviados:
                    log_file.write(f"{arquivo_enviado}\n")
            print(f"Log de arquivos enviados atualizado em '{SENT_FILES_LOG}'.")
        except Exception as e:
            print(f"Erro ao atualizar o log de arquivos enviados: {e}")


# Função para registrar o último horário de execução
def registrar_execucao():
    """Registra o horário atual como o último horário de execução."""
    agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(EXECUTION_LOG_FILE, "w") as file:
            json.dump({"last_execution": agora}, file)
        print(f"Último horário de execução registrado: {agora}")
    except Exception as e:
        print(f"Erro ao registrar o horário de execução: {e}")


# Função para obter o último horário de execução
def get_last_execution_time():
    """Obtém o último horário de execução registrado no arquivo JSON."""
    try:
        if os.path.exists(EXECUTION_LOG_FILE):
            with open(EXECUTION_LOG_FILE, "r") as file:
                data = json.load(file)
                return data.get("last_execution", "2023-01-01 00:00:00")
    except (json.JSONDecodeError, OSError) as e:
        print(f"Erro ao ler o arquivo de log: {e}")
  
    return "2025-01-01 00:00:00"

def executar_funcoes_e_limpar_diretorio(XML_DIR, funcoes):
  
    for func in funcoes:
        func()

    # Apagar todos os arquivos do diretório
    try:
        for filename in os.listdir(XML_DIR):
            file_path = os.path.join(XML_DIR, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
        print(f"Todos os arquivos em {XML_DIR} foram apagados.")
    except Exception as e:
        print(f"Ocorreu um erro ao apagar os arquivos: {e}")


# Função principal
def main():
    connection, erro_conexao = conectar_oracle()
    if erro_conexao:
        print(erro_conexao)
        return

    # Carrega o último horário de execução
    last_execution_time = get_last_execution_time()
    print(f"Último horário de execução: {last_execution_time}")

    try:
        empresas, erro_empresas = buscar_empresas(connection)
        if erro_empresas:
            print(erro_empresas)
            return

        for empresa in empresas:
            # Processar notas Difal
            notas_difal, erro_notas_difal = buscar_notas_difal(
                connection, 
                empresa["EMPRESA_APOLLO"], 
                empresa["REVENDA_APOLLO"], 
                last_execution_time
            )
            if erro_notas_difal:
                print(f"Erro ao buscar notas Difal para {empresa}: {erro_notas_difal}")
                continue

            if notas_difal:
                arquivos_difal = salvar_xml_difal(notas_difal)
                enviar_para_api(arquivos_difal, empresa)

            # Processar notas ICMS
            notas_icms, erro_notas_icms = buscar_notas_icms(
                connection, 
                empresa["EMPRESA_APOLLO"], 
                empresa["REVENDA_APOLLO"], 
                last_execution_time
            )
            if erro_notas_icms:
                print(f"Erro ao buscar notas ICMS para {empresa}: {erro_notas_icms}")
                continue

            if notas_icms:
                arquivos_icms = salvar_xml_icms(notas_icms)
                enviar_para_api(arquivos_icms, empresa)

        # Registrar execução após o processamento de todas as empresas
        registrar_execucao()

        # Limpar o diretório após processar todas as empresas
        executar_funcoes_e_limpar_diretorio(XML_DIR, [lambda: None])

    finally:
        if connection:
            connection.close()

if __name__ == "__main__":
    main()
