# AGENTS.md — Directives per a OpenCode

## Entorn i Stack Tècnic

El projecte StudyBudget és una aplicació web de gestió econòmica personal orientada a estudiants, desenvolupada mitjançant la metodologia Spec-Driven Development (SDD).

El desenvolupament s'ha de realitzar utilitzant les tecnologies següents:

- **Llenguatge:** Python 3.11 o superior.
- **Backend:** Flask.
- **Persistència:** SQLite3 mitjançant la llibreria estàndard de Python.
- **Frontend:** HTML5, CSS3, Jinja2 i JavaScript Vanilla.
- **Proves automatitzades:** pytest.
- **Entorn de desenvolupament:** VSCode amb Docker Dev Containers.
- **Agent d'intel·ligència artificial:** OpenCode amb el model Big Pickle.
- **Control de versions:** Git i GitHub.
- **Modelatge del sistema:** Mermaid.
- **Metodologia:** Spec-Driven Development (SDD).

No s'han d'incorporar frameworks, llibreries ni dependències addicionals sense l'autorització explícita de l'equip de desenvolupament.

## Comandes de Desenvolupament

Totes les comandes s'han d'executar des de l'arrel del projecte, dins del Dev Container.

Instal·lació de dependències:

python3 -m pip install -r requirements.txt

Execució de l'aplicació, una vegada implementada:

python3 -m flask --app src.app run --host=0.0.0.0 --port=5000

L'aplicació ha d'estar disponible a:

http://localhost:5000

Execució de totes les proves automatitzades:

python3 -m pytest -v

Execució d'un fitxer de proves concret:

python3 -m pytest test/nom_fitxer.py -v

Comprovació de l'estat del repositori:

git status
git diff

Consulta de l'historial de commits:

git log --oneline

## Convencions de Codi

- Seguir les convencions d'estil PEP 8.
- Utilitzar noms de variables, funcions i classes descriptius i coherents.
- Utilitzar preferentment el català per als identificadors propis del domini, els comentaris i la documentació.
- Respectar les convencions pròpies de Python, Flask i les altres tecnologies utilitzades.
- Separar la lògica de negoci, la persistència, les rutes web i la presentació.
- Evitar la duplicació de codi.
- Implementar funcions petites, amb una responsabilitat clarament definida.
- Documentar les funcions quan sigui necessari per facilitar-ne la comprensió.
- Utilitzar consultes SQL parametritzades.
- Validar al servidor totes les dades introduïdes per l'usuari.
- Representar els imports monetaris mitjançant nombres enters en cèntims per evitar errors de precisió.
- Utilitzar UTF-8 en tots els fitxers de text.
- Mostrar els textos i missatges de la interfície en català.
- Mantenir una interfície visual coherent, accessible i adaptable a diferents mides de pantalla.
- Evitar complexitat innecessària i funcionalitats no especificades.

## Regles de Gestió de Tasques (`TASKS.md`)

El desenvolupament s'ha de realitzar de manera incremental, seguint estrictament les tasques definides a `TASKS.md`.

Els fitxers `AGENTS.md`, `SPECIFICATIONS.md` i `TASKS.md` constitueixen la font de referència del desenvolupament.

Abans d'executar qualsevol tasca, l'agent ha de:

1. Llegeix les directrius d'`AGENTS.md`.
2. Consulta únicament la tasca autoritzada de `TASKS.md` i les seves dependències.
3. Consulta els requisits, escenaris Gherkin, regles de negoci i models de `SPECIFICATIONS.md` aplicables a la tasca.
4. Consulta únicament els fitxers de codi i proves necessaris.
5. Amplia el context consultat només quan sigui necessari per garantir la correcció de la implementació.

Les tasques han d'utilitzar els estats següents:

- `[ ]` Tasca pendent.
- `[/]` Tasca en desenvolupament.
- `[x]` Tasca completada i verificada.

Durant l'execució d'una tasca, l'agent ha de:

