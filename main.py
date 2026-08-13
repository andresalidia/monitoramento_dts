import json
import requests
from playwright.sync_api import sync_playwright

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
    
    # Carrega a configuração das rádios do JSON
    with open("radios_config.json", "r", encoding="utf-8") as f:
        config_radios = json.load(f)

    # Estrutura base do JSON resultante
    dados_finais = {}

    # Preenche a checagem de status inicial via TXT
    for cidade in config_radios.keys():
        url_status = urls_status.get(cidade, "")
        status = checar_status(url_status) if url_status else "offline"
        
        dados_finais[cidade] = {
            "Status": status,
            "Musica": "",
            "Autor": "",
            "Album": ""
        }

    # Navegação no site para capturar Capa, Música e Artista
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True) # Rode headless=False para ver a janela abrindo se quiser testar
        page = browser.new_page()
        
        # Acessa o site principal
        page.goto("https://cafm.com.br", wait_until="networkidle")

        for cidade, label_modal in config_radios.items():
            try:
                # Clica no botão "ESCOLHA SUA RÁDIO"
                page.click("text=ESCOLHA SUA RÁDIO")
                page.wait_for_selector(f"text={label_modal}", timeout=5000)

                # Clica na opção da rádio
                page.click(f"text={label_modal}")
                
                # Aguarda atualizar os dados do player
                page.wait_for_timeout(2000)

                # Captura a URL da capa do álbum (Tag <img> do player)
                # O Playwright localiza a imagem principal do ao vivo
                img_element = page.query_selector("img[src*='uploads'], img[src*='album'], .cover img, .player img")
                src_album = img_element.get_attribute("src") if img_element else ""

                # Captura o texto "MÚSICA - ARTISTA" marcado em azul
                # Busca elementos de título/subtítulo onde a música fica em destaque
                texto_el = page.query_selector("h2, h3, .song-title, .track-title")
                texto_musica_autor = texto_el.inner_text().strip() if texto_el else ""

                # Separa Música e Autor pelo delimitador '-'
                if "-" in texto_musica_autor:
                    partes = texto_musica_autor.split("-", 1)
                    musica = partes[0].strip()
                    autor = partes[1].strip()
                else:
                    musica = texto_musica_autor
                    autor = ""

                # Salva os dados extraídos no dicionário
                dados_finais[cidade]["Musica"] = musica
                dados_finais[cidade]["Autor"] = autor
                dados_finais[cidade]["Album"] = src_album

            except Exception as e:
                print(f"Erro ao capturar informações da rádio {cidade}: {e}")

        browser.close()

    # Grava tudo no arquivo resultado.json
    with open("resultado.json", "w", encoding="utf-8") as f:
        json.dump(dados_finais, f, ensure_ascii=False, indent=4)
        
    print("Monitoramento concluído com sucesso!")

if __name__ == "__main__":
    executar_monitoramento()