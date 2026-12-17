# TASKS.md — StudyBudget

## Gestió de les tasques

El desenvolupament de StudyBudget segueix la metodologia Spec-Driven Development (SDD).

Les tasques es defineixen a partir dels requisits, les històries d'usuari, els models Mermaid i els escenaris Gherkin de SPECIFICATIONS.md.

Cada tasca disposa d'un identificador únic, una descripció, unes dependències, una traçabilitat i uns criteris de finalització.

### Estats de les tasques

- [ ] Tasca pendent.
- [/] Tasca en desenvolupament.
- [x] Tasca completada i verificada.

### Normes d'execució

- Executar les tasques respectant l'ordre de les dependències.
- Executar únicament una tasca cada vegada.
- Respectar les instruccions definides a AGENTS.md.
- Implementar únicament les funcionalitats especificades.
- Crear les proves automatitzades associades a cada tasca.
- Executar les proves existents abans de donar una tasca per completada.
- No marcar una tasca com a completada si alguna comprovació aplicable falla.
- Realitzar un commit independent per cada tasca completada.
- Esperar l'autorització de l'equip abans de començar la tasca següent.
- No implementar funcionalitats d'increments posteriors.

## Increment 1 — Gestió econòmica bàsica

Versió de l'especificació: 1.1.

Estat: completat i validat.

### Objectiu

Desenvolupar una primera versió funcional de StudyBudget que permeti registrar, consultar, modificar i eliminar ingressos i despeses, classificar els moviments mitjançant categories i consultar el resum econòmic global.

Les dades s'han de conservar mitjançant SQLite3 i les funcionalitats han d'estar verificades amb pytest.

### Tasques d'Execució

### [x] T1.01 — Crear l'estructura inicial de l'aplicació

**Descripció:**

Crear l'estructura mínima del projecte i configurar una aplicació Flask executable dins del Dev Container.

**Dependències:**

- Cap.

**Traçabilitat:**

- Històries d'usuari: US-08.
- Requisits: RNF-01, RNF-03, RNF-07, RNF-12, RNF-13.
- Verificacions: VT-01, VT-05, VT-06.

**Accions:**

- Crear els directoris src, data i test.
- Crear els directoris de plantilles i fitxers estàtics.
- Crear el punt d'entrada src/app.py.
- Configurar una factoria d'aplicacions Flask.
- Permetre configurar l'aplicació per executar proves independents.
- Crear una ruta principal provisional.
- Crear una prova automatitzada que comprovi l'arrencada de l'aplicació i la resposta HTTP 200.

**Criteris de finalització:**

- L'aplicació Flask s'inicia correctament.
- La ruta principal retorna HTTP 200.
- Les proves automatitzades finalitzen correctament.
- L'estructura respecta AGENTS.md.
- No s'han implementat funcionalitats de negoci.

### [x] T1.02 — Implementar la inicialització de SQLite

**Descripció:**

Implementar la connexió i la inicialització de la base de dades segons el diagrama de classes de l'increment 1.

**Dependències:**

- T1.01.

**Traçabilitat:**

- Històries d'usuari: US-07.
- Requisits: RF-01, RF-03, RNF-02, RNF-04, RNF-07.
- Escenaris: part estructural de GS-01, GS-03, GS-04 i GS-47.

**Accions:**

- Crear el mòdul de connexió a SQLite.
- Crear les taules Categoria i Moviment.
- Definir les claus primàries i foranes.
- Definir les restriccions del model de dades.
- Activar les claus foranes en totes les connexions.
- Permetre configurar la ubicació de la base de dades.
- Garantir que la inicialització no elimina les dades existents.
- Crear les proves de l'estructura, la integritat referencial i l'aïllament de les bases de dades.

**Criteris de finalització:**

- Les taules es creen correctament.
- L'estructura coincideix amb el model Mermaid.
- SQLite rebutja moviments amb categories inexistents.
- La inicialització conserva les dades existents.
- Les proves utilitzen bases de dades temporals.
- Totes les proves finalitzen correctament.

### [x] T1.03 — Inicialitzar les categories predefinides

**Descripció:**

Implementar la creació automàtica i la consulta de les categories inicials del sistema.

**Dependències:**

- T1.02.

**Traçabilitat:**

- Històries d'usuari: US-01, US-02, US-07.
- Requisits: RF-02, RF-03.
- Escenaris: GS-01, GS-02.

**Accions:**

