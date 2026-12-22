# Plan de Mejora y Consolidación — *La Campana Final*

> Documento técnico de arquitectura y ejecución para estabilizar, asegurar y automatizar de extremo a extremo el podcast diario *La Campana Final* en el repositorio canónico `podcast-generator-la-campana-final`.

---

## 1. Resumen ejecutivo

El pipeline automático de *La Campana Final* lleva roto en silencio desde el **2026-09-01**: durante 52 ejecuciones programadas consecutivas falló por créditos agotados en Gemini y modelos obsoletos, pero reutilizó el audio del 2 de septiembre, duplicó 52 veces el mismo episodio en `podcast.xml` y reportó éxito.
Además, el 100 % del código productivo vive fuera de Git en `scratch/podcast_generator/` junto a 190 scripts desechables, 548 MB de perfiles personales de Chrome copiados y credenciales expuestas en texto plano e imágenes.
Este plan consolida únicamente los 6 módulos productivos existentes en el repositorio Git `podcast-generator-la-campana-final`, rota y limpia los secretos expuestos, y elimina toda automatización frágil de navegador (Playwright/Chrome/`taskkill`).
La publicación migrará a un **RSS real alojado en Cloudflare R2** (MP3, portada PNG y `podcast.xml` deduplicado) conectado una sola vez a **Spotify for Creators** y **Apple Podcasts**, evitando los 57+ scripts del asistente web.
El contenido diario se enriquecerá desde el RSS oficial de *The Rundown* + **Gemini con Google Search Grounding** (noticias, `fun_fact` diario y calendario sabatino `--weekly`), manteniendo **Gemini TTS** (`Charon`/`Fenrir`) con fallo estricto y una bandera explícita `--allow-edge-fallback` con alerta inmediata de créditos agotados.
Las portadas automáticas se repararán migrando fuera del modelo muerto `imagen-3.0-generate-002`, y las notificaciones por **Gmail** (enlace + ideas de juguetes Muppet + alertas de fallo) se automatizarán vía SMTP/API sin tocar Chrome.
Finalmente, la ejecución desatendida migrará a **GitHub Actions** (lunes a sábado + disparo manual) en 12 Pull Requests chicos, probados con mocks y listos para ser ejecutados paso a paso por Claude Code.

---

## 2. Mapas de flujo (Mermaid)

### 2.1 Flujo actual (bucle zombi programado + publicación manual/Playwright + brecha de Git)

```mermaid
flowchart TD
    subgraph GIT["Repo Git actual (podcast-generator-la-campana-final)"]
        G1["Solo 2 commits (2026-06-09) y 5 archivos demo (0 codigo fuente)"]
    end

    subgraph SCHED["Ruta programada activa (rotura silenciosa desde 2026-09-01)"]
        S1["Windows Task Scheduler (LaCampanaFinalPodcast L-V 10:00 AM)"]
        S2["run_daily_podcast.ps1 (sin --force-regen ni --weekly, log UTF-16LE mojibake)"]
        S3["run_pipeline.py - Fase 1: scrape_spotify_transcript.py"]
        S4["Cache sin fecha: lee episode_transcript.txt del 2026-09-02"]
        S5["Fase 2 Guion: reutiliza debate_script_gemini_web.txt del 2026-09-02"]
        S6["Fase 2 Portada: imagen-3.0-generate-002 falla 404 (0 de 99), conserva PNG del 2026-07-23"]
        S7["Fase 3 Audio: Gemini TTS falla 429 creditos agotados"]
        S8["Fallback silencioso: preserva podcast_output.mp3 viejo y retorna True"]
        S9["Fase 4 RSS: podcast.xml suma 52x duplicados con URLs dummy diego.github.io"]
        S10["Fase 5 Monitor: monitor_pipeline.py valida solo existencia e imprime EXITO"]
    end

    subgraph MANUAL["Ruta manual / agente (automation_prompt.md, ultima ejecucion real 2026-09-02)"]
        M1["Edicion manual de episode_transcript.txt y fun_fact en run_pipeline.py"]
        M2["Ejecucion local manual (MP3 2026-09-02 con firma edge-tts 48 kbps)"]
        M3["57+ scripts Playwright/Chrome (taskkill chrome.exe, perfiles 548 MB) hacia Spotify Wizard"]
        M4["scratch/send_gmail.py via Playwright mail.google.com (Control+Enter)"]
    end

    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10
    M1 --> M2 --> M3 --> M4
    G1 -. "100% del codigo productivo esta fuera de Git" .-> S1
```

### 2.2 Flujo propuesto (Cloudflare R2 + RSS único + Gemini Grounding + GitHub Actions)

```mermaid
flowchart TD
    T1["GitHub Actions: Cron L-V diario / Sabado --weekly / workflow_dispatch"]
    T2["Ejecucion local identica via CLI (dev y pruebas --mock / --dry-run)"]

    subgraph CORE["Pipeline core consolidado (podcast-generator-la-campana-final)"]
        C1["fetch_rundown.py: RSS oficial anchor.fm (content:encoded, filtro diarios, fecha hoy, timeout)"]
        C2["Gemini Search Grounding: enriquecimiento noticias + fun_fact diario + calendario --weekly"]
        C3["generate_debate.py: guion estructurado Pydantic (David/Julio) e ideas de juguetes Muppet"]
        C4["Portada: modelo Gemini/Imagen configurable por env var (fallback explicito + alerta)"]
        C5["generate_podcast_gemini.py: Gemini TTS Charon/Fenrir (fallo estricto sin reutilizar MP3 viejo)"]
        C6{"Creditos Gemini agotados?"}
        C7{"Flag --allow-edge-fallback activo?"}
        C8["Fallback controlado a edge-tts (Jorge/Gonzalo)"]
        C9["Fallo rapido (exit code != 0)"]
        C10["monitor_pipeline.py: valida frescura, ffprobe duracion/bitrate y esquema RSS"]
    end

    subgraph DIST["Publicacion RSS y alertas (cero Playwright/Chrome)"]
        D1["generate_feed.py: podcast.xml deduplicado por GUID con tamano y duracion reales"]
        D2["storage_r2.py (boto3 S3): sube MP3, cover PNG y podcast.xml a Cloudflare R2"]
        D3["Spotify for Creators y Apple Podcasts (consumen RSS unico en R2)"]
        D4["notifier_gmail.py (Gmail SMTP App Password o Gmail API): email publicado + juguetes Muppet"]
        D5["notifier_gmail.py: alerta inmediata de fallo o creditos agotados"]
    end

    T1 --> C1
    T2 --> C1
    C1 --> C2 --> C3
    C3 --> C4
    C3 --> C5
    C5 --> C6
    C6 -- "No (TTS OK)" --> C10
    C6 -- "Si" --> C7
    C7 -- "Si" --> C8
    C8 --> D5
    C8 --> C10
    C7 -- "No" --> C9 --> D5
    C4 --> C10
    C10 -- "Valido" --> D1 --> D2 --> D3
    D2 --> D4
    C10 -- "Invalido" --> D5
```

---

## 3. Tabla de hallazgos

### 3.1 Exposición de secretos y riesgos de seguridad (Prioridad bloqueante)

> **Regla de seguridad aplicada**: No se reproduce ningún valor de clave, token, cookie, contraseña ni correo personal; solo archivo, línea y tipo de activo expuesto.

