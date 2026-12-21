<div align="center">

<img src="assets/logo.png" alt="" width="104">

# Agent Project Launcher

**Abre tu agente de programación en la carpeta correcta.**

Explora tus proyectos, consulta su stack y rama de Git, e inicia una sesión desde la terminal.

[![Última versión estable](https://img.shields.io/github/v/release/SeBytev3/agent-project-launcher?color=3dc6b8)](https://github.com/SeBytev3/agent-project-launcher/releases/latest)
[![Pruebas en main](https://github.com/SeBytev3/agent-project-launcher/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/SeBytev3/agent-project-launcher/actions/workflows/ci.yml?query=branch%3Amain+event%3Apush)

![Python 3.9 o posterior](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Windows, macOS y Linux](https://img.shields.io/badge/Platforms-Windows%20%7C%20macOS%20%7C%20Linux-24292f)
![Cero dependencias Python de terceros](https://img.shields.io/badge/Runtime_dependencies-0-2ea44f)
[![Licencia MIT](https://img.shields.io/badge/License-MIT-3dc6b8)](LICENSE)

[**Descargar ZIP**](https://github.com/SeBytev3/agent-project-launcher/releases/latest) · [Instalación](#instalación) · [Instalar con un agente](#instalar-con-un-agente) · [Agentes](#agentes-compatibles) · [Atajos](#atajos-de-teclado) · [English](docs/README.en.md)

<img src="docs/assets/terminal-preview.png" alt="Vista de la terminal con los proyectos agrupados en columnas de nombre, stack y rama, y el panel de detalles a la derecha">

</div>

## Qué incluye

- **Lista por columnas.** Cada proyecto muestra su nombre, stack y rama de Git alineados en columnas. En la vista **All** los proyectos se agrupan bajo un encabezado por carpeta, cada grupo con su color. Los favoritos (★) aparecen primero dentro de su grupo.
- **Panel de detalles.** Desde 96 columnas, la lista ocupa el ancho que necesitan sus columnas y el panel usa el resto: grupo, stack, rama, ruta, hosts virtuales y las acciones disponibles. Las acciones que el agente actual no admite aparecen atenuadas.
- **Proyectos o carpetas de proyectos.** Añade una carpeta suelta o una carpeta contenedora para cargar todos los proyectos de sus subcarpetas. El lanzador sugiere la opción según lo que encuentre dentro.
- **Búsqueda rápida.** Busca por nombre, ruta, grupo, stack o rama. Puedes escribir varias palabras (`api python`) y no importan las tildes.
- **Varios agentes.** Claude Code, Codex CLI, Antigravity CLI y comandos personalizados.
- **Avisos de versión.** El lanzador te avisa cuando hay una versión nueva y la instala con **U**, verificando antes su suma SHA-256.
- **Sin dependencias.** Solo usa la biblioteca estándar de Python. Los datos se guardan en tu equipo y no hay telemetría.

## Instalación

Necesitas **Python 3.9+**, una terminal compatible con ANSI y al menos un agente instalado y autenticado por separado. En Windows se recomienda Windows Terminal. Git permite clonar el repositorio y consultar ramas. VS Code y Tk son opcionales.

Descarga y descomprime el ZIP de la [última versión estable](https://github.com/SeBytev3/agent-project-launcher/releases/latest). El archivo `SHA256SUMS.txt` de la publicación permite verificar la descarga. También puedes clonar el repositorio.

```bash
git clone https://github.com/SeBytev3/agent-project-launcher.git
cd agent-project-launcher
```

Ejecuta el instalador desde la carpeta del proyecto.

**Windows**

```powershell
py -3 install.py
```

**macOS y Linux**

```bash
python3 install.py
```

1. Pulsa **A** para escribir una ruta o **G** para abrir el selector gráfico si Tk está disponible.
2. Elige **Container** para cargar como proyectos todas las subcarpetas directas o **Project** para añadir una carpeta concreta. El instalador sugiere la opción adecuada. Pulsa **X** para retirar una ruta o **Enter** para confirmar.
3. Selecciona un agente y abre el acceso directo en Windows o macOS. En macOS y Linux también puedes ejecutar `~/.local/bin/agent-project-launcher`.

El instalador empieza con una lista vacía en una instalación nueva y funciona con permisos de usuario. Puedes [añadir más carpetas](#añadir-carpetas-después-de-instalar) cuando quieras.

<details>
<summary>Instalación por línea de comandos</summary>

Puedes repetir `--root` y `--project` para añadir varias rutas. Sustituye las rutas de ejemplo por las tuyas.

```bash
python3 install.py --root "$HOME/workspace" --project "$HOME/one-project" --agent claude
```

```powershell
py -3 install.py --root "$HOME\workspace" --project "$HOME\one-project" --agent codex
```

Si usas Laragon, añade `--laragon "ruta de instalación"`.

</details>

## Instalar con un agente

Abre Claude Code, Codex CLI u otro asistente de programación y pega este prompt. También está disponible [en inglés](INSTALL_PROMPT.md).

```text
Ayúdame a instalar Agent Project Launcher desde el repositorio público
https://github.com/SeBytev3/agent-project-launcher o desde la copia local de ese
repositorio si ya está en el directorio actual.

1. Detecta mi sistema operativo y comprueba que tengo Python 3.9 o posterior y Git.
2. Revisa README.md, install.py y launcher.py antes de ejecutar el instalador.
3. Muéstrame los comandos exactos y el destino de instalación. Espera mi
   aprobación antes de escribir archivos. No cambies la configuración global,
   mis proyectos, los permisos del agente ni mis credenciales.
4. Abre el instalador en modo interactivo, sin argumentos, para que yo elija
   las carpetas y el agente en su guía. No me pidas esas rutas en el chat.
   Si no puedes abrir una terminal interactiva, dame el comando para ejecutarlo.
5. Ejecuta las pruebas unitarias y, tras la instalación, verifica el
   descubrimiento con --list en el lanzador instalado. No publiques los
   resultados de --list ni rutas privadas. Indícame cómo abrir el lanzador
   y qué requisitos faltan, si los hay.
```

## Añadir carpetas después de instalar

Pulsa **N** en el lanzador y selecciona una carpeta con el selector gráfico o escribe su ruta. Después elige cómo añadirla:

| Opción | Qué hace | Ejemplo |
| --- | --- | --- |
| **Container** | Añade como proyecto cada subcarpeta directa. | `~/code/clientes` con `alpha/`, `beta/` y `gamma/` dentro |
| **Project** | Añade la carpeta como un único proyecto. | `~/code/mi-api` |

El lanzador propone **Container** cuando la carpeta no es un proyecto pero sus subcarpetas sí, por ejemplo porque tienen un repositorio Git, `package.json`, `pyproject.toml` u otro marcador conocido. Pulsa **Enter** para aceptar la sugerencia, o escribe `1` para **Container** o `2` para **Project**. Después indica la etiqueta del grupo.

La carpeta se guarda en `config.json` y se mantiene entre sesiones. Si es un contenedor, los proyectos que añadas después dentro de ella aparecerán al pulsar **R**. Para retirar una carpeta, pulsa **G** y borra su entrada en `roots`, o vuelve a ejecutar el [instalador interactivo](#instalación), que ofrece las mismas dos opciones.

## Agentes compatibles

| Agente | Comando | Nueva sesión | Continuar | Elegir sesión | Planificar |
| --- | --- | :---: | :---: | :---: | :---: |
| Claude Code | `claude` | ✓ | ✓ | ✓ | ✓ |
| Codex CLI | `codex` | ✓ | ✓ | ✓ | — |
| Antigravity CLI | `agy` | ✓ | ✓ | — | ✓ |
| Personalizado | Configurable | ✓ | Opcional | Opcional | Opcional |

Pulsa **A** para alternar entre los agentes disponibles en `PATH`. El lanzador guarda tu selección y muestra un aviso cuando una acción no está disponible.

<details>
<summary>Configurar un comando personalizado</summary>

Pulsa **G** para abrir la configuración en VS Code. Añade un perfil a `customAgents` y pulsa **R** para recargar.

```json
{
  "customAgents": [
    {
      "id": "my-agent",
      "name": "Mi agente",
      "command": "my-agent",
      "new": [],
      "continue": ["resume", "--last"]
    }
  ]
}
```

El comando se ejecuta desde el proyecto seleccionado. Define los argumentos como listas y usa un identificador distinto de los perfiles integrados. Para usar una aplicación de escritorio, su comando debe aceptar explícitamente la carpeta del proyecto.

</details>

## Atajos de teclado

| Tecla | Acción | Tecla | Acción |
| --- | --- | --- | --- |
| ↑ / ↓ | Navegar | Enter | Iniciar sesión |
| / | Buscar | A | Cambiar de agente |
| Tab | Alternar todos, favoritos y recientes | C | Continuar sesión |
| F | Marcar como favorito | S | Elegir una sesión anterior |
| P | Planificar | V | Abrir VS Code |
| E | Abrir el explorador de archivos | T | Abrir una terminal |
| O | Abrir la URL configurada | N | Añadir un proyecto o una carpeta de proyectos |
| R | Recargar la lista | G | Editar la configuración |
| L | Abrir Laragon | U | Buscar e instalar una actualización |
| RePág / AvPág | Saltar una página | Inicio / Fin | Ir al primero o al último |
| Esc | Limpiar la búsqueda o salir | | |

La búsqueda incluye el nombre, la ruta, el grupo, el stack y la rama. Mientras escribes puedes moverte con las flechas, y **Enter** cierra la búsqueda conservando el filtro. El panel de detalles aparece a partir de 96 columnas y la interfaz se redibuja sola al cambiar el tamaño de la ventana. Se recomienda una ventana de unos 120 × 30.

## Configuración y privacidad

El lanzador guarda la configuración, los favoritos y el historial localmente en `~/.agent-project-launcher/`. La [configuración de ejemplo](config.example.json) incluye los campos disponibles y una lista de proyectos vacía.

La interfaz pinta su propio fondo oscuro para que se vea igual en cualquier terminal. Si prefieres el fondo y la transparencia de tu tema, añade `"useTerminalBackground": true` a `config.json`. Con la variable de entorno [`NO_COLOR`](https://no-color.org/) definida, el lanzador no usa colores.

Para integrar Apache o Nginx, añade el motor y el directorio de configuración en `vhostDirs`. El lanzador reconoce directivas habituales y pide confirmación antes de abrir URL con un dominio distinto de `.test`.

- **Actualizar** · Consulta [Actualizaciones](#actualizaciones).
- **Desinstalar** · Cierra el lanzador, retira el acceso directo y el comando auxiliar si existen, y borra el directorio de datos después de respaldar las preferencias que quieras conservar.

## Actualizaciones

**Cómo saber que hay una versión nueva**

- **En el lanzador.** Al abrirse, el lanzador consulta en segundo plano la última versión estable publicada en GitHub Releases. Si hay una más reciente, la cabecera muestra `Update vX.Y.Z · U`. La consulta se hace como máximo una vez al día, no retrasa la interfaz y, si no hay conexión, se ignora.
- **En GitHub.** En el repositorio, pulsa **Watch → Custom → Releases** para recibir un aviso con cada publicación. También puedes suscribirte al feed [`releases.atom`](https://github.com/SeBytev3/agent-project-launcher/releases.atom) desde un lector RSS.
- **En la terminal.** `agent-project-launcher --check-update` indica si tienes la última versión. En Windows, usa el comando manual que mostró el instalador seguido de `--check-update`.

**Cómo actualizar**

Pulsa **U** en el lanzador. Verás la versión nueva y el enlace a sus notas, y se te pedirá confirmación. El lanzador descarga el ZIP de la publicación, comprueba que su SHA-256 coincide con el `SHA256SUMS.txt` publicado y ejecuta el instalador nuevo con `--update`. Ese modo conserva tus carpetas, favoritos, historial y ajustes, guarda un respaldo con fecha y actualiza el acceso directo. Después vuelve a abrir el lanzador.

También puedes actualizar a mano: descarga el ZIP de la [última versión](https://github.com/SeBytev3/agent-project-launcher/releases/latest) y ejecuta `python3 install.py --update` (`py -3 install.py --update` en Windows). Sin `--update`, el instalador abre la guía interactiva con tus carpetas cargadas y permite importar una configuración anterior de Claude Projects.

> La versión 1.0.2 y las anteriores no incluyen el actualizador, así que es necesario actualizar a mano una vez.

La comprobación solo envía una petición anónima a la API pública de GitHub y guarda la respuesta en `~/.agent-project-launcher/update.json`. Para desactivarla, añade `"checkForUpdates": false` a `config.json`. Con **U** podrás seguir comprobando manualmente.

## Solución de problemas

| Problema | Qué comprobar |
| --- | --- |
| El agente no aparece | Ejecuta su comando en tu terminal habitual, comprueba `PATH` y pulsa **R**. |
| No aparecen proyectos | Revisa las rutas y el modo **Container** o **Project** de cada una. |
| El selector gráfico no se abre | Pulsa **A** y escribe la ruta. |
| La interfaz se ve estrecha o deformada | Amplía la terminal y usa una fuente compatible con Unicode. |
| Los colores no se ven bien | Usa una terminal con color de 24 bits, como Windows Terminal, iTerm2 o la mayoría de terminales de Linux. Prueba `"useTerminalBackground": true` o define `NO_COLOR`. |
| Un contenedor no muestra un proyecto | Solo se exploran las subcarpetas directas. Las carpetas ocultas y las de `excludedFolders` se omiten. Pulsa **R** tras crear una carpeta. |
| Falta la URL de un proyecto | Comprueba el directorio de hosts virtuales y la configuración del servidor. |
| El acceso directo no encuentra los agentes | Ejecuta el lanzador desde la terminal donde tengas configurado `PATH`. |

## Desarrollo y publicaciones

```bash
python -m unittest -v
python -m compileall -q launcher.py install.py
python launcher.py --version
```

Las pruebas cubren el descubrimiento, la búsqueda, los contenedores y el renderizado de la interfaz en varios tamaños de terminal. GitHub Actions prueba Python 3.9 y 3.13 en Windows, macOS y Linux. Un tag anotado `vX.Y.Z` activa la matriz completa y, si pasa, publica el ZIP, su suma SHA-256 y las notas del changelog. Las sesiones con agentes reales y los accesos directos de escritorio requieren comprobaciones manuales por plataforma.

[Contribuir](CONTRIBUTING.md) · [Checklist de publicación](docs/RELEASE-CHECKLIST.md) · [Historial de cambios](CHANGELOG.md) · [Seguridad](SECURITY.md) · [Licencia MIT](LICENSE)