- Crear les sis categories predefinides de despesa.
- Crear les quatre categories predefinides d'ingrés.
- Evitar la duplicació de categories durant la inicialització.
- Implementar la consulta de categories per tipus.
- Implementar la consulta d'una categoria per identificador.
- Crear les proves automatitzades corresponents.

**Criteris de finalització:**

- Existeixen exactament deu categories inicials.
- Les categories coincideixen amb SPECIFICATIONS.md.
- Reiniciar l'aplicació no duplica les categories.
- Les categories es poden consultar per tipus i identificador.
- Totes les proves finalitzen correctament.

### [x] T1.04 — Implementar la validació de moviments

**Descripció:**

Implementar la lògica de validació i normalització de les dades dels moviments econòmics.

**Dependències:**

- T1.03.

**Traçabilitat:**

- Històries d'usuari: US-01, US-02, US-04.
- Requisits: RF-09, RF-10, RF-11, RF-12, RF-13, RF-14, RNF-06, RNF-16.
- Regles de negoci: RN-01, RN-02, RN-03.
- Escenaris: validació unitària de GS-11 a GS-20.

**Accions:**

- Validar el concepte.
- Eliminar els espais inicials i finals del concepte.
- Validar el format i els límits dels imports.
- Convertir els imports a nombres enters en cèntims.
- Validar el tipus del moviment.
- Validar l'existència i la compatibilitat de la categoria.
- Validar el format i la validesa de la data.
- Generar els missatges d'error especificats.
- Crear proves unitàries amb valors vàlids, invàlids i límit.

**Criteris de finalització:**

- Les dades vàlides són acceptades.
- Les dades invàlides són rebutjades.
- Els missatges d'error coincideixen amb l'especificació.
- Els imports es converteixen sense pèrdua de precisió.
- No s'utilitzen nombres de coma flotant per als imports.
- Totes les proves finalitzen correctament.

### [x] T1.05 — Implementar la persistència de nous moviments

**Descripció:**

Implementar les operacions necessàries per emmagatzemar moviments econòmics vàlids a SQLite.

**Dependències:**

- T1.04.

**Traçabilitat:**

- Històries d'usuari: US-01, US-02, US-07.
- Requisits: RF-03, RF-06, RF-07, RF-08, RF-16, RNF-05.
- Escenaris: persistència de GS-03, GS-07, GS-08, GS-09 i GS-44.

**Accions:**

- Implementar la inserció de moviments.
- Assignar identificadors automàtics i únics.
- Emmagatzemar els imports en cèntims.
- Associar cada moviment a la categoria corresponent.
- Utilitzar consultes SQL parametritzades.
- Integrar la validació abans de la inserció.
- Crear les proves de registre i persistència.

**Criteris de finalització:**

- Es poden emmagatzemar ingressos i despeses vàlids.
- Els moviments disposen d'identificadors únics.
- Els moviments invàlids no es registren.
- Les dades es conserven després de reiniciar l'aplicació.
- Les consultes SQL són parametritzades.
- Totes les proves finalitzen correctament.

### [x] T1.06 — Implementar la consulta de moviments

**Descripció:**

Implementar la recuperació dels moviments econòmics emmagatzemats i de les categories associades.

**Dependències:**

- T1.05.

**Traçabilitat:**

- Històries d'usuari: US-03, US-04, US-05.
- Requisits: RF-18, RF-19.
- Regles de negoci: RN-03, RN-09.
- Escenaris: consulta de dades de GS-22, GS-23 i GS-24.

**Accions:**

- Implementar la consulta de tots els moviments.
- Implementar la consulta d'un moviment per identificador.
- Recuperar el nom i el tipus de la categoria associada.
- Ordenar els moviments per data descendent.
- Ordenar els moviments amb la mateixa data per identificador descendent.
- Gestionar les consultes sense resultats.
- Crear les proves automatitzades corresponents.

**Criteris de finalització:**

- Es recuperen tots els moviments registrats.
- Cada moviment inclou la informació de la categoria.
- L'ordre dels moviments coincideix amb l'especificació.
- Les consultes sense resultats es gestionen correctament.
- Totes les proves finalitzen correctament.

### [x] T1.07 — Implementar el càlcul del resum econòmic

**Descripció:**

Implementar la lògica de càlcul dels totals econòmics i el format de presentació monetària.

**Dependències:**

- T1.06.

**Traçabilitat:**

