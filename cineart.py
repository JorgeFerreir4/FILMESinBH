import json
import requests
from bs4 import BeautifulSoup

URL = "https://www.cineart.com.br/cinema/cineart-del-rey"

headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9",
}

resp = requests.get(URL, headers=headers, timeout=15)
print("status:", resp.status_code)

soup = BeautifulSoup(resp.text, "html.parser")

tag = soup.select_one("cinema-prog")
if tag is None:
    print("Tag cinema-prog não encontrada")
    raise SystemExit

dados = json.loads(tag.get(":cinemas"))

# salva o JSON completo num arquivo, para você abrir no editor
with open("cineart_bruto.json", "w", encoding="utf-8") as f:
    json.dump(dados, f, ensure_ascii=False, indent=2)


def mostrar(obj, nivel=0, max_nivel=4):
    """Imprime só a estrutura: nomes dos campos, tipos e tamanhos."""
    pad = "  " * nivel
    if nivel > max_nivel:
        return
    if isinstance(obj, dict):
        for chave, valor in list(obj.items())[:8]:
            if isinstance(valor, (dict, list)):
                print(f"{pad}{chave}: {type(valor).__name__} ({len(valor)})")
                mostrar(valor, nivel + 1, max_nivel)
            else:
                print(f"{pad}{chave}: {repr(valor)[:50]}")
    elif isinstance(obj, list) and obj:
        print(f"{pad}[0] ->")
        mostrar(obj[0], nivel + 1, max_nivel)


# mostra a estrutura de apenas o primeiro dia
primeira_data = list(dados.keys())[0]
print("\nDatas:", list(dados.keys()))
print(f"\nEstrutura de {primeira_data}:")
mostrar(dados[primeira_data])