| Severidad | Archivo(s) y línea(s) | Variable / Tipo de activo | Hallazgo y riesgo |
|---|---|---|---|
| **CRÍTICA** | `scratch/describe_all.py:5`, `scratch/describe_generated.py:5`, `scratch/describe_image.py:5`, `scratch/test_gemini.py:5` | `api_key` (clave de Google/Gemini) | Clave API escrita literalmente en 4 scripts sueltos de Python. |
| **CRÍTICA** | `scratch/podcast_generator/.env:3` | `GEMINI_API_KEY` | Clave API en texto plano dentro de carpeta sin `.gitignore`. |
| **CRÍTICA** | `scratch/podcast_generator/notion_token.txt:1` | Token de integración de Notion | Token bearer en texto plano en disco; leído por `create_notion_via_api.py:58-60`. |
| **CRÍTICA** | `scratch/podcast_generator/.agents/explorer_m1_1/analysis.md:14`, `handoff.md:5,19,41`; `explorer_m1_3/analysis.md:13`, `BRIEFING.md:32`, `handoff.md:7` | Token de integración de Notion | El mismo token en texto plano replicado en 7 líneas de artefactos Markdown. |
| **CRÍTICA** | `scratch/podcast_generator/notion_token_revealed.png` (+ 19 PNGs de Gmail/Notion: `gmail_sent.png`, `gmail_filled_and_attached.png`, `gmail_step5_sent_playwright.png`, etc.) | Fuga visual de credenciales y sesiones | Captura de pantalla con el token de Notion revelado y pantallas de bandeja/envíos de Gmail. |
| **CRÍTICA** | `scratch/podcast_generator/junction_user_data` (usado en `run_junction_publish.py:26-37`) | NTFS Directory Junction | Apunta directamente al perfil real de Chrome (`%LOCALAPPDATA%\Google\Chrome\User Data`) con sesiones, cookies y contraseñas personales. |
| **CRÍTICA** | `scratch/chrome-profile` (299.03 MB), `podcast_generator/chrome_profile` (135.65 MB), `podcast_generator/temp_user_data` (83.22 MB), `scratch/temp_profile_1` (30.50 MB) | Copias de perfiles Chrome (548.40 MB, 4,566 archivos) | Almacenes `Local State`, `Login Data`, `Web Data`, `Network\Cookies` y `Local Storage` duplicados en disco en carpetas temporales. |
| **CRÍTICA** | 12 scripts: `launch_chrome.ps1:1`, `launch_chrome_diego.ps1:1`, `launch_chrome_9223.ps1:1`, `start_chrome_cdp.py:14`, `scratch/publish_today.py:63`, `scratch/publish_isolated.py:63`, `scratch/send_gmail_isolated.py:78`, entre otros | `--remote-debugging-port=9222/9223 --remote-allow-origins=*` | Expone el navegador personal del usuario a **Cross-Site WebSocket Hijacking (CSWSH)** desde cualquier pestaña web abierta. |
| **ALTA** | `scratch/podcast_generator/spotify_cookies.json` (`:11,:19`, 20 entradas) | Cookies de sesión Spotify (`__Host-device_id`, `__Host-sp_csrf_sid`, `sp_t`, `sp_sso_csrf_token`, `sp_window_session`) | Cookies de autenticación/sesión exportadas en JSON en texto plano. |
| **ALTA** | `scratch/podcast_generator/check_all_profiles_for_spotify.py:5-27`, `test_read_cookies.py:35-49` | Descifrador DPAPI + AES-GCM | Scripts que descifran la clave maestra de Chrome (`win32crypt.CryptUnprotectData`) y leen la base SQLite de cookies. |
| **MEDIA** | `podcast_generator/automation_prompt.md:39`, `send_gmail_audio.py:57`, `inspect_output.txt:119`, `scratch/send_gmail.py:204`, `scratch/send_gmail_isolated.py:53` | Correo personal del destinatario (PII) | Dirección personal de Gmail escrita en texto fijo en prompts, scripts y logs. |
| **BAJA** | `podcast_generator/notion_page_url.txt:1` | UUID de página de Notion | Identificador del espacio de trabajo almacenado en archivo suelto. |
| **LIMPIO** | `podcast-generator-la-campana-final/.git` (commits `81e499b`, `b0a1659`) | Historial Git actual | **0 secretos** detectados en el repositorio Git actual. Visibilidad pública/privada en GitHub: **Por confirmar**. |

### 3.2 Hallazgos técnicos, arquitectura y calidad de ingeniería

| Problema | Archivo(s) y línea(s) | Impacto | Esfuerzo |
|---|---|---|---|
| **Bucle zombi de falso éxito (52 corridas consecutivas)** — Caché local sin validación de fecha, fallback TTS que retorna `True` reutilizando MP3 viejo y monitor que solo revisa `os.path.exists`. De 99 ejecuciones programadas (`2026-06-05` a `2026-12-22`), solo 5 generaron guion nuevo, 17 MP3 nuevo y 24 se abortaron sin concluir (causa raíz de abortos silenciosos: **Por confirmar**). | `scrape_spotify_transcript.py:19-24`, `run_pipeline.py:36-43,183-191`, `generate_podcast_gemini.py:246-250`, `monitor_pipeline.py:5,13-52`, `daily_run.log:2560-2573` | Alto | Medio (4–6 h) |
| **Créditos Gemini agotados y fallo TTS silencioso/incompleto** — `429 RESOURCE_EXHAUSTED` desde `2026-09-01`; `quota_exhausted=True` salta modelos fallback; turnos individuales fallidos se descartan en silencio; `generate_script()` rompe con `NameError` de `client`; `TTS_MODELS_FALLBACK` sin usar; mutación global `socket.setdefaulttimeout(60.0)`; daemon threads colgados; ruido `[WARN] file does not start with RIFF id` en PCM. | `generate_podcast_gemini.py:40-41,64-132,99,143-245,162,188-200,204-209,223-235,241,246-250,267-272` | Alto | Medio (4–5 h) |
| **Modelos de IA inexistentes o retirados** — `gemini-3.6-flash` no existe y falla en cada intento; `imagen-3.0-generate-002` retornó `404 NOT_FOUND` 179 veces (0 portadas generadas en 99 corridas; portada actual data de `2026-07-23`). | `generate_debate.py:163,294-346,319`, `daily_run.log:310` | Alto | Bajo (2–3 h) |
| **Contenido estático obsoleto quemado en código** — `fun_fact` de Hermès Birkin (2 sep) en código fuente; fallback de Broadcom (4 jun); guion de respaldo (1 sep); `fun_fact` Danuri; ejemplos Flow de junio; `upcoming_week.txt` estancado en 15–19 jun; precedencia de `debate_script_gemini_web.txt` sobre `debate_script_spanish.txt`. | `run_pipeline.py:142-143,183-185,207-212`, `generate_debate.py:28-34,62-66,187-240,369-371`, `upcoming_week.txt` | Alto | Medio (4–5 h) |
| **RSS `podcast.xml` roto, sin deduplicación y con URLs dummy** — Inserta ciegamente en índice 10 sin verificar GUID/fecha (168 ítems, solo 67 títulos únicos, 52x repetido el 2 sep, 16x el 4 jun); usa `diego.github.io`, `podcast@example.com`, `length="1024000"` fijo y `datetime.utcnow()` deprecado. | `generate_feed.py:15,23,70,77,92`, `run_pipeline.py:291-292`, `podcast.xml:19` | Alto | Bajo (2–3 h) |
| **Ingesta frágil y faltantes en `fetch_rundown.py`** — Scraping headless de Spotify falla sin sesión (`daily_run.log:12`); `fetch_rundown.py` no tiene `timeout=` en `urlopen`, `fetch_latest_episode()` ignora `content:encoded`, no filtra episodios especiales/Deep Dives y solo imprime advertencia si la fecha no es hoy. | `scrape_spotify_transcript.py:13,19-24,34-41`, `fetch_rundown.py:15,33-41,75,95-96,108-113` | Alto | Bajo (2–3 h) |
| **Publicación Spotify y Gmail acopladas a navegador (frágil y destructiva)** — `run_pipeline.py` nunca publica; publicación depende de 57+3 scripts Playwright sobre SPA en español (OneTrust, borradores `"Sin título"`, React inputs), omite portada (`upload_thumbnail_correct.py` aparte), guarda URL `/wizard` en vez de URL pública, y 31 scripts ejecutan `taskkill /F /IM chrome.exe` destruyendo sesiones del usuario. | `publish_clean_today.py:9-34,64-70,93-103,123-309,300-307`, `upload_thumbnail_correct.py:84-155`, `click_siguiente_js.py:35-51`, `edit_metadata_today.py:160-166`, `scratch/send_gmail.py:23,35,45,186` | Alto | Alto (8–10 h para reemplazar por R2 + Gmail SMTP/API) |
| **100 % del código productivo fuera de Git y sin scaffolding** — `podcast-generator-la-campana-final` solo tiene 5 archivos demo del `2026-06-09`; `podcast_generator/` no tiene `.git`; faltan `pyproject.toml`, `requirements.txt`, `.venv`, `.gitignore`, `.env.example`, CI y linter; 10+ scripts duplican parsers manuales de `.env`. | `podcast-generator-la-campana-final/` (commits `81e499b`, `b0a1659`), `scratch/podcast_generator/` | Alto | Bajo (2–3 h) |
| **Dispersión extrema de código y basura en disco (~594.9 MB / ~5,060 archivos)** — 190 `.py` + 5 `.ps1` + 173 `.png` en `podcast_generator/`, más 10 `.py` + 30 `.png` sueltos en `scratch/` y 548.4 MB en 4 copias de perfiles Chrome; `scan_profiles.py:2` contiene error de sintaxis. | `scratch/podcast_generator/` (249.09 MB), `scratch/` sueltos (333.27 MB), `podcast-generator-la-campana-final/` (12.53 MB) | Alto | Bajo (1–2 h) |
| **Cero pruebas automatizadas** — Los 26 archivos `test_*.py` (25 en `podcast_generator/` + `scratch/test_gemini.py`) son sondas manuales contra Chrome/CDP/APIs reales sin `pytest`, `unittest` ni `assert`. | `scratch/podcast_generator/test_*.py`, `scratch/test_gemini.py` | Alto | Medio (4–6 h) |
| **Manejo de excepciones, timeouts y concurrencia deficientes** — 19 (137 totales) `except:` desnudos, 85 (268) `except Exception:`, 3 (10) `except Exception: pass`, 0 timeouts en `urllib`/`subprocess.run`, 139 (640) `time.sleep()`, 0 bloqueos de concurrencia (lockfile), y 318 rutas absolutas `C:\Users\diego` (45 en núcleo). | `run_complete_pipeline_today.py:68,80,108,208`, `publish_clean_today.py:133,194`, `scratch/send_gmail.py:87,97,151,175`, `fetch_rundown.py:15,75`, `run_pipeline.py:37,83,145,183,221,245,278,299` | Alto | Medio (3–4 h) |
| **Corrupción de codificación en Windows, logging y scheduler incompleto** — `daily_run.log` (902 KB, 6,097 líneas) está en UTF-16LE con 1,209 líneas mojibake; `run_daily_podcast.ps1` reutiliza `$Timestamp` de inicio al cierre, hardcodea `Python313\python.exe` y no programa el sábado `--weekly`; 0/14 scripts core usan `logging` ni UTF-8; modo `--mock` escribe bytes inválidos `b"MOCK_PNG_DATA"` / `b"MOCK_MP3_DATA"`. | `run_daily_podcast.ps1:5,10-30`, `register_task.ps1:4,5,13`, `run_pipeline.py:244-252,276-280`, `daily_run.log` | Medio | Bajo (1–2 h) |
| **Deriva documental y tareas manuales sin alertas** — `README.md` describe la comparativa vieja de junio; `automation_prompt.md` contradice el modelo TTS del código (`gemini-2.5-flash-preview-tts` vs `gemini-3.1-flash-tts-preview`) y prohíbe `edge-tts` aunque el MP3 del 2 sep tiene firma `edge-tts` (48 kbps / 24 kHz mono); no existe ninguna alerta ante fallos. | `README.md`, `automation_prompt.md:9-39`, `PROJECT.md`, `.agents/*.md`, `podcast_output.mp3` | Medio | Bajo (1–2 h) |

