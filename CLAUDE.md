# subagent-startup-cost — contexto

Repo público de Andrés. **Es un método, no un benchmark**: mide cuánto pagan los subagentes
por cargar reglas que no pueden ejecutar, y da el guion para que cualquiera lo reproduzca en su
máquina.

Nació el 17 ago 2026 de medir el propio `CLAUDE.md`: 33.662 → 17.408 tokens de arranque, −48%,
sin borrar una regla. El detalle vive en `~/.claude/PROTOCOLO.md`, sección *Lo que cuesta un
subagente* — **esa es la fuente**, este repo es su versión pública y en inglés.

## Reglas de este repo

- **Todo en inglés.** README, código, comentarios, commits. La audiencia es un CTO que usa
  Claude Code o Cursor, no un lector hispanohablante.
- **Sin dependencias.** Python 3.8+, librería estándar. Si hace falta instalar algo, el repo
  falló en su promesa.
- **Ninguna cifra sin su medición.** Cada número del README y del `PROTOCOL.md` sale de una
  corrida real de ese día. Si se añade una, se añade con la fecha y con qué agente se midió.
- **Las salvedades no se recortan.** El README declara que es n=1, que no hay A/B controlado y
  que el contador mide contexto y no facturación. Eso es lo que lo hace creíble; quitarlo para
  que suene más fuerte lo convierte en marketing.
- **`audit.py` no mide el agente**, mide el input. Medir el agente requiere lanzarlo, y eso lo
  reporta el harness. No mezclar las dos cosas en el mismo script.

## Estado

- `audit.py` — probado contra `C:\Proyectos\Buscar Trabajo` (4 archivos, 18.644 car) y contra
  `C:\Windows` (solo el global). Encuentra global, `rules/`, ancestros, proyecto y `MEMORY.md`.
- `PROTOCOL.md` — los cuatro pasos y los tres callejones cerrados.
- `README.md` — la historia, los números y las salvedades.
- **Pendiente:** repo remoto en GitHub. No se ha creado ni subido nada todavía.

## Trampa ya pisada

La carpeta de memoria (`~/.claude/projects/<clave>/`) convierte espacios en guiones y no
respeta las mayúsculas de la unidad. La primera versión de `audit.py` construía la clave sin
eso y **no encontraba el `MEMORY.md` sin dar error** — un informe limpio al que le faltaba un
archivo. La comparación es insensible a mayúsculas por eso.
