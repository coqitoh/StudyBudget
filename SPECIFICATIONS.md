# SPECIFICATIONS.md — StudyBudget (v1.1)

## 1. Visió General

### 1.1. Descripció del sistema

StudyBudget és una aplicació web de gestió econòmica personal orientada principalment a estudiants universitaris que necessiten controlar els seus ingressos, despeses, pressupostos i objectius d'estalvi.

L'aplicació permet centralitzar la informació econòmica de l'usuari, facilitar la consulta dels moviments registrats i proporcionar indicadors que ajudin a prendre decisions sobre la gestió dels diners.

El sistema es desenvolupa mitjançant la metodologia Spec-Driven Development (SDD), utilitzant Python, Flask, SQLite3, HTML5, CSS3, Jinja2 i JavaScript Vanilla.

### 1.2. Usuaris del sistema

L'actor principal és l'estudiant que vol gestionar la seva economia personal.

L'aplicació està concebuda per a un ús individual i local. No inclou autenticació, registre de comptes, connexions amb entitats bancàries ni gestió simultània de diferents usuaris.

### 1.3. Objectius

- Facilitar el registre dels ingressos i les despeses.
- Classificar els moviments econòmics per categories.
- Consultar i modificar els moviments registrats.
- Conèixer el saldo econòmic disponible.
- Garantir la persistència i la integritat de les dades.
- Facilitar la planificació econòmica i l'estalvi personal.
- Proporcionar una experiència d'usuari senzilla i professional.

### 1.4. Planificació dels increments

#### Increment 1 — Gestió econòmica bàsica

Estat: completat i validat.

Funcionalitats:

- Registre d'ingressos i despeses.
- Consulta dels moviments econòmics.
- Edició dels moviments.
- Eliminació dels moviments.
- Classificació mitjançant categories predefinides.
- Càlcul del total d'ingressos, del total de despeses i del saldo.
- Persistència de les dades amb SQLite3.
- Validació de les dades introduïdes.
- Interfície web adaptable.
- Proves automatitzades amb pytest.

#### Increment 2 — Planificació i anàlisi econòmica

Estat: planificat, pendent d'especificació detallada.

Funcionalitats previstes:

- Filtratge de moviments per mes, tipus i categoria.
- Resum econòmic mensual.
- Representació gràfica de les despeses per categoria.
- Configuració del pressupost mensual.
- Avisos de superació del pressupost.
- Gestió d'objectius d'estalvi.
- Registre d'aportacions als objectius.
- Consulta del progrés d'estalvi.
- Exportació dels moviments a CSV.

Les funcionalitats del segon increment no s'han d'implementar fins que els seus requisits, models, escenaris d'acceptació i tasques estiguin especificats i aprovats.

### 1.5. Historial de versions

- Versió 1.0: especificació inicial de la gestió econòmica bàsica corresponent a l'increment 1.
- Versió 1.1: tancament i validació de l'increment 1; documentació dels resultats de les verificacions tècniques VT-01 a VT-07.

## 2. User Stories (Històries d'Usuari)

### US-01 — Registrar despeses

Com a estudiant, vull registrar les meves despeses amb el concepte, l'import, la categoria i la data, per controlar en què gasto els meus diners.

Increment: 1.

### US-02 — Registrar ingressos

Com a estudiant, vull registrar els meus ingressos amb el concepte, l'import, la categoria i la data, per conèixer els diners que rebo.

Increment: 1.

### US-03 — Consultar moviments

Com a estudiant, vull consultar tots els ingressos i les despeses registrats, per revisar la meva activitat econòmica.

Increment: 1.

### US-04 — Editar moviments

Com a estudiant, vull modificar els moviments registrats, per corregir possibles errors en les dades.

Increment: 1.

### US-05 — Eliminar moviments

Com a estudiant, vull eliminar els moviments incorrectes o innecessaris, per mantenir la informació econòmica actualitzada.

Increment: 1.

### US-06 — Consultar el resum econòmic

Com a estudiant, vull consultar el total dels meus ingressos, el total de les meves despeses i el saldo resultant, per conèixer la meva situació econòmica.

Increment: 1.

### US-07 — Conservar les dades

Com a estudiant, vull que els meus moviments es conservin quan tanco l'aplicació, per poder recuperar la informació en sessions posteriors.

Increment: 1.

### US-08 — Utilitzar una interfície accessible

Com a estudiant, vull utilitzar una interfície clara i adaptable a diferents dispositius, per gestionar la meva economia de manera còmoda.

Increment: 1.

## 3. Models (Mermaid)

### 3.1. Model de dades — Diagrama de classes

El model de dades representa les entitats persistents del primer increment, els seus atributs, els tipus de dades, les claus i les relacions.

```mermaid
classDiagram
    direction LR

    class Categoria {
        +INTEGER id PK
        +TEXT nom
        +TEXT tipus
    }

    class Moviment {
        +INTEGER id PK
        +TEXT concepte
        +INTEGER import_centims
        +TEXT data
        +INTEGER categoria_id FK
    }

    Categoria "1" -- "0..*" Moviment : classifica
```

#### Entitat Categoria

Representa una classificació dels moviments econòmics.

Atributs:

- id: INTEGER. Clau primària generada automàticament.
- nom: TEXT. Obligatori i no buit.
- tipus: TEXT. Obligatori. Els valors permesos són INGRES i DESPESA.

La combinació dels atributs nom i tipus ha de ser única.

#### Entitat Moviment

Representa un ingrés o una despesa econòmica.

Atributs:

- id: INTEGER. Clau primària generada automàticament.
- concepte: TEXT. Obligatori. Entre 1 i 100 caràcters després d'eliminar els espais inicials i finals.
- import_centims: INTEGER. Obligatori. Nombre enter entre 1 i 99999999.
- data: TEXT. Obligatori. Data vàlida en format YYYY-MM-DD.
- categoria_id: INTEGER. Clau forana obligatòria que referencia Categoria.id.

El tipus del moviment es determina mitjançant el tipus de la categoria associada. No es duplica aquest atribut a la taula Moviment.

#### Cardinalitats i integritat

- Cada moviment pertany exactament a una categoria.
- Una categoria pot classificar zero, un o diversos moviments.
- No poden existir moviments associats a categories inexistents.
- Les categories predefinides no es poden modificar ni eliminar des de la interfície del primer increment.
- La integritat referencial s'ha de garantir mitjançant les restriccions de claus foranes de SQLite.

#### Categories inicials