### 3.3 Estado actual por componente

| Componente | Estado | Situación real verificada |
|---|---|---|
| `fetch_rundown.py` (Ingesta RSS *The Rundown*) | **Completo (mejorable)** | Funciona con stdlib (`urllib.request` + `xml.etree`), pero requiere `timeout`, `content:encoded` en modo diario, filtro de episodios no diarios y validación estricta de fecha. |
| `generate_debate.py` (Guion + Portada) | **A medias / Roto en portada** | Guion estructurado Pydantic útil, pero prueba `gemini-3.6-flash` inexistente, tiene fallbacks viejos y portada con `imagen-3.0-generate-002` (0 % éxito). |
| `generate_podcast_gemini.py` (Síntesis TTS) | **Roto en producción** | Bloqueado por `429` créditos agotados, falso `True` reutilizando MP3 viejo, omite turnos fallidos en silencio y `NameError` en `__main__`. |
| `run_pipeline.py` (Orquestador) | **A medias / Roto en prod** | Orquesta fases locales pero atrapado en caché sin fecha, `fun_fact` hardcoded del 2 sep, sin publicación ni alertas. |
| `generate_feed.py` + `podcast.xml` (RSS) | **Roto** | Sin deduplicación (52x duplicados), tamaño `1024000` fijo y URLs ficticias `diego.github.io`. |
| `monitor_pipeline.py` (Diagnóstico) | **Roto / Obsoleto** | Revisa `generate_audio_local.py` obsoleto y solo valida `os.path.exists`. |
| Publicación Spotify (`publish_*.py`, 57+3 scripts) | **A medias / Frágil -> Reemplazar** | Basado en Playwright/Chrome y `taskkill`; se reemplazará por RSS en **Cloudflare R2** conectado una vez a Spotify + Apple Podcasts. |
| Notificación Gmail (`scratch/send_gmail.py`) | **A medias / Frágil -> Reemplazar** | Usa Playwright + `taskkill chrome.exe`; se reemplazará por `notifier_gmail.py` (SMTP App Password o Gmail API). |
| Programación Windows (`register_task.ps1`, `run_daily_podcast.ps1`) | **Roto / Sin sábado -> Retirar** | Sin `--force-regen`, sin `--weekly` sábado, log mojibake (estado vivo de tareas en Windows Task Scheduler: **Por confirmar**); se migrará a **GitHub Actions** y se retirará tras validación. |
| Notion (`create_notion_via_api.py`, `.agents/`, 28 scripts) | **Legado fuera de alcance** | Bootstrap único del `2026-06-29` sin sync diario (si las 3 DBs quedaron pobladas en Notion: **Por confirmar**); fuera de alcance diario (sí se incluye rotación y limpieza del token expuesto en Fase 0). |
| Video / Reels / Google Flow (`create_flow_video.py`, `flow_prompts_today.txt`) | **Legado fuera de alcance** | Experimentos manuales abandonados del `2026-06-14` / `2026-08-25`; sin renderizado ni publicación. |
| WhatsApp (`scratch/whatsapp-podcast-helper/index.html`) | **Legado fuera de alcance** | Demo HTML estático del `2026-06-04` con `wa.me` sin API ni vínculo con episodios diarios. |

### 3.4 Dependencias y servicios externos

- **Google Gemini API (`google-genai` >= 2.8.0)**: Guion estructurado (`pydantic` >= 2.13), **Google Search Grounding** (enriquecimiento diario, `fun_fact` y calendario `--weekly`), generación de portadas (modelo Imagen/Gemini configurable por variable de entorno), y síntesis TTS primaria (`Charon`/`Fenrir`). Requiere `GEMINI_API_KEY` con créditos activos.
- **The Rundown RSS**: `https://anchor.fm/s/f06a1be8/podcast/rss` — fuente pública sin autenticación (`urllib.request` con `timeout` explícito).
- **Cloudflare R2 (Nuevo, vía `boto3`)**: Almacenamiento compatible con S3 (nivel gratuito 10 GB, 0 cargos de egress) para alojar MP3 diarios, portadas PNG y `podcast.xml` público.
- **Spotify for Creators & Apple Podcasts**: Consumen el feed `podcast.xml` en R2 tras una configuración única (cero Playwright/Chrome/cookies en producción).
- **Gmail SMTP (App Password) o Gmail API (Nuevo)**: Envío automático de correos de episodio publicado (con ideas de juguetes Muppet) y alertas inmediatas de error/créditos agotados.
- **Fallback TTS opcional (`edge-tts`)**: Voces `Jorge`/`Gonzalo` usadas únicamente bajo bandera explícita `--allow-edge-fallback` cuando Gemini agote créditos/cuota, siempre acompañadas de alerta por correo.
- **GitHub Actions**: Ejecución desatendida programada (L–V diario + sábado `--weekly` + `workflow_dispatch`), CI (`ruff` + `pytest`) y gestión de secretos en GitHub Secrets.
- **Binarios locales verificados (entorno Windows actual)**: Python `3.13.0`, `pip 24.2`, `ffmpeg 8.1.1`, `ffprobe 8.1.1`, `git 2.56.1`, `pytest 9.1.1` (se creará `.venv` aislado; Playwright y Chrome dejan de ser dependencias productivas).

---

## 4. Plan de desarrollo por fases y desglose en Pull Requests chicos

El desarrollo se organiza en **4 fases secuenciales** (Fase 0 bloqueante -> Fase 1 -> Fase 2 -> Fase 3) divididas en **12 Pull Requests chicos**, mejorando incrementalmente los 6 módulos existentes (`fetch_rundown.py`, `generate_debate.py`, `generate_podcast_gemini.py`, `generate_feed.py`, `run_pipeline.py`, `monitor_pipeline.py`) sin reescribir innecesariamente desde cero.

---

### Fase 0 — Contención, Seguridad e Higiene (Riesgoso / Bloqueante)

#### Checklist manual de contención inmediata (ejecutar por el propietario ANTES de pasar a producción)
1. **Rotar secretos comprometidos**:
   - Revocar y regenerar `GEMINI_API_KEY` (expuesta en `podcast_generator/.env:3` y en 4 scripts `scratch/describe_*.py:5` y `scratch/test_gemini.py:5`).
   - Revocar y regenerar (o eliminar si ya no se usa) el token de integración de Notion (expuesto en `notion_token.txt:1`, `notion_token_revealed.png` y 7 líneas bajo `.agents/`).
   - Cerrar sesiones activas de Spotify en dispositivos no reconocidos para invalidar las 20 cookies de `spotify_cookies.json`.
