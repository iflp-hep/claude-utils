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

En Claude Code (2.1.275 o posterior), un paso por cada uno:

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

Quien usa claude.ai o la app de escritorio sin Claude Code puede instalarlos desde la
biblioteca de la organización. Si tenés algo instalado desde las dos fuentes, desinstalá
una de las dos copias para que las skills no se carguen dos veces.

### Activarlos automáticamente en un repo de análisis

En el `.claude/settings.json` del repo:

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
- Después del merge, publicá la versión nueva en la biblioteca de la organización (una
  skill suelta se sube como el zip de su carpeta). No edites directamente ahí.
