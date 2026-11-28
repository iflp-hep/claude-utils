# claude-utils

Marketplace de plugins de Claude Code del grupo HEP del IFLP. Este repo es la fuente única:
los cambios se hacen acá (por PR) y desde acá se publican también en la biblioteca de la
organización en claude.ai.

## Plugins

| Plugin | Contenido |
|---|---|
| [`atlas-utils`](plugins/atlas-utils/README.md) | Flujo de trabajo en la grid de ATLAS: PanDA, Rucio, AMI, proxy VOMS. |
| [`hep-research`](plugins/hep-research/README.md) | Estructura de proyectos de investigación y revisiones bibliográficas en InspireHEP. |

## Instalación

En Claude Code:

```
/plugin marketplace add iflp-hep/claude-utils
/plugin install atlas-utils@iflp-hep
/plugin install hep-research@iflp-hep
```

Para traer versiones nuevas: `/plugin marketplace update iflp-hep`.

Quien usa claude.ai o la app de escritorio sin Claude Code puede instalarlos desde la
biblioteca de la organización. Si tenés un plugin instalado desde las dos fuentes, desinstalá
uno de los dos para que las skills no se carguen dos veces.

### Activarlos automáticamente en un repo de análisis

En el `.claude/settings.json` del repo:

```json
{
  "extraKnownMarketplaces": {
    "iflp-hep": { "source": { "source": "github", "repo": "iflp-hep/claude-utils" } }
  },
  "enabledPlugins": {
    "atlas-utils@iflp-hep": true,
    "hep-research@iflp-hep": true
  }
}
```

Claude Code ofrece instalar el marketplace y los plugins la primera vez que se abre el repo.

## Mantenimiento

- Cada plugin vive en `plugins/<nombre>/`, con su `.claude-plugin/plugin.json`, sus
  `skills/<skill>/SKILL.md` y, si hace falta, un `.mcp.json`.
- Para agregar un plugin, crealo en `plugins/` y sumalo a `.claude-plugin/marketplace.json`.
- Con cada cambio subí `version` en el `plugin.json` y anotalo en el changelog del README del plugin.
- Antes de hacer merge, validá:

  ```bash
  claude plugin validate .
  claude plugin validate plugins/atlas-utils
  claude plugin validate plugins/hep-research
  ```

- No pongas credenciales ni rutas de tu máquina en los plugins: las rutas internas usan
  `${CLAUDE_PLUGIN_ROOT}` y las credenciales (proxy VOMS, cuenta de Rucio) salen de las
  variables de entorno de cada usuario.
- Después del merge, publicá la versión nueva en la biblioteca de la organización. No edites
  los plugins directamente ahí.