2. **Limpieza local de artefactos sensibles en la máquina Windows (fuera de Git)**:
   - Eliminar el NTFS junction `scratch/podcast_generator/junction_user_data` usando `rmdir` (nunca borrando el destino real en `%LOCALAPPDATA%\Google\Chrome\User Data`).
   - Eliminar las 4 copias de perfiles Chrome (`scratch/chrome-profile`, `podcast_generator/chrome_profile`, `podcast_generator/temp_user_data`, `scratch/temp_profile_1` — 548.4 MB).
   - Eliminar `notion_token.txt`, `notion_token_revealed.png`, `spotify_cookies.json`, las 19 capturas con credenciales/Gmail, los 4 scripts `scratch/describe_*.py`/`test_gemini.py` con clave literal y las líneas con token en `.agents/`.
   - Pausar temporalmente la tarea `LaCampanaFinalPodcast` y eliminar cualquier tarea `LaunchChromeDebug*` con `--remote-allow-origins=*` en Windows Task Scheduler hasta que GitHub Actions quede validado.

#### PR-01 — Scaffolding seguro del repositorio canónico
- **Nombre de la rama**: `chore/repo-scaffolding-security`
- **Objetivo**: Preparar `podcast-generator-la-campana-final` con estándares modernos de Python, higiene de seguridad y herramientas de desarrollo antes de migrar código productivo.
- **Archivos que toca**:
  - `.gitignore` (nuevo: ignora `.env`, `.venv/`, `outputs/`, `logs/`, `*.mp3`, `*.wav`, `*.log`, `*.png` temporales, `__pycache__/`, `.pytest_cache/`, perfiles Chrome, cookies)
  - `.env.example` (nuevo: documenta `GEMINI_API_KEY`, `GEMINI_SCRIPT_MODEL`, `GEMINI_IMAGE_MODEL`, `GEMINI_TTS_MODEL`, `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`, `R2_PUBLIC_BASE_URL`, `GMAIL_USER`, `GMAIL_APP_PASSWORD`, `GMAIL_TO`, `PODCAST_BASE_URL`, `ALLOW_EDGE_FALLBACK`)
  - `pyproject.toml` (nuevo: metadatos, Python `>=3.11`, dependencias core `google-genai`, `pydantic`, `python-dotenv`, `boto3`, `edge-tts`; dev deps `pytest`, `ruff`, `pyyaml`; config de `ruff` y `pytest`)
  - `requirements.txt` (nuevo: espejo fijado de dependencias core para instalaciones rápidas)
  - `tests/__init__.py` y `tests/test_smoke_env.py` (nuevo: prueba mínima que valida ausencia de secretos reales en `.env.example` y carga de paquete)
- **Pasos**:
  1. Crear `.gitignore` exhaustivo bloqueando secretos, artefactos multimedia generados, logs y perfiles de navegador.
  2. Crear `.env.example` con placeholders seguros (sin valores reales ni correos personales).
  3. Crear `pyproject.toml` y `requirements.txt` sin `playwright`, `pywin32` ni `cryptography`.
  4. Agregar `tests/test_smoke_env.py` y verificar con `ruff` y `pytest`.
- **Criterios de aceptación**:
  - `git status` ignora cualquier `.env`, `.venv/` o archivo en `outputs/` y `logs/`.
  - `pip install -e ".[dev]"` funciona limpio dentro de `.venv` en Python 3.13.
  - `ruff check .` y `pytest` pasan en verde.
- **Cómo probarlo**:
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
  .\.venv\Scripts\python.exe -X utf8 -m ruff check .
  .\.venv\Scripts\python.exe -X utf8 -m pytest
  ```
- **Depende de**: `Ninguno`

#### PR-02 — Migración limpia de los módulos productivos existentes y configuración centralizada
- **Nombre de la rama**: `feat/migrate-clean-core-modules`
- **Objetivo**: Consolidar únicamente los 6 módulos de producción reales desde `scratch/podcast_generator/` hacia `podcast-generator-la-campana-final`, eliminando rutas absolutas `C:\Users\diego`, parsers manuales duplicados de `.env` y referencias a Playwright/Chrome.
- **Archivos que toca**:
  - `config.py` (nuevo: carga única con `python-dotenv`, rutas relativas con `pathlib.Path`, validación de variables de entorno y parámetros de modelos)
  - `fetch_rundown.py` (migrado y limpiado desde `scratch/podcast_generator/fetch_rundown.py`)
  - `generate_debate.py` (migrado y limpiado desde `scratch/podcast_generator/generate_debate.py`)
  - `generate_podcast_gemini.py` (migrado y limpiado desde `scratch/podcast_generator/generate_podcast_gemini.py`)
  - `generate_feed.py` (migrado y limpiado desde `scratch/podcast_generator/generate_feed.py`)
  - `run_pipeline.py` (migrado desde `scratch/podcast_generator/run_pipeline.py`, desacoplando `scrape_spotify_transcript.py` y `debate_script_gemini_web.txt`)
  - `monitor_pipeline.py` (migrado desde `scratch/podcast_generator/monitor_pipeline.py`, actualizando lista de módulos reales)
  - `assets/show_cover_default.png` (copia limpia de la portada base del show para fallback explícito)
- **Pasos**:
  1. Crear `config.py` usando `pathlib.Path` y `dotenv.load_dotenv()` para eliminar los 10+ parsers manuales de `.env` y el acoplamiento a `cwd`.
  2. Copiar únicamente los 6 módulos productivos al repo canónico (dejando fuera los 184 scripts desechables, `.agents/`, perfiles Chrome y logs).
  3. Reemplazar todas las referencias a `C:\Users\diego`, `scrape_spotify_transcript`, `generate_audio_local` y `debate_script_gemini_web.txt`.
  4. Verificar con `grep`/búsqueda que no existan rutas locales de usuario, `taskkill`, `playwright` ni literales de secretos en el repo.
- **Criterios de aceptación**:
  - Los 6 módulos se importan sin errores (`python -X utf8 -c "import fetch_rundown, generate_debate, generate_podcast_gemini, generate_feed, run_pipeline, monitor_pipeline"`).
  - Cero coincidencias de `C:\Users\`, `taskkill`, `playwright`, `--remote-allow-origins` o claves API en el repositorio.
  - No se modifica ningún archivo dentro de `scratch/podcast_generator/`.
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -c "import config, fetch_rundown, generate_debate, generate_podcast_gemini, generate_feed, run_pipeline, monitor_pipeline; print('OK')"
  .\.venv\Scripts\python.exe -X utf8 -m ruff check .
  ```
- **Depende de**: `PR-01`

---

### Fase 1 — Reparar lo Roto del Pipeline Core

#### PR-03 — Logging UTF-8, bloqueo de concurrencia, modo `--mock` limpio y monitor real
- **Nombre de la rama**: `fix/utf8-logging-and-cli-safety`
- **Objetivo**: Eliminar mojibake UTF-16LE/CP437 en Windows, evitar carreras entre ejecuciones simultáneas, corregir los bytes inválidos del modo `--mock` y convertir `monitor_pipeline.py` en un validador real de frescura e integridad.
- **Archivos que toca**:
  - `logging_utils.py` (nuevo: `logging` estándar con `RotatingFileHandler` en UTF-8 y `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`)
  - `run_pipeline.py` (integra `logging_utils`, lockfile por ejecución para prevenir solapamientos, añade bandera CLI `--dry-run` para ejecutar el flujo local sin efectos externos de publicación/correo, corrige `--mock` en líneas equivalentes a `:244-252,276-280` generando PNG/MP3 sintéticos válidos o fixtures de prueba en lugar de `b"MOCK_PNG_DATA"`/`b"MOCK_MP3_DATA"`, y garantiza código de salida distinto de 0 ante fallo)
  - `monitor_pipeline.py` (añade interfaz CLI con `--date YYYY-MM-DD` y reemplaza el chequeo obsoleto de `generate_audio_local.py:23` y `os.path.exists:5` por validación de fecha/frescura de archivos del episodio del día, tamaño mínimo, `ffprobe` para verificar audio válido, y parseo XML de `podcast.xml`)
- **Pasos**:
  1. Implementar `configure_logging()` con salida UTF-8 a consola y log rotativo (`logs/pipeline.log`, máx. 5 MB x 5 respaldos).
  2. Agregar un lockfile interplataforma (creación atómica con detección de PID) y la bandera CLI `--dry-run` en `run_pipeline.py`.
  3. Reparar `--mock` para que genere un audio WAV/MP3 mínimo válido (vía `wave` + `ffmpeg`) y un PNG válido 1x1 o copia de `assets/show_cover_default.png`, sin llamar a APIs externas.
  4. Reescribir `monitor_pipeline.py` con soporte CLI `--date YYYY-MM-DD` y verificaciones estructuradas (`passed`, `errors`, `warnings`) que fallen si el audio es antiguo, vacío o corrupto.
