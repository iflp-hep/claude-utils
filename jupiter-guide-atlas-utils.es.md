## Plugin de Claude: atlas-utils

`atlas-utils` es el plugin de Claude Code del equipo, con herramientas e instrucciones
compartidas para ATLAS. Por ahora cubre el flujo de trabajo en la grid:

- **Tareas de PanDA:** estado, progreso, jobs fallidos agrupados por error, retry/kill (Claude siempre pregunta antes).
- **Outputs:** nombres de los containers de salida de las tareas terminadas y la lista para descargar.
- **Rucio:** tamaños, cantidad de archivos, eventos, réplicas y reglas, con el servidor MCP `rucio-atlas` (solo lectura).
- **AMI:** metadatos de datasets, secciones eficaces y AMI tags, con el servidor MCP `ami`.
- **Problemas conocidos:** chequeo del proxy VOMS y tareas trabadas en `pending` ("brokerage failed").

### Instalación

1. Verificá que tenés Claude Code 2.1.273 o posterior (`claude --version`) y que iniciaste
   sesión con tu cuenta de claude.ai de nuestra organización (`/status`; no con una API key).
   Si actualizaste después de iniciar sesión, volvé a hacer `/login`.
2. Agregá el plugin. Abrí
   https://claude.ai/customize/plugins/plugin_017rkacj7nB91rajL94jA2Zd y agregalo ahí, o
   desde una terminal:

   ```bash
   claude plugin marketplace add --claudeai claudeai-organization-library
   claude plugin install atlas-utils@claudeai-organization-library
   ```

   Si `claude plugin marketplace list` no muestra la biblioteca de la organización en
   `From claude.ai:`, avisale al administrador del equipo.
3. Si ya habías configurado vos los servidores MCP de Rucio/AMI, borrá tus copias para que las
   herramientas no se carguen dos veces (el plugin ya los registra):

   ```bash
   claude mcp remove rucio-atlas -s user
   claude mcp remove ami -s user
   ```

4. Si tenías `panda-grid-tasks`, desactivalo: `atlas-utils` ya lo incluye.
5. Abrí una sesión nueva. Los plugins y sus actualizaciones se cargan al iniciar la sesión.

### Antes de usarlo

- **Proxy VOMS (para Rucio y AMI):**

  ```bash
  setupATLAS
  voms-proxy-init -voms atlas -valid 96:00
  ```

  Claude revisa el proxy antes de usar Rucio/AMI y te pide que lo renueves, pero no puede
  escribir tu contraseña. Si Rucio dice "Cannot connect to the Rucio server", casi seguro que
  el proxy está vencido.
- **Login en bigpanda (de vez en cuando):** la primera consulta de tareas muestra un link
  `https://atlas-auth.cern.ch/device?...`. Corré en una terminal el comando que te da Claude,
  abrí el link, iniciá sesión y respondé `y`. El token se guarda en `~/.pathena/.token`.
- **Cuenta de Rucio:** si no coincide con tu usuario de jupiter, definí `RUCIO_ACCOUNT` antes
  de abrir Claude.

### Probalo

- "Revisá mis jobs de la grid"
- "¿Por qué falló la tarea 12345678?"
- "¿Cuánto ocupan los ntuples v02 y dónde están?"
- "Dame la lista para descargar con rucio de las tareas terminadas"
- "¿Por qué esta tarea sigue en pending?"