Categories de tipus DESPESA:

- Menjar.
- Transport.
- Estudis.
- Oci.
- Habitatge.
- Altres despeses.

Categories de tipus INGRES:

- Sou.
- Beca.
- Ajuda familiar.
- Altres ingressos.

Les categories es creen automàticament durant la inicialització de la base de dades.

### 3.2. Model d'interacció — Diagrama de seqüència

El diagrama següent representa el procés de registre d'un moviment econòmic, incloent-hi la validació, la persistència i l'actualització del resum.

```mermaid
sequenceDiagram
    actor U as Estudiant
    participant N as Navegador
    participant F as Aplicacio Flask
    participant V as Validador
    participant P as Persistencia
    participant BD as SQLite

    U->>N: Accedir a nou moviment
    N->>F: GET /moviments/nou
    F->>P: Consultar categories
    P->>BD: SELECT categories
    BD-->>P: Categories disponibles
    P-->>F: Llista de categories
    F-->>N: Formulari de registre
    N-->>U: Mostrar formulari

    U->>N: Introduir i enviar dades
    N->>F: POST /moviments/nou
    F->>V: Validar camps del moviment
    V->>P: Consultar categoria seleccionada
    P->>BD: SELECT categoria per ID
    BD-->>P: Categoria o resultat buit
    P-->>V: Resultat de la consulta

    alt Dades invalides
        V-->>F: Errors de validacio
        F-->>N: HTTP 400 i formulari amb errors
        N-->>U: Mostrar errors i conservar dades
    else Dades valides
        V-->>F: Moviment validat
        F->>P: Registrar moviment
        P->>BD: INSERT parametritzat
        BD-->>P: Identificador generat
        P->>BD: COMMIT
        BD-->>P: Confirmacio
        P-->>F: Moviment registrat
        F-->>N: HTTP 303 cap a /
        N->>F: GET /
        F->>P: Consultar moviments i totals
        P->>BD: SELECT moviments i agregacions
        BD-->>P: Moviments i totals
        P-->>F: Informacio economica
        F-->>N: HTTP 200 i resum actualitzat
        N-->>U: Mostrar confirmacio i resum
    end
```

Aquest model està relacionat amb les històries US-01, US-02, US-03 i US-06.

### 3.3. Regles de negoci

- RN-01: Els imports monetaris es representen internament mitjançant nombres enters en cèntims.
- RN-02: Tots els imports dels moviments han de ser estrictament positius.
- RN-03: El tipus del moviment es determina a partir de la categoria associada.
- RN-04: El total d'ingressos és la suma dels imports dels moviments classificats com a INGRES.
- RN-05: El total de despeses és la suma dels imports dels moviments classificats com a DESPESA.
- RN-06: El saldo és el total d'ingressos menys el total de despeses.
- RN-07: El saldo pot ser positiu, negatiu o zero.
- RN-08: Els imports es mostren en euros, amb dos decimals i coma com a separador decimal.
- RN-09: Els moviments s'ordenen per data descendent i, en cas d'empat, per identificador descendent.

## 4. Requisits

### 4.1. Patró de redacció SOPHIST

Els requisits es redacten mitjançant els patrons següents:

Requisit d'acció autònoma del sistema:

[Condició], el sistema haurà de [verb d'acció] [objecte] [complements].

Requisit d'interacció amb l'usuari:

[Condició], el sistema haurà de proporcionar a l'usuari la possibilitat de [verb d'acció] [objecte] [complements].

L'expressió "haurà de" indica que el requisit és obligatori.

Cada requisit disposa d'un identificador únic i està associat a una o diverses històries d'usuari.

### 4.2. Requisits funcionals — Increment 1

#### Persistència i inicialització

**RF-01 — Inicialització de la base de dades**

Quan s'iniciï l'aplicació i la base de dades no existeixi, el sistema haurà de crear una base de dades SQLite amb les entitats i restriccions definides al model de dades.

Traçabilitat: US-07.

**RF-02 — Inicialització de categories**

Quan s'inicialitzi la base de dades, el sistema haurà de crear les categories predefinides que encara no existeixin.

Traçabilitat: US-01, US-02, US-07.

**RF-03 — Conservació de la informació**

Quan s'iniciï l'aplicació i la base de dades ja existeixi, el sistema haurà de conservar els moviments i les categories prèviament emmagatzemats.

Traçabilitat: US-07.

#### Registre de moviments

**RF-04 — Formulari de registre**

El sistema haurà de proporcionar a l'usuari la possibilitat d'introduir el tipus, el concepte, l'import, la categoria i la data d'un nou moviment econòmic.

Traçabilitat: US-01, US-02.

**RF-05 — Selecció de categories**

Quan l'usuari seleccioni el tipus d'un moviment, el sistema haurà de mostrar únicament les categories corresponents al tipus seleccionat.

Traçabilitat: US-01, US-02, US-04.

**RF-06 — Registre d'una despesa**

Quan l'usuari enviï un formulari de registre de despesa amb dades vàlides, el sistema haurà d'emmagatzemar un nou moviment associat a una categoria de tipus DESPESA.

Traçabilitat: US-01.

**RF-07 — Registre d'un ingrés**

Quan l'usuari enviï un formulari de registre d'ingrés amb dades vàlides, el sistema haurà d'emmagatzemar un nou moviment associat a una categoria de tipus INGRES.

Traçabilitat: US-02.

**RF-08 — Identificació dels moviments**

Quan es registri un moviment, el sistema haurà d'assignar-li un identificador enter positiu i únic generat automàticament.

Traçabilitat: US-01, US-02.

#### Validació de dades

**RF-09 — Validació del concepte**

Quan l'usuari enviï un formulari de moviment, el sistema haurà de validar que el concepte contingui entre 1 i 100 caràcters després d'eliminar els espais inicials i finals.

Traçabilitat: US-01, US-02, US-04.

**RF-10 — Validació de l'import**

Quan l'usuari enviï un formulari de moviment, el sistema haurà de validar que l'import sigui un valor numèric comprès entre 0,01 i 999999,99 euros, amb un màxim de dos decimals i amb coma o punt com a separador decimal.

No s'admet la notació científica ni els valors numèrics especials.

Traçabilitat: US-01, US-02, US-04.

**RF-11 — Conversió monetària**

Quan es validi correctament l'import d'un moviment, el sistema haurà de convertir-lo a un nombre enter de cèntims sense arrodoniments ni pèrdues de precisió.