- **Criterios de aceptación**:
  - `run_pipeline.py --mock` escribe logs legibles en UTF-8 (con tildes y `¡`) sin mojibake.
  - `monitor_pipeline.py` detecta y reprueba explícitamente un archivo MP3 antiguo o corrupto y valida con éxito la salida de `--mock`.
  - Una segunda ejecución simultánea aborta limpiamente por lockfile.
- **Cómo probarlo**:
  ```powershell
  $env:PYTHONUTF8="1"
  .\.venv\Scripts\python.exe -X utf8 run_pipeline.py --mock --dry-run
  .\.venv\Scripts\python.exe -X utf8 monitor_pipeline.py --date $(Get-Date -Format yyyy-MM-dd)
  ```
- **Depende de**: `PR-02`

#### PR-04 — Ingesta RSS robusta en `fetch_rundown.py` y eliminación del bucle zombi de caché
- **Nombre de la rama**: `fix/rss-ingestion-and-freshness`
- **Objetivo**: Hacer confiable la ingesta desde el RSS oficial de *The Rundown* (`anchor.fm/s/f06a1be8/podcast/rss`) y eliminar el caché sin fecha que congeló el podcast en el 2 de septiembre.
- **Archivos que toca**:
  - `fetch_rundown.py` (añadir `timeout=20` a `urlopen`, leer `content:encoded` en `fetch_latest_episode()`, reutilizar el filtro anti Deep Dives/entrevistas de `fetch_weekly_episodes()`, validar fecha del día en zona horaria configurada y devolver estado estructurado/excepción explícita si no hay episodio de hoy en lugar de solo `print`)
  - `run_pipeline.py` (almacenar artefactos por fecha en `outputs/YYYY-MM-DD/` en vez de archivos globales sobrescritos; exigir `--force-regen` solo para regenerar el mismo día, nunca reutilizar silenciosamente días anteriores; eliminar cualquier fallback a junio 4 `:142-143`)
  - `tests/test_fetch_rundown.py` (nuevo: pruebas unitarias mockeadas para `content:encoded`, filtro de Deep Dives/entrevistas, validación de fecha, `timeout=` en `urlopen` y ausencia de caché zombi por fecha)
- **Pasos**:
  1. Refactorizar `fetch_rundown.py` para extraer `content:encoded` (limpiando HTML a texto plano) tanto en modo diario como semanal.
  2. Aplicar filtros de exclusión de episodios no diarios (`Deep Dive`, entrevistas) también en `fetch_latest_episode()`.
  3. Incorporar `timeout` y reintentos con backoff exponencial acotado (máx. 3 intentos) sin `except:` desnudos.
  4. Cambiar `run_pipeline.py` para trabajar sobre `outputs/<YYYY-MM-DD>/` y fallar con claridad (o permitir `--allow-latest-if-holiday` explícito) cuando el RSS aún no tenga episodio de la fecha objetivo.
  5. Crear `tests/test_fetch_rundown.py` con XML RSS sintético (sin red) cubriendo todos los casos anteriores.
- **Criterios de aceptación**:
  - `fetch_rundown.py` parsea correctamente XML RSS de prueba con `content:encoded`, filtra Deep Dives y rechaza episodios de fechas pasadas cuando se exige fecha actual.
  - Ninguna llamada a `urllib.request.urlopen()` queda sin `timeout=`.
  - Ejecutar el pipeline en un día nuevo nunca lee `episode_transcript.txt` ni guiones de días anteriores.
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v tests/test_fetch_rundown.py
  ```
- **Depende de**: `PR-03`

#### PR-05 — Reparación de modelos Gemini, eliminación de contenido hardcoded y portadas automáticas
- **Nombre de la rama**: `fix/gemini-models-and-cover-art`
- **Objetivo**: Eliminar el modelo inexistente `gemini-3.6-flash`, limpiar textos obsoletos quemados en `generate_debate.py` y reparar la generación de portadas por episodio migrando fuera del modelo muerto `imagen-3.0-generate-002`.
- **Archivos que toca**:
  - `generate_debate.py` (reemplazar `["gemini-3.6-flash", ...]` por lista configurable desde `config.py` empezando por modelos vigentes ej. `gemini-2.5-flash` / `gemini-2.5-pro`; eliminar fallback de guion del 1 sep `:187-240`, `fun_fact` Danuri `:28-34` y ejemplos viejos de junio `:62-66,369-371`; migrar `generate_podcast_thumbnail()` `:294-346` de `imagen-3.0-generate-002` a un modelo Imagen 4 / Gemini image generation configurable vía `GEMINI_IMAGE_MODEL`)
  - `run_pipeline.py` (eliminar `fun_fact` de Hermès Birkin `:207-212`; propagar resultado de portada `{path, used_fallback, warning}` para que el notificador emita alerta cuando se recurra al arte estático `assets/show_cover_default.png`)
  - `tests/test_generate_debate.py` (nuevo: pruebas unitarias con cliente Gemini mockeado validando selección de modelos configurables, fallo explícito sin guion hardcoded y fallback explícito de portada con bandera de advertencia)
- **Pasos**:
  1. Mover todos los nombres de modelos (`GEMINI_SCRIPT_MODEL`, `GEMINI_SCRIPT_FALLBACK_MODELS`, `GEMINI_IMAGE_MODEL`) a `config.py` con valores por defecto vigentes y sobreescribibles por `.env`.
  2. Eliminar los textos hardcodeados de noticias y fun facts; si el LLM falla tras los reintentos/fallbacks, levantar excepción explícita en lugar de emitir un guion falso del 1 de septiembre.
  3. Actualizar `generate_podcast_thumbnail()` para soportar tanto `generate_images()` (Imagen 4) como generación nativa de imágenes de Gemini según el modelo configurado, validando los bytes PNG resultantes antes de guardar.
  4. Si la generación de portada falla, copiar explícitamente `assets/show_cover_default.png` a `outputs/YYYY-MM-DD/cover.png`, registrar `WARNING` y marcar `cover_fallback=True` para alertar en el correo.
  5. Crear `tests/test_generate_debate.py` cubriendo éxito y fallback de portada sin llamar a la API real.
- **Criterios de aceptación**:
  - Cero referencias a `gemini-3.6-flash`, `imagen-3.0-generate-002`, Hermès Birkin, Danuri o guiones de septiembre/junio en el código.
  - Ante error simulado del cliente de imágenes, el pipeline no se cae pero usa explícitamente `assets/show_cover_default.png` y emite bandera de advertencia/alerta.
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v tests/test_generate_debate.py
  ```
- **Depende de**: `PR-04`

#### PR-06 — Política estricta de Gemini TTS y fallback controlado `--allow-edge-fallback`
- **Nombre de la rama**: `fix/tts-strict-failure-and-edge-fallback`
- **Objetivo**: Reparar todos los bugs de `generate_podcast_gemini.py`, prohibir la reutilización silenciosa de MP3 viejos o la omisión de turnos fallidos, e implementar la política exacta de fallo estricto + `--allow-edge-fallback` con alerta obligatoria de créditos agotados.
- **Archivos que toca**:
  - `generate_podcast_gemini.py` (corregir `NameError` en `generate_script()` `:99`; eliminar `socket.setdefaulttimeout(60.0)` `:162`; unificar lista `TTS_MODELS_FALLBACK` desde `config.py`; arreglar decodificación PCM crudo sin el falso `[WARN] file does not start with RIFF id` `:267-272`; añadir `timeout=` a `subprocess.run` de `ffmpeg`; reemplazar daemon threads colgados `:204-209` por timeout del cliente/futuro controlado; fallar inmediatamente si algún turno falla o si 0 segmentos se generan — nunca retornar `True` con un archivo viejo `:246-250`)
  - `tts_edge_fallback.py` (nuevo módulo limpio basado en `edge-tts` con las voces de los hosts David y Julio: `es-MX-JorgeNeural` y `es-CO-GonzaloNeural`, ensamblando audio con `ffmpeg` a bitrate/muestreo uniforme y `timeout=`)
  - `run_pipeline.py` (añadir bandera CLI `--allow-edge-fallback` y soporte de env var `ALLOW_EDGE_FALLBACK`; distinguir excepción `GeminiCreditsDepletedError` para: (a) sin bandera -> fallar rápido con código != 0 y disparar alerta; (b) con bandera -> ejecutar `tts_edge_fallback.py`, registrar advertencia y disparar alerta inmediata de créditos agotados)
  - `tests/test_tts_policy.py` (nuevo: pruebas unitarias mockeadas para fallo parcial de turno, `429` sin bandera -> exit != 0 sin reutilizar MP3 viejo, `429` con `--allow-edge-fallback` -> `edge-tts` + alerta obligatoria, y ausencia de `[WARN]` en PCM crudo)
