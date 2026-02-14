# Leads Finder Telegram Bot 🔍

Bot de Telegram inteligente para la búsqueda y generación de reportes de leads empresariales, potenciado por IA de Google Gemini y búsqueda en Google Maps vía SerpApi.

## 📋 Descripción

Este proyecto implementa un bot de Telegram que permite a los usuarios buscar negocios locales (leads) mediante lenguaje natural. El bot utiliza IA para interpretar las solicitudes, busca información en Google Maps, extrae datos de contacto (incluidos correos electrónicos mediante web scraping), y genera reportes en formato CSV.

### Características Principales

- **Búsqueda Inteligente con IA**: Utiliza Google Gemini para interpretar consultas en lenguaje natural y extraer parámetros de búsqueda (tipo de negocio + ubicación)
- **Integración con Google Maps**: Búsqueda de negocios mediante SerpApi (Google Maps API)
- **Extracción Automática de Emails**: Web scraping de sitios web para obtener correos de contacto
- **Generación de Reportes**: Creación automática de archivos CSV con información detallada de leads
- **Contexto Conversacional**: Almacenamiento de historial de conversaciones en Supabase para mantener contexto
- **Chat Conversacional**: Respuestas inteligentes para consultas que no son búsquedas de leads

## 🏗️ Arquitectura

El proyecto sigue una **arquitectura modular** (Modular Monolith) organizada por features/dominios:

```
src/
├── config.py           # Configuración centralizada (Pydantic Settings)
├── main.py            # Punto de entrada principal
└── features/          # Features organizadas por dominio
    ├── ai/           # Integración con Gemini AI
    ├── chat/         # Bot de Telegram y handlers
    ├── context/      # Gestión de contexto (Supabase)
    └── leads/        # Búsqueda y procesamiento de leads
```

### Patrón de Diseño

- **Domain-Driven Design (DDD)**: Cada feature es un dominio independiente
- **Dependency Injection**: Servicios singleton exportados desde cada módulo
- **Async/Await**: Operaciones I/O asíncronas para mejor rendimiento
- **ThreadPool Executor**: Ejecución de operaciones bloqueantes en threads separados

## 🔧 Stack Tecnológico

### Core
- **Python 3.x**
- **python-telegram-bot**: Framework para bots de Telegram
- **Pydantic & Pydantic Settings**: Validación de datos y configuración

### Integraciones
- **Google Gemini AI** (`google-generativeai`): Procesamiento de lenguaje natural
- **SerpApi** (`google-search-results`): Búsqueda en Google Maps
- **Supabase** (`supabase-py`): Base de datos y almacenamiento de contexto
- **BeautifulSoup4**: Web scraping para extracción de emails

### Utilidades
- **Requests**: HTTP client para scraping
- **CSV**: Generación de reportes
- **APScheduler**: (Disponible para tareas programadas)
- **SQLAlchemy**: (Disponible para ORM alternativo)

## 📁 Estructura del Proyecto

```
leads_finder_telegram_bot/
│
├── src/                              # Código fuente principal
│   ├── config.py                     # Configuración con Pydantic Settings
│   ├── main.py                       # Entry point y configuración de logging
│   │
│   └── features/                     # Features por dominio
│       ├── ai/                       # Feature: Integración con IA
│       │   └── gemini_service.py     # Servicio de Gemini AI
│       │
│       ├── chat/                     # Feature: Bot de Telegram
│       │   ├── bot.py                # Configuración del bot
│       │   └── handlers.py           # Handlers de comandos y mensajes
│       │
│       ├── context/                  # Feature: Gestión de contexto
│       │   └── supabase_service.py   # Cliente de Supabase
│       │
│       └── leads/                    # Feature: Búsqueda de leads
│           ├── serpapi_service.py    # Cliente de SerpApi
│           ├── email_extractor.py    # Extracción de emails por scraping
│           └── sheets_service.py     # Generación de reportes CSV
│
├── tests/                            # Tests automatizados
├── leads_data/                       # Directorio de reportes generados
├── run.py                            # Script de ejecución
├── requirements.txt                  # Dependencias del proyecto
├── .env                              # Variables de entorno (NO en repo)
└── .env.example                      # Plantilla de variables de entorno
```

## 🚀 Instalación y Configuración

