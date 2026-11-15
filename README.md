# AI-pedagogiikassa

Tämä repo sisältää Svelte-käyttöliittymän ja FastAPI-pohjaisen backend-palvelun.

## Ennen aloitusta

Asenna seuraavat työkalut:

- [Git](https://git-scm.com/download/win)
- [Node.js (v20+)](https://nodejs.org/en/download/)
- [Python 3.13](https://www.python.org/downloads/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- [Ollama](https://ollama.com/download)

npm tulee Node.js-asennuksen mukana, joten sitä ei tarvitse asentaa erikseen.

Voit tarkistaa asentamasi versiot komennolla:

```powershell
git --version
node --version
npm --version
python --version
uv --version
ollama --version
```

Muista tarvittaessa lisätä/päivittää työkalut myös PATHiin, että toimivat komennoilla terminaalissa.

## 1. Kloonaa projekti GitHubista

```powershell
git clone https://github.com/nibzZzz/ai-pedagogiikassa
cd ai-pedagogiikassa
```

Jos olet jo kloonannut repositorion, siirry projektikansioon:

```powershell
cd ai-pedagogiikassa
```

## 2. Asenna frontend-riippuvuudet

```powershell
cd frontend
npm install
```

Käynnistä Svelte-kehityspalvelin:

```powershell
npm run dev
```

Sovellus käynnistyy oletuksena osoitteesta `http://localhost:5173`.

Jätä kehityspalvelin käyntiin ja avaa toinen PowerShell-ikkuna backendin käynnistämiseksi.

## 3. Asenna backendin riippuvuudet

```powershell
cd ..\backend
uv sync
```

Tämä luo virtuaaliympäristön ja asentaa projektin riippuvuudet määritellyistä `pyproject.toml`-asetuksista.
Windowsissa PyTorch asennetaan CUDA 13.0 -versiona NVIDIA-näytönohjaimen käyttöä varten. Varmista
asennuksen jälkeen, että PyTorch tunnistaa näytönohjaimen:

```powershell
uv run python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CUDA GPU not detected')"
```

Käynnistä FastAPI-kehityspalvelin:

```powershell
uv run fastapi dev main.py
```

API on saatavilla osoitteessa `http://localhost:8000`.

Voit tarkistaa API:n avaamalla:

- `http://localhost:8000/`
- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

Frontendin API-tyypit generoidaan `openapi-typescript`-työkalulla FastAPI-palvelimen OpenAPI-skeemasta, ja `openapi-fetch` käyttää niitä pyynnöissä. Pidä backend käynnissä ja suorita frontend-kansiossa:

```powershell
npm run generate:api
```

FastAPI tarjoaa skeeman automaattisesti osoitteessa `http://localhost:8000/openapi.json`; sitä ei tarvitse luoda tai ylläpitää erillisenä tiedostona.

Generoitu `frontend/src/lib/api/schema.d.ts` on jätetty pois Gitistä, joten aja generointikomento.

## 4. Asenna kielimallit

Tekstien eriyttämiseen käytetään Poro 2 -mallia (n. 5 GB):

```powershell
ollama pull hf.co/mradermacher/Llama-Poro-2-8B-Instruct-GGUF:Q4_K_M
ollama cp hf.co/mradermacher/Llama-Poro-2-8B-Instruct-GGUF:Q4_K_M poro2  
```

Tehtävien luomiseen käytetään Gemma 4 -mallia (n. 8 GB):

```powershell
ollama pull gemma4:12b
```

Huom! Mallit vievät yhteensä n. 13 GB. Varmista, että vapaata levytilaa on riittävästi.

Voit tarkistaa, että Ollama on käynnissä osoitteesta `http://localhost:11434/`

Jos backendin käynnistys tai mallipyyntö päättyy virheeseen `provided PTX was
compiled with an unsupported toolchain`, päivitä Ollama uusimpaan versioon ja
NVIDIA-näytönohjaimen ajuri, käynnistä Ollama uudelleen ja kokeile pyyntöä
uudestaan. Tämä CUDA-virhe tulee Ollaman mallipalvelimesta eikä sitä voi korjata
backendin Python-asetuksilla.

## 5. Projektin käynnistäminen yhdessä

Frontend käyttää oletusarvoisesti porttia `5173`, backend porttia `8000` ja Ollama porttia `11434`.

## Projektin rakenne

```text
ai-pedagogiikassa/
├── backend/                  # FastAPI-backend
│   ├── main.py
│   ├── pyproject.toml
│   └── src/backend/
└── frontend/                 # Svelte-käyttöliittymä
    ├── src/
    ├── package.json
    └── vite.config.ts
```

## Teknologiat

- Svelte 5
- SvelteKit
- TypeScript
- FastAPI
- Python 3.13
- uv
- npm
- Ollama + Llama-Poro 2 + Gemma 4