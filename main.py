import json
import requests
from datetime import datetime
import time

#Aqui ajusta o intervalo de hora do scrip
intervalo_hora = 2
# 1. Função para carregar as URLs do arquivo .txt
def carregar_urls_status(caminho_txt="urls_status.txt"):
    urls = {}
    try:
        with open(caminho_txt, "r", encoding="utf-8") as f:
            for linha in f:
                linha = linha.strip()
                if linha and "=" in linha:
                    cidade, url = linha.split("=", 1)
                    urls[cidade.strip()] = url.strip()
    except FileNotFoundError:
        print(f"Aviso: Arquivo {caminho_txt} não encontrado.")
    return urls

# 2. Função para checar o status no HTML simples do body
def checar_status(url):
    try:
        response = requests.get(url, timeout=5)
        # Verifica se o código é 200 e se contém "ok" no texto do body
        if response.status_code == 200 and "ok" in response.text.lower():
            return "playing..."
    except Exception:
        pass
    return "offline"

# 3. Execução Principal
def executar_monitoramento():
    urls_status = carregar_urls_status()
    dados_finais = {}

    # Percorre diretamente as cidades/URLs lidas do arquivo .txt
    for cidade, url_status in urls_status.items():
        status = checar_status(url_status)
        agora = datetime.now()
        
        dados_finais[cidade] = {
            "Status": status,
            "Data": agora.strftime("%d/%m/%Y"),
            "Hora": agora.strftime("%H:%M:%S")
        }

    # Grava tudo no arquivo resultado.json
    with open("resultado.json", "w", encoding="utf-8") as f:
        json.dump(dados_finais, f, ensure_ascii=False, indent=4)
        
    print("Monitoramento concluído com sucesso!")

if __name__ == "__main__":
    # Converte o intervalo de horas para segundos (1 hora = 3600 segundos)
    intervalo_segundos = intervalo_hora * 60
    try:
        while True:
            horario_monitoramento = datetime.now().strftime("%H:%M:%S")
            print(f"Iniciando serviço de monitoramento.[{horario_monitoramento}]")
            executar_monitoramento()
            time.sleep(intervalo_segundos)

    except KeyboardInterrupt:
        print("\nMonitoramento encerrado pelo usuário.")