- **Pasos**:
  1. Definir excepciones tipadas `TTSGenerationError` y `GeminiCreditsDepletedError` (detectando `429` / `RESOURCE_EXHAUSTED` / `prepayment credits depleted`).
  2. Hacer que `generate_audio()` verifique que **100 % de los turnos** se hayan sintetizado; si falta siquiera 1 turno tras reintentos/modelos fallback, fallar sin generar MP3 incompleto.
  3. Detectar formato PCM vs WAV por cabecera (`data[:4] == b"RIFF"`) para eliminar los falsos `[WARN]`.
  4. Implementar `tts_edge_fallback.py` (`es-MX-JorgeNeural` / `es-CO-GonzaloNeural`) con normalización vía `ffmpeg` y cablear `--allow-edge-fallback` en `run_pipeline.py`.
  5. Crear `tests/test_tts_policy.py` verificando todas las ramas de la política TTS con mocks.
- **Criterios de aceptación**:
  - Si Gemini devuelve `429` créditos agotados y `--allow-edge-fallback` NO está activo, el proceso termina con código distinto de 0, NO toca `podcast.xml`, NO reutiliza MP3 previo y marca alerta de créditos agotados.
  - Si `--allow-edge-fallback` SÍ está activo y Gemini devuelve `429`, genera el episodio completo con `edge-tts` (`es-MX-JorgeNeural`/`es-CO-GonzaloNeural`), marca `used_edge_fallback=True` y solicita alerta inmediata de créditos agotados.
  - Si 1 de 14 turnos falla por error no recuperable, `generate_audio()` falla (cero diálogos truncados silenciosamente).
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v tests/test_tts_policy.py
  ```
- **Depende de**: `PR-05`

#### PR-07 — Consolidación de fixtures, pruebas de monitoreo y regresión E2E mockeada del core
- **Nombre de la rama**: `test/core-pipeline-unit-suite`
- **Objetivo**: Consolidar fixtures compartidos y completar la cobertura de integración/regresión end-to-end del pipeline core (`monitor_pipeline.py` y `run_pipeline.py`) sin llamadas reales a APIs pagas ni a la red.
- **Archivos que toca**:
  - `tests/conftest.py` (nuevo: fixtures compartidos refactorizados — XML RSS de *The Rundown*, cliente Gemini mockeado, `ffmpeg` sintético/mockeado, directorio temporal `tmp_path`)
  - `tests/test_monitor_pipeline.py` (nuevo: pruebas de frescura por fecha, rechazo de MP3 corrupto/vacío/viejo y validación XML)
  - `tests/test_run_pipeline.py` (nuevo: pruebas de integración E2E mockeadas para flujo diario completo, modo `--mock --dry-run`, bloqueo por lockfile, prevención de bucle zombi entre días y propagación de alertas de créditos/portada)
  - `tests/test_fetch_rundown.py`, `tests/test_generate_debate.py`, `tests/test_tts_policy.py` (refactorizados para reutilizar fixtures de `tests/conftest.py`)
- **Pasos**:
  1. Extraer fixtures comunes en `tests/conftest.py` para eliminar duplicación entre pruebas de `PR-04`–`PR-06`.
  2. Implementar `tests/test_monitor_pipeline.py` y `tests/test_run_pipeline.py` cubriendo los escenarios de regresión end-to-end de la auditoría (bucle zombi, lockfile concurrente, `--mock --dry-run`, `--allow-edge-fallback`).
  3. Garantizar que toda la suite corra offline en < 10 segundos y sin crear archivos fuera de `tmp_path`.
- **Criterios de aceptación**:
  - `pytest -v` ejecuta toda la suite en verde sin `GEMINI_API_KEY` real ni acceso a internet.
  - Cobertura verificada de integración y regresión sobre todos los flujos de error críticos de Fase 1.
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v
  .\.venv\Scripts\python.exe -X utf8 -m ruff check .
  ```
- **Depende de**: `PR-06`

---

### Fase 2 — Lo que Falta para Publicación y Alertas Desatendidas

#### PR-08 — Reparación de `generate_feed.py` (deduplicación, metadatos reales e iTunes/Spotify RSS)
- **Nombre de la rama**: `fix/rss-feed-dedup-and-metadata`
- **Objetivo**: Convertir `podcast.xml` en un feed RSS 2.0 + iTunes completamente válido para Spotify for Creators y Apple Podcasts, idempotente y sin URLs ni tamaños ficticios.
- **Archivos que toca**:
  - `generate_feed.py` (reemplazar `datetime.utcnow()` `:70` por `datetime.now(timezone.utc)`; calcular `length` real en bytes del MP3 en lugar de `1024000` `:77`; calcular `<itunes:duration>` real vía `ffprobe`; añadir `<guid isPermaLink="false">` determinista `la-campana-final-YYYY-MM-DD[-weekly]`; deduplicar/actualizar en sitio si el GUID ya existe en lugar de insertar duplicados; cargar metadatos del canal y `R2_PUBLIC_BASE_URL` desde `config.py` eliminando `diego.github.io` y `podcast@example.com`; soportar `<itunes:image>` por episodio)
  - `tests/test_generate_feed.py` (nuevo: valida idempotencia ejecutando 3 veces el mismo día, orden cronológico descendente, bytes/duración reales y etiquetas iTunes requeridas)
- **Pasos**:
  1. Actualizar cabecera del canal con nombre oficial (*La Campana Final*), idioma `es`, categoría de negocios/finanzas, `<itunes:explicit>`, portada del show y propietario configurable por variables de entorno.
  2. Implementar upsert por `<guid>` ordenando los ítems por fecha de publicación descendente (más reciente primero).
  3. Añadir función utilitaria `deduplicate_feed()` para sanear cualquier `podcast.xml` previo si se desea migrar historial.
  4. Escribir pruebas en `tests/test_generate_feed.py`.
- **Criterios de aceptación**:
  - Ejecutar `init_or_update_rss()` 5 veces para la misma fecha produce exactamente **1** `<item>` para esa fecha.
  - `enclosure@length` coincide exactamente con `os.path.getsize(mp3_path)` y `<itunes:duration>` con `ffprobe`.
  - Cero ocurrencias de `diego.github.io`, `example.com`, `1024000` ni `datetime.utcnow()`.
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v tests/test_generate_feed.py
  ```
- **Depende de**: `PR-07`

#### PR-09 — Alojamiento y publicación automática en Cloudflare R2 (`storage_r2.py`)
- **Nombre de la rama**: `feat/cloudflare-r2-storage-publisher`
- **Objetivo**: Implementar la subida automática y atómica del MP3 diario, la portada PNG y el `podcast.xml` actualizado a Cloudflare R2 vía `boto3`, eliminando definitivamente los 57+ scripts de Playwright/Chrome.
- **Archivos que toca**:
  - `storage_r2.py` (nuevo: cliente `boto3` S3 apuntando a `https://<R2_ACCOUNT_ID>.r2.cloudflarestorage.com`; descarga `podcast.xml` existente desde R2 si existe; sube `episodes/YYYY-MM-DD/episode.mp3` con `ContentType="audio/mpeg"` y `episodes/YYYY-MM-DD/cover.png` con `ContentType="image/png"`; solo tras confirmar subida exitosa del audio y portada actualiza y sube `podcast.xml` con `ContentType="application/rss+xml; charset=utf-8"` y `CacheControl="public, max-age=300"`)
  - `run_pipeline.py` (integrar publicación R2 tras `monitor_pipeline.py`, respetando `--dry-run` introducido en `PR-03` para generar y validar todo localmente sin subir nada a R2)
  - `tests/test_storage_r2.py` (nuevo: pruebas con cliente `boto3` mockeado validando orden de subida, `ContentType`, rollback lógico si falla la subida del MP3 y modo `--dry-run`)
- **Pasos**:
  1. Implementar `R2Publisher` con validación explícita de credenciales (`R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`, `R2_PUBLIC_BASE_URL`) y timeouts de `botocore.config.Config`.
  2. Garantizar seguridad transaccional: nunca sobrescribir `podcast.xml` en R2 si falla la carga de `episode.mp3`.
  3. Retornar URLs públicas finales (`audio_url`, `cover_url`, `rss_url`) para incluirlas en el correo de notificación.
  4. Agregar pruebas unitarias en `tests/test_storage_r2.py`.
