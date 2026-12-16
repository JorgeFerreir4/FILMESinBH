import json
import requests
from bs4 import BeautifulSoup
import time

urls = [ "https://www.cineart.com.br/cinema/cineart-del-rey",
        "https://www.cineart.com.br/cinema/cineart-boulevard",
        "https://www.cineart.com.br/cinema/cineart-cidade",
        "https://www.cineart.com.br/cinema/cineart-minas",
        "https://www.cineart.com.br/cinema/cineart-open-air",
        "https://www.cineart.com.br/cinema/cineart-ponteio",
        "https://www.cineart.com.br/cinema/cineart-via",]

headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept-Language": "pt-BR,pt;q=0.9",
    }





def coletar_cineart(url):
    
    #baixar pagina html
    resp = requests.get(url, headers=headers)
    #inicializando soup
    soup = BeautifulSoup(resp.text, 'html.parser')

    #pegando os dados com formato errado da tag
    sessao = soup.select_one("cinema-prog")

    #transformando todos os dados em um texto so com formato correto
    texto = sessao.get(":cinemas") 

    #transformando o texto em diconario/json pra que possa ler oq eu quiser
    dados = json.loads(texto)

    sessoes = []

    # 2. Adiciona um objeto por horário (mesmo padrão do seu JSON)
    for data, dia in dados.items():
        cinema = dia.get("CINEMA")
        for id_filme, filme in dia.get("FILMES", {}).items():
            titulo = filme.get("TITLE")
            genero = filme.get("GENRES")
            classificacao = filme.get("AGE")

            for id_sala, sala in filme.get("SALAS", {}).items():
                nome_sala = sala.get("SALA")
                idioma = sala.get("LEGENDA") or None

                for h in sala.get("HORARIOS", []):
                    # Converte "14:30:01" -> "14h30"
                    horario_hhmm = h["HORARIO"][:5].replace(":", "h")

                    sessoes.append({
                    "data": data,
                    "cinema": cinema,
                    "titulo": titulo,
                    "genero": genero,
                    "classificacao": classificacao,
                    "sala": nome_sala,
                    "horario": horario_hhmm,
                    "idioma": idioma,
                    "formato": sala.get("TIPO"),
                    "imax": h.get("IMAX") == 1,
                    "link_ingresso": h.get("URL_COMPRA"),
                    
                })
    return sessoes

filmes_existentes = []
for url in urls:
    try:
        filmes_existentes.extend(coletar_cineart(url))
    except Exception as e:
        print("Falhou:", url, e)
    time.sleep(1) 

# 3. Salva de volta no arquivo
with open("filmes.json", "w", encoding="utf-8") as f:
    json.dump(filmes_existentes, f, ensure_ascii=False, indent=2)