### 1. Requisitos Previos
- Python 3.8+
- Cuenta de Telegram con un bot creado ([BotFather](https://t.me/botfather))
- API Keys de:
  - [Google AI Studio](https://aistudio.google.com/) (Gemini)
  - [SerpApi](https://serpapi.com/)
  - [Supabase](https://supabase.com/)

### 2. Instalación

```bash
# Clonar el repositorio
git clone <repo-url>
cd leads_finder_telegram_bot

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Configuración de Variables de Entorno

Copia `.env.example` a `.env` y completa los valores:

```bash
cp .env.example .env
```

Edita `.env` con tus credenciales reales:

```env
TELEGRAM_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
GEMINI_API_KEY=AIzaSyA...
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SERPAPI_KEY=abc123...
MODEL_NAME=gemini-1.5-flash
```

### 4. Configuración de Supabase

**Crear tabla de mensajes**:
```sql
CREATE TABLE messages (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Índices para mejor rendimiento
CREATE INDEX idx_messages_user_id ON messages(user_id);
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);
```

### 5. Ejecución

```bash
python run.py
```

El bot comenzará a hacer polling y estará listo para recibir mensajes.

## 📝 Uso del Bot

### Comandos Disponibles

- `/start` - Iniciar el bot y ver mensaje de bienvenida
- `/help` - Obtener ayuda sobre cómo usar el bot

### Ejemplos de Uso

**Búsqueda de Leads**:
```
Usuario: Dentistas en Madrid
Bot: 🔍 Buscando 'dentistas' en 'Madrid'... Dame un momento.
Bot: ✅ Encontré 20 resultados. Generando reporte...
Bot: [Envía archivo CSV]
```

**Búsquedas Variadas**:
- "Pizzerías en Buenos Aires"
- "Gimnasios en Medellín"
- "Peluquerías en Barcelona"
- "Talleres mecánicos en Santiago"

**Chat Conversacional**:
```
Usuario: ¿Cómo funciona el bot?
Bot: [Respuesta generada por Gemini con contexto]
```

## 🔑 Variables de Entorno

| Variable | Descripción | Requerida | Default |
|----------|-------------|-----------|---------|
| `TELEGRAM_TOKEN` | Token del bot de Telegram obtenido de @BotFather | ✅ | - |
| `GEMINI_API_KEY` | API Key de Google AI Studio | ✅ | - |
| `SUPABASE_URL` | URL del proyecto Supabase | ✅ | - |
| `SUPABASE_KEY` | Anon Key de Supabase | ✅ | - |
| `SERPAPI_KEY` | API Key de SerpApi | ✅ | - |
| `MODEL_NAME` | Modelo de Gemini a utilizar | ❌ | `gemini-1.5-flash` |

## 🧪 Testing

El proyecto incluye tests con pytest:

```bash
# Ejecutar todos los tests
pytest

# Ejecutar con cobertura
pytest --cov=src

# Ejecutar tests específicos
pytest tests/test_gemini_service.py
```

## 📊 Features Detallados

### 1. AI Feature (`src/features/ai/`)

**GeminiService**:
- Generación de respuestas conversacionales con contexto
- Extracción de parámetros de búsqueda (query + location) desde lenguaje natural
- Manejo robusto de errores con fallbacks

### 2. Chat Feature (`src/features/chat/`)

**Handlers**:
- Procesamiento de comandos `/start` y `/help`
- Orquestación del flujo principal de mensajes
- Ejecución asíncrona de operaciones bloqueantes

### 3. Context Feature (`src/features/context/`)

**SupabaseService**:
- Almacenamiento de historial conversacional
- Recuperación de contexto para IA
- Gestión de errores y logging

### 4. Leads Feature (`src/features/leads/`)

**SerpApiService**:
- Búsqueda en Google Maps con paginación
- Extracción de datos estructurados de negocios
- Soporte para hasta 20 resultados por búsqueda

**EmailExtractor**:
- Web scraping inteligente de sitios web
- Búsqueda en links `mailto:` y texto visible
- Filtrado de emails falsos

**CSVReportService**:
- Generación de reportes CSV con encoding UTF-8
- Timestamps automáticos
- Almacenamiento organizado en `leads_data/`

## 🚧 Limitaciones Conocidas

1. **Rate Limits**: SerpApi y Gemini AI tienen límites según el plan
2. **Web Scraping**: Algunos sitios pueden bloquear el scraping (timeout 3s)
3. **Extracción de Emails**: No todos los sitios tienen emails visibles o accesibles

## 🔮 Mejoras Futuras

- [ ] Caché de búsquedas recientes
- [ ] Soporte para múltiples idiomas
- [ ] Integración con CRM
- [ ] Exportación a Google Sheets nativa
- [ ] Dashboard web para visualización
- [ ] Búsquedas programadas
- [ ] Validación de emails con servicios externos

## 📄 Licencia

[Especificar licencia del proyecto]

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Para preguntas o problemas, por favor abre un issue en el repositorio.
