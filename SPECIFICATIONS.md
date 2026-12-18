# SPECIFICATIONS.md — StudyBudget (v2.0)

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

Estat: especificat, pendent de planificació de tasques i desenvolupament.

Funcionalitats especificades:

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
- Versió 2.0: especificació del segon increment; es conserva la validació del primer increment.
- Versió 2.1: tancament i validació de l'increment 2; documentació dels resultats reals de la validació final (VT-08 a VT-12) amb autorització explícita de l'equip.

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

### Històries d’usuari — Increment 2

### US-09 — Filtrar moviments

Com a estudiant, vull filtrar els moviments per mes, tipus i categoria, per localitzar les operacions que m’interessen.

Increment: 2.

### US-10 — Consultar el resum mensual

Com a estudiant, vull consultar els totals d’un mes, per analitzar la meva economia mensual.

Increment: 2.

### US-11 — Visualitzar despeses

Com a estudiant, vull veure la distribució de despeses per categoria, per identificar on gasto més.

Increment: 2.

### US-12 — Gestionar pressupostos

Com a estudiant, vull configurar i modificar un pressupost mensual, per limitar les meves despeses.

Increment: 2.

### US-13 — Consultar avisos

Com a estudiant, vull conèixer l’estat del pressupost, per detectar excessos de despesa.

Increment: 2.

### US-14 — Gestionar objectius

Com a estudiant, vull crear, editar i eliminar objectius d’estalvi, per planificar les meves metes.

Increment: 2.

### US-15 — Gestionar aportacions

Com a estudiant, vull registrar i eliminar aportacions, per controlar els diners reservats.

Increment: 2.

### US-16 — Consultar el progrés

Com a estudiant, vull consultar l’import estalviat i el percentatge assolit, per conèixer el progrés dels objectius.

Increment: 2.

### US-17 — Exportar moviments

Com a estudiant, vull descarregar els moviments filtrats en CSV, per consultar-los fora de l’aplicació.

Increment: 2.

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

### 3.4. Model de dades ampliat — Increment 2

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
    class Pressupost {
        +INTEGER id PK
        +TEXT mes UNIQUE
        +INTEGER limit_centims
    }
    class ObjectiuEstalvi {
        +INTEGER id PK
        +TEXT nom
        +INTEGER import_objectiu_centims
    }
    class Aportacio {
        +INTEGER id PK
        +INTEGER objectiu_id FK
        +INTEGER import_centims
        +TEXT data
    }
    Categoria "1" -- "0..*" Moviment : classifica
    ObjectiuEstalvi "1" -- "0..*" Aportacio : rep
```

Tots els atributs són obligatoris. Els identificadors són enters positius generats automàticament. Pressupost.mes és un mes gregorià YYYY-MM (any 0001–9999); és únic. Els tres nous camps monetaris són enters entre 1 i 99999999 cèntims. El nom de l'objectiu té entre 1 i 100 caràcters després de retallar espais; es permeten noms repetits. Aportacio.data segueix RF-14. Cada aportació referencia exactament un objectiu existent; eliminar un objectiu elimina les seves aportacions en la mateixa transacció (ON DELETE CASCADE). Pressupost es relaciona conceptualment amb els moviments pel mes de la data, no per una clau forana. Les entitats de l'increment 1 mantenen les seves restriccions.

### 3.5. Model d'interacció — Consulta mensual

```mermaid
sequenceDiagram
    actor U as Estudiant
    participant N as Navegador
    participant F as Aplicacio Flask
    participant V as Validador
    participant P as Persistencia
    participant BD as SQLite
    U->>N: Seleccionar mes
    N->>F: GET /resum?mes=2026-12
    F->>V: Validar mes
    alt Mes invalid
        V-->>F: Error
        F-->>N: HTTP 400
    else Mes valid
        V-->>F: Mes normalitzat
        F->>P: Consultar totals, categories i pressupost
        P->>BD: SELECT parametritzats pel mes
        BD-->>P: Resultats
        P-->>F: Dades agregades i pressupost
        F->>F: Calcular saldo i estat del pressupost
        F-->>N: HTTP 200 amb resum i grafic
        N-->>U: Mostrar indicadors i avisos
    end