Traçabilitat: US-01, US-02, US-04, US-06.

**RF-12 — Validació del tipus**

Quan l'usuari enviï un formulari de moviment, el sistema haurà de validar que el tipus indicat sigui INGRES o DESPESA.

Traçabilitat: US-01, US-02, US-04.

**RF-13 — Validació de la categoria**

Quan l'usuari enviï un formulari de moviment, el sistema haurà de validar que la categoria seleccionada existeixi i correspongui al tipus indicat.

Traçabilitat: US-01, US-02, US-04.

**RF-14 — Validació de la data**

Quan l'usuari enviï un formulari de moviment, el sistema haurà de validar que la data correspongui a una data real del calendari gregorià i segueixi el format YYYY-MM-DD.

Traçabilitat: US-01, US-02, US-04.

**RF-15 — Comunicació d'errors**

Quan les dades d'un formulari de moviment siguin invàlides, el sistema haurà de mostrar els errors de validació associats als camps incorrectes.

Traçabilitat: US-01, US-02, US-04.

**RF-16 — Rebuig de dades invàlides**

Quan les dades d'un formulari de moviment siguin invàlides, el sistema haurà de rebutjar l'operació sense modificar la informació persistent.

Traçabilitat: US-01, US-02, US-04.

**RF-17 — Conservació del formulari**

Quan es rebutgi un formulari de moviment per errors de validació, el sistema haurà de conservar els valors vàlids introduïts per l'usuari.

Traçabilitat: US-01, US-02, US-04.

#### Consulta de moviments

**RF-18 — Llistat de moviments**

El sistema haurà de mostrar tots els moviments registrats amb el tipus, el concepte, l'import, la categoria i la data.

Traçabilitat: US-03.

**RF-19 — Ordenació de moviments**

Quan es mostri el llistat de moviments, el sistema haurà d'ordenar els moviments per data descendent i, en cas d'empat, per identificador descendent.

Traçabilitat: US-03.

**RF-20 — Llistat buit**

Quan no existeixin moviments registrats, el sistema haurà de mostrar el missatge "No hi ha moviments registrats.".

Traçabilitat: US-03.

**RF-21 — Format monetari**

Quan es mostri un import monetari, el sistema haurà de representar-lo en euros, amb dos decimals, coma com a separador decimal i el símbol €.

Traçabilitat: US-03, US-06.

#### Edició de moviments

**RF-22 — Accés a l'edició**

El sistema haurà de proporcionar a l'usuari la possibilitat d'accedir a un formulari d'edició per a cadascun dels moviments registrats.

Traçabilitat: US-04.

**RF-23 — Inicialització del formulari d'edició**

Quan l'usuari accedeixi al formulari d'edició d'un moviment existent, el sistema haurà de mostrar els valors actuals del moviment.

Traçabilitat: US-04.

**RF-24 — Modificació d'un moviment**

Quan l'usuari enviï un formulari d'edició amb dades vàlides, el sistema haurà d'actualitzar el tipus, el concepte, l'import, la categoria i la data del moviment seleccionat, mantenint el seu identificador original.

Traçabilitat: US-04.

**RF-25 — Edició d'un moviment inexistent**

Quan l'usuari sol·liciti consultar o editar un moviment inexistent, el sistema haurà de retornar una resposta HTTP 404 sense modificar les dades persistents.

Traçabilitat: US-04.

#### Eliminació de moviments

**RF-26 — Sol·licitud d'eliminació**

El sistema haurà de proporcionar a l'usuari la possibilitat de sol·licitar l'eliminació de cadascun dels moviments registrats.

Traçabilitat: US-05.

**RF-27 — Confirmació d'eliminació**

Quan l'usuari sol·liciti eliminar un moviment, el sistema haurà de demanar una confirmació explícita abans d'executar l'operació.

Traçabilitat: US-05.

**RF-28 — Eliminació confirmada**

Quan l'usuari confirmi l'eliminació d'un moviment existent, el sistema haurà d'eliminar exclusivament el moviment seleccionat.

Traçabilitat: US-05.

**RF-29 — Cancel·lació d'eliminació**

Quan l'usuari cancel·li una sol·licitud d'eliminació, el sistema haurà de conservar el moviment seleccionat.

Traçabilitat: US-05.

**RF-30 — Eliminació d'un moviment inexistent**

Quan l'usuari sol·liciti eliminar un moviment inexistent, el sistema haurà de retornar una resposta HTTP 404 sense modificar les dades persistents.

Traçabilitat: US-05.

#### Resum econòmic

**RF-31 — Total d'ingressos**

Quan l'usuari consulti el resum econòmic, el sistema haurà de calcular la suma dels imports de tots els moviments de tipus INGRES.

Traçabilitat: US-06.

**RF-32 — Total de despeses**

Quan l'usuari consulti el resum econòmic, el sistema haurà de calcular la suma dels imports de tots els moviments de tipus DESPESA.

Traçabilitat: US-06.

**RF-33 — Càlcul del saldo**

Quan l'usuari consulti el resum econòmic, el sistema haurà de calcular el saldo restant el total de despeses al total d'ingressos.

Traçabilitat: US-06.

**RF-34 — Presentació del resum**

El sistema haurà de mostrar a la pàgina principal el total d'ingressos, el total de despeses i el saldo resultant.

Traçabilitat: US-06.

**RF-35 — Resum sense moviments**

Quan no existeixin moviments registrats, el sistema haurà de mostrar un valor de 0,00 € per al total d'ingressos, el total de despeses i el saldo.

Traçabilitat: US-06.

**RF-36 — Actualització del resum**

Quan es registri, modifiqui o elimini un moviment correctament, el sistema haurà d'actualitzar el resum econòmic amb les dades persistents resultants.

Traçabilitat: US-01, US-02, US-04, US-05, US-06.

#### Navegació i comunicació

**RF-37 — Confirmació d'operacions**

Quan es completi correctament una operació de registre, edició o eliminació, el sistema haurà de mostrar un missatge de confirmació a la pàgina principal.

Traçabilitat: US-01, US-02, US-04, US-05.

**RF-38 — Cancel·lació de formularis**

El sistema haurà de proporcionar a l'usuari la possibilitat de cancel·lar els formularis de registre i edició i tornar a la pàgina principal sense modificar les dades persistents.

Traçabilitat: US-01, US-02, US-04, US-08.

### 4.3. Requisits no funcionals

**RNF-01 — Tecnologia del servidor**

El sistema haurà d'utilitzar Python 3.11 o superior i Flask per implementar el servidor web.

