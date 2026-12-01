# claude-utils

Marketplace de plugins y skills de Claude Code del grupo HEP del IFLP. Este repo es la
fuente única: los cambios se hacen acá (por PR) y desde acá se publican también en la
biblioteca de la organización en claude.ai.

## Contenido

| Nombre | Tipo | Contenido |
|---|---|---|
| [`atlas-utils`](plugins/atlas-utils/README.md) | plugin | Flujo de trabajo en la grid de ATLAS: PanDA, Rucio, AMI, proxy VOMS (incluye los servidores MCP). |
| [`research-project-workflow`](skills/research-project-workflow/SKILL.md) | skill | Estructura de un proyecto de análisis: estrategia, tareas numeradas, reportes, estudios y registro de decisiones. |
| [`hep-literature-review`](skills/hep-literature-review/SKILL.md) | skill | Revisión bibliográfica de un tema en InspireHEP y la web. |

Cada uno se instala por separado: instalá solo lo que te sirve.

## Instalación

Hay dos formas de instalarlos. **Elegí una sola** por cada plugin o skill: si instalás lo
mismo por las dos, se carga dos veces (ver [Evitar duplicados](#evitar-duplicados)).

| | A. Biblioteca de la organización (recomendada) | B. Marketplace de GitHub |
|---|---|---|
| Para quién | Todos los miembros del grupo | Quien mantiene o prueba versiones nuevas, o quien no está en la organización de claude.ai |
| Dónde funciona | claude.ai, app de escritorio y Claude Code | Solo Claude Code |
| Cómo se instala | Un clic en claude.ai | Comandos en Claude Code |
| Actualizaciones | Llegan solas cuando se publica una versión | `/plugin marketplace update iflp-hep` |
| Versión | La última publicada en la organización | La última en `main` de este repo |

### A. Desde la biblioteca de la organización

1. Entrá a claude.ai con tu cuenta de la organización.
2. Plugins (por ejemplo `atlas-utils`): abrí **Customize → Plugins**, buscá el plugin en la
   biblioteca de la organización y agregalo.
3. Skills sueltas (`research-project-workflow`, `hep-literature-review`): abrí
   **Customize → Skills** y activalas si no aparecen ya activas.
4. Claude Code: no hace falta instalar nada. Lo que agregaste en claude.ai se sincroniza
   solo cuando iniciás sesión con la cuenta de la organización. Verificá:
   - `/status` muestra tu cuenta de claude.ai de la organización (no una API key). Si
     acabás de actualizar Claude Code, volvé a hacer `/login`.
   - `claude plugin list` muestra el plugin como `atlas-utils@synced`.

### B. Desde el marketplace de GitHub (solo Claude Code)

Necesitás acceso de lectura a `iflp-hep/claude-utils` en GitHub. En Claude Code (2.1.275 o
posterior), un comando por cada uno:

```
/plugin install atlas-utils --marketplace iflp-hep/claude-utils
/plugin install research-project-workflow --marketplace iflp-hep/claude-utils
/plugin install hep-literature-review --marketplace iflp-hep/claude-utils
```

O agregando primero el marketplace:

```
/plugin marketplace add iflp-hep/claude-utils
/plugin install atlas-utils@iflp-hep
```

Para traer versiones nuevas: `/plugin marketplace update iflp-hep`.

### Evitar duplicados

Lo mismo se duplica cuando llega por dos caminos. Para revisarlo en Claude Code:

```bash
claude plugin list        # el mismo plugin como @synced (A) y como @iflp-hep (B)
ls ~/.claude/skills/      # copias o symlinks hechos a mano
```

- Si un plugin aparece como `@synced` y como `@iflp-hep`, Claude Code carga uno solo: el
  de GitHub, y marca el `@synced` como no cargado. No se rompe nada, pero quedate con uno
  para saber qué versión usás. Para volver a la organización:
  `claude plugin uninstall atlas-utils@iflp-hep`.
- Si tenés una copia propia en `~/.claude/skills/<nombre>` (o configuraste a mano los
  servidores MCP con `claude mcp add`), borrala: ya viene en el plugin o la skill.
- No uses en un repo la configuración automática de abajo si los que lo usan ya tienen
  los plugins desde la organización.

### Activarlos automáticamente en un repo de análisis (forma B)

Solo para grupos que usan la forma B. En el `.claude/settings.json` del repo:

```json
{
  "extraKnownMarketplaces": {
    "iflp-hep": { "source": { "source": "github", "repo": "iflp-hep/claude-utils" } }
  },
  "enabledPlugins": {
    "atlas-utils@iflp-hep": true,
    "research-project-workflow@iflp-hep": true
  }
}
```

Claude Code ofrece instalar el marketplace y lo activado la primera vez que se abre el repo.

## Mantenimiento

- **¿Skill suelta o plugin?**
  - Una skill independiente va en `skills/<nombre>/SKILL.md` y lleva su propia entrada en
    `.claude-plugin/marketplace.json` (con `"source": "./"`, `"strict": false` y
    `"skills": ["./skills/<nombre>"]`). Su versión se lleva en esa entrada.
  - Varias piezas que se usan juntas (servidores MCP, scripts compartidos, skills que
    dependen unas de otras) van como plugin en `plugins/<nombre>/`, con su
    `.claude-plugin/plugin.json`. Ejemplo: `atlas-utils`.
- Con cada cambio subí `version` (en `plugin.json` o en la entrada del marketplace) y, en
  los plugins, anotalo en el changelog de su README.
- Antes de hacer merge, validá:

  ```bash
  claude plugin validate .
  claude plugin validate plugins/atlas-utils
  ```

- No pongas credenciales ni rutas de tu máquina: las rutas internas de un plugin usan
  `${CLAUDE_PLUGIN_ROOT}` y las credenciales (proxy VOMS, cuenta de Rucio) salen de las
  variables de entorno de cada usuario.
- No edites los plugins ni las skills directamente en claude.ai: todo cambio entra por este
  repo.

## Publicación en la biblioteca de la organización

La biblioteca de la organización está sincronizada con este repo: cada push a `main`
publica la versión nueva sola. Los miembros no necesitan acceso al repo.

Configuración (una sola vez, la hace un Owner de la organización en claude.ai):

1. **Organization settings → Plugins & skills → Add → Sync from GitHub**, elegir
   `iflp-hep/claude-utils` (tiene que ser privado o interno; el acceso es por la Claude
   GitHub App, que crea el webhook).
2. Activar **Sync automatically**. Sin eso, hay que apretar **Re-sync** después de cada
   merge.
3. En la pestaña **Inventory**, elegir para cada plugin el acceso por defecto (*Available
   to install*, *Installed by default* o *Required*).

Notas:

- Cada entrada de `marketplace.json` aparece en la biblioteca como un plugin, también las
  skills sueltas.
- Solo se publica lo que llega a `main`: lo que esté en otra rama o en un PR abierto no
  llega a los usuarios.
- Un marketplace sincronizado con GitHub no acepta subidas a mano desde claude.ai: los
  cambios siempre vienen del repo.
- Documentación: [org-sync](https://claude.com/docs/plugins/org-sync),
  [administración](https://claude.com/docs/plugins/admin),
  [despliegue en la organización](https://claude.com/docs/plugins/org-rollout).