- Històries d'usuari: US-06.
- Requisits: RF-21, RF-31, RF-32, RF-33, RF-35, RNF-16.
- Regles de negoci: RN-01, RN-04, RN-05, RN-06, RN-07, RN-08.
- Escenaris: càlcul de GS-35 a GS-39.

**Accions:**

- Calcular el total d'ingressos.
- Calcular el total de despeses.
- Calcular el saldo resultant.
- Gestionar el cas sense moviments.
- Implementar el format monetari en euros.
- Crear proves amb saldos positius, negatius i zero.
- Crear proves de precisió monetària.

**Criteris de finalització:**

- Els totals es calculen correctament.
- El saldo és igual als ingressos menys les despeses.
- Els imports es representen amb dos decimals i coma decimal.
- Els càlculs utilitzen nombres enters en cèntims.
- Totes les proves finalitzen correctament.

### [x] T1.08 — Implementar la pàgina principal

**Descripció:**

Crear la pàgina principal de StudyBudget amb el resum econòmic i el llistat de moviments.

**Dependències:**

- T1.07.

**Traçabilitat:**

- Històries d'usuari: US-03, US-06, US-08.
- Requisits: RF-18, RF-19, RF-20, RF-21, RF-34, RF-35, RNF-09, RNF-15.
- Escenaris: GS-22, GS-23, GS-24, GS-35, GS-36, GS-37, GS-38, GS-39, GS-45.

**Accions:**

- Crear la plantilla base de l'aplicació.
- Crear la capçalera amb el nom StudyBudget.
- Mostrar el total d'ingressos.
- Mostrar el total de despeses.
- Mostrar el saldo.
- Mostrar el llistat de moviments.
- Mostrar el missatge corresponent quan no existeixin moviments.
- Aplicar el format monetari especificat.
- Escapar les dades introduïdes per l'usuari.
- Crear les proves d'integració de la pàgina principal.

**Criteris de finalització:**

- La ruta principal retorna HTTP 200.
- El resum econòmic mostra els valors correctes.
- Els moviments es mostren amb totes les dades especificades.
- El llistat buit mostra el missatge corresponent.
- La informació introduïda per l'usuari es representa de manera segura.
- Totes les proves finalitzen correctament.

### [x] T1.09 — Implementar el formulari de registre

**Descripció:**

Crear el formulari web que permet introduir les dades d'un nou moviment econòmic.

**Dependències:**

- T1.08.

**Traçabilitat:**

- Històries d'usuari: US-01, US-02, US-08.
- Requisits: RF-04, RF-05, RF-38, RNF-09, RNF-11.
- Escenaris: GS-05, GS-06, GS-10.

**Accions:**

- Crear la ruta GET /moviments/nou.
- Crear la plantilla del formulari.
- Incorporar el selector del tipus de moviment.
- Incorporar els camps concepte, import, categoria i data.
- Mostrar les categories corresponents al tipus seleccionat.
- Implementar la selecció dinàmica de categories amb JavaScript Vanilla.
- Incorporar l'acció de desar.
- Incorporar l'acció de cancel·lar.
- Afegir l'accés al formulari des de la pàgina principal.
- Crear les proves automatitzables del formulari.
- Verificar manualment el canvi dinàmic de categories.

**Criteris de finalització:**

- El formulari és accessible des de la pàgina principal.
- Tots els camps especificats són visibles.
- El selector mostra únicament les categories compatibles.
- Cancel·lar el formulari no modifica la base de dades.
- Les proves automatitzades i les comprovacions manuals són satisfactòries.

### [x] T1.10 — Integrar el registre de moviments

**Descripció:**

Connectar el formulari de registre amb la validació, la persistència i l'actualització del resum econòmic.

**Dependències:**

- T1.09.

**Traçabilitat:**

- Històries d'usuari: US-01, US-02, US-06.
- Requisits: RF-06 a RF-17, RF-36, RF-37, RNF-06, RNF-14.
- Escenaris: GS-07, GS-08, GS-09, GS-11 a GS-21, GS-40, GS-46.

**Accions:**

- Implementar la ruta POST /moviments/nou.
- Recuperar les dades enviades pel formulari.
- Executar la validació al servidor.
- Registrar els moviments vàlids.
- Rebutjar les dades invàlides sense modificar la base de dades.
- Mostrar els errors associats als camps incorrectes.
- Conservar els valors vàlids del formulari.
- Retornar HTTP 400 quan les dades siguin invàlides.
- Redirigir a la pàgina principal amb HTTP 303 quan el registre sigui correcte.
- Mostrar un missatge de confirmació.
- Verificar l'actualització del resum econòmic.
- Crear les proves d'integració corresponents.