- **Criterios de aceptación**:
  - Con `--dry-run`, no se realiza ninguna llamada de red a R2.
  - Si falla la subida del MP3 en el mock, `podcast.xml` NO se sube.
  - Los `Content-Type` y `Cache-Control` cumplen requisitos de Spotify y Apple Podcasts.
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v tests/test_storage_r2.py
  .\.venv\Scripts\python.exe -X utf8 run_pipeline.py --mock --dry-run
  ```
- **Depende de**: `PR-08`

#### PR-10 — Notificaciones automáticas y alertas inmediatas por Gmail SMTP/API (`notifier_gmail.py`)
- **Nombre de la rama**: `feat/gmail-notifications-and-alerts`
- **Objetivo**: Reemplazar `scratch/send_gmail.py` (Playwright/`taskkill chrome.exe`) por un notificador limpio en Python vía Gmail SMTP (App Password) o Gmail API que envíe el resumen de episodio + ideas de juguetes Muppet y alertas inmediatas ante fallos o créditos agotados.
- **Archivos que toca**:
  - `notifier_gmail.py` (nuevo: envío vía `smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20)` con `GMAIL_USER`/`GMAIL_APP_PASSWORD` y capa extensible para Gmail API; dos plantillas HTML+texto UTF-8: `send_episode_published_email()` con enlace RSS/Spotify + resumen + ideas de juguetes Muppet, y `send_alert_email()` para fallos del pipeline, fallback de portada o créditos Gemini agotados)
  - `generate_debate.py` (añadir función `generate_muppet_toy_ideas()` con salida Pydantic estructurada para los 3–5 accesorios de escritorio estilo Muppet por episodio)
  - `run_pipeline.py` (integrar notificación automática al finalizar publicación y disparo garantizado de `send_alert_email()` dentro del manejador de errores, al activar `--allow-edge-fallback`, o cuando se use portada estática de respaldo; respetando `--dry-run` / `--no-email`)
  - `tests/test_notifier_gmail.py` (nuevo: pruebas con `SMTP_SSL` mockeado validando encabezados UTF-8, plantilla de éxito con juguetes Muppet, plantilla de alerta de créditos agotados y supresión en `--dry-run`)
- **Pasos**:
  1. Construir `EmailMessage` multiparte (`text/plain` + `text/html` en UTF-8) usando `GMAIL_TO` desde `.env` (sin correos personales quemados en código).
  2. Garantizar que un fallo al enviar el correo de notificación se registre con claridad sin ocultar el estado real de publicación, y que un fallo en TTS/créditos SIEMPRE intente enviar alerta antes de salir con código != 0.
  3. Añadir generación de ideas de juguetes Muppet en `generate_debate.py` con fixture mockeado para `--mock`.
  4. Probar todo el flujo en `--mock --dry-run` y con `pytest`.
- **Criterios de aceptación**:
  - Cero uso de Chrome, Playwright o `taskkill`.
  - Si Gemini agota créditos (con o sin `--allow-edge-fallback`), se invoca `send_alert_email()` indicando acción requerida de recarga.
  - En publicación exitosa, el correo contiene título, fecha, enlace al episodio/RSS, lista de ideas de juguetes Muppet y advertencia si se usó portada estática o `edge-tts`.
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v tests/test_notifier_gmail.py
  .\.venv\Scripts\python.exe -X utf8 run_pipeline.py --mock --dry-run
  ```
- **Depende de**: `PR-09`

---

### Fase 3 — Mejoras de Automatización y Operación Cloud

#### PR-11 — Enriquecimiento dinámico con Gemini Search Grounding (noticias, `fun_fact` y calendario `--weekly`)
- **Nombre de la rama**: `feat/gemini-search-grounding-content`
- **Objetivo**: Eliminar por completo la curación manual de contexto, del `fun_fact` diario y de `upcoming_week.txt`, usando Gemini con herramienta `google_search` (Search Grounding) para enriquecer noticias, generar el dato curioso del día y armar el calendario económico/empresarial de los sábados.
- **Archivos que toca**:
  - `generate_debate.py` (añadir `enrich_daily_news_with_grounding()`, `generate_daily_fun_fact()` y `generate_upcoming_week_calendar()` usando `types.Tool(google_search=types.GoogleSearch())` de `google-genai`, validando formato y devolviendo fuentes citadas para trazabilidad en logs)
  - `run_pipeline.py` (conectar enriquecimiento y `fun_fact` en modo diario, y `generate_upcoming_week_calendar()` en modo `--weekly`, eliminando toda dependencia del archivo estático `upcoming_week.txt`)
  - `tests/test_grounding_content.py` (nuevo: pruebas con respuestas mockeadas de Gemini Grounding para modo diario y `--weekly`, incluyendo degradación limpia si Grounding no devuelve fuentes suficientes)
- **Pasos**:
  1. Implementar llamadas de Search Grounding encapsuladas con timeout y validación Pydantic en `generate_debate.py`.
  2. Alimentar el guion diario con: notas del RSS de *The Rundown* + contexto actualizado por Grounding + `fun_fact` financiero/histórico fresco del día.
  3. Alimentar el guion sabatino `--weekly` con: episodios de la semana de *The Rundown* + calendario de reportes/eventos macro de la semana entrante generado vía Grounding.
  4. Añadir cobertura unitaria mockeada en `tests/test_grounding_content.py`.
- **Criterios de aceptación**:
  - Ni el flujo diario ni `--weekly` requieren edición manual de código ni de `upcoming_week.txt`.
  - Si Search Grounding falla temporalmente en enriquecimiento, se registra advertencia y el pipeline puede continuar con el contenido del RSS o fallar según configuración explícita, sin usar datos viejos hardcoded.
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v tests/test_grounding_content.py
  .\.venv\Scripts\python.exe -X utf8 run_pipeline.py --weekly --mock --dry-run
  ```
- **Depende de**: `PR-10`

#### PR-12 — Automatización en GitHub Actions, documentación operativa y retiro del legado local
- **Nombre de la rama**: `ci/github-actions-schedule-and-docs`
- **Objetivo**: Migrar la ejecución desatendida a GitHub Actions (CI en PRs + cron lunes–sábado + disparo manual), documentar la operación y migración de RSS en `README.md`, y proveer el procedimiento seguro para retirar Windows Task Scheduler y `scratch/podcast_generator/`.
- **Archivos que toca**:
  - `.github/workflows/ci.yml` (nuevo: ejecuta `ruff check .` y `pytest` en cada push/PR con Python 3.13)
  - `.github/workflows/podcast.yml` (nuevo: instala `ffmpeg` + Python 3.13 + deps; dispara cron lunes–viernes diario, cron sábado con `--weekly`, y `workflow_dispatch` con inputs `weekly`, `dry_run`, `allow_edge_fallback`; inyecta secretos desde GitHub Secrets; sube logs como artefacto de workflow en caso de fallo)
  - `README.md` (reescritura completa: arquitectura vigente, configuración de Cloudflare R2, conexión única del RSS a Spotify for Creators y Apple Podcasts, configuración de Gmail App Password y GitHub Secrets, ejecución local y checklist de retiro de `LaCampanaFinalPodcast` y `scratch/podcast_generator/`)
  - `docs/LEGACY_RETIREMENT.md` (nuevo: registro exacto de módulos retirados — Playwright Spotify, Notion bootstrap, Google Flow/Reels, WhatsApp HTML — y pasos para deshabilitar Windows Task Scheduler y archivar/borrar `scratch/podcast_generator/` únicamente después de 5 corridas exitosas consecutivas en GitHub Actions)
- **Pasos**:
  1. Crear `.github/workflows/ci.yml` y `.github/workflows/podcast.yml` fijando `PYTHONUTF8=1`, `concurrency` (evitar ejecuciones paralelas) y `timeout-minutes: 25`.
  2. Documentar en `README.md` la guía exacta para enlazar el RSS público de R2 en Spotify for Creators y Apple Podcasts una sola vez.
  3. Documentar en `docs/LEGACY_RETIREMENT.md` el criterio de corte y los comandos seguros para dar de baja `LaCampanaFinalPodcast` en Windows.
  4. Validar la sintaxis YAML de ambos workflows y correr la suite completa (`ruff` + `pytest` + `--mock --dry-run`).
- **Criterios de aceptación**:
  - YAML de `.github/workflows/ci.yml` y `.github/workflows/podcast.yml` válido y sin secretos embebidos.
  - `workflow_dispatch` permite ejecutar pruebas en la nube en modo `dry_run=true` antes de activar publicación real.
  - `README.md` refleja al 100 % el estado real del proyecto (sin la comparativa obsoleta de junio).
- **Cómo probarlo**:
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 -c "import pathlib, yaml; [yaml.safe_load(p.read_text(encoding='utf-8')) for p in pathlib.Path('.github/workflows').glob('*.yml')]; print('YAML OK')"
  .\.venv\Scripts\python.exe -X utf8 -m ruff check .
  .\.venv\Scripts\python.exe -X utf8 -m pytest -v
  ```
