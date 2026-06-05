# 💹 FinScope — Análisis de Acciones con IA

App de análisis bursátil construida con Streamlit. Ingresás tickers, consulta Yahoo Finance y genera análisis en lenguaje simple usando IA.

## ¿Qué hace?

- Muestra precio, métricas fundamentales y estadísticas del período
- Genera gráficos de precio, volumen, medias móviles y retornos
- Proyecta ganancias a 30, 90 y 365 días en 3 escenarios
- Explica cada acción en lenguaje simple usando Llama 3.3 (Groq)

## Requisitos

- Python 3.9 o superior
- Una API Key de Groq (gratis)

## Instalación

1. Cloná el repositorio:
   ```bash
   git clone https://github.com/tu-usuario/finscope.git
   cd finscope
   ```

2. Instalá las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

3. Obtené tu API Key de Groq gratis:
   - Entrá a https://console.groq.com
   - Creá una cuenta
   - Hacé click en **API Keys** → **Create API Key**
   - Copiá la key (empieza con `gsk_...`)

4. Configurá la key:
   ```bash
   cp .env.example .env
   ```
   Abrí el archivo `.env` y reemplazá `your_groq_api_key_here` con tu key.

5. Corré la app:
   ```bash
   python -m streamlit run app.py
   ```

La app queda disponible en `http://localhost:8501`.

## Uso

1. Ingresá uno o más tickers separados por coma (ej: `AAPL, MSFT, TSLA`)
2. Elegí el período histórico
3. Presioná **Analizar**
4. Para ver la proyección de ganancias, presioná **📈 Ver proyección de ganancias**
5. Para el análisis en lenguaje simple, presioná **✨ Explicame estas acciones**

## Stack

| Componente | Tecnología |
|---|---|
| UI | Streamlit |
| Datos de mercado | Yahoo Finance (yfinance) |
| Gráficos | Matplotlib |
| IA | Groq — Llama 3.3 70B |

## Disclaimer

Las proyecciones mostradas son estimaciones estadísticas basadas en comportamiento histórico. No constituyen asesoramiento financiero. El rendimiento pasado no garantiza resultados futuros.
