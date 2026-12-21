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

<img src="docs/assets/terminal-preview.png" alt="Vista de la terminal con la lista de proyectos, sus ramas de Git y el panel de detalles">

</div>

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
2. Elige **Container** para detectar los proyectos de las carpetas hijas directas o **Project** para añadir una carpeta concreta. Pulsa **X** para retirar una ruta o **Enter** para confirmar.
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

- **Un proyecto externo.** Pulsa **N** en el lanzador y selecciona la carpeta. Para conservarla entre sesiones, pulsa **F** sobre el proyecto recién añadido. Aparecerá en Favoritos.
- **Una carpeta permanente, como proyecto o contenedor.** Vuelve a ejecutar el [instalador interactivo](#instalación). La guía carga las carpetas guardadas. Pulsa **A** o **G**, añade la nueva ruta, elige **Project** o **Container** y confirma con **Enter**. Si el lanzador sigue abierto, pulsa **R** para recargar la lista.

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
| O | Abrir la URL configurada | N | Añadir una carpeta externa |
| R | Actualizar la lista | G | Editar la configuración |
| L | Abrir Laragon | Esc | Limpiar la búsqueda o salir |

La búsqueda incluye el nombre, la ruta, el grupo y el stack. El panel de detalles aparece a partir de 96 columnas.

## Configuración y privacidad

El lanzador guarda la configuración, los favoritos y el historial localmente en `~/.agent-project-launcher/`. La [configuración de ejemplo](config.example.json) incluye los campos disponibles y una lista de proyectos vacía.

Para integrar Apache o Nginx, añade el motor y el directorio de configuración en `vhostDirs`. El lanzador reconoce directivas habituales y pide confirmación antes de abrir URL con un dominio distinto de `.test`.

- **Actualizar** · Ejecuta el instalador de la nueva versión. Mantiene tus carpetas si conservas la selección y crea un respaldo con fecha. También permite importar una configuración anterior de Claude Projects con tu confirmación.
- **Desinstalar** · Cierra el lanzador, retira el acceso directo y el comando auxiliar si existen, y borra el directorio de datos después de respaldar las preferencias que quieras conservar.

## Solución de problemas

| Problema | Qué comprobar |
| --- | --- |
| El agente no aparece | Ejecuta su comando en tu terminal habitual, comprueba `PATH` y pulsa **R**. |
| No aparecen proyectos | Revisa las rutas y el modo **Container** o **Project** de cada una. |
| El selector gráfico no se abre | Pulsa **A** y escribe la ruta. |
| La interfaz se ve estrecha o deformada | Amplía la terminal y usa una fuente compatible con Unicode. |
| Falta la URL de un proyecto | Comprueba el directorio de hosts virtuales y la configuración del servidor. |
| El acceso directo no encuentra los agentes | Ejecuta el lanzador desde la terminal donde tengas configurado `PATH`. |

## Desarrollo y publicaciones

```bash
python -m unittest -v
python -m compileall -q launcher.py install.py
```

GitHub Actions prueba Python 3.9 y 3.13 en Windows, macOS y Linux. Un tag anotado `vX.Y.Z` activa la matriz completa y, si pasa, publica el ZIP, su suma SHA-256 y las notas del changelog. Las sesiones con agentes reales y los accesos directos de escritorio requieren comprobaciones manuales por plataforma.

[Contribuir](CONTRIBUTING.md) · [Checklist de publicación](docs/RELEASE-CHECKLIST.md) · [Historial de cambios](CHANGELOG.md) · [Seguridad](SECURITY.md) · [Licencia MIT](LICENSE)
