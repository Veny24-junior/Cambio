from flask import Flask, render_template, request, url_for
import requests
from datetime import datetime
import os 

app = Flask(__name__)

# --- CONFIGURAÇÃO DA API DO EXCHANGERATE_API---
API_KEY = "64e05d0aa4db4651666bcdce" 

# Moedas que o utilizador pode escolher para converter A PARTIR delas
MOEDAS_DE_ORIGEM = ["MZN", "USD", "EUR", "ZAR", "GBP"]

def obter_taxas_e_converter(base_currency, valor_origem):
    """
    Chama a API de câmbio, armazena o valor convertido e a taxa.
    """
    
    API_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/{base_currency}"
    taxa_data = None
    
    try:
        response = requests.get(API_URL, timeout=5)
        response.raise_for_status() 
        
        dados = response.json()
        
        if dados.get("result") != "success":
            return None, None, "Erro: A API de Câmbio retornou falha. Verifique a chave ou o endpoint."

        taxas = dados.get('conversion_rates')
        taxa_timestamp = dados.get('time_last_update_utc')
        
        if taxa_timestamp:
            taxa_data = datetime.strptime(taxa_timestamp, '%a, %d %b %Y %H:%M:%S +0000').strftime('%d/%b/%Y %H:%M')

        # Armazenar [Valor Convertido, Taxa]
        resultados = {}
        
        # Converte para todas as moedas na lista de origem + a moeda base (para mostrar 1:1)
        moedas_a_converter = MOEDAS_DE_ORIGEM
        
        for moeda in moedas_a_converter:
            if moeda in taxas:
                taxa = taxas[moeda]
                valor_convertido = valor_origem * taxa
                
                # Armazena uma lista com [Valor Convertido, Taxa]
                resultados[moeda] = [round(valor_convertido, 2), taxa]
        
        return resultados, taxa_data, None

#--TRATAMENTO DE ERROS EM GERAL
    except requests.exceptions.HTTPError as err_h:
        return None, None, f"Erro HTTP: {err_h}. Chave API inválida ou limite excedido."
    except requests.exceptions.ConnectionError as err_c:
        return None, None, f"Erro de Conexão: {err_c}. Sem ligação à internet."
    except requests.exceptions.RequestException as err:
        return None, None, f"Ocorreu um erro inesperado: {err}"
    except Exception as e:
        return None, None, f"Erro interno: {e}"


@app.route('/', methods=['GET', 'POST'])
def index():
    resultados = None
    erro_mensagem = None
    taxa_data = None
    valor_origem = 100.00 
    base_currency = "MZN" 

    if request.method == 'POST':
        try:
            valor_origem = float(request.form.get('origem_value'))
            base_currency = request.form.get('base_currency')
            
            resultados, taxa_data, erro_mensagem = obter_taxas_e_converter(base_currency, valor_origem)

        except ValueError:
            erro_mensagem = "Por favor, insira um valor numérico válido."
        except Exception as e:
            erro_mensagem = f"Erro geral: {e}"
    
    return render_template(
        'cambio.html', 
        moedas_disponiveis=MOEDAS_DE_ORIGEM,
        base_currency=base_currency,
        resultados=resultados, 
        erro_mensagem=erro_mensagem,
        valor_origem=valor_origem,
        taxa_data=taxa_data
    )

if __name__ == '__main__':
    if not os.path.exists('static'):
        os.makedirs('static')
    app.run(debug=True)