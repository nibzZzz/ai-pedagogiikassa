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

Käynnistä FastAPI-kehityspalvelin:

```powershell
uv run fastapi dev main.py
```

API on saatavilla osoitteessa `http://localhost:8000`.

### Valinnainen ComfyUI-kuvagenerointi

Kuvien generointi käyttää oletuksena backendin Diffusers-mallia. Voit ohjata pyynnöt käynnissä olevaan ComfyUI-palvelimeen asettamalla ympäristömuuttujan ennen backendin käynnistystä:

```powershell
$env:USE_COMFYUI = "1"
uv run fastapi dev main.py
```

Oletusosoite on `http://127.0.0.1:8188`. Jos ComfyUI on muualla, aseta myös `COMFYUI_URL`. ComfyUI-palvelimella tulee olla `sd_xl_base_1.0.safetensors` `models/checkpoints`-kansiossa. Mallin tiedostonimeä voi vaihtaa `COMFYUI_MODEL`-muuttujalla. Diffusersiin palaat asettamalla `USE_COMFYUI`-arvoksi `"0"` tai käynnistämällä backendin ilman sitä.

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

## 4. Asenna kielimalli

Huom! Kielimallin koko on n. 8 GB. Varmista, että vapaata levytilaa on riittävästi.

```powershell
ollama pull gemma4:12b
```

Voit tarkistaa, että Ollama on käynnissä osoitteesta `http://localhost:11434/`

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
- Ollama + Gemma 4