**RNF-02 — Tecnologia de persistència**

El sistema haurà d'utilitzar SQLite3 com a únic sistema de persistència.

**RNF-03 — Tecnologia de presentació**

El sistema haurà d'utilitzar HTML5, CSS3, Jinja2 i JavaScript Vanilla per implementar la interfície web.

**RNF-04 — Integritat referencial**

El sistema haurà de mantenir activades les restriccions de claus foranes en totes les connexions SQLite.

**RNF-05 — Seguretat de les consultes**

El sistema haurà d'utilitzar consultes SQL parametritzades per executar operacions que incorporin dades introduïdes per l'usuari.

**RNF-06 — Validació al servidor**

El sistema haurà de validar al servidor les dades rebudes dels formularis abans d'executar qualsevol modificació persistent.

**RNF-07 — Aïllament de les proves**

El sistema haurà de permetre executar les proves automatitzades amb bases de dades temporals independents de la base de dades real.

**RNF-08 — Automatització de proves**

El projecte haurà d'incloure proves automatitzades amb pytest que verifiquin els escenaris d'acceptació susceptibles d'automatització.

**RNF-09 — Internacionalització**

El sistema haurà de mostrar els textos, les etiquetes i els missatges de la interfície en català.

**RNF-10 — Adaptabilitat**

El sistema haurà de presentar una interfície utilitzable en amplades de pantalla compreses entre 360 i 1440 píxels, sense desbordament horitzontal de la pàgina.

Les taules de la interfície poden disposar de desplaçament horitzontal intern quan sigui necessari.

**RNF-11 — Accessibilitat**

El sistema haurà de proporcionar etiquetes associades als camps dels formularis, controls accessibles mitjançant el teclat i indicadors textuals que no depenguin exclusivament del color.

**RNF-12 — Mantenibilitat**

El sistema haurà de separar la lògica de negoci, la persistència, les rutes web i les plantilles de presentació.

**RNF-13 — Entorn d'execució**

El sistema haurà de permetre executar l'aplicació i les proves automatitzades dins del Dev Container del projecte.

**RNF-14 — Protecció de les operacions de modificació**

El sistema haurà d'utilitzar peticions HTTP POST per registrar, modificar i eliminar moviments.

Les peticions GET no han de modificar les dades persistents.

**RNF-15 — Tractament de dades de presentació**

El sistema haurà d'escapar les dades introduïdes per l'usuari abans de representar-les com a contingut HTML.

**RNF-16 — Precisió monetària**

El sistema haurà d'efectuar els càlculs monetaris mitjançant nombres enters en cèntims, sense utilitzar nombres de coma flotant.

### 4.4. Contracte de la interfície web

Rutes disponibles:

- GET / : mostrar el resum econòmic i els moviments.
- GET /moviments/nou : mostrar el formulari de registre.
- POST /moviments/nou : validar i registrar un moviment.
- GET /moviments/id/editar : mostrar el formulari d'edició.
- POST /moviments/id/editar : validar i actualitzar un moviment.
- GET /moviments/id/eliminar : mostrar la confirmació d'eliminació.
- POST /moviments/id/eliminar : eliminar el moviment confirmat.

El segment id representa l'identificador enter positiu del moviment.

Codis de resposta:

- HTTP 200: consulta o visualització correcta.
- HTTP 303: redirecció a la pàgina principal després d'una modificació correcta.
- HTTP 400: formulari invàlid.
- HTTP 404: moviment inexistent.
- HTTP 405: mètode HTTP no permès.

### 4.5. Missatges de validació

Concepte:

- Buit o només espais: "El concepte no pot estar buit."
- Més de 100 caràcters: "El concepte no pot superar els 100 caràcters."

Import:

- Format no numèric: "L'import no és vàlid."
- Zero o negatiu: "L'import ha de ser superior a zero."
- Més de dos decimals: "L'import ha de tenir com a màxim dos decimals."
- Superior a 999999,99 €: "L'import supera el màxim permès."

Tipus:

- Tipus desconegut: "El tipus de moviment no és vàlid."

Categoria:

- Categoria inexistent: "La categoria no existeix."
- Tipus incompatible: "La categoria no correspon al tipus de moviment."

Data:

- Format incorrecte: "La data ha de tenir el format YYYY-MM-DD."
- Data inexistent: "La data no és vàlida."

### 4.6. Estructura de la interfície

La pàgina principal ha d'incloure:

- Capçalera amb el nom StudyBudget.
- Indicador del total d'ingressos.
- Indicador del total de despeses.
- Indicador del saldo.
- Accés al formulari de nou moviment.
- Llistat dels moviments registrats.
- Accions d'edició i eliminació.
- Missatges de confirmació quan correspongui.

Els formularis de registre i edició han d'incloure:

- Selector del tipus de moviment.
- Camp del concepte.
- Camp de l'import en euros.
- Selector de categoria.
- Camp de data.
- Botó per desar.
- Acció per cancel·lar.
- Missatges de validació associats als camps.

La pantalla de confirmació d'eliminació ha d'identificar el moviment seleccionat i oferir les accions de confirmar i cancel·lar.

## 5. Criteris d'acceptació i proves (Gherkin scenarios)

Els escenaris següents defineixen el comportament observable esperat del primer increment.

Cada escenari disposa d'un identificador únic i de les etiquetes dels requisits que verifica.

Les proves automatitzades s'han d'executar sobre bases de dades temporals i independents.

### 5.1. Inicialització i persistència

```gherkin
Feature: Inicialització i persistència

  @GS-01 @RF-01 @RF-02 @RNF-02 @RNF-04
  Scenario: Inicialitzar una base de dades nova
    Given que no existeix la base de dades
    When s'inicia l'aplicació
    Then es crea la taula Categoria
    And es crea la taula Moviment
    And existeixen 6 categories de despesa
    And existeixen 4 categories d'ingrés
    And no existeix cap moviment
    And les claus foranes estan activades

  @GS-02 @RF-02 @RF-03
  Scenario: Reiniciar l'aplicació sense duplicar categories
    Given una base de dades inicialitzada amb 10 categories
    When es reinicia l'aplicació
    Then continuen existint exactament 10 categories

  @GS-03 @RF-03
  Scenario: Conservar els moviments entre sessions
    Given un moviment registrat de 850 cèntims
    When es tanca i es reinicia l'aplicació
    Then el moviment conserva el seu identificador
    And el moviment conserva totes les seves dades

  @GS-04 @RNF-04
  Scenario: Impedir moviments amb categories inexistents
    Given una base de dades inicialitzada
    When s'intenta inserir un moviment amb categoria inexistent
    Then SQLite rebutja l'operació
    And no es registra el moviment
```

