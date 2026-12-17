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

Estat: planificat, pendent d'especificació detallada.

### Objectiu

Ampliar les funcionalitats del primer increment per facilitar l'anàlisi econòmica, la planificació pressupostària i la gestió dels objectius d'estalvi.

### Funcionalitats previstes

- Filtratge de moviments per mes, tipus i categoria.
- Resum econòmic mensual.
- Gràfics de distribució de despeses.
- Configuració del pressupost mensual.
- Avisos de superació del pressupost.
- Gestió d'objectius d'estalvi.
- Registre d'aportacions als objectius.
- Consulta del progrés d'estalvi.
- Exportació de moviments a CSV.
- Ampliació de les proves automatitzades.
- Millora de la interfície web.

### Tasques d'Execució

Les tasques del segon increment es definiran després de completar i validar l'increment 1.

Abans de començar el desenvolupament de l'increment 2, l'equip haurà d'actualitzar SPECIFICATIONS.md amb les noves històries d'usuari, els requisits SOPHIST, els models Mermaid i els escenaris Gherkin.

Posteriorment, es definiran les tasques atòmiques corresponents amb les seves dependències, traçabilitat i criteris de finalització.