import streamlit as st
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from collections import Counter

# Configurazione credenziali
cid = "10bdffe5a2614b91a2409232856731ad"
secret = "3dc78686353c4ef9bf10cd2d4799dcdc"
redirect_url = "https://google.com"  
permessi = "user-top-read"

# Configurazione della pagina web
st.title("🎵 La mia Dashboard Spotify")
st.write("Scopri le tue canzoni, artisti e album più ascoltati!")

# Autenticazione
oauth = SpotifyOAuth(
    client_id=cid, 
    client_secret=secret,
    redirect_uri=redirect_url,
    scope=permessi
)

# 1. Gestione Autenticazione sull'interfaccia web
st.subheader("1. Autenticazione")
link_autorizzazione = oauth.get_authorize_url()

# Creiamo un bottone cliccabile che apre la pagina di Spotify
st.video("https://images.unsplash.com/photo-1614680376593-902f74fa0d41?w=500") # Giusto un tocco visivo per l'app
st.markdown(f"[🔗 Clicca qui per accedere a Spotify e autorizzare l'app]({link_autorizzazione})")

# Campo di testo web anziché input() del terminale
url_risposta = st.text_input("Incolla qui l'URL completo della pagina a cui sei stato reindirizzato (con 'code='):")

if url_risposta:
    try:
        code = oauth.parse_response_code(url_risposta.strip())
        token_info = oauth.get_access_token(code, check_cache=False)
        sp = spotipy.Spotify(auth=token_info['access_token'])
        
        st.success("Autenticazione riuscita!")
        st.write("---")

        # 2. Menu di selezione Web (Menu a tendina e selettori)
        st.subheader("2. Scegli cosa vuoi vedere")
        
        periodo_scelto = st.selectbox(
            "Seleziona il periodo di tempo:",
            options=["short_term", "medium_term", "long_term"],
            format_func=lambda x: "Ultime 4 settimane" if x == "short_term" else "Ultimi 6 mesi" if x == "medium_term" else "Ultimi anni"
        )
        
        scelta = st.radio(
            "Cosa vuoi visualizzare?",
            options=["Canzoni preferite", "Artisti preferiti", "Album preferiti", "Cerca canzoni di un artista"]
        )

        # 3. Logica di visualizzazione dei dati sul sito
        if scelta == "Canzoni preferite":
            canzoni = sp.current_user_top_tracks(limit=20, time_range=periodo_scelto)
            st.write("### 🏆 Le tue canzoni preferite")
            for i, canzone in enumerate(canzoni['items'], start=1):
                artisti_canzone = ", ".join([artista['name'] for artista in canzone['artists']])
                st.write(f"**{i}.** {canzone['name']} — *{artisti_canzone}*")

        elif scelta == "Artisti preferiti":
            artisti = sp.current_user_top_artists(limit=20, time_range=periodo_scelto)
            st.write("### 👩‍🎤 I tuoi artisti preferiti")
            for i, artista in enumerate(artisti['items'], start=1):
                st.write(f"**{i}.** {artista['name']}")
                
        elif scelta == "Album preferiti":
            album_list = []
            album_details = {}  
            top_tracks = sp.current_user_top_tracks(limit=50, time_range=periodo_scelto)

            for track in top_tracks['items']:
                album_name = track['album']['name']
                album_id = track['album']['id']
                artist_name = track['album']['artists'][0]['name']
                album_list.append(album_id)
                if album_id not in album_details:
                    album_details[album_id] = {'name': album_name, 'artist': artist_name}

            album_counts = Counter(album_list)
            st.write("### 💿 I tuoi album preferiti")
            for i, (album_id, count) in enumerate(album_counts.most_common(), start=1):
                if i > 10: break
                info = album_details[album_id]
                st.write(f"**{i}.** {info['name']} di {info['artist']} *(Trovato in {count} brani)*")

        elif scelta == "Cerca canzoni di un artista":
            artista_cercato = st.text_input("Scrivi il nome dell'artista:")
            if artista_cercato:
                top_tracks = sp.current_user_top_tracks(limit=50, time_range=periodo_scelto)
                canzoni_trovate = []

                for track in top_tracks['items']:
                    for artista in track['artists']:
                        if artista_cercato.lower() in artista['name'].lower():
                            canzoni_trovate.append(track['name'])
                            break

                st.write(f"### 🔍 Brani di '{artista_cercato.upper()}' nei tuoi top")
                if canzoni_trovate:
                    for i, canzone in enumerate(canzoni_trovate, start=1):
                        st.write(f"**{i}.** {canzone}")
                else:
                    st.info("Nessun brano trovato per questo artista nei tuoi top ascolti di questo periodo.")

    except Exception as e:
        st.error(f"Errore durante l'elaborazione: {e}")