- **Depende de**: `PR-11`

---

## 5. Preguntas pendientes ("Por confirmar")

Las 7 decisiones arquitectónicas clave ya quedaron cerradas (repo único, Cloudflare R2 + RSS único, RSS *The Rundown* + Gemini Search Grounding, Gemini TTS estricto + `--allow-edge-fallback` con alerta, portada con modelo Gemini/Imagen configurable, Gmail SMTP/API sin Notion/Reels/WhatsApp diarios, y GitHub Actions). Solo permanecen los siguientes puntos operativos sin verificar desde el código:

1. **Visibilidad y acceso del repositorio GitHub (`pabloseptienrg-bit/podcast-generator-la-campana-final`)**: Por confirmar si el repositorio es **privado o público** (crítico antes de migrar código/flujos) y si Diego y Pablo tienen permisos de administrador para configurar GitHub Secrets y GitHub Actions.
2. **Estado real de tareas programadas en Windows**: Por confirmar el estado vivo de `LaCampanaFinalPodcast`, `LaunchChromeDebug` y `LaunchChromeDebug2` en el Programador de Tareas de Windows (`schtasks` / `Get-ScheduledTask` no fueron consultables desde el entorno aislado, aunque `daily_run.log` confirma ejecuciones hasta `2026-12-22 01:11:06`).
3. **Tipo de clave `GEMINI_API_KEY` y plan de créditos**: Por confirmar si la clave actual corresponde a Google AI Studio o Vertex AI Express, por qué se agotaron los créditos prepago el `2026-09-01` y cuándo se recargará la cuenta para reactivar producción.
4. **Configuración de cuenta y dominio en Cloudflare R2**: Por confirmar si ya existe cuenta de Cloudflare, nombre del bucket deseado y si el feed público `podcast.xml` se expondrá mediante dominio propio (ej. `rss.lacampanafinal.com`, recomendado para estabilidad a largo plazo en Spotify/Apple) o subdominio `r2.dev`.
5. **Transición de alojamiento en Spotify for Creators (`033tiuba61MJ6aDkFqpKaS`)**: Por confirmar si el show está alojado nativamente en Spotify/Anchor y coordinar la redirección/conexión única al RSS externo en Cloudflare R2 (y alta en Apple Podcasts) preservando suscriptores e historial de episodios.
6. **Credenciales y destinatarios de Gmail**: Por confirmar la cuenta remitente (`GMAIL_USER`), la lista de destinatarios (`GMAIL_TO`) para correos de episodio y alertas de fallo, y si se utilizará **App Password vía SMTP** (recomendado por simplicidad) o **OAuth de Gmail API**.
7. **Confirmación de rotación de secretos y estado de Notion**: Por confirmar que se rotaron `GEMINI_API_KEY`, el token de integración de Notion y las sesiones/cookies de Spotify, y confirmar si las 3 bases de datos creadas por `create_notion_via_api.py` (`2026-06-29`) siguen en uso o si la integración de Notion puede revocarse definitivamente.
8. **Horario exacto y zona horaria de los crons en GitHub Actions**: Por confirmar la hora exacta deseada (y zona horaria de referencia) para el episodio L–V (posterior a la salida diaria de *The Rundown*) y para el resumen sabatino `--weekly`, contemplando que GitHub Actions programa en UTC.

---

## 6. Instrucciones para Claude Code

### 6.1 Entorno local verificado (Windows)

- **Sistema operativo / Shell**: Windows con PowerShell (`ExecutionPolicy` en `Undefined` en todos los ámbitos). Si se ejecuta algún `.ps1`, usar `powershell -NoProfile -ExecutionPolicy Bypass -File ...`. Si alguna vez se invoca Node/npm, usar `npm.cmd`.
- **Herramientas verificadas en PATH**:
  - Python `3.13.0` (`C:\Users\diego\AppData\Local\Programs\Python\Python313\python.exe`, `pip 24.2`)
  - `ffmpeg 8.1.1` y `ffprobe 8.1.1`
  - `git 2.56.1.windows.2`
  - `pytest 9.1.1` (instalado globalmente; crear `.venv` local en el repo para aislar del Python global con 140+ paquetes).
- **Codificación obligatoria en Windows**: Ejecutar siempre Python con `$env:PYTHONUTF8="1"` o `python -X utf8 ...` para evitar `UnicodeEncodeError` y mojibake en consola/logs.

### 6.2 Comandos exactos de instalación, ejecución y pruebas

```powershell
# 1. Ubicarse en el repositorio canónico
Set-Location C:\Users\diego\.gemini\antigravity\scratch\podcast-generator-la-campana-final

# 2. Crear y preparar entorno virtual aislado (desde PR-01 en adelante)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
# Alternativa si se usa requirements.txt:
# .\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. Ejecutar linting y pruebas automatizadas (100 % offline / mockeadas)
$env:PYTHONUTF8="1"
.\.venv\Scripts\python.exe -X utf8 -m ruff check .
.\.venv\Scripts\python.exe -X utf8 -m ruff format --check .
.\.venv\Scripts\python.exe -X utf8 -m pytest -v

# 4. Ejecutar simulaciones locales seguras (cero llamadas pagas, cero publicación, cero correos)
.\.venv\Scripts\python.exe -X utf8 run_pipeline.py --mock --dry-run
.\.venv\Scripts\python.exe -X utf8 run_pipeline.py --weekly --mock --dry-run
```

> **ADVERTENCIA CRÍTICA DE SEGURIDAD PARA CLAUDE CODE**:
> - **NUNCA** ejecutar ninguno de los 26 archivos legados `scratch/podcast_generator/test_*.py` ni `scratch/test_gemini.py`: son sondas manuales sin `assert` que llaman a APIs pagas, abren Chrome/CDP o ejecutan `taskkill /F /IM chrome.exe`.
> - **NUNCA** ejecutar `taskkill /F /IM chrome.exe`, lanzar Chrome con `--remote-allow-origins=*`, ni leer/copiar `%LOCALAPPDATA%\Google\Chrome\User Data` o `junction_user_data`.
> - **NUNCA** llamar a APIs pagas de Gemini, subir archivos a R2 ni enviar correos reales durante el desarrollo o pruebas automatizadas.
> - **NUNCA** copiar valores de `.env`, `notion_token.txt` ni `spotify_cookies.json` en código, commits, logs o PRs.

### 6.3 Convenciones del repositorio

1. **Mejora incremental**: Evolucionar los 6 módulos existentes (`fetch_rundown.py`, `generate_debate.py`, `generate_podcast_gemini.py`, `generate_feed.py`, `run_pipeline.py`, `monitor_pipeline.py`) en lugar de reescribir desde cero; solo crear módulos nuevos para capacidades inexistentes (`config.py`, `logging_utils.py`, `tts_edge_fallback.py`, `storage_r2.py`, `notifier_gmail.py`).
2. **Ramas y PRs chicos**: Una rama por PR siguiendo los nombres definidos (`chore/...`, `feat/...`, `fix/...`, `test/...`, `ci/...`), siempre partiendo de `main` actualizado y pasando `ruff` + `pytest` antes de abrir el PR.
3. **Cero secretos y cero rutas absolutas**: Toda configuración entra por `config.py` / variables de entorno (`.env` gitignored, `.env.example` actualizado); toda ruta de archivos usa `pathlib.Path` relativa al proyecto.
4. **UTF-8 en todo**: Abrir todos los archivos de texto con `encoding="utf-8"`, usar `logging` en vez de `print` dispersos y configurar `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`.
5. **Fallos explícitos**: Prohibidos los `except:` desnudos, los `except Exception: pass` silenciosos y el retorno `True` cuando faltan datos o fallan turnos TTS. Todas las llamadas de red y `subprocess.run()` deben declarar `timeout=`.
6. **No modificar la carpeta legada**: Tratar `scratch/podcast_generator/` como **solo lectura** durante toda la migración; solo se retirará manualmente tras completar Fase 3 y validar producción en GitHub Actions.

### 6.4 Punto de inicio y orden exacto de ejecución

Comenzar estrictamente por **`PR-01`** (`chore/repo-scaffolding-security`) una vez revisado el plan y confirmadas las preguntas bloqueantes de la Sección 5 (en especial la visibilidad del repo y la rotación de secretos de Fase 0). Seguir el grafo de dependencias en orden:

```text
Fase 0 (Contención y base):   PR-01 -> PR-02
Fase 1 (Reparar core):        PR-02 -> PR-03 -> PR-04 -> PR-05 -> PR-06 -> PR-07
Fase 2 (Publicación/alertas): PR-07 -> PR-08 -> PR-09 -> PR-10
Fase 3 (Cloud y retiro):      PR-10 -> PR-11 -> PR-12
```