```

### 3.6. Regles de negoci — Increment 2

- RN-10: Els filtres actius es combinen amb AND; els absents no restringeixen la consulta.
- RN-11: El resum global conserva el comportament de l'increment 1; el resum mensual és independent dels filtres de tipus i categoria.
- RN-12: El mes correspon als primers set caràcters de la data del moviment; el mes per defecte del resum és el mes local del servidor.
- RN-13: El pressupost només comptabilitza despeses del mes seleccionat. Restant = límit menys despeses. Sense pressupost no hi ha avís; restant negatiu significa superat, zero assolit i positiu disponible.
- RN-14: L'estalvi acumulat és la suma de les aportacions de l'objectiu; no modifica els moviments, el saldo ni el pressupost.
- RN-15: El progrés és la part entera inferior de 100 × estalvi / objectiu; pot superar el 100%. La barra visual es limita al 100%. Un objectiu està assolit quan l'estalvi és igual o superior a l'import objectiu.
- RN-16: Les aportacions poden superar l'objectiu; no es comprova el saldo disponible.
- RN-17: Els percentatges de despesa es calculen amb divisió entera de 100 × despesa de categoria / despesa total. Si el total és zero no es calcula cap percentatge. Els percentatges mostrats poden sumar menys de 100 per truncament.
- RN-18: L'exportació utilitza els mateixos filtres i ordre que el llistat.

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

### 4.7. Requisits funcionals — Increment 2

**RF-39 — Ampliació de la base de dades**

Quan s’iniciï l’aplicació, el sistema haurà de crear les tres entitats noves que faltin sense alterar les dades existents.

Traçabilitat: US-07, US-12, US-14, US-15.

**RF-40 — Controls de filtratge**

El sistema haurà de proporcionar a l’usuari la possibilitat de seleccionar mes, tipus i categoria al llistat, amb una opció sense restricció per a cada filtre.

Traçabilitat: US-09.

**RF-41 — Filtre de mes**

Quan se seleccioni un mes vàlid, el sistema haurà de mostrar únicament els moviments amb data dins d’aquest mes.

Traçabilitat: US-09.

**RF-42 — Filtre de tipus**

Quan se seleccioni un tipus vàlid, el sistema haurà de mostrar únicament els moviments d’aquest tipus.

Traçabilitat: US-09.

**RF-43 — Filtre de categoria**

Quan se seleccioni una categoria existent, el sistema haurà de mostrar únicament els moviments associats a aquesta categoria.

Traçabilitat: US-09.

**RF-44 — Combinació de filtres**

Quan s’apliquin diversos filtres, el sistema haurà de retornar la intersecció dels resultats mantenint l’ordre RN-09.

Traçabilitat: US-09.

**RF-45 — Validació dels filtres**

Quan es rebi un filtre invàlid, el sistema haurà de retornar HTTP 400 amb un missatge en català; un tipus i una categoria incompatibles es consideren invàlids.

Traçabilitat: US-09, US-17.

**RF-46 — Restabliment de filtres**

El sistema haurà de proporcionar a l’usuari la possibilitat de restablir tots els filtres i mostrar tots els moviments.

Traçabilitat: US-09.

**RF-47 — Resultat buit filtrat**

Quan una consulta filtrada no retorni moviments, el sistema haurà de mostrar «No hi ha moviments que coincideixin amb els filtres.»

Traçabilitat: US-09.

**RF-48 — Selecció mensual**

El sistema haurà de proporcionar a l’usuari la possibilitat de seleccionar un mes al resum mensual, amb el mes local actual per defecte.

Traçabilitat: US-10.

**RF-49 — Totals mensuals**

Quan es consulti un mes vàlid, el sistema haurà de mostrar els ingressos, les despeses i el saldo calculats exclusivament amb els moviments del mes.

Traçabilitat: US-10.

**RF-50 — Resum mensual buit**

Quan no existeixin moviments del mes seleccionat, el sistema haurà de mostrar els tres totals a 0,00 €.

Traçabilitat: US-10.

**RF-51 — Validació del mes**

Quan es rebi un mes explícit que no sigui YYYY-MM gregorià vàlid, el sistema haurà de retornar HTTP 400 sense modificar dades.

Traçabilitat: US-10, US-12, US-13.

**RF-52 — Agrupació de despeses**

Quan es consulti el resum mensual, el sistema haurà de calcular la suma de despeses per categoria del mes seleccionat, excloent ingressos i categories sense despesa.

Traçabilitat: US-11.

**RF-53 — Gràfic de despeses**

Quan hi hagi despeses mensuals, el sistema haurà de mostrar un gràfic de barres amb nom, import i percentatge textual de cada categoria segons RN-17.

Traçabilitat: US-11.

**RF-54 — Gràfic buit**

Quan el total mensual de despeses sigui zero, el sistema haurà de mostrar «No hi ha despeses aquest mes.» en lloc de barres.

Traçabilitat: US-11.

**RF-55 — Formulari de pressupost**

El sistema haurà de proporcionar a l’usuari la possibilitat d’introduir el mes i el límit en euros i consultar el límit existent del mes seleccionat.

Traçabilitat: US-12.

**RF-56 — Desament de pressupost**

Quan es desi un pressupost vàlid, el sistema haurà de crear-lo si el mes no existeix o actualitzar exclusivament el límit del pressupost existent.

Traçabilitat: US-12.

**RF-57 — Validació de pressupost**

Quan es desi un pressupost, el sistema haurà de validar el límit amb RF-10 i RF-11; si és invàlid haurà de rebutjar-lo amb HTTP 400, error de camp i conservació dels camps vàlids.

Traçabilitat: US-12.

**RF-58 — Estat del pressupost**

Quan existeixi un pressupost del mes, el sistema haurà de mostrar el límit, les despeses i l’import restant segons RN-13.

Traçabilitat: US-13.

**RF-59 — Avís de superació**

Quan les despeses mensuals superin el límit, el sistema haurà de mostrar «Pressupost superat» i l’import excedit.

Traçabilitat: US-13.

**RF-60 — Pressupost assolit**

Quan les despeses mensuals siguin iguals al límit, el sistema haurà de mostrar «Pressupost assolit» sense avís de superació.

Traçabilitat: US-13.

**RF-61 — Absència de pressupost**

Quan no existeixi pressupost del mes, el sistema haurà de mostrar «No hi ha pressupost configurat.» sense avís de superació.

Traçabilitat: US-13.

**RF-62 — Actualització mensual**

Quan es consulti el resum després de crear, editar o eliminar moviments, el sistema haurà de recalcular totals, gràfic i estat del pressupost amb les dades actuals.

Traçabilitat: US-10, US-11, US-13.

**RF-63 — Creació d’objectius**

El sistema haurà de proporcionar a l’usuari la possibilitat de crear un objectiu amb nom i import objectiu en euros i desar-lo si és vàlid.

Traçabilitat: US-14.

**RF-64 — Validació d’objectius**

Quan es desi un objectiu, el sistema haurà de validar el nom segons RF-09 i l’import segons RF-10 i RF-11; si són invàlids haurà de retornar HTTP 400 amb errors de camp i conservar els camps vàlids sense modificar dades.

Traçabilitat: US-14.

**RF-65 — Consulta d’objectius**

El sistema haurà de mostrar els objectius per identificador descendent amb nom, import objectiu, estalvi i progrés; si no n’hi ha haurà de mostrar «No hi ha objectius d’estalvi.»

Traçabilitat: US-14, US-16.

**RF-66 — Edició d’objectius**

El sistema haurà de proporcionar a l’usuari la possibilitat d’editar el nom i l’import objectiu mitjançant un formulari preemplenat, conservant identificador i aportacions.

Traçabilitat: US-14.

**RF-67 — Eliminació d’objectius**

Quan es confirmi explícitament l’eliminació d’un objectiu mitjançant POST, el sistema haurà d’eliminar l’objectiu i les seves aportacions en una transacció, sense alterar altres objectius ni moviments.

Traçabilitat: US-14, US-15.

**RF-68 — Registre d’aportacions**

El sistema haurà de proporcionar a l’usuari la possibilitat de registrar una aportació amb import i data en un objectiu existent.

Traçabilitat: US-15.

**RF-69 — Validació d’aportacions**

Quan es desi una aportació, el sistema haurà de validar import segons RF-10 i RF-11 i data segons RF-14; si són invàlids haurà de retornar HTTP 400 amb errors de camp i conservar els camps vàlids sense modificar dades.

Traçabilitat: US-15.

**RF-70 — Consulta d’aportacions**

Quan es consulti un objectiu, el sistema haurà de mostrar les seves aportacions amb import i data en ordre de data descendent i identificador descendent; si no n’hi ha haurà de mostrar «No hi ha aportacions.»

Traçabilitat: US-15.

**RF-71 — Eliminació d’aportacions**

Quan es confirmi explícitament l’eliminació d’una aportació mitjançant POST, el sistema haurà d’eliminar exclusivament l’aportació seleccionada.

Traçabilitat: US-15.

**RF-72 — Recursos inexistents**

Quan es consulti o modifiqui un objectiu o aportació inexistent, o una aportació no pertanyi a l’objectiu indicat, el sistema haurà de retornar HTTP 404 sense modificar dades.

Traçabilitat: US-14, US-15.

**RF-73 — Cancel·lació d’operacions**

El sistema haurà de proporcionar a l’usuari la possibilitat de cancel·lar formularis i confirmacions nous sense modificar dades persistents.

Traçabilitat: US-12, US-14, US-15.

**RF-74 — Càlcul del progrés**

Quan es consulti un objectiu, el sistema haurà de mostrar l’estalvi acumulat i el percentatge segons RN-15.

Traçabilitat: US-16.

**RF-75 — Objectiu assolit**

Quan l’estalvi acumulat sigui igual o superior a l’objectiu, el sistema haurà de mostrar «Objectiu assolit» i el percentatge real, limitant la barra al 100%.

Traçabilitat: US-16.

**RF-76 — Actualització i independència de l’estalvi**

Quan es registri o elimini una aportació o es modifiqui l’import objectiu, el sistema haurà de recalcular el progrés sense modificar moviments ni totals econòmics.

Traçabilitat: US-15, US-16.

**RF-77 — Persistència ampliada**

Quan es reiniciï l’aplicació, el sistema haurà de conservar pressupostos, objectius i aportacions amb els identificadors i valors originals.

Traçabilitat: US-07, US-12, US-14, US-15.

**RF-78 — Exportació CSV**

El sistema haurà de proporcionar a l’usuari la possibilitat de descarregar un CSV amb els moviments que coincideixin amb els filtres actius, en ordre RN-09 i amb el format definit al contracte.

Traçabilitat: US-17.

**RF-79 — Exportació buida**

Quan no hi hagi moviments coincidents, el sistema haurà de generar un CSV que contingui únicament la capçalera.

Traçabilitat: US-17.

**RF-80 — Confirmació de modificacions**

Quan es completi correctament una modificació de pressupost, objectiu o aportació, el sistema haurà de redirigir amb HTTP 303 i mostrar un missatge de confirmació en català a la pantalla de destinació.

Traçabilitat: US-12, US-14, US-15.

### 4.8. Requisits no funcionals — Increment 2

Els RNF-01 a RNF-16 continuen aplicant-se a totes les funcionalitats noves.

**RNF-17 — Compatibilitat de dades**

El sistema haurà d'ampliar l'esquema SQLite de manera idempotent, sense eliminar ni recrear les taules existents. Traçabilitat: US-07.

**RNF-18 — Representació gràfica**

El sistema haurà de generar els gràfics amb HTML/CSS, SVG o JavaScript Vanilla, sense dependències externes, amb una alternativa textual accessible. Traçabilitat: US-11, US-16.

**RNF-19 — Exportació interoperable**

El sistema haurà de generar CSV mitjançant el mòdul csv de Python, amb UTF-8 amb BOM, separador punt i coma i escapament correcte de camps. Els camps textuals controlats per l'usuari que, després d'ignorar espais inicials, comencin per =, +, - o @, o comencin per tabulador o retorn de carro, s'hauran de prefixar amb un apòstrof en l'exportació per evitar interpretació com a fórmula. Les dades originals no es modifiquen. Traçabilitat: US-17.

**RNF-20 — Integritat de les noves operacions**

El sistema haurà d'executar les modificacions noves exclusivament mitjançant POST i transaccions SQLite; les consultes GET no hauran de modificar dades de negoci. Traçabilitat: US-12, US-14, US-15.

### 4.9. Contracte web — Increment 2

- GET /?mes=YYYY-MM&tipus=DESPESA&categoria_id=ID : llistat filtrat; paràmetres opcionals, buit equival a absent. Els totals globals no es filtren.
- GET /resum?mes=YYYY-MM : resum mensual; si mes és absent, mes local actual.
- GET /pressupost?mes=YYYY-MM : formulari del pressupost; mes local actual si absent.
- POST /pressupost : desar mes i límit; redirecció a /resum amb el mes desat.
- GET /objectius : llista d'objectius.
- GET i POST /objectius/nou : formulari i creació; destinació /objectius.
- GET /objectius/id : detall i aportacions.
- GET i POST /objectius/id/editar : formulari i edició; destinació /objectius/id.
- GET i POST /objectius/id/eliminar : confirmació i eliminació; destinació /objectius.
- GET i POST /objectius/id/aportacions/nova : formulari i registre; destinació /objectius/id.
- GET i POST /objectius/id/aportacions/aid/eliminar : confirmació i eliminació; destinació /objectius/id.
- GET /moviments/exportar : descàrrega CSV amb els mateixos paràmetres que GET /.

Els identificadors id i aid són enters positius. Els formularis cancel·lats tornen a la destinació indicada per a l'operació correcta, excepte el pressupost, que torna al resum del mes consultat. Els codis HTTP de l'apartat 4.4 continuen vigents. Les rutes noves de consulta no alteren les dades de negoci.

CSV: Content-Type text/csv; charset=utf-8, Content-Disposition attachment amb nom moviments.csv. Capçalera exacta: tipus;concepte;import_euros;categoria;data. Imports positius amb dos decimals i coma, sense símbol monetari; tipus INGRES o DESPESA, dates YYYY-MM-DD. Una fila per moviment. El mòdul csv gestiona cometes, separadors i salts de línia dins dels camps.

### 4.10. Interfície i missatges — Increment 2

La navegació ha de permetre accedir a Moviments, Resum mensual i Objectius d'estalvi. El llistat incorpora filtres, acció de restabliment i exportació. El resum mensual incorpora selector de mes, tres totals, gràfic accessible i estat del pressupost amb accés a configurar-lo. Els objectius incorporen llista, formularis, detall d'aportacions, progrés textual i confirmacions d'eliminació. Es conserva el disseny i l'accessibilitat de l'increment 1.

Els errors de nom, import i data reutilitzen els criteris i missatges de 4.5 (substituint «concepte» per «nom» quan correspongui). Mes invàlid: «El mes no és vàlid. Utilitza el format YYYY-MM.» Filtre invàlid: «El filtre seleccionat no és vàlid.» Les confirmacions d'eliminació d'objectius han d'indicar que també s'eliminaran les aportacions associades.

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

### 5.12. Escenaris Gherkin — Increment 2

```gherkin
Feature: Planificació i anàlisi econòmica

  @GS-51 @RF-39
  Scenario: Ampliació de la base de dades
    Given una base de dades de l’increment 1 amb un moviment
    When s’inicia l’aplicació dues vegades
    Then existeixen les tres taules noves i el moviment original conserva totes les dades

  @GS-52 @RF-40
  Scenario: Controls de filtratge
    Given la pàgina principal
    When l’usuari consulta els filtres
    Then es mostren els tres controls i les opcions sense restricció

  @GS-53 @RF-41
  Scenario: Filtre de mes
    Given moviments de novembre i desembre de 2026
    When es filtra per 2026-12
    Then només apareixen els moviments de desembre

  @GS-54 @RF-42
  Scenario: Filtre de tipus
    Given un ingrés i una despesa
    When es filtra per DESPESA
    Then només apareix la despesa

  @GS-55 @RF-43
  Scenario: Filtre de categoria
    Given despeses de Menjar i Transport
    When es filtra per Menjar
    Then només apareixen els moviments de Menjar

  @GS-56 @RF-44
  Scenario: Combinació de filtres
    Given despeses de Menjar de novembre i desembre i una despesa de Transport de desembre
    When es filtra per 2026-12, DESPESA i Menjar
    Then només apareixen les despeses de Menjar de desembre en ordre RN-09

  @GS-57 @RF-45
  Scenario: Validació dels filtres
    Given una consulta de moviments
    When es consulta amb mes 2026-13, tipus DESCONEGUT, categoria inexistent o una categoria incompatible amb el tipus, en peticions independents
    Then cada resposta és HTTP 400 i les dades persistents no canvien

  @GS-58 @RF-46
  Scenario: Restabliment de filtres
    Given un llistat filtrat
    When es restableixen els filtres
    Then es mostren tots els moviments i els controls queden sense restricció

  @GS-59 @RF-47
  Scenario: Resultat buit filtrat
    Given un moviment de novembre
    When es filtra per desembre
    Then es mostra el missatge de resultat buit filtrat

  @GS-60 @RF-48
  Scenario: Selecció mensual
    Given la pàgina de resum sense paràmetre mes
    When l’usuari hi accedeix
    Then es mostra el mes local actual i un selector de mes

  @GS-61 @RF-49
  Scenario: Totals mensuals
    Given un ingrés de 10000 i una despesa de 2500 cèntims de desembre i un ingrés de 5000 de novembre
    When es consulta desembre
    Then els totals són 100,00 €, 25,00 € i 75,00 € respectivament

  @GS-62 @RF-50
  Scenario: Resum mensual buit
    Given un mes sense moviments
    When es consulta el resum del mes
    Then els tres totals són 0,00 €

  @GS-63 @RF-51
  Scenario: Validació del mes
    Given la pàgina de resum o el formulari de pressupost
    When s’envia 2026-00, 2026-13, 2026-1 o 0000-01 en peticions independents
    Then cada resposta és HTTP 400 i no es modifica cap dada

  @GS-64 @RF-52
  Scenario: Agrupació de despeses
    Given despeses de Menjar de 1000 i 500 cèntims, Transport de 500 i un ingrés del mateix mes
    When es consulta el resum
    Then Menjar suma 1500 cèntims i Transport 500 cèntims; no apareixen categories d’ingrés

  @GS-65 @RF-53
  Scenario: Gràfic de despeses
    Given Menjar amb 1500 i Transport amb 500 cèntims
    When es consulta el gràfic
    Then es mostren Menjar 15,00 € i 75%, Transport 5,00 € i 25%

  @GS-66 @RF-54
  Scenario: Gràfic buit
    Given un mes amb ingressos però sense despeses
    When es consulta el resum
    Then es mostra el missatge i no es calcula cap percentatge

  @GS-67 @RF-55
  Scenario: Formulari de pressupost
    Given un pressupost de desembre de 10000 cèntims
    When s’obre el formulari de desembre
    Then el mes i el límit de 100,00 € apareixen preemplenats

  @GS-68 @RF-56
  Scenario: Desament de pressupost
    Given un pressupost de novembre de 8000 cèntims
    When es desa desembre amb 100,00 € i després amb 120,00 €
    Then existeix un únic pressupost de desembre de 12000 cèntims i novembre no canvia

  @GS-69 @RF-57
  Scenario: Validació de pressupost
    Given un pressupost existent de 10000 cèntims
    When s’envia un límit 0, -1, 8.500, abc o 1000000 en peticions independents
    Then cada resposta és HTTP 400 amb error i el pressupost conserva el límit original

  @GS-70 @RF-58
  Scenario: Estat del pressupost
    Given un pressupost de 10000 i despeses de 7500 cèntims
    When es consulta el mes
    Then es mostren 100,00 €, 75,00 € i 25,00 € amb estat Disponible

  @GS-71 @RF-59
  Scenario: Avís de superació
    Given un pressupost de 10000 i despeses de 12000 cèntims
    When es consulta el mes
    Then es mostra Pressupost superat i un excés de 20,00 €

  @GS-72 @RF-60
  Scenario: Pressupost assolit
    Given un pressupost i despeses de 10000 cèntims
    When es consulta el mes
    Then es mostra Pressupost assolit i restant 0,00 €

  @GS-73 @RF-61
  Scenario: Absència de pressupost
    Given un mes amb despeses i sense pressupost
    When es consulta el resum
    Then es mostra el missatge sense avís de superació

  @GS-74 @RF-62
  Scenario: Actualització mensual
    Given un pressupost de 10000 i una despesa de 9000 cèntims
    When s’edita la despesa a 11000 i després s’elimina, consultant el resum després de cada operació
    Then primer es mostra un excés de 10,00 € i després despeses zero i restant 100,00 €

  @GS-75 @RF-63
  Scenario: Creació d’objectius
    Given que no existeixen objectius
    When es desa Viatge amb import 300,00 €
    Then existeix un objectiu Viatge amb identificador positiu i import de 30000 cèntims

  @GS-76 @RF-64
  Scenario: Validació d’objectius
    Given un objectiu existent
    When s’envia un nom buit, de 101 caràcters o un import invàlid en peticions independents de creació i edició
    Then cada resposta és HTTP 400 i els objectius originals no canvien

  @GS-77 @RF-65
  Scenario: Consulta d’objectius
    Given que no existeixen objectius
    When es consulta la llista i després es creen dos objectius
    Then primer es mostra el missatge buit i després els dos objectius en ordre descendent amb els indicadors

  @GS-78 @RF-66
  Scenario: Edició d’objectius
    Given un objectiu Viatge de 30000 cèntims amb una aportació de 5000
    When s’obre l’edició i es desa Vacances amb import 400,00 €
    Then el formulari inicial conté els valors originals i el mateix objectiu conserva l’aportació i té import 40000 cèntims

  @GS-79 @RF-67
  Scenario: Eliminació d’objectius
    Given dos objectius amb aportacions i un moviment
    When es consulta la confirmació del primer i es confirma per POST
    Then la consulta no modifica dades i el POST elimina només el primer objectiu i les seves aportacions

  @GS-80 @RF-68
  Scenario: Registre d’aportacions
    Given un objectiu de 30000 cèntims
    When es registra una aportació de 50,00 € amb data 2026-12-17
    Then existeix una aportació de 5000 cèntims vinculada a l’objectiu amb aquesta data

  @GS-81 @RF-69
  Scenario: Validació d’aportacions
    Given un objectiu sense aportacions
    When s’envia import 0 o data 2026-02-30 en peticions independents
    Then cada resposta és HTTP 400 i no es registra cap aportació

  @GS-82 @RF-70
  Scenario: Consulta d’aportacions
    Given un objectiu amb aportacions de dates diferents i un altre sense aportacions
    When es consulten els dos objectius
    Then el primer mostra només les seves aportacions ordenades i el segon mostra el missatge buit

  @GS-83 @RF-71
  Scenario: Eliminació d’aportacions
    Given un objectiu amb dues aportacions
    When es consulta la confirmació de la primera i es confirma per POST
    Then la consulta no modifica dades i el POST elimina només la primera aportació

  @GS-84 @RF-72
  Scenario: Recursos inexistents
    Given dos objectius i una aportació del primer
    When es consulta un objectiu inexistent o se sol·licita eliminar l’aportació des del segon objectiu per GET i POST
    Then cada resposta és HTTP 404 i totes les dades es conserven

  @GS-85 @RF-73
  Scenario: Cancel·lació d’operacions
    Given un pressupost i un objectiu amb aportacions
    When es cancel·la cadascun dels formularis de pressupost, creació i edició d’objectiu, registre d’aportació i confirmacions d’eliminació
    Then les dades originals es conserven i es torna a la pantalla de procedència definida al contracte

  @GS-86 @RF-74
  Scenario: Càlcul del progrés
    Given un objectiu de 30000 cèntims amb aportacions de 5000 i 10000
    When es consulta l’objectiu
    Then es mostra 150,00 € estalviats i 50% de progrés

  @GS-87 @RF-75
  Scenario: Objectiu assolit
    Given un objectiu de 10000 cèntims amb aportacions de 10000
    When es consulta i després s’afegeix una aportació de 2500
    Then primer es mostra 100% i després 125%, amb estat Objectiu assolit i barra completa en ambdós casos

  @GS-88 @RF-76
  Scenario: Actualització i independència de l’estalvi
    Given un objectiu de 10000 cèntims sense aportacions i un ingrés de 20000
    When s’afegeix una aportació de 5000, s’edita l’objectiu a 20000 i s’elimina l’aportació
    Then el progrés passa de 0% a 50%, 25% i 0%, i el saldo continua sent 200,00 €

  @GS-89 @RF-77
  Scenario: Persistència ampliada
    Given un pressupost, un objectiu i una aportació registrats
    When es reinicia l’aplicació
    Then totes les dades i relacions es conserven

  @GS-90 @RF-78
  Scenario: Exportació CSV
    Given moviments de novembre i desembre
    When es descarrega el CSV filtrat per desembre
    Then el fitxer conté la capçalera definida i només els moviments de desembre ordenats

  @GS-91 @RF-79
  Scenario: Exportació buida
    Given un filtre sense resultats
    When es descarrega el CSV
    Then el fitxer conté únicament la capçalera

  @GS-92 @RF-80
  Scenario: Confirmació de modificacions
    Given un formulari vàlid de cadascuna de les noves operacions de modificació
    When es completa cada operació
    Then cada resposta és HTTP 303 i la destinació mostra una confirmació

  @GS-93 @RNF-17
  Scenario: Migració idempotent
    Given una base de dades antiga amb moviments
    When s’inicialitza dues vegades
    Then les dades antigues es mantenen i no es dupliquen categories ni taules

  @GS-94 @RNF-18
  Scenario: Alternativa textual
    Given un resum amb despeses i un objectiu amb aportacions
    When es consulten els gràfics sense dependre del color
    Then els noms, imports i percentatges són llegibles com a text

  @GS-95 @RNF-19
  Scenario: CSV amb camps especials
    Given moviments amb conceptes que contenen punt i coma, cometes, salts de línia i un concepte que comença per =
    When s’exporta i es llegeix el CSV amb el mòdul csv
    Then cada moviment ocupa un registre lògic, els camps es recuperen correctament i el concepte de fórmula té un apòstrof inicial

  @GS-96 @RNF-20
  Scenario: Consultes sense modificació
    Given un pressupost i un objectiu amb aportacions
    When es consulten totes les rutes GET noves incloses les confirmacions
    Then les dades de negoci es mantenen intactes

  @GS-97 @RNF-04
  Scenario: Integritat de les aportacions
    Given una base de dades inicialitzada
    When s’intenta inserir una aportació amb objectiu inexistent
    Then SQLite rebutja la inserció

  @GS-98 @RNF-10 @RNF-11
  Scenario: Accessibilitat de pantalles noves
    Given les pantalles noves de resum, pressupost i objectius
    When es consulten a 360, 768 i 1440 píxels i es navega amb teclat
    Then no hi ha desbordament horitzontal de pàgina i els controls tenen etiquetes i focus visible

  @GS-99 @RNF-16
  Scenario: Precisió de les aportacions
    Given un objectiu de 100 cèntims
    When es registren aportacions de 10 i 20 cèntims
    Then l’estalvi és 0,30 € i el progrés és 30%

  @GS-100 @RF-34
  Scenario: Conservació del resum global
    Given moviments de dos mesos
    When es filtra el llistat per un mes
    Then els totals globals continuen incloent tots els moviments

