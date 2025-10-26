# Em dados_clima/services.py
import requests
from datetime import datetime
from .models import Ano, Mes, Dia, Hora # Importa os modelos

from dotenv import load_dotenv
import os

# Carrega variáveis do arquivo .env
load_dotenv()

API_URL = os.getenv('API_URL')
MEU_TOKEN = os.getenv('MEU_TOKEN')
# --- Configuração da API ---

def _chamar_api(endpoint: str) -> dict:
    """
    Função privada auxiliar para fazer a chamada HTTP.
    
    Args:
        endpoint (str): A parte da URL após o /dados (ex: "/diario/2024-01-01")
        
    Returns:
        dict: Os dados da API em formato JSON (dicionário Python)
        
    Raises:
        requests.exceptions.RequestException: Em caso de erro de HTTP ou conexão.
    """
    headers = {"Authorization": f"Bearer {MEU_TOKEN}"}
    url_completa = f"{API_URL}{endpoint}"
    
    print(f"SERVICE: Chamando API em {url_completa}...")
    
    response = requests.get(url_completa, headers=headers)
    
    # Isso vai lançar uma exceção automaticamente se a API
    # retornar um erro (4xx ou 5xx), o que é uma boa prática.
    response.raise_for_status() 
    
    return response.json()


def processar_e_salvar_dados_diarios(data_str: str):
    """
    Orquestra a busca, tratamento e salvamento dos dados de um dia.
    
    Args:
        data_str (str): A data no formato "YYYY-MM-DD"
    """
    
    # 1. EXTRAIR (Extract)
    try:
        dados_brutos = _chamar_api(f"/diario/{data_str}")
        # Exemplo: dados_brutos = {"DT_MEDICAO": "2024-01-01", "TEMP_MAX": "28.7", ...}
    except requests.exceptions.RequestException as e:
        print(f"ERRO DE API: Falha ao buscar dados para {data_str}. Erro: {e}")
        # Retorna para não continuar se a API falhar
        return
        
    # 2. TRANSFORMAR (Transform)
    # Aqui é onde entram seus cálculos e tratamento.
    # Vamos pegar a data e encontrar/criar os pais (Mes e Ano)
    try:
        data_obj = datetime.strptime(dados_brutos['DT_MEDICAO'], "%Y-%m-%d").date()
        
        # Garante que o Ano exista
        ano_obj, _ = Ano.objects.get_or_create(
            ano=data_obj.year
            # Você pode preencher os outros campos do Ano aqui
            # ou ter outro service só para dados anuais
        )
        
        # Garante que o Mes exista, já ligado ao Ano
        mes_obj, _ = Mes.objects.get_or_create(
            ano=ano_obj,
            mes=data_obj.month
            # Idem para os campos do Mes
        )
        
        # --- Lógica de Tratamento (Exemplo) ---
        # (Aqui você faria cálculos complexos se precisasse)
        temp_max_tratada = float(dados_brutos.get('TEMP_MAX', 0))
        temp_min_tratada = float(dados_brutos.get('TEMP_MIN', 0))
        # ... outros tratamentos
        
    except (KeyError, ValueError, TypeError) as e:
        print(f"ERRO DE TRATAMENTO: Dados brutos inválidos para {data_str}. Erro: {e}")
        return

    # 3. CARREGAR (Load)
    # Usamos update_or_create para salvar no banco.
    # Ele atualiza se a data_medicao já existir, ou cria um novo.
    try:
        dia_obj, criado = Dia.objects.update_or_create(
            data_medicao=data_obj,
            defaults={
                'mes': mes_obj,
                'temp_maxima': temp_max_tratada,
                'temp_minima': temp_min_tratada,
                'temp_media': dados_brutos.get('TEMP_MED'),
                'umidade_minima': dados_brutos.get('UMD_MIN'),
                'umidade_media': dados_brutos.get('UMD_MED'),
                'chuva': dados_brutos.get('CHUVA'),
                'vento_velocidade_media': dados_brutos.get('VEN_VEL'),
                'umidade_maxima': dados_brutos.get('maiorUmidade'),
                'radiacao_solar': dados_brutos.get('radiacaoSolar'),
                'rajada_de_vento': dados_brutos.get('rajadaDeVento'),
                'direcao_rajada': dados_brutos.get('direcaoRajada'),
            }
        )
        
        if criado:
            print(f"SALVO: Dados de {data_str} criados com sucesso.")
        else:
            print(f"ATUALIZADO: Dados de {data_str} atualizados com sucesso.")
            
        # Você poderia chamar aqui outra função para buscar
        # os dados HORÁRIOS deste dia e salvar
        # processar_e_salvar_dados_horarios(dia_obj)

    except Exception as e:
        print(f"ERRO DE BANCO: Falha ao salvar dados para {data_str}. Erro: {e}")