### 5.2. Registre de moviments

```gherkin
Feature: Registre de moviments econòmics

  @GS-05 @RF-04 @RF-05
  Scenario: Accedir al formulari de registre
    Given que l'usuari es troba a la pàgina principal
    When accedeix al formulari de nou moviment
    Then es mostra el selector de tipus
    And es mostren els camps concepte, import, categoria i data
    And es mostra una acció per desar
    And es mostra una acció per cancel·lar

  @GS-06 @RF-05
  Scenario: Mostrar categories compatibles
    Given el formulari de registre
    When l'usuari selecciona el tipus DESPESA
    Then es mostren exactament 6 categories de despesa
    And no es mostren categories d'ingrés
    When l'usuari selecciona el tipus INGRES
    Then es mostren exactament 4 categories d'ingrés
    And no es mostren categories de despesa

  @GS-07 @RF-06 @RF-08 @RF-11 @RF-37
  Scenario: Registrar una despesa vàlida
    Given que no existeixen moviments
    When l'usuari selecciona el tipus DESPESA
    And introdueix el concepte "Dinar"
    And introdueix l'import "8,50"
    And selecciona la categoria "Menjar"
    And introdueix la data "2026-12-10"
    And desa el moviment
    Then es registra exactament un moviment
    And el moviment té un identificador enter positiu
    And l'import emmagatzemat és de 850 cèntims
    And el moviment correspon al tipus DESPESA
    And la resposta HTTP és 303
    And es mostra una confirmació a la pàgina principal

  @GS-08 @RF-07 @RF-08 @RF-11 @RF-37
  Scenario: Registrar un ingrés vàlid
    Given que no existeixen moviments
    When l'usuari selecciona el tipus INGRES
    And introdueix el concepte "Beca"
    And introdueix l'import "250.00"
    And selecciona la categoria "Beca"
    And introdueix la data "2026-12-10"
    And desa el moviment
    Then es registra exactament un moviment
    And l'import emmagatzemat és de 25000 cèntims
    And el moviment correspon al tipus INGRES
    And la resposta HTTP és 303
    And es mostra una confirmació a la pàgina principal

  @GS-09 @RF-08
  Scenario: Generar identificadors diferents
    Given un moviment registrat
    When es registra un segon moviment vàlid
    Then existeixen dos moviments
    And els seus identificadors són diferents

  @GS-10 @RF-38
  Scenario: Cancel·lar el registre
    Given que no existeixen moviments
    And l'usuari ha introduït dades al formulari
    When l'usuari cancel·la el registre
    Then torna a la pàgina principal
    And no existeix cap moviment
```

### 5.3. Validació de dades

```gherkin
Feature: Validació dels moviments

  Background:
    Given que no existeixen moviments registrats
    And un formulari amb tipus DESPESA
    And el concepte "Dinar"
    And l'import "8.50"
    And la categoria "Menjar"
    And la data "2026-12-10"

  @GS-11 @RF-09 @RF-15 @RF-16
  Scenario: Rebutjar conceptes buits
    When l'usuari envia un concepte buit
    Then la resposta HTTP és 400
    And es mostra "El concepte no pot estar buit."
    And no es registra cap moviment
    When l'usuari envia un concepte format només per espais
    Then la resposta HTTP és 400
    And es mostra "El concepte no pot estar buit."
    And no es registra cap moviment

  @GS-12 @RF-09 @RF-15 @RF-16
  Scenario: Rebutjar un concepte massa llarg
    When l'usuari envia un concepte de 101 caràcters
    Then la resposta HTTP és 400
    And es mostra "El concepte no pot superar els 100 caràcters."
    And no es registra cap moviment

  @GS-13 @RF-09
  Scenario: Acceptar els límits del concepte
    When l'usuari envia un concepte d'1 caràcter
    Then la resposta HTTP és 303
    And es registra exactament un moviment
    When l'usuari registra un altre moviment amb un concepte de 100 caràcters
    Then la resposta HTTP és 303
    And existeixen dos moviments

  @GS-14 @RF-10 @RF-15 @RF-16
  Scenario: Rebutjar imports invàlids
    When l'usuari envia l'import "abc"
    Then la resposta HTTP és 400
    And es mostra "L'import no és vàlid."
    When l'usuari envia un import buit
    Then la resposta HTTP és 400
    And es mostra "L'import no és vàlid."
    When l'usuari envia l'import "NaN"
    Then la resposta HTTP és 400
    And es mostra "L'import no és vàlid."
    When l'usuari envia l'import "1e3"
    Then la resposta HTTP és 400
    And es mostra "L'import no és vàlid."
    When l'usuari envia l'import "0"
    Then la resposta HTTP és 400
    And es mostra "L'import ha de ser superior a zero."
    When l'usuari envia l'import "-5"
    Then la resposta HTTP és 400
    And es mostra "L'import ha de ser superior a zero."
    When l'usuari envia l'import "8.555"
    Then la resposta HTTP és 400
    And es mostra "L'import ha de tenir com a màxim dos decimals."
    When l'usuari envia l'import "1000000.00"
    Then la resposta HTTP és 400
    And es mostra "L'import supera el màxim permès."
    And no es registra cap moviment

  @GS-15 @RF-10 @RF-11 @RNF-16
  Scenario: Acceptar imports vàlids i valors límit
    When l'usuari registra un moviment amb import "0.01"
    Then la resposta HTTP és 303
    And l'import emmagatzemat és d'1 cèntim
    When l'usuari registra un moviment amb import "8"
    Then la resposta HTTP és 303
    And l'import emmagatzemat és de 800 cèntims
    When l'usuari registra un moviment amb import "8.5"
    Then la resposta HTTP és 303
    And l'import emmagatzemat és de 850 cèntims
    When l'usuari registra un moviment amb import "8,50"
    Then la resposta HTTP és 303
    And l'import emmagatzemat és de 850 cèntims
    When l'usuari registra un moviment amb import "999999.99"
    Then la resposta HTTP és 303
    And l'import emmagatzemat és de 99999999 cèntims
    And existeixen exactament cinc moviments

  @GS-16 @RF-12 @RF-15 @RF-16
  Scenario: Rebutjar un tipus desconegut
    When l'usuari envia el tipus "DESCONEGUT"
    Then la resposta HTTP és 400
    And es mostra "El tipus de moviment no és vàlid."
    And no es registra cap moviment

  @GS-17 @RF-13 @RF-15 @RF-16
  Scenario: Rebutjar una categoria inexistent
    When l'usuari envia una categoria amb identificador inexistent
    Then la resposta HTTP és 400
    And es mostra "La categoria no existeix."
    And no es registra cap moviment

  @GS-18 @RF-13 @RF-15 @RF-16
  Scenario: Rebutjar una categoria incompatible
    When l'usuari envia el tipus DESPESA
    And selecciona la categoria "Beca"
    Then la resposta HTTP és 400
    And es mostra "La categoria no correspon al tipus de moviment."
    And no es registra cap moviment

  @GS-19 @RF-14 @RF-15 @RF-16
  Scenario: Rebutjar dates invàlides
    When l'usuari envia la data "10/12/2026"
    Then la resposta HTTP és 400
    And es mostra "La data ha de tenir el format YYYY-MM-DD."
    When l'usuari envia la data "2026-1-01"
    Then la resposta HTTP és 400
    And es mostra "La data ha de tenir el format YYYY-MM-DD."
    When l'usuari envia la data "2026-02-30"
    Then la resposta HTTP és 400
    And es mostra "La data no és vàlida."
    When l'usuari envia la data "2026-02-29"
    Then la resposta HTTP és 400
    And es mostra "La data no és vàlida."
    When l'usuari envia la data "2026-13-01"
    Then la resposta HTTP és 400
    And es mostra "La data no és vàlida."
    And no es registra cap moviment

  @GS-20 @RF-14
  Scenario: Acceptar una data de traspàs
    When l'usuari envia la data "2028-02-29"
    Then la resposta HTTP és 303
    And es registra exactament un moviment

  @GS-21 @RF-17
  Scenario: Conservar els camps vàlids
    When l'usuari envia l'import "abc"
    Then la resposta HTTP és 400
    And el formulari conserva el concepte "Dinar"
    And conserva el tipus DESPESA
    And conserva la categoria "Menjar"
    And conserva la data "2026-12-10"
```

