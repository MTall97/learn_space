"""Carte du code d'un projet : arborescence, liens entre fichiers, fonctions et appels.

Sans dépendance (bibliothèque standard seulement). Lit les fichiers suivis par Git (donc jamais
ce qui est ignoré, comme les données réelles), sinon tous les fichiers hors dossiers d'outils.

    python .claude/skills/exigences/scripts/cartographier.py . --sortie docs/architecture/CARTE_DU_CODE.md

Python : analyse exacte de la syntaxe (`ast`). JavaScript : repérage par motifs, donc approximatif
(appels dynamiques et fonctions anonymes non vus) : la carte le dit en tête.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

IGNORES = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".wrangler",
           "graphify-out", ".pytest_cache", "donnees"}
EXT_CODE = {".py", ".js", ".mjs", ".cjs", ".html"}


@dataclass
class Symbole:
    nom: str            # « f », « Classe », « Classe.methode », « LS.ajouterCarte »
    genre: str          # fonction, classe, méthode
    ligne: int
    appelle: set[str] = field(default_factory=set)      # identifiants « fichier::nom »


@dataclass
class Fichier:
    chemin: str
    symboles: dict[str, Symbole] = field(default_factory=dict)
    utilise: set[str] = field(default_factory=set)      # fichiers du projet importés ou chargés


def fichiers_du_projet(racine: Path) -> list[str]:
    try:
        sortie = subprocess.run(["git", "ls-files"], cwd=racine, capture_output=True, text=True,
                                check=True).stdout
        liste = [l for l in sortie.splitlines() if l]
    except (OSError, subprocess.CalledProcessError):
        liste = [p.relative_to(racine).as_posix() for p in racine.rglob("*") if p.is_file()]
    return sorted(c for c in liste if not set(PurePosixPath(c).parts) & IGNORES)


# ---------- Python ----------

def _module_de(chemin: str) -> str:
    p = PurePosixPath(chemin).with_suffix("")
    parts = list(p.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def analyser_python(chemin: str, texte: str, modules: dict[str, str]) -> Fichier:
    f = Fichier(chemin)
    try:
        arbre = ast.parse(texte)
    except SyntaxError:
        return f
    parties = _module_de(chemin).split(".")
    paquet = parties if chemin.endswith("__init__.py") else parties[:-1]
    alias_module: dict[str, str] = {}     # nom local -> fichier du module importé
    alias_nom: dict[str, str] = {}        # nom local -> « fichier::nom »

    def resoudre(module: str | None, niveau: int) -> str | None:
        if niveau:                                # import relatif : « from ..x import y »
            base = paquet[: len(paquet) - (niveau - 1)]
            module = ".".join(base + ([module] if module else []))
        return modules.get(module or "")

    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Import):
            for a in noeud.names:
                cible = modules.get(a.name)
                if cible:
                    f.utilise.add(cible)
                    alias_module[a.asname or a.name] = cible
        elif isinstance(noeud, ast.ImportFrom):
            cible = resoudre(noeud.module, noeud.level)
            for a in noeud.names:
                sous = resoudre(f"{noeud.module}.{a.name}" if noeud.module else a.name, noeud.level)
                if sous:                                  # « from paquet import module »
                    f.utilise.add(sous)
                    alias_module[a.asname or a.name] = sous
                elif cible:
                    f.utilise.add(cible)
                    alias_nom[a.asname or a.name] = f"{cible}::{a.name}"

    def appels(corps: ast.AST, classe: str | None) -> set[str]:
        trouves = set()
        for n in ast.walk(corps):
            if not isinstance(n, ast.Call):
                continue
            fn = n.func
            if isinstance(fn, ast.Name):
                if fn.id in alias_nom:
                    trouves.add(alias_nom[fn.id])
                else:
                    trouves.add(f"{chemin}::{fn.id}")       # filtré plus tard s'il n'existe pas
            elif isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name):
                if fn.value.id in alias_module:
                    trouves.add(f"{alias_module[fn.value.id]}::{fn.attr}")
                elif fn.value.id in ("self", "cls") and classe:
                    trouves.add(f"{chemin}::{classe}.{fn.attr}")
        return trouves

    for noeud in arbre.body:
        if isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef)):
            f.symboles[noeud.name] = Symbole(noeud.name, "fonction", noeud.lineno, appels(noeud, None))
        elif isinstance(noeud, ast.ClassDef):
            f.symboles[noeud.name] = Symbole(noeud.name, "classe", noeud.lineno)
            for m in noeud.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    nom = f"{noeud.name}.{m.name}"
                    f.symboles[nom] = Symbole(nom, "méthode", m.lineno, appels(m, noeud.name))
    return f


# ---------- JavaScript et HTML ----------

DEF_JS = [
    re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)\s*\(", re.M),
    re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s+)?"
               r"(?:function\b|\([^)]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>)", re.M),
    re.compile(r"^\s*([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+)\s*=\s*(?:async\s+)?"
               r"(?:function\b|\([^)]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>)", re.M),
    re.compile(r"^\s*(?:export\s+)?class\s+([A-Za-z_$][\w$]*)", re.M),
]
IMPORT_JS = re.compile(r"""(?:import\s[^'"]*?from\s*|import\s*\(\s*|require\s*\(\s*)['"](\.{1,2}/[^'"]+)['"]""")
IMPORT_NOMS = re.compile(r"""import\s*\{([^}]*)\}\s*from\s*['"](\.{1,2}/[^'"]+)['"]""")
SRC_HTML = re.compile(r"""<(?:script|link)\b[^>]*?\b(?:src|href)\s*=\s*['"]([^'"#?]+)['"]""", re.I)


def _relatif(depuis: str, cible: str, existants: set[str]) -> str | None:
    base = PurePosixPath(depuis).parent
    for essai in (cible, cible + ".js", cible + "/index.js"):
        parts: list[str] = []
        for p in (base / essai).parts:
            if p == "..":
                if parts:
                    parts.pop()
            elif p != ".":
                parts.append(p)
        chemin = "/".join(parts)
        if chemin in existants:
            return chemin
    return None


def analyser_js(chemin: str, texte: str, existants: set[str]) -> tuple[Fichier, dict[str, str]]:
    f = Fichier(chemin)
    importes: dict[str, str] = {}
    for motif in DEF_JS:
        for m in motif.finditer(texte):
            nom = m.group(1)
            ligne = texte.count("\n", 0, m.start(1)) + 1
            genre = "classe" if motif is DEF_JS[3] else "fonction"
            f.symboles.setdefault(nom, Symbole(nom, genre, ligne))
    for m in IMPORT_JS.finditer(texte):
        cible = _relatif(chemin, m.group(1), existants)
        if cible:
            f.utilise.add(cible)
    for m in IMPORT_NOMS.finditer(texte):
        cible = _relatif(chemin, m.group(2), existants)
        if cible:
            for nom in m.group(1).split(","):
                morceaux = nom.strip().split(" as ")
                if morceaux[0]:
                    importes[morceaux[-1].strip()] = f"{cible}::{morceaux[0].strip()}"
    return f, importes


def analyser_html(chemin: str, texte: str, existants: set[str]) -> Fichier:
    f = Fichier(chemin)
    for m in SRC_HTML.finditer(texte):
        cible = m.group(1)
        if cible.startswith(("http:", "https:", "//", "data:")):
            continue
        rel = _relatif(chemin, cible if cible.startswith(".") else "./" + cible.lstrip("/"), existants)
        if rel:
            f.utilise.add(rel)
    return f


def appels_js(fichiers: dict[str, Fichier], textes: dict[str, str], importes: dict[str, dict[str, str]]):
    """Relie les appels JavaScript : noms importés, noms du même fichier, puis noms globaux pointés
    (« LS.ajouterCarte(… ») définis dans un seul fichier (sites chargés par balises <script>)."""
    globaux: dict[str, list[str]] = defaultdict(list)
    for ch, f in fichiers.items():
        for nom in f.symboles:
            if "." in nom:
                globaux[nom].append(ch)
    for ch, f in fichiers.items():
        if not ch.endswith((".js", ".mjs", ".cjs")):
            continue
        texte = textes[ch]
        bornes = sorted((s.ligne, n) for n, s in f.symboles.items())
        def symbole_a(ligne: int) -> str | None:
            choisi = None
            for l, n in bornes:
                if l <= ligne:
                    choisi = n
            return choisi
        candidats = {**{n: f"{ch}::{n}" for n in f.symboles}, **importes.get(ch, {})}
        for nom, cible in {**candidats, **{g: f"{c[0]}::{g}" for g, c in globaux.items() if len(c) == 1}}.items():
            for m in re.finditer(r"(?<![\w$.])" + re.escape(nom) + r"\s*\(", texte):
                ligne = texte.count("\n", 0, m.start()) + 1
                appelant = symbole_a(ligne)
                if appelant and f"{ch}::{appelant}" != cible:
                    f.symboles[appelant].appelle.add(cible)
                cible_fichier = cible.split("::")[0]
                if cible_fichier != ch:
                    f.utilise.add(cible_fichier)


# ---------- Carte ----------

def construire(racine: Path) -> dict[str, Fichier]:
    tous = fichiers_du_projet(racine)
    existants = set(tous)
    code = [c for c in tous if PurePosixPath(c).suffix in EXT_CODE]
    modules = {_module_de(c): c for c in code if c.endswith(".py")}
    fichiers: dict[str, Fichier] = {}
    textes: dict[str, str] = {}
    importes: dict[str, dict[str, str]] = {}
    for c in code:
        try:
            texte = (racine / c).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        textes[c] = texte
        if c.endswith(".py"):
            fichiers[c] = analyser_python(c, texte, modules)
        elif c.endswith(".html"):
            fichiers[c] = analyser_html(c, texte, existants)
        else:
            fichiers[c], importes[c] = analyser_js(c, texte, existants)
    appels_js(fichiers, textes, importes)
    connus = {f"{ch}::{n}" for ch, f in fichiers.items() for n in f.symboles}
    for f in fichiers.values():
        f.utilise.discard(f.chemin)
        for s in f.symboles.values():
            s.appelle = {a for a in s.appelle if a in connus and a != f"{f.chemin}::{s.nom}"}
    return fichiers


def _id(texte: str) -> str:
    return "n_" + re.sub(r"\W", "_", texte)


def arborescence(chemins: list[str]) -> list[str]:
    lignes, vus = [], set()
    for c in chemins:
        parts = PurePosixPath(c).parts
        for i in range(len(parts) - 1):
            dossier = "/".join(parts[: i + 1])
            if dossier not in vus:
                vus.add(dossier)
                lignes.append("  " * i + f"{parts[i]}/")
        lignes.append("  " * (len(parts) - 1) + parts[-1])
    return lignes


def en_markdown(racine: Path, fichiers: dict[str, Fichier]) -> str:
    appelants: dict[str, set[str]] = defaultdict(set)
    for ch, f in fichiers.items():
        for s in f.symboles.values():
            for a in s.appelle:
                appelants[a].add(f"{ch}::{s.nom}")
    o = ["# Carte du code", "",
         "Générée par `.claude/skills/exigences/scripts/cartographier.py` : ne pas modifier à la main,",
         "relancer le script. Python : analyse exacte ; JavaScript : repérage par motifs (appels dynamiques",
         "et fonctions anonymes non vus). Seuls les fichiers suivis par Git sont lus.", "",
         "## Arborescence", "", "```"] + arborescence(fichiers_du_projet(racine)) + ["```", ""]
    o += ["## Liens entre fichiers", "",
          "Une flèche va du fichier qui importe, charge ou appelle vers le fichier utilisé.", "",
          "```mermaid", "flowchart LR"]
    lies = {ch for ch, f in fichiers.items() if f.utilise} | {u for f in fichiers.values() for u in f.utilise}
    par_dossier: dict[str, list[str]] = defaultdict(list)
    for ch in sorted(lies):
        par_dossier[str(PurePosixPath(ch).parent)].append(ch)
    for dossier, liste in sorted(par_dossier.items()):
        o.append(f'  subgraph {_id("d_" + dossier)}["{dossier}"]')
        o += [f'    {_id(ch)}["{PurePosixPath(ch).name}"]' for ch in liste]
        o.append("  end")
    for ch in sorted(fichiers):
        for u in sorted(fichiers[ch].utilise):
            o.append(f"  {_id(ch)} --> {_id(u)}")
    o += ["```", "", "## Fonctions et appels, fichier par fichier", ""]
    for ch in sorted(fichiers):
        f = fichiers[ch]
        if not f.symboles and not f.utilise:
            continue
        o += [f"### `{ch}`", ""]
        if f.utilise:
            o += ["Utilise : " + ", ".join(f"`{u}`" for u in sorted(f.utilise)), ""]
        if f.symboles:
            o += ["| Élément | Genre | Ligne | Appelle | Appelé par |", "|---|---|---|---|---|"]
            for s in sorted(f.symboles.values(), key=lambda s: s.ligne):
                def court(x: str) -> str:
                    fic, nom = x.split("::", 1)
                    return f"`{nom}`" if fic == ch else f"`{PurePosixPath(fic).name}::{nom}`"
                o.append(f"| `{s.nom}` | {s.genre} | {s.ligne} | "
                         f"{', '.join(sorted(map(court, s.appelle))) or '-'} | "
                         f"{', '.join(sorted(map(court, appelants.get(f'{ch}::{s.nom}', ())))) or '-'} |")
            o.append("")
    return "\n".join(o) + "\n"


def en_json(fichiers: dict[str, Fichier]) -> str:
    return json.dumps({ch: {"utilise": sorted(f.utilise),
                            "symboles": {n: {"genre": s.genre, "ligne": s.ligne, "appelle": sorted(s.appelle)}
                                         for n, s in f.symboles.items()}}
                       for ch, f in sorted(fichiers.items())}, ensure_ascii=False, indent=1)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Carte du code : arborescence, liens, fonctions et appels.")
    p.add_argument("racine", nargs="?", default=".")
    p.add_argument("--sortie", default="docs/architecture/CARTE_DU_CODE.md")
    p.add_argument("--json", help="écrit aussi le graphe en JSON à ce chemin")
    a = p.parse_args(argv)
    racine = Path(a.racine).resolve()
    fichiers = construire(racine)
    sortie = racine / a.sortie
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(en_markdown(racine, fichiers), encoding="utf-8")
    if a.json:
        (racine / a.json).write_text(en_json(fichiers), encoding="utf-8")
    nb = sum(len(f.symboles) for f in fichiers.values())
    print(f"{len(fichiers)} fichiers de code, {nb} fonctions ou classes : {sortie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