1. Marcar la tasca com a tasca en desenvolupament.
2. Implementar únicament els canvis necessaris per satisfer-la.
3. Crear o actualitzar les proves automatitzades corresponents.
4. Verificar els requisits i els escenaris d'acceptació associats.
5. Executar les proves existents per detectar possibles regressions.
6. Revisar els fitxers modificats.
7. Marcar la tasca com a completada únicament si totes les comprovacions aplicables són satisfactòries.
8. Informar l'equip dels resultats obtinguts.
9. Aturar-se i esperar l'autorització per continuar.

Si una tasca no es pot completar, l'agent ha de comunicar el problema i mantenir-la en desenvolupament.

L'agent no ha de començar automàticament la tasca següent.

Cada tasca completada i verificada ha de correspondre a un commit independent de Git.

Els missatges dels commits han de ser descriptius i seguir preferentment el format:

tipus: identificador de tasca i descripció

L'agent no ha de realitzar commits ni pushes automàticament. Aquestes operacions les efectuarà l'equip després de revisar els canvis.

## Restriccions de Desenvolupament

### Compliment de l'especificació

- No implementar funcionalitats que no estiguin definides a `SPECIFICATIONS.md`.
- No modificar els requisits per adaptar-los a una implementació existent.
- Respectar els requisits funcionals i no funcionals.
- Respectar els models Mermaid i les regles de negoci especificades.
- Mantenir la traçabilitat entre històries d'usuari, requisits, escenaris Gherkin, tasques i proves.
- Davant d'una ambigüitat o contradicció, consultar l'equip abans de continuar.
- No modificar `AGENTS.md` ni `SPECIFICATIONS.md` sense autorització explícita.
- No alterar la planificació de `TASKS.md` sense autorització, excepte per actualitzar l'estat de la tasca autoritzada.

### Desenvolupament incremental

- Desenvolupar únicament les funcionalitats corresponents a l'increment actiu.
- No anticipar funcionalitats d'increments posteriors.
- Mantenir el sistema en un estat funcional després de cada tasca completada.
- Preservar les funcionalitats implementades en increments anteriors.
- Registrar l'evolució de l'especificació entre increments.
- Evitar modificacions de fitxers no relacionats amb la tasca actual.

### Persistència i seguretat

- Utilitzar exclusivament SQLite3 com a sistema de persistència.
- Garantir la integritat de les dades i de les relacions entre entitats.
- Activar les restriccions de claus foranes quan siguin necessàries.
- Evitar la construcció de consultes SQL mitjançant concatenació de dades introduïdes per l'usuari.
- No eliminar ni sobreescriure dades existents sense una operació explícitament especificada.
- No incloure credencials, secrets ni dades personals reals al repositori.

### Proves i qualitat

- Utilitzar pytest per a les proves automatitzades.
- Utilitzar bases de dades temporals i independents durant les proves.
- No modificar la base de dades real de l'aplicació durant els tests.
- Incloure casos vàlids, invàlids, límit i excepcionals segons l'especificació.
- No eliminar, desactivar ni modificar proves per ocultar errors de la implementació.
- Executar les proves de regressió després de cada increment funcional.
- No considerar una funcionalitat completada si incompleix els criteris d'acceptació.
- Garantir que l'aplicació es pot executar dins del Dev Container.
- Prioritzar la llegibilitat, la mantenibilitat, la robustesa i la qualitat del resultat final.

### Restriccions específiques de l'increment 2

- Garantir la compatibilitat amb les funcionalitats implementades durant l'increment 1.
- Ampliar l'estructura de la base de dades sense eliminar ni modificar les dades existents.
- Executar totes les proves de regressió de l'increment 1 després de cada tasca.
- Utilitzar HTML5, CSS3 i JavaScript Vanilla per representar els gràfics, sense incorporar biblioteques externes.
- Utilitzar el mòdul csv de la biblioteca estàndard de Python per generar els fitxers CSV.
- Mantenir la coherència visual amb la interfície desenvolupada durant l'increment 1.
- No incorporar funcionalitats que no estiguin definides a SPECIFICATIONS.md.