### 5.4. Consulta de moviments

```gherkin
Feature: Consulta dels moviments

  @GS-22 @RF-18 @RF-20
  Scenario: Consultar un llistat buit
    Given que no existeixen moviments
    When l'usuari accedeix a la pàgina principal
    Then la resposta HTTP és 200
    And es mostra "No hi ha moviments registrats."

  @GS-23 @RF-18 @RF-21
  Scenario: Consultar ingressos i despeses
    Given una despesa amb concepte "Dinar"
    And import de 850 cèntims
    And categoria "Menjar"
    And data "2026-12-10"
    And un ingrés amb concepte "Beca"
    And import de 25000 cèntims
    And categoria "Beca"
    And data "2026-12-11"
    When l'usuari accedeix a la pàgina principal
    Then es mostren els dos moviments
    And es mostra el tipus de cada moviment
    And es mostren els conceptes, categories i dates
    And els imports es mostren com "8,50 €" i "250,00 €"

  @GS-24 @RF-19
  Scenario: Ordenar moviments per data i identificador
    Given un moviment amb identificador 1, concepte "Dinar" i data "2026-12-10"
    And un moviment amb identificador 2, concepte "Metro" i data "2026-12-15"
    And un moviment amb identificador 3, concepte "Llibre" i data "2026-12-15"
    When l'usuari consulta el llistat
    Then el primer moviment és "Llibre"
    And el segon moviment és "Metro"
    And el tercer moviment és "Dinar"
```

### 5.5. Edició de moviments

```gherkin
Feature: Edició de moviments

  Background:
    Given un moviment amb identificador 1
    And tipus DESPESA
    And concepte "Dinar"
    And import de 850 cèntims
    And categoria "Menjar"
    And data "2026-12-10"

  @GS-25 @RF-22 @RF-23
  Scenario: Consultar el formulari d'edició
    When l'usuari accedeix a l'edició del moviment 1
    Then la resposta HTTP és 200
    And el formulari mostra el tipus DESPESA
    And mostra el concepte "Dinar"
    And mostra l'import equivalent a 850 cèntims
    And mostra la categoria "Menjar"
    And mostra la data "2026-12-10"

  @GS-26 @RF-24 @RF-37
  Scenario: Modificar un moviment correctament
    When l'usuari modifica el moviment 1
    And introdueix el concepte "Sopar"
    And introdueix l'import "15.00"
    And selecciona la categoria "Oci"
    And introdueix la data "2026-12-11"
    And desa el moviment
    Then la resposta HTTP és 303
    And el moviment conserva l'identificador 1
    And el concepte emmagatzemat és "Sopar"
    And l'import emmagatzemat és de 1500 cèntims
    And la categoria emmagatzemada és "Oci"
    And la data emmagatzemada és "2026-12-11"
    And es mostra una confirmació

  @GS-27 @RF-05 @RF-24
  Scenario: Canviar el tipus d'un moviment
    When l'usuari modifica el tipus a INGRES
    And selecciona la categoria "Sou"
    And desa el moviment
    Then la resposta HTTP és 303
    And el moviment conserva l'identificador 1
    And el tipus resultant és INGRES
    And la categoria resultant és "Sou"

  @GS-28 @RF-09 @RF-10 @RF-12 @RF-13 @RF-14 @RF-15 @RF-16
  Scenario: Rebutjar modificacions invàlides
    When l'usuari envia una modificació amb el concepte buit
    Then la resposta HTTP és 400
    And es mostra un error de validació
    And el moviment conserva totes les dades originals
    When l'usuari envia una modificació amb import "-5"
    Then la resposta HTTP és 400
    And es mostra un error de validació
    And el moviment conserva totes les dades originals
    When l'usuari envia una modificació amb tipus "DESCONEGUT"
    Then la resposta HTTP és 400
    And es mostra un error de validació
    And el moviment conserva totes les dades originals
    When l'usuari envia una modificació amb categoria incompatible "Beca"
    Then la resposta HTTP és 400
    And es mostra un error de validació
    And el moviment conserva totes les dades originals
    When l'usuari envia una modificació amb data "2026-02-30"
    Then la resposta HTTP és 400
    And es mostra un error de validació
    And el moviment conserva totes les dades originals

  @GS-29 @RF-25
  Scenario: Editar un moviment inexistent
    When l'usuari envia una petició GET a "/moviments/999/editar"
    Then la resposta HTTP és 404
    When l'usuari envia una petició POST a "/moviments/999/editar"
    Then la resposta HTTP és 404
    And el moviment 1 conserva totes les seves dades

  @GS-30 @RF-38
  Scenario: Cancel·lar una modificació
    Given que l'usuari ha modificat el formulari d'edició
    When l'usuari cancel·la l'operació
    Then torna a la pàgina principal
    And el moviment 1 conserva totes les dades originals
```

