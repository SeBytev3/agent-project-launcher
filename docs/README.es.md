# Agent Project Launcher

<img src="../assets/logo.png" alt="Icono de Agent Project Launcher" width="96">

**Tus proyectos. Tu agente. Una sola terminal.**

Un lanzador multiplataforma para trabajar con agentes de programación desde la carpeta correcta. No incluye rutas personales predeterminadas, no instala agentes ni modifica tus proyectos.

[English README](../README.md) · [Prompt de instalación](../INSTALL_PROMPT.md)

## Instalar

Requisitos: Python 3.9+, terminal compatible con ANSI y al menos un agente instalado por separado. Git, VS Code, Tk y Laragon son opcionales.

Clona el repositorio y abre una terminal en esa carpeta:

```bash
git clone https://github.com/SeBytev3/agent-project-launcher.git
cd agent-project-launcher
```

También puedes descargar y extraer el ZIP de la [última versión estable](https://github.com/SeBytev3/agent-project-launcher/releases/latest). Las versiones publicadas mediante GitHub Actions incluyen `SHA256SUMS.txt` para verificar el ZIP.

Windows:
```powershell
py -3 install.py
```

macOS/Linux:
```bash
python3 install.py
```

Pulsa A para ingresar una ruta o G para seleccionarla visualmente (si Tk está disponible). Elige si es un contenedor de proyectos o un proyecto individual. Añade todas las rutas que quieras, elimina con X y confirma con Enter. Puedes elegir el agente instalado que prefieras.

Para automatizar la instalación, especifica las rutas explícitamente (sustituye los ejemplos por tus carpetas reales):

```bash
python3 install.py --root "$HOME/workspace" --project "$HOME/one-project" --agent claude
```

En Windows utiliza `py -3 install.py` con las opciones equivalentes. Si utilizas Laragon, añade `--laragon "ruta de instalación"` cuando corresponda.

Abre el acceso directo en Windows/macOS o ejecuta `~/.local/bin/agent-project-launcher` en macOS/Linux.

## Agentes

| Agente | Comando | Nueva sesión | Continuar | Recuperar | Planificar |
|---|---|---|---|---|---|
| Claude Code | claude | Sí | Sí | Sí | Sí |
| Codex CLI | codex | Sí | Sí | Sí | No |
| Antigravity CLI | agy | Sí | Sí | No | Sí |
| Personalizado | Configurable | Sí | Opcional | Opcional | Opcional |

La tecla A alterna entre los agentes detectados. No se anuncia integración automática con las aplicaciones de escritorio: Codex Desktop y Antigravity IDE requieren integraciones específicas de plataforma. Los perfiles personalizados se definen en el JSON local mediante un ejecutable y listas de argumentos; puedes ver un ejemplo en el [README principal](../README.md#custom-command-profiles).

## Atajos

- Flechas: navegar; Enter: iniciar agente.
- A: cambiar agente; C: continuar; S: recuperar; P: planificación si está disponible.
- /: buscar; Tab: todos/favoritos/recientes; F: favorito.
- V: VS Code; E: explorador; T: shell; O: dominio configurado.
- N: otra carpeta; R: actualizar; G: configuración; L: Laragon; Esc: salir.

## Instalación con IA

Pasa el [prompt de instalación](../INSTALL_PROMPT.md) a tu asistente. Debe revisar el código, preguntarte las rutas exactas, solicitar tu aprobación antes de instalar y comprobar el resultado. No debe alterar permisos globales, credenciales ni publicar rutas privadas.

## Configuración, actualizaciones y privacidad

Los archivos de configuración, favoritos e historial permanecen bajo `~/.agent-project-launcher/`. Al actualizar se crea un respaldo. Si venías de Claude Projects puedes importar la configuración previa voluntariamente. No se modifica ni elimina el directorio antiguo.

Para desinstalar, cierra el programa y elimina el acceso directo, el comando auxiliar y el directorio de configuración después de respaldarlo si lo necesitas. Tus proyectos y agentes permanecen intactos.

Puedes leer los detalles de detección y solución de problemas en el [README principal](../README.md#troubleshooting). Las pruebas automáticas se ejecutan con `python -m unittest -v`. La matriz de CI está preparada para Windows, macOS y Linux; el funcionamiento de cada agente real requiere validación manual.

¿Quieres contribuir? Consulta [CONTRIBUTING.md](../CONTRIBUTING.md) y no publiques secretos ni rutas personales en las incidencias.

Los mantenedores publican nuevas versiones mediante un tag anotado `vX.Y.Z`. GitHub Actions ejecuta toda la matriz de pruebas y publica el ZIP, su suma SHA-256 y las notas de `CHANGELOG.md`. Consulta el [checklist de publicación](RELEASE-CHECKLIST.md). El proyecto usa la [licencia MIT](../LICENSE).
