import json
import requests
from bs4 import BeautifulSoup

url = "https://www.cineart.com.br/cinema/cineart-del-rey"

headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept-Language": "pt-BR,pt;q=0.9",
    }

#baixar pagina html
resp = requests.get(url, headers=headers)
#inicializando soup
soup = BeautifulSoup(resp.text, 'html.parser')

#pegando os dados com formato errado da tag
secao = soup.select_one("cinema-prog")

#transformando todos os dados em um texto so com formato correto
texto = secao.get(":cinemas") 

#transformando o texto em diconario/json pra que possa ler oq eu quiser
dados = json.loads(texto)



for data, dia in dados.items():
    for id_filme, filme in dia["FILMES"].items():
            print(data, 
                  filme["TITLE"]," | ",
                  filme["DURATION"]," | ",
                  filme["AGE"]," | ",
                  filme["GENRES"])





#with open("cineart_bruto.json", "w", encoding="utf-8") as f:
   # json.dump(dados, f, ensure_ascii=False, indent=2)