### 5.6. Eliminació de moviments

```gherkin
Feature: Eliminació de moviments

  Background:
    Given dos moviments registrats amb identificadors 1 i 2

  @GS-31 @RF-26 @RF-27 @RNF-14
  Scenario: Sol·licitar una eliminació
    When l'usuari accedeix a "/moviments/1/eliminar"
    Then es mostra una pantalla de confirmació
    And s'identifica el moviment 1
    And existeixen els dos moviments originals

  @GS-32 @RF-28 @RF-37
  Scenario: Confirmar una eliminació
    Given la pantalla de confirmació del moviment 1
    When l'usuari confirma l'eliminació mitjançant POST
    Then la resposta HTTP és 303
    And el moviment 1 deixa d'existir
    And el moviment 2 conserva totes les seves dades
    And es mostra una confirmació

  @GS-33 @RF-29
  Scenario: Cancel·lar una eliminació
    Given la pantalla de confirmació del moviment 1
    When l'usuari cancel·la l'eliminació
    Then torna a la pàgina principal
    And existeixen els dos moviments originals

  @GS-34 @RF-30
  Scenario: Eliminar un moviment inexistent
    When l'usuari envia una petició GET a "/moviments/999/eliminar"
    Then la resposta HTTP és 404
    When l'usuari envia una petició POST a "/moviments/999/eliminar"
    Then la resposta HTTP és 404
    And existeixen els dos moviments originals
```

### 5.7. Resum econòmic

```gherkin
Feature: Resum econòmic

  @GS-35 @RF-34 @RF-35
  Scenario: Consultar el resum sense moviments
    Given que no existeixen moviments
    When l'usuari accedeix a la pàgina principal
    Then el total d'ingressos és "0,00 €"
    And el total de despeses és "0,00 €"
    And el saldo és "0,00 €"

  @GS-36 @RF-31 @RF-32 @RF-33 @RF-34
  Scenario: Calcular un saldo positiu
    Given ingressos de 25000 i 10000 cèntims
    And despeses de 850 i 150 cèntims
    When l'usuari consulta el resum
    Then el total d'ingressos és "350,00 €"
    And el total de despeses és "10,00 €"
    And el saldo és "340,00 €"

  @GS-37 @RF-33 @RF-34
  Scenario: Calcular un saldo negatiu
    Given ingressos de 1000 cèntims
    And despeses de 1500 cèntims
    When l'usuari consulta el resum
    Then el saldo és "-5,00 €"

  @GS-38 @RF-33
  Scenario: Calcular un saldo zero
    Given ingressos de 5000 cèntims
    And despeses de 5000 cèntims
    When l'usuari consulta el resum
    Then el saldo és "0,00 €"

  @GS-39 @RF-11 @RF-21 @RNF-16
  Scenario: Garantir la precisió monetària
    Given dos ingressos de 10 i 20 cèntims
    When l'usuari consulta el resum
    Then el total d'ingressos és "0,30 €"
    And el saldo és "0,30 €"

  @GS-40 @RF-36
  Scenario: Actualitzar el resum després de registrar un moviment
    Given un ingrés de 10000 cèntims
    When es registra una despesa de 2500 cèntims
    Then el total de despeses és "25,00 €"
    And el saldo és "75,00 €"

  @GS-41 @RF-36
  Scenario: Actualitzar el resum després d'editar un moviment
    Given un ingrés de 10000 cèntims
    And una despesa de 2500 cèntims
    When es modifica la despesa a 4000 cèntims
    Then el total de despeses és "40,00 €"
    And el saldo és "60,00 €"

  @GS-42 @RF-36
  Scenario: Actualitzar el resum després d'eliminar un moviment
    Given un ingrés de 10000 cèntims
    And una despesa de 4000 cèntims
    When s'elimina la despesa
    Then el total de despeses és "0,00 €"
    And el saldo és "100,00 €"

  @GS-43 @RF-24 @RF-36
  Scenario: Actualitzar el resum després de canviar el tipus
    Given un moviment de tipus DESPESA de 1000 cèntims
    When es modifica el moviment a tipus INGRES
    And s'assigna una categoria d'ingrés vàlida
    Then el total d'ingressos és "10,00 €"
    And el total de despeses és "0,00 €"
    And el saldo és "10,00 €"
```

### 5.8. Seguretat i qualitat

```gherkin
Feature: Seguretat i qualitat del sistema

  @GS-44 @RNF-05
  Scenario: Tractar un concepte amb sintaxi SQL com a text
    Given un formulari de moviment vàlid
    When es registra el concepte "'); DROP TABLE Moviment; --"
    Then el concepte s'emmagatzema com a text
    And la taula Moviment continua existint

  @GS-45 @RNF-15
  Scenario: Escapar contingut HTML introduït per l'usuari
    Given un moviment amb concepte "<script>alert(1)</script>"
    When es mostra el llistat de moviments
    Then el concepte es representa com a text
    And no s'executa el codi JavaScript introduït

  @GS-46 @RNF-06
  Scenario: Validar peticions directes al servidor
    Given una petició POST amb un import negatiu
    When s'envia la petició sense utilitzar el formulari web
    Then la resposta HTTP és 400
    And no es registra cap moviment

  @GS-47 @RNF-07
  Scenario: Aïllar les bases de dades de prova
    Given dues aplicacions configurades amb bases de dades temporals diferents
    When es registra un moviment a la primera aplicació
    Then la primera aplicació conté un moviment
    And la segona aplicació no conté cap moviment
    And la base de dades real no es modifica

  @GS-48 @RNF-10
  Scenario: Consultar la pàgina en diferents dispositius
    Given una finestra de navegador de 360 píxels
    When l'usuari accedeix a la pàgina principal
    Then el resum econòmic és visible
    And els controls són accessibles
    And la pàgina no presenta desbordament horitzontal
    When l'amplada de la finestra passa a 768 píxels
    Then el resum econòmic continua visible
    And els controls són accessibles
    And la pàgina no presenta desbordament horitzontal
    When l'amplada de la finestra passa a 1440 píxels
    Then el resum econòmic continua visible
    And els controls són accessibles
    And la pàgina no presenta desbordament horitzontal

  @GS-49 @RNF-11
  Scenario: Utilitzar un formulari amb el teclat
    Given el formulari de registre
    When l'usuari navega mitjançant la tecla Tab
    Then pot accedir a tots els controls interactius
    And cada camp disposa d'una etiqueta associada
    And els errors es poden identificar mitjançant text

  @GS-50 @RNF-14
  Scenario: Consultar rutes sense modificar les dades
    Given un moviment registrat
    When l'usuari consulta mitjançant GET la pàgina principal
    And consulta el formulari de registre
    And consulta el formulari d'edició
    And consulta la pantalla de confirmació d'eliminació
    Then el moviment conserva totes les seves dades
    And no es crea ni s'elimina cap moviment
```