**Criteris de finalització:**

- Es poden registrar ingressos i despeses des del navegador.
- Les dades invàlides no es registren.
- Els errors es mostren correctament.
- El resum econòmic s'actualitza després del registre.
- El comportament coincideix amb el diagrama de seqüència.
- Totes les proves finalitzen correctament.

### [x] T1.11 — Implementar l'edició de moviments

**Descripció:**

Permetre consultar i modificar les dades d'un moviment econòmic existent.

**Dependències:**

- T1.10.

**Traçabilitat:**

- Històries d'usuari: US-04, US-06.
- Requisits: RF-05, RF-09 a RF-17, RF-22 a RF-25, RF-36, RF-37, RF-38.
- Escenaris: GS-25 a GS-30, GS-41, GS-43.

**Accions:**

- Implementar l'actualització de moviments a SQLite.
- Implementar la ruta GET /moviments/id/editar.
- Implementar la ruta POST /moviments/id/editar.
- Incorporar l'acció d'edició al llistat.
- Reutilitzar el formulari i la lògica de validació.
- Mostrar els valors actuals del moviment.
- Permetre modificar tots els camps especificats.
- Conservar l'identificador original.
- Gestionar els moviments inexistents amb HTTP 404.
- Rebutjar les modificacions invàlides.
- Permetre cancel·lar l'edició.
- Mostrar la confirmació i actualitzar el resum.
- Crear les proves automatitzades corresponents.

**Criteris de finalització:**

- Es poden modificar els moviments existents.
- Les modificacions vàlides es conserven a SQLite.
- Les modificacions invàlides no alteren les dades originals.
- Els moviments inexistents retornen HTTP 404.
- Cancel·lar l'edició no modifica les dades.
- El resum econòmic s'actualitza correctament.
- Totes les proves finalitzen correctament.

### [x] T1.12 — Implementar l'eliminació de moviments

**Descripció:**

Permetre eliminar moviments econòmics després d'una confirmació explícita de l'usuari.

**Dependències:**

- T1.11.

**Traçabilitat:**

- Històries d'usuari: US-05, US-06.
- Requisits: RF-26 a RF-30, RF-36, RF-37, RNF-14.
- Escenaris: GS-31 a GS-34, GS-42.

**Accions:**

- Implementar l'eliminació de moviments a SQLite.
- Incorporar l'acció d'eliminació al llistat.
- Implementar la ruta GET /moviments/id/eliminar.
- Crear la pantalla de confirmació.
- Identificar el moviment que es vol eliminar.
- Implementar la ruta POST /moviments/id/eliminar.
- Permetre confirmar o cancel·lar l'operació.
- Gestionar els moviments inexistents amb HTTP 404.
- Mostrar la confirmació i actualitzar el resum.
- Crear les proves automatitzades corresponents.

**Criteris de finalització:**

- Es poden eliminar moviments existents.
- Les peticions GET no eliminen moviments.
- Només s'elimina el moviment seleccionat.
- Cancel·lar l'operació conserva les dades.
- Els moviments inexistents retornen HTTP 404.
- El resum econòmic s'actualitza correctament.
- Totes les proves finalitzen correctament.

### [x] T1.13 — Millorar el disseny i l'accessibilitat

**Descripció:**

Aplicar un disseny visual coherent, professional i adaptable a les pantalles del primer increment.

**Dependències:**

- T1.12.

**Traçabilitat:**

- Històries d'usuari: US-08.
- Requisits: RNF-03, RNF-09, RNF-10, RNF-11.
- Escenaris: GS-48, GS-49.
- Verificacions: VT-03, VT-04.

**Accions:**

- Definir una paleta de colors coherent.
- Millorar la capçalera i la navegació.
- Presentar els totals econòmics mitjançant indicadors visuals.
- Millorar la llegibilitat del llistat de moviments.
- Unificar el disseny dels formularis.
- Diferenciar visualment els ingressos i les despeses sense dependre exclusivament del color.
- Adaptar la interfície a diferents amplades de pantalla.
- Comprovar les etiquetes dels formularis.
- Garantir la navegació mitjançant el teclat.
- Revisar els textos de la interfície.
- Executar les comprovacions manuals i les proves de regressió.

**Criteris de finalització:**

