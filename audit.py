"""What your subagents pay for before they do anything.

Every CLAUDE.md in scope is loaded into every subagent you start. That includes
the rules only the orchestrator can act on - which skill to invoke, how to spawn
other agents, how to phrase a task for a human. A cold subagent can act on none
of them and pays for all of them.

This prints what is in scope from a given directory, and how much of it is text
you wrote. It does not measure your agent: it measures the input you are handing
it. To measure the agent, use the no-op in PROTOCOL.md.

    python audit.py [directory]        defaults to the current one

No dependencies. Python 3.8+.
"""

import os
import sys
from pathlib import Path

# Characters per token. Not a constant of nature - it depends on the language and
# on the tokenizer. Measured over two cuts of Spanish markdown on 17 Aug 2026:
# 2.3 and 2.7. English prose runs closer to 4. The character count is the fact;
# this number is a lens, and it is printed so you can disagree with it.
CHARS_PER_TOKEN = {"es": 2.5, "en": 4.0}

# Words that appear in Spanish text and almost never in English, used only to
# pick a divisor. Wrong guesses cost you an estimate, not a fact.
SPANISH_HINTS = (" que ", " para ", " con ", " los ", " las ", " una ", " por ", "ción")


def idioma(texto):
    hits = sum(texto.lower().count(w) for w in SPANISH_HINTS)
    return "es" if hits > len(texto) / 400 else "en"


def en_alcance(inicio: Path):
    """The files Claude Code loads for a session started in `inicio`.

    Global first, then every ancestor from the filesystem root down, then the
    directory itself - which is the order they are read in. A file that does not
    exist is skipped silently; a directory with no CLAUDE.md is the normal case.
    """
    hogar = Path.home() / ".claude"
    encontrados = []

    for nombre in ("CLAUDE.md", "CLAUDE.local.md"):
        p = hogar / nombre
        if p.is_file():
            encontrados.append(("global", p))

    # `rules/` is loaded like the global file. Everything in it rides along too.
    reglas = hogar / "rules"
    if reglas.is_dir():
        for p in sorted(reglas.glob("*.md")):
            encontrados.append(("global rules", p))

    cadena = list(reversed([inicio] + list(inicio.parents)))
    for d in cadena:
        for nombre in ("CLAUDE.md", "CLAUDE.local.md"):
            p = d / nombre
            if p.is_file():
                etiqueta = "project" if d == inicio else "ancestor"
                encontrados.append((etiqueta, p))

    # Auto memory: the index Claude Code keeps per project path. The folder name is
    # the path with every separator, colon and space turned into a dash - but the
    # exact casing is not something to guess, so the match is case-insensitive.
    # Guessing it wrong is silent: you get a clean report that is missing a file.
    proyectos = hogar / "projects"
    if proyectos.is_dir():
        clave = str(inicio)
        for ch in (":", "\\", "/", " "):
            clave = clave.replace(ch, "-")
        clave = clave.lower()
        for d in proyectos.iterdir():
            if d.name.lower() == clave and (d / "memory" / "MEMORY.md").is_file():
                encontrados.append(("memory", d / "memory" / "MEMORY.md"))
                break

    return encontrados


def main():
    inicio = Path(sys.argv[1] if len(sys.argv) > 1 else os.getcwd()).resolve()
    archivos = en_alcance(inicio)

    if not archivos:
        print(f"Nothing in scope from {inicio}.")
        print("Either there is no CLAUDE.md above this directory, or this is not a Claude Code setup.")
        return

    print(f"In scope from {inicio}\n")
    print(f"{'':14} {'chars':>8} {'~tokens':>8}  file")
    print("-" * 78)

    total_car = 0
    idiomas = []
    for etiqueta, p in archivos:
        texto = p.read_text(encoding="utf-8", errors="replace")
        car = len(texto)
        lang = idioma(texto)
        idiomas.append(lang)
        total_car += car
        try:
            mostrado = p.relative_to(Path.home())
            mostrado = f"~/{mostrado}"
        except ValueError:
            mostrado = p
        print(f"{etiqueta:14} {car:8,} {int(car / CHARS_PER_TOKEN[lang]):8,}  {mostrado}")

    lang = max(set(idiomas), key=idiomas.count)
    div = CHARS_PER_TOKEN[lang]
    total_tok = int(total_car / div)

    print("-" * 78)
    print(f"{'TOTAL':14} {total_car:8,} {total_tok:8,}  "
          f"in {len(archivos)} file(s), {div} chars/token ({lang})")
    print()
    print("Every subagent you start pays this before it reads a line of your task.")
    print("Ten subagents in a session: " + f"{total_tok * 10:,} tokens of the same text.")
    print()
    print("Next: measure the agent itself with the no-op in PROTOCOL.md, then move")
    print("what only the orchestrator can act on and measure again. Same no-op, new session.")


if __name__ == "__main__":
    main()
