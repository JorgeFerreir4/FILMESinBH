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



#1. Carrega o filmes.json existente
try:
    with open("filmes.json", "r", encoding="utf-8") as f:
        filmes_existentes = json.load(f)
except FileNotFoundError:
    filmes_existentes = []

# 2. Adiciona um objeto por horário (mesmo padrão do seu JSON)
for data, dia in dados.items():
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

                filmes_existentes.append({
                    "data": data,
                    "cinema": "Cineart",
                    "titulo": titulo,
                    "genero": genero,
                    "classificacao": classificacao,
                    "sala": nome_sala,
                    "horario": horario_hhmm,
                    "idioma": idioma
                })

# 3. Salva de volta no arquivo
with open("filmes.json", "w", encoding="utf-8") as f:
    json.dump(filmes_existentes, f, ensure_ascii=False, indent=2)