```

### 5.13. Verificacions tècniques — Increment 2

**VT-08 — Regressió**

Executar les 84 proves de referència de l’increment 1 i totes les noves; justificar qualsevol adaptació de proves sense relaxar els criteris originals.

**VT-09 — Migració**

Verificar l’ampliació idempotent sobre una còpia temporal de la base de dades antiga i la integritat referencial.

**VT-10 — Interfície**

Verificar manualment els filtres, gràfics, pressupostos, objectius, aportacions, cancel·lacions i exportació; repetir GS-48 i GS-49 a les pantalles noves.

**VT-11 — Qualitat tècnica**

Revisar separació de responsabilitats, consultes parametritzades, enters monetaris, CSV, dependències i coherència Mermaid.

**VT-12 — Execució i traçabilitat**

Executar l’aplicació i pytest al Dev Container; revisar correspondència US–RF–GS–tasques i historial Git.

### 5.14. Criteris de finalització de l'increment 2

- RF-39 a RF-80 i RNF-17 a RNF-20 implementats i verificats; els requisits previs continuen complint-se.
- GS-51 a GS-100 verificats mitjançant pytest o comprovació manual justificada.
- VT-08 a VT-12 satisfactoris i regressió de l'increment 1 superada.
- Models Mermaid coherents amb la implementació i tasques atòmiques completades amb commits independents.
- Aplicació executable al Dev Container i aprovació de l'equip.
- Resultats reals documentats a l'especificació i tancament registrat a l'historial de versions. No es declara cap verificació nova superada abans d'executar-la.

### 5.15. Resultats de la validació de l'increment 2

Data de la validació: 2026-12-18.

Resultat global: satisfactòria. L'equip ha confirmat manualment les comprovacions pendents i ha autoritzat explícitament el tancament de l'increment 2.

**Comprovacions automatitzades**

- `python3 -m pytest -q`: 276 proves superades, 0 fallides.
- La suite cobreix regressió de l'increment 1 i escenaris/controls automatitzables de l'increment 2 (filtres, resum mensual, gràfic, pressupost, objectius, aportacions, progrés, exportació CSV, persistència, migració, integritat, seguretat i accessibilitat estructural).
- `git diff --check`: sense incidències abans del tancament documental.
- Execució al Dev Container: `python3 -m flask --app src.app run --host=0.0.0.0 --port=5000` arrenca correctament; comprovació local amb `curl` retorna HTTP 200 a `/`, `/resum` i `/objectius`.

**Comprovacions manuals/documentals confirmades per l'equip**

- VT-10 complet: filtres, gràfics, pressupostos, objectius, aportacions, cancel·lacions i exportació verificats manualment.
- GS-48 i GS-49 verificats manualment i repetits a les pantalles noves.
- GS-98 verificat manualment (navegació per teclat, focus visible i comportament a 360/768/1440 px a les pantalles noves).
- Traçabilitat US–RF–GS–tasques revisada i coherent.
- Models Mermaid revisats i coherents amb la implementació final.

**Verificacions tècniques**

- VT-08 regressió: satisfactòria (suite completa en verd, incloent proves de referència de l'increment 1).
- VT-09 migració: satisfactòria (prova d'inicialització idempotent sobre BD antiga amb conservació de dades).
- VT-10 interfície: satisfactòria segons comprovació manual confirmada per l'equip.
- VT-11 qualitat tècnica: satisfactòria (separació de responsabilitats, consultes parametritzades, enters en cèntims, CSV estàndard, sense dependències noves, Mermaid coherent).
- VT-12 execució i traçabilitat: satisfactòria (execució i pytest al Dev Container; traçabilitat/historial revisats; tancament autoritzat per l'equip).
