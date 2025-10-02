import requests
import base64
import urllib.parse
import json
import os
from credenciais import credenciais

# === CONFIGURAÇÕES DO APP ===
CLIENT_ID = credenciais['client_id']
CLIENT_SECRET = credenciais['client_secret']
REDIRECT_URI = "https://example.com/callback"
SCOPES = "user-modify-playback-state user-read-playback-state"
TOKEN_FILE = "tokens.json"


# 1. Montar URL de login
def get_auth_url():
    query = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPES
    }
    return "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode(query)


# 2. Trocar code por tokens
def get_tokens(auth_code):
    token_url = "https://accounts.spotify.com/api/token"
    auth_str = f"{CLIENT_ID}:{CLIENT_SECRET}"
    b64_auth = base64.b64encode(auth_str.encode()).decode()

    headers = {
        "Authorization": f"Basic {b64_auth}",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "grant_type": "authorization_code",
        "code": auth_code,
        "redirect_uri": REDIRECT_URI
    }

    r = requests.post(token_url, headers=headers, data=data)
    r.raise_for_status()
    return r.json()


# 3. Renovar usando refresh_token
def refresh_access_token(refresh_token):
    token_url = "https://accounts.spotify.com/api/token"
    auth_str = f"{CLIENT_ID}:{CLIENT_SECRET}"
    b64_auth = base64.b64encode(auth_str.encode()).decode()

    headers = {
        "Authorization": f"Basic {b64_auth}",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token
    }

    r = requests.post(token_url, headers=headers, data=data)
    r.raise_for_status()
    return r.json()


# 4. Funções de controle do player
def skip_next(access_token):
    url = "https://api.spotify.com/v1/me/player/next"
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.post(url, headers=headers)
    print("➡️ Next:", r.status_code, r.text if r.text else "OK")


def skip_previous(access_token):
    url = "https://api.spotify.com/v1/me/player/previous"
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.post(url, headers=headers)
    print("⬅️ Previous:", r.status_code, r.text if r.text else "OK")


def pause_playback(access_token):
    url = "https://api.spotify.com/v1/me/player/pause"
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.put(url, headers=headers)
    print("⏸️ Pause:", r.status_code, r.text if r.text else "OK")


def start_playback(access_token):
    url = "https://api.spotify.com/v1/me/player/play"
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.put(url, headers=headers)
    print("▶️ Play:", r.status_code, r.text if r.text else "OK")

def play_specific_track(access_token, track_uri):
    url = "https://api.spotify.com/v1/me/player/play"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"  # Importante para enviar dados JSON
    }
    data = {
        "uris": [track_uri]
    }
    r = requests.put(url, headers=headers, json=data)
    print(f"▶️ Play Specific: {track_uri}", r.status_code, r.text if r.text else "OK")

def play_specific_playlist(access_token, playlist_uri):
    url = "https://api.spotify.com/v1/me/player/play"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    data = {
        "context_uri": playlist_uri
    }
    r = requests.put(url, headers=headers, json=data)
    print(f"▶️ Play Playlist: {playlist_uri}", r.status_code, r.text if r.text else "OK")

def get_track_id(access_token, track_name):
    """
    Busca o ID de uma faixa específica no Spotify usando o nome da música e do artista.

    Args:
        access_token (str): O token de acesso da API do Spotify.
        track_name (str): O nome da música a ser buscada.
        artist_name (str): O nome do artista da música.

    Returns:
        str: O ID da faixa encontrada, ou None se não for encontrada.
    """
    search_url = "https://api.spotify.com/v1/search"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    # Monta a query de busca usando os filtros de campo para maior precisão
    query = f"track:{track_name}"
    
    params = {
        'q': query,
        'type': 'track', # Especifica que queremos buscar apenas por faixas (músicas)
        'limit': 1      # Pega apenas o resultado mais relevante
    }

    try:
        r = requests.get(search_url, headers=headers, params=params)
        r.raise_for_status()
        
        search_results = r.json()
        
        # Verifica se a busca retornou alguma música
        if search_results['tracks']['items']:
            track_id = search_results['tracks']['items'][0]['id']
            print(f"✅ ID encontrado para '{track_name}': {track_id}")
            return track_id
        else:
            print(f"❌ Nenhuma música encontrada com o nome '{track_name}' do artista")
            return None

    except requests.exceptions.HTTPError as err:
        print(f"Erro na busca da música: {err}")
        return None
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")
        return None

# 5. Salvar e carregar tokens em arquivo
def save_tokens(tokens):
    with open(TOKEN_FILE, "w") as f:
        json.dump(tokens, f)


def load_tokens():
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r") as f:
            return json.load(f)
    return None


if __name__ == "__main__":
    tokens = load_tokens()

    if tokens:
        print("🔑 Usando refresh_token salvo...")
        new_tokens = refresh_access_token(tokens["refresh_token"])
        tokens.update(new_tokens)
        save_tokens(tokens)
        access_token = tokens["access_token"]

    else:
        print("=== PASSO 1: Autentique-se no navegador ===")
        print("Abra esta URL e faça login:\n")
        print(get_auth_url())
        print("\nApós o login, copie o parâmetro 'code' da URL e cole aqui.\n")

        auth_code = input("Cole o 'code' aqui: ").strip()

        print("\n=== PASSO 2: Trocando code por tokens ===")
        tokens = get_tokens(auth_code)
        save_tokens(tokens)
        access_token = tokens["access_token"]
        print("Tokens salvos em", TOKEN_FILE)

    # Menu de controle do player
    while True:
        print("\n=== CONTROLE DO SPOTIFY ===")
        print("1. ▶️ Play")
        print("2. ⏸️ Pause")
        print("3. ⏭️ Next")
        print("4. ⏮️ Previous")
        print("5. ❌ Sair")

        opcao = input("Escolha: ")

        if opcao == "1":
            start_playback(access_token)
        elif opcao == "2":
            pause_playback(access_token)
        elif opcao == "3":
            skip_next(access_token)
        elif opcao == "4":
            skip_previous(access_token)
        elif opcao == "5":
            break
        else:
            print("Opção inválida.")