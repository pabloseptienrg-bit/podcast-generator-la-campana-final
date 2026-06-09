# La Campana Final — Comparador de Generación de Voz (Gemini vs. Edge-TTS)

Este proyecto es una demostración de automatización que extrae la transcripción del podcast financiero *"The Rundown"*, redacta un guion de debate en español usando la API de Gemini y genera el audio final del podcast comparando dos tecnologías de síntesis de voz (TTS): **Gemini Multimodal** y **Microsoft Edge-TTS**.

---

## 🎙️ ¿Qué hace este proyecto?

1. **Scraping automático**: Navega a Spotify, extrae la transcripción del episodio más reciente del podcast *"The Rundown"*.
2. **Redacción de Guion**: Llama a Gemini para generar un diálogo dinámico en español entre dos presentadores ficticios: **David** (dinámico y optimista) y **Julio** (analítico y escéptico).
3. **Síntesis de Audio**: Genera el episodio final utilizando dos métodos distintos para comparar su calidad, entonación y costos.
4. **Panel de Comparación**: Expone una interfaz web interactiva (`differences.html`) montada en un servidor local para escuchar y comparar ambas tecnologías.

---

## 🔊 Comparación de Tecnologías de Voz

### 1. Gemini 2.5 Multimodal TTS (Vía Nube)
* **Voces Usadas**: *"Charon"* (David) y *"Fenrir"* (Julio).
* **Entonación**: Extremadamente humana. Respeta pausas naturales, modula la entonación basándose en el contexto emocional de la conversación (alegría, duda, sorpresa).
* **Velocidad**: Moderada (requiere múltiples llamadas API para un diálogo turnado).
* **Costos**:
  - **Costo de API**: Se cobra por tokens de salida de audio (aproximadamente **$0.30 USD por cada 1 millón de caracteres** generados en Gemini 2.5 Flash). Para un podcast diario de 5 minutos, el costo aproximado es de **$0.05 a $0.15 USD por episodio**.

### 2. Microsoft Edge-TTS (Local)
* **Voces Usadas**: *"Jorge"* (México - David) y *"Gonzalo"* (Colombia - Julio).
* **Entonación**: Fluida pero más lineal. Mantiene una pronunciación limpia y acentos regionales excelentes, pero carece de la modulación emocional profunda de Gemini.
* **Velocidad**: Ultra rápida (generación local casi instantánea).
* **Costos**:
  - **100% Gratis**: No consume créditos de API y funciona de manera ilimitada incluso sin conexión a internet.

---

## 💡 ¿Para qué sirve esta comparativa?

Entender las diferencias entre estos dos enfoques ayuda a tomar decisiones de arquitectura al construir aplicaciones de voz:
* **Casos de Alta Calidad (Gemini)**: Ideal para audiolibros, podcasts producidos, narración de historias o asistentes virtuales donde la empatía y la modulación humana sean críticas.
* **Casos de Eficiencia (Edge-TTS)**: Perfecto para lectores de noticias rápidos, notificaciones del sistema, herramientas de accesibilidad en tiempo real o proyectos con presupuesto cero.

---

## 🚀 Cómo reproducirlo localmente

1. Abre tu terminal en la carpeta del proyecto.
2. Inicia el servidor HTTP local:
   ```bash
   python -m http.server 8000
   ```
3. Abre tu navegador y ve a:
   [http://localhost:8000/differences.html](http://localhost:8000/differences.html)