- La interfície presenta un disseny coherent.
- La pàgina és utilitzable a 360, 768 i 1440 píxels.
- No existeix desbordament horitzontal de la pàgina.
- Els controls són accessibles mitjançant el teclat.
- Els textos de la interfície estan en català.
- No s'han introduït regressions funcionals.
- L'equip ha verificat manualment GS-48 i GS-49.

### [x] T1.14 — Verificar la seguretat i la integritat

**Descripció:**

Verificar transversalment les restriccions de seguretat, persistència i integritat del primer increment.

**Dependències:**

- T1.13.

**Traçabilitat:**

- Requisits: RF-03, RF-16, RNF-04, RNF-05, RNF-06, RNF-07, RNF-14, RNF-15, RNF-16.
- Escenaris: GS-04, GS-44, GS-45, GS-46, GS-47, GS-50.
- Verificacions: VT-07.

**Accions:**

- Revisar les consultes SQL parametritzades.
- Comprovar la integritat referencial.
- Verificar el tractament segur de les dades introduïdes per l'usuari.
- Verificar la validació de peticions directes al servidor.
- Comprovar que les peticions GET no modifiquen les dades.
- Verificar l'aïllament de les bases de dades de prova.
- Revisar la precisió dels càlculs monetaris.
- Completar les proves de seguretat i integritat que encara no estiguin cobertes.
- Executar totes les proves de regressió.

**Criteris de finalització:**

- Totes les restriccions de seguretat especificades es compleixen.
- Les dades persistents mantenen la seva integritat.
- Les proves no modifiquen la base de dades real.
- Les consultes i els càlculs respecten les restriccions tècniques.
- Totes les proves finalitzen correctament.

### [x] T1.15 — Validar i tancar l'increment 1

**Descripció:**

Verificar el compliment complet de l'especificació de l'increment 1 abans de començar l'increment següent.

**Dependències:**

- T1.14.

**Traçabilitat:**

- Històries d'usuari: US-01 a US-08.
- Requisits: RF-01 a RF-38.
- Requisits no funcionals: RNF-01 a RNF-16.
- Escenaris: GS-01 a GS-50.
- Verificacions: VT-01 a VT-07.

**Accions:**

- Executar totes les proves automatitzades amb pytest.
- Revisar la traçabilitat entre els requisits i les proves.
- Comprovar els escenaris Gherkin verificats manualment.
- Executar l'aplicació dins del Dev Container.
- Verificar manualment el registre, la consulta, l'edició i l'eliminació de moviments.
- Comprovar el resum econòmic.
- Comprovar la persistència després de reiniciar l'aplicació.
- Revisar la coherència entre els models Mermaid i la implementació.
- Revisar l'organització del codi.
- Revisar l'historial de commits.
- Documentar els resultats reals de la validació.
- Actualitzar l'estat de l'increment amb l'autorització de l'equip.

**Criteris de finalització:**

- Tots els requisits de l'increment estan verificats.
- Tots els escenaris d'acceptació estan coberts mitjançant proves automatitzades o comprovacions manuals justificades.
- Totes les verificacions tècniques són satisfactòries.
- Totes les proves pytest finalitzen correctament.
- Totes les tasques anteriors estan completades.
- L'aplicació funciona correctament dins del Dev Container.
- L'equip ha aprovat el resultat de l'increment.
- No s'han implementat funcionalitats de l'increment 2.

**Resultats de la validació (2026-12-17):**

- Resultat global: satisfactòria; l'equip ha aprovat el primer increment i n'ha autoritzat el tancament.
- Comprovacions automatitzades: `python3 -m pytest -v` → 84 passed, 0 failed; arrencada de l'aplicació al Dev Container; historial incremental revisat; models Mermaid coherents; cap funcionalitat de l'increment 2 a `src/`.
- Comprovacions manuals de l'equip: registre, consulta, edició i eliminació de moviments; actualització del resum; persistència després de reiniciar; GS-06, GS-10, GS-30, GS-33, GS-48 i GS-49.
- Verificacions tècniques VT-01 a VT-07: satisfactòries; el detall, amb la distinció entre comprovacions automatitzades, manuals i documentals, està registrat a `SPECIFICATIONS.md`, secció 5.11.

## Increment 2 — Planificació i anàlisi econòmica

Versió de l'especificació: 2.0.

Estat: pendent de desenvolupament.

### Objectiu

Ampliar StudyBudget amb filtres, resum mensual, gràfics, pressupostos, objectius d'estalvi, aportacions i exportació CSV, conservant les funcionalitats i dades de l'increment 1.