### 5.9. Verificacions tècniques i manuals

**VT-01 — Tecnologies**

Requisits associats: RNF-01, RNF-02, RNF-03.

Revisar les tecnologies utilitzades i les dependències del projecte.

**VT-02 — Proves automatitzades**

Requisits associats: RNF-08.

Executar totes les proves pytest i revisar la cobertura dels escenaris automatitzables.

**VT-03 — Idioma de la interfície**

Requisits associats: RNF-09.

Revisar els textos de totes les pantalles i missatges per comprovar que estan escrits en català.

**VT-04 — Adaptabilitat i accessibilitat**

Requisits associats: RNF-10, RNF-11.

Verificar manualment l'adaptabilitat, la navegació amb teclat i els escenaris GS-48 i GS-49.

**VT-05 — Organització del codi**

Requisits associats: RNF-12.

Revisar l'organització i la separació de responsabilitats del codi.

**VT-06 — Entorn d'execució**

Requisits associats: RNF-13.

Executar l'aplicació i pytest dins del Dev Container.

**VT-07 — Seguretat i precisió monetària**

Requisits associats: RNF-05, RNF-16.

Revisar les consultes SQL i la representació interna dels imports.

### 5.10. Criteris de finalització de l'increment 1

L'increment 1 es considerarà completat quan:

- Tots els requisits funcionals RF-01 a RF-38 estiguin implementats i verificats.
- Tots els requisits no funcionals RNF-01 a RNF-16 estiguin verificats.
- Tots els escenaris GS-01 a GS-50 hagin estat verificats mitjançant proves automatitzades o comprovacions manuals justificades.
- Totes les verificacions tècniques VT-01 a VT-07 siguin satisfactòries.
- Totes les proves automatitzades amb pytest finalitzin correctament.
- Els models Mermaid siguin coherents amb el sistema implementat.
- Totes les tasques del primer increment estiguin completades.
- L'historial de Git reflecteixi el desenvolupament incremental.
- L'aplicació es pugui executar correctament dins del Dev Container.
- No s'hagin implementat funcionalitats corresponents al segon increment.

La finalització de l'increment s'haurà de registrar a l'historial de versions de l'especificació abans de començar el desenvolupament del segon increment.

### 5.11. Resultats de la validació de l'increment 1

Data de la validació: 2026-12-17.

Resultat global: satisfactòria. L'equip ha aprovat el primer increment i n'ha autoritzat el tancament. No s'han modificat els requisits, les històries d'usuari ni els escenaris Gherkin existents.

**Comprovacions automatitzades**

- `python3 -m pytest -v`: 84 proves recollides, 84 superades, 0 fallides, en 6,47 s.
- Les proves automatitzades cobreixen els escenaris susceptibles d'automatització amb bases de dades temporals independents; GS-43 queda cobert per la combinació de la prova de canvi de tipus i de les proves de resum.
- Revisió del diff: només s'han modificat `SPECIFICATIONS.md` i `TASKS.md` per documentar el tancament; l'historial de Git conté 19 commits, inclòs un commit independent per a T1.01 a T1.14 i els commits documentals i de revisió de l'increment.
- Revisió estàtica: els models Mermaid són coherents amb `src/db.py` i `src/app.py`; la lògica de negoci, la persistència, les rutes i la presentació estan separades; no s'han detectat funcionalitats de l'increment 2 a `src/`.
- Execució al Dev Container: `python3 -m flask --app src.app run --host=0.0.0.0 --port=5000` va arrencar sense errors i va escoltar a `http://127.0.0.1:5000`.

**Comprovacions manuals de l'equip**

- Registre, consulta, edició i eliminació de moviments: satisfactòries.
- Actualització del resum econòmic: satisfactòria.
- Persistència de les dades després de reiniciar l'aplicació: satisfactòria.
- Selecció dinàmica de categories (GS-06): satisfactòria.
- Cancel·lació del registre, l'edició i l'eliminació (GS-10, GS-30 i GS-33): satisfactòria.
- Disseny responsive a 360, 768 i 1440 píxels (GS-48): satisfactòria.
- Navegació per teclat i accessibilitat (GS-49): satisfactòria.

**Verificacions tècniques**

| Verificació | Tipus de comprovació | Resultat real |
| --- | --- | --- |
| VT-01 | Revisió documental i estàtica de `requirements.txt` i del codi | Satisfactòria: Python 3.11.18, Flask, SQLite3, HTML5, CSS3, Jinja2 i JavaScript Vanilla, sense dependències alienes a les autoritzades. |
| VT-02 | Automatitzada | Satisfactòria: `python3 -m pytest -v` → 84 passed, 0 failed; revisada la cobertura dels escenaris automatitzables. |
| VT-03 | Automatitzada i revisió documental | Satisfactòria: prova automatitzada de textos en català i revisió dels missatges de validació. |
| VT-04 | Manual de l'equip, amb suport automatitzat | Satisfactòria: GS-48 i GS-49 verificats manualment a 360, 768 i 1440 píxels i amb navegació per teclat; proves estructurals d'accessibilitat superades. |
| VT-05 | Revisió estàtica | Satisfactòria: lògica de negoci, persistència, rutes i presentació separades en mòduls i plantilles diferents. |
| VT-06 | Automatitzada i execució manual al Dev Container | Satisfactòria: pytest i arrencada de l'aplicació executats dins del contenidor, al port 5000. |
| VT-07 | Automatitzada i revisió estàtica | Satisfactòria: proves de consultes parametritzades, SQL sense interpolació i imports representats com a enters en cèntims. |