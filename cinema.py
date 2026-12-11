import requests
from bs4 import BeautifulSoup


headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9",
}

url = "https://minastenisclube.com.br/cultura/cinema/"
resp = requests.get(url, headers = headers)

with open("pagina.html", "w", encoding="utf-8") as f:
    f.write(resp.text)

soup = BeautifulSoup(resp.text, 'html.parser')
secaoPorDia = soup.select(".sessoes-dia")
filmes = soup.select(".sessoes-dia .sessao-info")
for secao in secaoPorDia:
    data  = secao.get("data-data")
    print("<----------",data,"---------->")
    
    
    for filme in secao.select(".sessao-info"):
        nome = filme.select_one(".cinema-col-1 h4 a").get_text(strip=True)
        genero = filme.select_one(".cinema-info-inline > div").get_text(strip=True)
        classificacao = filme.select_one(".cinema-info-inline img").get("alt")
        sala = filme.select_one(".cinema-col-2 > div .salas").get_text(strip=True)
        horario = filme.select_one(".cinema-col-2 span").get_text(strip=True)
        print(nome, "|", genero, "|", classificacao, "|","sala: ",sala, "|",horario,)
        print("\n")

#print(secaoPorDia[0])
#print(nome, "|", genero, "|", classificacao, "|","sala: ",sala, "|",horario)
#print(len(secaoPorDia))