### Tasques d'Execució

Prerequisit: increment 1 completat i validat per l'equip. Les referències parcials a escenaris indiquen proves unitàries o de persistència; els escenaris complets es verifiquen quan existeix la interfície corresponent. Cada tasca requereix pytest complet, revisió de canvis i un commit independent. Les revisions conjuntes es fan després de T2.05, T2.10, T2.15 i T2.20. No es marca una tasca com a completada si hi ha comprovacions aplicables pendents.

### [x] T2.01 — Ampliacio de la base de dades

**Dependències:**

- T1.15.

**Traçabilitat:**

- Històries d'usuari: US-07, US-12, US-14, US-15.
- Requisits: RF-39; RNF-04, RNF-17.
- Escenaris i verificacions: GS-51, GS-93, GS-97; VT-09.

**Accions:**

- Crear les tres entitats segons el model Mermaid, amb restriccions i claus foranes; inicialitzar de manera idempotent sense recrear taules antigues.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Una base antiga temporal conserva moviments i categories després de dues inicialitzacions; una aportació òrfena és rebutjada.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.01 ampliacio de la base de dades`

### [ ] T2.02 — Validacio dels filtres

**Dependències:**

- T2.01.

**Traçabilitat:**

- Històries d'usuari: US-09, US-10, US-12, US-13, US-17.
- Requisits: RF-45, RF-51; RNF-05, RNF-06.
- Escenaris i verificacions: GS-57, GS-63 (validació unitària).

**Accions:**

- Implementar validació reutilitzable de mes gregorià YYYY-MM, tipus i categoria existent i compatible; distingir mes absent de mes explícit invàlid segons el contracte.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Proves unitàries de valors vàlids, absents, incompatibles i invàlids, inclosos identificadors fora de rang.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.02 validacio dels filtres`

### [ ] T2.03 — Consulta filtrada de moviments

**Dependències:**

- T2.02.

**Traçabilitat:**

- Històries d'usuari: US-09.
- Requisits: RF-41 a RF-44; RNF-05.
- Escenaris i verificacions: GS-53 a GS-56 (persistència).

**Accions:**

- Ampliar la consulta de moviments amb filtres opcionals combinats mitjançant SQL parametritzat i ordre RN-09.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Els filtres individuals i combinats retornen exactament la intersecció esperada, sense modificar dades.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.03 consulta filtrada de moviments`

### [ ] T2.04 — Interficie de filtratge

**Dependències:**

- T2.03.

**Traçabilitat:**

- Històries d'usuari: US-09, US-06.
- Requisits: RF-40 a RF-47, RF-34.
- Escenaris i verificacions: GS-52 a GS-59, GS-100.

**Accions:**

- Integrar els filtres a GET /, conservar seleccions, mostrar errors HTTP 400, restabliment i missatge buit; mantenir totals globals.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Proves HTTP dels filtres i totals globals; controls i restabliment verificats al navegador quan calgui.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.04 interficie de filtratge`

### [ ] T2.05 — Calcul del resum mensual

**Dependències:**

- T2.04.

**Traçabilitat:**

- Històries d'usuari: US-10.
- Requisits: RF-49, RF-50; RNF-16.
- Escenaris i verificacions: GS-61, GS-62 (càlcul).

**Accions:**

- Implementar agregacions mensuals d’ingressos, despeses i saldo en cèntims.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Els totals exclouen altres mesos, admeten saldo negatiu i són zero en mesos buits.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.05 calcul del resum mensual`

### [ ] T2.06 — Interficie del resum mensual

**Dependències:**

- T2.05.

**Traçabilitat:**

- Històries d'usuari: US-10.
- Requisits: RF-48 a RF-51.
- Escenaris i verificacions: GS-60 a GS-63.

**Accions:**

- Implementar GET /resum, selector de mes, mes local actual per defecte, totals i error HTTP 400; afegir navegació.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- El resum mostra el mes correcte, els tres totals i els errors especificats.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.06 interficie del resum mensual`

### [ ] T2.07 — Grafic de despeses

**Dependències:**

- T2.06.

**Traçabilitat:**

- Històries d'usuari: US-11.
- Requisits: RF-52 a RF-54; RNF-18.
- Escenaris i verificacions: GS-64 a GS-66; GS-94 (gràfic).

**Accions:**

- Agrupar despeses del mes per categoria i representar barres amb nom, import i percentatge segons RN-17, sense dependències externes.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- No inclou ingressos ni categories sense despesa; mostra alternativa textual i missatge buit.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.07 grafic de despeses`

### [ ] T2.08 — Persistencia dels pressupostos

**Dependències:**

- T2.07.

**Traçabilitat:**

- Històries d'usuari: US-12.
- Requisits: RF-55 a RF-57; RNF-16, RNF-20.
- Escenaris i verificacions: GS-67 a GS-69 (persistència i validació).

**Accions:**

- Implementar consulta per mes, validació del límit i desament transaccional amb creació o actualització exclusiva del mes.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Un pressupost per mes, imports exactes i cap canvi davant dades invàlides.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.08 persistencia dels pressupostos`

### [ ] T2.09 — Formulari de pressupost

**Dependències:**

- T2.08.

**Traçabilitat:**

- Històries d'usuari: US-12.
- Requisits: RF-51, RF-55 a RF-57, RF-73, RF-80.
- Escenaris i verificacions: GS-67 a GS-69; GS-85, GS-92 (pressupost).

**Accions:**

- Implementar GET i POST /pressupost, formulari preemplenat, errors de camp, cancel·lació i redirecció 303 al resum del mes amb confirmació.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- El formulari crea i actualitza el pressupost, conserva camps vàlids i cancel·la sense canvis.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.09 formulari de pressupost`

### [ ] T2.10 — Estat i avisos del pressupost

**Dependències:**

- T2.09.

**Traçabilitat:**

- Històries d'usuari: US-10, US-11, US-13.
- Requisits: RF-58 a RF-62.
- Escenaris i verificacions: GS-70 a GS-74.

**Accions:**

- Integrar al resum el límit, despesa, restant i estats segons RN-13; recalcular totals, gràfic i pressupost després de canvis de moviments.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Es verifiquen absència, despesa inferior, igual i superior al límit, i actualització després de CRUD.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.10 estat i avisos del pressupost`

### [ ] T2.11 — Creacio i consulta d objectius

**Dependències:**

- T2.10.

**Traçabilitat:**

- Històries d'usuari: US-14, US-16.
- Requisits: RF-63 a RF-65, RF-73, RF-80.
- Escenaris i verificacions: GS-75 a GS-77; GS-85, GS-92 (creació).

**Accions:**

- Implementar persistència, validació, llista i formulari de creació; mostrar imports i progrés inicial zero, ordre i missatge buit.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Creació vàlida amb 303 i confirmació; errors 400 sense canvis; llista ordenada i cancel·lació correcta.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.11 creacio i consulta d objectius`

### [ ] T2.12 — Edicio d objectius

**Dependències:**

- T2.11.

**Traçabilitat:**

- Històries d'usuari: US-14.
- Requisits: RF-64, RF-66, RF-72, RF-73, RF-80.
- Escenaris i verificacions: GS-76, GS-78; GS-84, GS-85, GS-92 (edició).

**Accions:**

- Implementar detall bàsic i formulari preemplenat, actualització de nom i import preservant identificador i aportacions, errors i cancel·lació.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Edició correcta amb 303, errors 400, recursos inexistents 404 i aportacions intactes.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.12 edicio d objectius`

### [ ] T2.13 — Eliminacio d objectius

**Dependències:**

- T2.12.

**Traçabilitat:**

- Històries d'usuari: US-14, US-15.
- Requisits: RF-67, RF-72, RF-73, RF-80; RNF-20.
- Escenaris i verificacions: GS-79; GS-84, GS-85, GS-92 (eliminació objectiu).

**Accions:**

- Implementar confirmació explícita que informa de les aportacions associades i eliminació transaccional per POST.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Només desapareixen l’objectiu seleccionat i les seves aportacions; GET i cancel·lació no modifiquen dades; 404 quan correspon.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.13 eliminacio d objectius`

### [ ] T2.14 — Registre i consulta d aportacions

**Dependències:**

- T2.13.

**Traçabilitat:**

- Històries d'usuari: US-15.
- Requisits: RF-68 a RF-70, RF-72, RF-73, RF-80.
- Escenaris i verificacions: GS-80 a GS-82; GS-84, GS-85, GS-92 (registre).

**Accions:**

- Implementar persistència i formulari d’aportació amb import i data, validació i llista al detall amb ordre i missatge buit.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Aportacions vinculades al seu objectiu, errors 400/404, cancel·lació i confirmació 303; cap canvi en moviments.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.14 registre i consulta d aportacions`

### [ ] T2.15 — Eliminacio d aportacions

**Dependències:**

- T2.14.

**Traçabilitat:**

- Històries d'usuari: US-15.
- Requisits: RF-71 a RF-73, RF-80; RNF-20.
- Escenaris i verificacions: GS-83 a GS-85, GS-92 (eliminació aportació).

**Accions:**

- Implementar confirmació i POST d’eliminació, comprovant pertinença a l’objectiu i existència dels recursos.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Només s’elimina l’aportació seleccionada; recursos inexistents o incompatibles donen 404; cancel·lació conserva dades.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.15 eliminacio d aportacions`

### [ ] T2.16 — Progres dels objectius d estalvi

**Dependències:**

- T2.15.

**Traçabilitat:**

- Històries d'usuari: US-15, US-16.
- Requisits: RF-65, RF-74 a RF-76; RNF-16, RNF-18.
- Escenaris i verificacions: GS-77, GS-86 a GS-88, GS-94, GS-99.

**Accions:**

- Calcular estalvi i percentatge segons RN-15, integrar llista i detall, barra limitada al 100% i percentatge real, recalcular després de canvis.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Proves de zero, progrés parcial, 100%, superació, precisió i independència del saldo; alternativa textual.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.16 progres dels objectius d estalvi`

### [ ] T2.17 — Exportacio CSV

**Dependències:**

- T2.16.

**Traçabilitat:**

- Històries d'usuari: US-17.
- Requisits: RF-45, RF-78, RF-79; RNF-19.
- Escenaris i verificacions: GS-90, GS-91, GS-95.

**Accions:**

- Implementar GET /moviments/exportar reutilitzant filtres i ordre; aplicar contracte CSV, BOM, escapament i protecció de fórmules; enllaç amb filtres actius.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- CSV llegible amb mòdul csv, capçalera exacta, imports i dates correctes, exportació buida i errors de filtre 400; dades originals intactes.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `feat: T2.17 exportacio csv`

### [ ] T2.18 — Disseny i accessibilitat

**Dependències:**

- T2.17.

**Traçabilitat:**

- Històries d'usuari: US-08 a US-17.
- Requisits: RNF-03, RNF-09 a RNF-11, RNF-18.
- Escenaris i verificacions: GS-94, GS-98; VT-10.

**Accions:**

- Unificar navegació, formularis, gràfics, taules i estats amb el disseny existent; verificar etiquetes, focus, teclat i amplades 360/768/1440.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Comprovacions manuals documentades, sense desbordament de pàgina ni informació dependent només del color; regressió correcta.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `style: T2.18 disseny i accessibilitat`

### [ ] T2.19 — Integritat persistencia i regressio

**Dependències:**

- T2.18.

**Traçabilitat:**

- Històries d'usuari: US-07, US-09 a US-17.
- Requisits: RF-77; RNF-04 a RNF-08, RNF-14 a RNF-20.
- Escenaris i verificacions: GS-89, GS-93 a GS-97, GS-99, GS-100; VT-08, VT-09, VT-11.

**Accions:**

- Verificar persistència després de reiniciar, migració, transaccions, GET sense canvis, SQL parametritzat, escapament HTML, precisió, CSV i aïllament de proves; completar proves mancants.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Les 84 proves de referència i les noves passen; qualsevol adaptació queda justificada sense relaxar criteris; integritat i persistència verificades.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `test: T2.19 integritat persistencia i regressio`

### [ ] T2.20 — Validacio i tancament de l increment 2

**Dependències:**

- T2.19.

**Traçabilitat:**

- Històries d'usuari: US-01 a US-17.
- Requisits: RF-01 a RF-80; RNF-01 a RNF-20.
- Escenaris i verificacions: GS-01 a GS-100; VT-01 a VT-12.

**Accions:**

- Revisar traçabilitat, Mermaid, historial Git, execució al Dev Container, proves i comprovacions manuals; documentar resultats reals i sol·licitar aprovació de l’equip abans de tancar.
- Crear o ampliar les proves automatitzades aplicables i executar tota la suite pytest.

**Criteris de finalització:**

- Tots els criteris de 5.14 satisfets; aprovació explícita abans de modificar l’estat i l’historial de SPECIFICATIONS.md; cap verificació pendent declarada superada.
- Totes les proves pytest finalitzen correctament i es respecten AGENTS.md i SPECIFICATIONS.md.

**Commit proposat:** `docs: T2.20 validacio i tancament de l increment 2`
