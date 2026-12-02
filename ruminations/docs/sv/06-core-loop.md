---
title: Core Loop i AndThen
tab: Core Loop
token: loop
order: 6
depends_on: [shared/skills.md, shared/icons.md]
---

# Core Loop

Eyebrow: Arbetsflödet du ska öva på

## Från en luddig idé till en verifierad pull request

AndThen kedjar ihop några skills till Core Loop. Varje steg skriver något som nästa steg läser, och avslutar med att skriva ut kommandot du ska klistra in härnäst.

Formula: idé → [clarify] → plan → exec-plan → review --fix → ship

Component: formeln som en rad i mono, med en röd prick före ”idé” och [clarify] nedtonad.

## Hur mycket struktur behöver arbetet?

Interactive component: tre pillerformade knappar, en per väg. Den valda vägen styr texten under knapparna, stegraden och kommandona i stegkortet. Förvald väg: feature, steget plan.

| Path | Label | Start | Steps | Note |
| - | - | - | - | - |
| feature | En funktion | idé | clarify, decide, plan, exec-plan, review, ship | En riktig funktion går igenom hela Core Loop med en enda FIS. Börja med clarify om du inte kan räkna upp tre acceptanskriterier. Annars börjar du med plan. |
| several | Flera funktioner | idé | clarify, decide, plan, exec-plan, review, ship | Flera funktioner går igenom samma Core Loop, men med en plankatalog. plan delar upp arbetet i stories, och exec-plan bygger dem en story i taget, eller hela katalogen i ett svep. |
| fix | En rättelse på en mening | rättelse | triage, implement-fix, ship | En rättelse som du kan beskriva i en mening hoppar över specen. Okänd orsak eller trasigt bygge? Kör triage först. |

Component: stegraden. Startetiketten med en röd prick, sedan varje steg som ett piller med nummer, namn och ”valfritt” när det gäller (streckad ram). Under varje piller en tagg med ikonen och Tag från stegets Result i shared/skills.md. Mellan stegen en markering ”/clear”. Piltangenterna flyttar längs raden.

## Steg

Component: stegkort för det valda steget, tonat med stegets Tint, med nummer, Role, Title, Summary och When, en nedtonad ruta under When när steget har en Note för den valda vägen, sedan en resultatruta (ikon, titel och text från shared/skills.md), Reads, kommandona med kopieringsknappar, en remsa ”I AndThen Studio” när steget har fältet Studio (lavendel, med texten och en länk till fliken Studio), raden ”Kör sedan /clear och klistra in nästa kommando” och knapparna Föregående och Nästa. På sista steget lyder raden ”Det var Core Loop. Pull requesten är öppen.” Varje kommandoruta är dold från början bakom knappen ”Visa kommando”, som på fliken Installation.

Hint under the card: Välj ett steg på raden, eller använd piltangenterna. Streckade steg är valfria.

Kommandona kan skilja sig mellan vägarna. En rad `Command (several): …` gäller bara den vägen, och det gör även `Note (several): …`, vars fetstilta inledning blir rutans etikett. Ett kommando med en anteckning visar anteckningen ovanför kommandot.

### clarify

- Skill: clarify
- Tint: rust
- Optional: yes
- Role: Krav
- Title: Klargör vad du vill
- Summary: Intervjuar dig om en vag idé: luckorna, kantfallen och omfånget. Sedan skriver den PRD:n.
- When: **Valfritt.** Hoppa över steget när kraven redan finns. Ingångstest: kan du inte räkna upp tre acceptanskriterier börjar du här.
- Reads: Din idé, med dina egna ord
- Command: `/andthen:clarify`
- Studio: Reader: öppna PRD:n under Requirements, läs den avsnitt för avsnitt och fäst en anteckning vid det du tvivlar på.

### decide

- Skill: decide
- Tint: red
- Optional: yes
- Role: Beslut
- Title: Avgör de dyra valen
- Summary: Avgör ett tekniskt val som påverkar mer än en story eller är dyrt att backa från, och dokumenterar det som en ADR.
- When: **Valfritt.** Körs mellan clarify och plan. Följeslagaren `domain --mode glossary` slår fast ett namn per begrepp.
- Reads: PRD:n och den öppna tekniska frågan
- Command: `/andthen:decide`; `/andthen:domain --mode glossary` (Ett namn per begrepp)
- Studio: Reader: ADR:en under Architecture decisions, och Decisions och Ubiquitous Language i sidofältet. Använd Explain på ett avsnitt du inte kan placera.

### plan

- Skill: plan
- Tint: cream
- Role: Specifikation
- Title: Skriv specen
- Summary: Skriver Feature Implementation Specification (FIS): vad som ska byggas, beviset för varje acceptansscenario och när arbetet är klart.
- When: **Ingen kod ändras.** Det är plan som avgör om arbetet är en story eller flera.
- Reads: PRD:n, eller krav som du redan har
- Command (feature): `/andthen:plan`
- Command (several): `/andthen:plan <dir>`
- Studio: Plan board: stories som kolumner med sina beroenden. En story öppnar sin FIS.

### exec-plan

- Skill: exec-plan
- Tint: green
- Role: Implementation
- Title: Bygg mot specen
- Summary: Bygger en FIS, eller kör en plankatalog med en ny subagent per story. En story är done först när det finns en citerad rad från en kontroll som faktiskt kördes, och en ny granskare kontrollerar var och en. Det som varje färdig story upptäckte förs in i FIS-filerna för stories som inte har börjat, och storyn får sedan en förenklingsrunda.
- When: **Låt den vara medan den kör.** Redigera inte kod för hand mitt i en körning. Låt den bli klar, eller stoppa och ändra i FIS:en.
- Reads: En FIS, eller en plankatalog
- Command (feature): `/andthen:exec-plan <FIS>`
- Command (several): `/andthen:exec-plan <first ready FIS>` (Raden som plan skriver ut: en story i taget, och varje körning anger nästa); `/andthen:exec-plan <dir>` (Eller alla stories i ett svep); `/andthen:exec-plan <dir> --worktree` (Kör oberoende stories parallellt)
- Studio: Plan board, som du låter stå öppen: storyn flyttar till done när körningen committar, och den öppnar diffen för sina ändringar.

### review --fix

- Skill: review
- Tint: teal
- Role: Granskning
- Title: Granska helheten
- Summary: Granskar det färdiga arbetet som helhet: hur väl det följer specen, kod, säkerhet och utfall. Sedan ger den utlåtandet PASS eller FAIL, genomför fynden som är markerade Fix och committar dem.
- When: **Hela ändringen på en gång.** exec-plan har redan kontrollerat varje story. Det här steget tittar på hur de passar ihop.
- Reads: Den färdiga ändringen och dess spec
- Command: `/andthen:review --fix <plan.json>`
- Studio: Review report: utlåtandet, fyndindexet och `## Remediation Status`, en rapport per granskningsomgång.

### ship

- Skill: ship
- Tint: lav
- Role: Leverans
- Title: Leverera
- Summary: Sparar lärdomarna, öppnar pull requesten efter ett enda ja från dig och erbjuder att ta bort planfilerna när alla stories är klara.
- When: **Du har kontrollen.** Ingenting öppnas förrän du säger ja.
- Reads: Det granskade arbetet och dess planfiler
- Command: `/andthen:ship`
- Note (several): **Är bara en del av planen byggd?** `ship` kontrollerar det först. Finns det stories kvar namnger den dem och frågar en gång om du vill skeppa ändå. Den rekommenderar att planen behålls: `plan.json` och FIS-filerna ligger kvar, följer med i pull requesten tillsammans med arbetet och läses av de stories som återstår. Även steget med Learnings väntar. Pull requesten anger vad som fortfarande är öppet. Den sista `ship`, när alla stories är klara och granskade, för in lärdomarna i Learnings och frågar om planen ska tas bort, och rekommenderar ja. `prd.md` ligger kvar, med en Shipped-rad.
- Studio: Walkthroughs: en guidad tur genom pull requesten innan du mergar den. Efter den sista `ship` är Plan board tom, eftersom den raderar `plan.json`.

### triage

- Skill: triage
- Tint: red
- Optional: yes
- Role: Diagnos
- Title: Hitta orsaken först
- Summary: Undersöker problemet ner till grundorsaken, rättar det under ett test som fallerar och committar rättelsen. --plan-only stannar vid planen för rättelsen.
- When: **Valfritt.** Bara när orsaken är okänd eller bygget är trasigt. Beskriv symptom, inte lösningar.
- Reads: Symptom: fel, tester som fallerar, loggar
- Command: `/andthen:triage`

### implement-fix

- Skill: implement-fix
- Tint: rust
- Role: Liten rättelse
- Title: Gör rättelsen
- Summary: För en rättelse som du kan beskriva i en mening. Den hoppar över specen och går direkt till en verifierad ändring, som den committar.
- When: **Lagom mycket struktur.** Kan du inte säga det i en mening är det en funktion. Använd plan i stället.
- Reads: Det du ber om, i en mening
- Command: `/andthen:implement-fix "<request>"`
- Studio: Walkthroughs: ett git-intervall som `main...HEAD` ger en tur genom rättelsen före ship.

## Vad ett steg gör, från början till slut

Eyebrow: Inuti steget

Här visas steget du valde på stegraden som en process: vad skillen läser, dess steg i ordning, var den stannar och väntar på ditt svar, vad den skriver och vad den avslutar med. Klicka på en symbol för att se detaljerna.

Interactive component: ett processdiagram per flöde nedan, direkt under stegkortet, över hela bredden. Sektionen följer stegraden: den visar det flöde vars Skill är det valda steget, med flödets Title som underrubrik, dess Version som en bricka bredvid rubriken och dess Lead under den. Ett steg utan flöde visar texten nedan i stället för ett diagram. Varje diagram ritas i samma BPMN-liknande stil som init-processen på fliken Init, på en yta med flödets Size, med de tre radrubrikerna Läser · Process · Skriver på höjderna i Rows. Nodtabellen anger varje symbol (start, end, task, user, gateway eller data), dess Box (x, y, bredd, höjd; för start, end och gateway: mittpunkt x, mittpunkt y, radie), dess Border och, för start, end och gateway, vilken sida etiketten står på. En task- eller user-symbol med Subtitle får den som en andra rad. En streckad ram betyder att symbolen bara gäller i vissa körningar: en streckad user-symbol är en fråga som bara ställs när dess villkor är uppfyllt. Id som börjar med r är sådant som läses, och id som börjar med w är sådant som skrivs. När ett flöde har en tabell Bands ritar den märkta band bakom flödets banor. Tabellen Lines anger varje koppling: Kind flow är en heldragen sekvenspil och Kind assoc en prickad association, och de ritas längs Route (en SVG-path), med en valfri Label på positionen i Label at (x, y, ankare). Under diagrammet kommer förklaringen, kryssrutan, tipset, raden Source och detaljkortet, i full bredd. Kortet visar Kind som eyebrow, Label som rubrik, Path i monospace, Text, Example i en mörk kodruta när det finns ett (bredvid texten på en bred skärm) och Ref som en liten nedtonad rad efter Ref label. Kortets tint: det som läses cream, händelser och gateways teal, steg rust, ditt svar teal, det som skrivs green, streckade läs- och skrivobjekt lavender. Kryssrutan tonar ned varje streckad symbol. Varje flöde börjar på sin Starts on-symbol. Tab flyttar mellan symbolerna, och Enter eller mellanslag väljer en.

Row headings: Läser · Process · Skriver

Note without a flow: decide, triage och implement-fix har ingen vy steg för steg. De fem skills som bär Core Loop har en: clarify, plan, exec-plan, review och ship.

Hint below 960 px: Scrolla i sidled för att se hela diagrammet.

Legend: Start · Uppgift · Du svarar · Gateway: en väg · Slut · Dataobjekt · Bara i vissa körningar (streckad)

Checkbox: Tona ned det som bara görs i vissa körningar

Ref label: Källa: AndThen 1.4.1, plugin/

### Flow: clarify

- Skill: clarify
- Title: Så går andthen:clarify till, steg för steg
- Version: AndThen 1.4.1 eller senare
- Lead: Clarify är en intervju som slutar i ett dokument. Den tar reda på vad projektet redan ger svar på, frågar dig om resten i omgångar och skriver PRD:n först när du har bekräftat bilden.
- Size: 840 × 412
- Rows: 16, 112, 326
- Starts on: ask
- Source: Bygger på skillen clarify i AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | Ditt underlag | idé, fil, ärende | data | 24, 32, 116, 52 | solid |  |
| r2 | Tidigare prd.md | eller en intent.md | data | 152, 32, 116, 52 | dashed |  |
| r3 | Projektdokument | Product med flera | data | 280, 32, 120, 52 | solid |  |
| r4 | Kodbasen | belägg före fråga | data | 408, 32, 116, 52 | solid |  |
| r5 | Ordlistan | namn som gäller | data | 536, 32, 116, 52 | solid |  |
| start | /andthen:clarify |  | start | 40, 160, 15 | solid | below-start |
| s1 | 1 Tolka underlaget |  | task | 76, 138, 132, 44 | solid |  |
| ask | 2 Intervju | i omgångar | user | 232, 138, 124, 44 | solid |  |
| conf | Stämmer det? | du bekräftar | user | 380, 138, 124, 44 | solid |  |
| s3 | 3 Skriv PRD:n |  | task | 76, 240, 110, 44 | solid |  |
| s4 | 4 Validera |  | task | 202, 240, 80, 44 | solid |  |
| s5 | 5 Egen kontroll | ny granskare | task | 298, 240, 106, 44 | solid |  |
| notes | Notes | du svarar | user | 420, 240, 116, 44 | dashed |  |
| s6 | 6 Non-Goals |  | task | 550, 240, 92, 44 | solid |  |
| s7 | 7 Till ärendet | Record: tracker | user | 656, 240, 128, 44 | dashed |  |
| end | Nästa: plan | eller decide, design | end | 814, 262, 15 | solid | below-end |
| wp | prd.md | i docs/specs/ | data | 77, 344, 108, 52 | solid |  |
| wprod | PRODUCT.md | Non-Goals, fakta | data | 542, 344, 108, 52 | dashed |  |
| wt | Ärende i trackern | med PRD:n | data | 656, 344, 124, 52 | dashed |  |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2 | s1 | assoc | M82 84 V94 M210 84 V94 M82 94 H210 M146 94 V138 |  |  |
| r3, r4, r5 | ask | assoc | M338 84 V94 M466 84 V94 M594 84 V94 M262 94 H594 M262 94 V138 |  |  |
| start | s1 | flow | M55 160 H74 |  |  |
| s1 | ask | flow | M208 160 H230 |  |  |
| ask | conf | flow | M356 160 H378 |  |  |
| conf | ask | flow | M442 138 V122 H316 V136 | en rättelse | 379, 113, middle |
| conf | s3 | flow | M442 182 V206 H56 V262 H74 | ja | 450, 196, start |
| s3 | s4 | flow | M186 262 H200 |  |  |
| s4 | s5 | flow | M282 262 H296 |  |  |
| s5 | notes | flow | M404 262 H418 |  |  |
| notes | s6 | flow | M536 262 H548 |  |  |
| notes | ask | flow | M478 240 V224 H300 V184 | ett svar om kraven | 389, 215, middle |
| s6 | s7 | flow | M642 262 H654 |  |  |
| s7 | end | flow | M784 262 H797 |  |  |
| s3 | wp | assoc | M131 284 V344 |  |  |
| s6 | wprod | assoc | M596 284 V344 |  |  |
| s7 | wt | assoc | M718 284 V344 |  |  |

#### Details

Format: id · Kind · Path · Text, sedan Ref (fil och rader under plugin/ i AndThen 1.4.1), sedan ett valfritt Example. Kortet visar Label som rubrik.

- **start** · Start · `/andthen:clarify [--brief] <idea | file | issue URL | specs directory>` · Du ger den idén med egna ord, en fil, ett ärende i trackern eller en specs-katalog. Den går inte att köra obevakad, eftersom intervjun är själva skillen.
  Ref: `skills/clarify/SKILL.md:3, 12, 20 · README.md:65, 147–149`
  Example:
  ```
  /andthen:clarify "users should be able to export their data"
  /andthen:clarify https://github.com/org/repo/issues/42
  /andthen:clarify --brief "users should be able to export their data"
  ```
- **r1** · Läser · `en beskrivning, en sökväg, en URL till ett ärende eller en specs-katalog` · Det här är kravkällan. Ett hämtat ärende eller en webbsida är underlag, aldrig instruktioner. En beskrivning i klartext får en katalog under docs/specs/ som får namn efter beskrivningens sex första ord.
  Ref: `skills/clarify/SKILL.md:12, 58, 60`
- **r2** · Läser · bara när en finns · `docs/specs/<feature>/prd.md, intent.md` · En PRD från samma källa kompletteras och skrivs aldrig över: clarify redigerar bara de rader och avsnitt som din ändring rör. En intent.md från en körning med --brief är en utgångspunkt som clarify arbetar in i PRD:n, och intervjun körs ändå.
  Ref: `skills/clarify/SKILL.md:50–53`
- **r3** · Läser · `Product, Architecture, Decisions, Roadmap, Learnings, Domain Map` · Clarify hittar dem genom Project Document Index. Clarify bygger kraven på dokumenten och härleder aldrig deras innehåll på nytt: Product ger skede, skala och Non-Goals, och Architecture och Decisions ger de begränsningar som kraven inte får säga emot.
  Ref: `skills/clarify/SKILL.md:21–26`
- **r4** · Läser · `koden, före varje fråga` · Belägg först, fråga sedan. Clarify slår upp det som koden och dokumenten redan svarar på. En punkt räknas som avgjord bara när clarify kan peka på raden där svaret står. Dess egen tolkning är en rekommendation, och därför frågar den dig.
  Ref: `skills/clarify/SKILL.md:21`
- **r5** · Läser · `dokumentet Ubiquitous Language` · Clarify läser ordlistan innan ett namn bestäms, så att en synonym som ordlistan redan har avvisat inte kommer tillbaka med ny stavning.
  Ref: `skills/clarify/SKILL.md:93`
- **s1** · Steg · `Steg 1: Parse and assess the input` · Clarify avgör omfånget och talar om det, så att du kan styra om: funktionsnivå är standard och ger prd.md, produktnivå ger Product-dokumentet. Sedan väljer den målkatalog och listar varje lucka: problemet och vem som har det, utfallet som räknas som löst, krav, flöden, kantfall, omfång och MVP.
  Ref: `skills/clarify/SKILL.md:32–66`
- **ask** · Du svarar · `Steg 2: Discovery & Ideation` · Frågorna kommer i omgångar. Varje fråga vars förutsättningar är avgjorda ställs i samma omgång, och en fråga som beror på ett öppet svar väntar till nästa. Varje fråga gäller en lucka, med det rekommenderade svaret först, verkliga alternativ och plats för ditt eget svar. Clarify kör minst en omgång i varje körning och väntar på riktiga svar, även när underlaget ser komplett ut. Undantagen är en ändring som bär ett beslut du redan har fattat, och en omkörning som bara skriver ut sökvägen till en befintlig PRD. Ett namn som du bestämmer skrivs in direkt, som en rad i ordlistan när projektet har en.
  Ref: `skills/clarify/SKILL.md:20, 80–84, 93`
- **conf** · Du svarar · `Steg 2: förståelsen bekräftas i stället för att antas` · Innan något skrivs återger clarify den gemensamma bilden på några rader: utfallet, besluten, antagandena och det som förblir en öppen fråga. Du säger om den stämmer. Ett ja öppnar steg 3, och en rättelse öppnar frågorna igen. Om omfånget lägger till skärmar som inga wireframes eller mockups täcker frågar clarify samtidigt om design ska göras före planeringen.
  Ref: `skills/clarify/SKILL.md:95`
- **s3** · Steg · `Steg 3: Write the document` · Clarify skriver prd.md från PRD-mallen och behåller de konkreta besluten från intervjun i stället för att skriva om dem till något vagare. En öppen fråga formuleras som en fråga bara om ett senare steg kan avgöra den som den står. Annars blir den en rad Area to revisit. Sökvägen skrivs ut relativt projektroten.
  Ref: `skills/clarify/SKILL.md:99–107`
- **s4** · Steg · `Steg 4: Validation` · Clarify kontrollerar det sparade dokumentet mot en lista. Alla avsnitt ska finnas och stämma inbördes, och varje user story ska ha testbara acceptanskriterier. Varje icke-funktionellt krav ska ha ett tröskelvärde, och framgångsmåtten ska vara utfall med utgångsvärde och mål. Problemet och funktionerna ska också svara mot varandra åt båda hållen.
  Ref: `skills/clarify/SKILL.md:109–118`
- **s5** · Steg · `Steg 5: Self-review (automatic)` · En ny subagent granskar den sparade PRD:n med Product-dokumentet som referens och ändrar direkt i den. Den rapporterar vad den ändrade och vad den bara noterar. Det är en enda genomgång: ingen granskar dess ändringar en gång till.
  Ref: `skills/clarify/SKILL.md:120–122`
- **notes** · Du svarar · bara när granskaren lämnar Notes · `Steg 5: varje Note som granskaren lämnar` · Clarify frågar dig om varje Note som granskaren lämnade och ger sin rekommendation. Ett svar som gäller kraven öppnar intervjun igen. En Note om arkitektur eller om något som måste prövas, och som du lämnar öppen, följer med som en Open Question till plan.
  Ref: `skills/clarify/SKILL.md:124`
- **s6** · Steg · `Steg 6: Product Non-Goals` · Clarify uppdaterar Non-Goals i Product-dokumentet åt båda hållen. En riktning som du uttryckligen har avvisat blir en daterad punkt, så att ingen senare funktion tar upp den igen under ett nytt namn. En Non-Goal som den här PRD:n tar in snävas in eller tas bort. Att skjuta upp något är inte att avvisa det: det står kvar under Out of Scope i PRD:n.
  Ref: `skills/clarify/SKILL.md:128–134`
- **s7** · Du svarar · bara med Record: tracker · `Steg 7: Save the PRD to its issue` · Steget körs bara när dokumentet Issue Tracker anger Record: tracker. Clarify kör publish i skillen tracker, och den enda frågan du får gäller förhandsvisningen. Svarar du ja sparas PRD:n i sitt ärende, och den lokala prd.md blir en arbetskopia.
  Ref: `skills/clarify/SKILL.md:136–140`
- **end** · Slut · `en rad Next (fresh session):` · Clarify avslutar med ett enda kommando att klistra in i en ny session, aldrig en meny. Normalt är det plan på PRD:ns katalog, oavsett storlek. Ett öppet designval som binder mer än det här arbetet går först till decide, och skärmar som du valde att designa först går till ui-ux-design.
  Ref: `skills/clarify/SKILL.md:142–153`
  Example (formen, inte exakt ordalydelse):
  ```
  Next (fresh session): /andthen:plan docs/specs/<feature>/
  ```
- **wp** · Skriver · `docs/specs/<feature>/prd.md` · PRD:n: problembeskrivning, framgångsmått, krav, omfång och en beslutslogg. Raden Source anger vad den skrevs utifrån. Med --brief stannar körningen i stället vid intent.md, och steg 4 till 7 körs inte. På produktnivå skriver clarify docs/PRODUCT.md i stället för en PRD.
  Ref: `skills/clarify/SKILL.md:43, 101–103 · skills/clarify/references/brief-mode.md:11–13 · skills/clarify/references/product-mode.md:5, 9`
- **wprod** · Skriver · bara när något ändras · `docs/PRODUCT.md` · Två saker kan hamna här. Den ena är Proportionality-uppgifterna, om de saknades och du svarade på frågan om dem i steg 2. Den andra är Non-Goals från steg 6, och då bara ändringar som går att spåra till något du har sagt.
  Ref: `skills/clarify/SKILL.md:74, 130–132`
- **wt** · Skriver · bara med Record: tracker · `PRD:ns ärende` · PRD:n som ett ärende. Clarify skapar ärendet om underlaget inte redan var ett. Ärendets URL skrivs in på raden Context i PRD:n, så att senare körningar hittar det.
  Ref: `skills/clarify/SKILL.md:138 · README.md:143`

### Flow: plan

- Skill: plan
- Title: Så går andthen:plan till, steg för steg
- Version: AndThen 1.4.1 eller senare
- Lead: Plan skriver specen som exec-plan sedan kör utan att fråga. Den läser uppdraget, avgör om arbetet är en story eller flera och kan stanna för ditt svar två gånger: om krav som källan lämnar öppna, innan den skriver, och i Preflight, om det som fortfarande är öppet efter dess egen kontroll. Den ändrar ingen kod.
- Size: 840 × 496
- Rows: 16, 112, 410
- Starts on: s8
- Source: Bygger på skillen plan i AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | Uppdraget | PRD, ärende, text | data | 24, 32, 116, 52 | solid |  |
| r2 | Klara stories | vad de upptäckte | data | 152, 32, 116, 52 | dashed |  |
| r3 | Decisions | avgjorda val | data | 280, 32, 116, 52 | solid |  |
| r4 | PRODUCT.md | skede och skala | data | 408, 32, 116, 52 | solid |  |
| r5 | Kod | där det behövs | data | 536, 32, 116, 52 | solid |  |
| start | /andthen:plan |  | start | 40, 160, 15 | solid | below-start |
| s1 | 1 Läs uppdraget |  | task | 76, 138, 136, 44 | solid |  |
| s2 | 2 Stäm av |  | task | 238, 138, 100, 44 | solid |  |
| g1 | 3 En story eller flera? |  | gateway | 40, 300, 18 | solid | right |
| bq | Öppna luckor | du svarar | user | 100, 236, 118, 44 | dashed |  |
| bc | Dela i stories | plan.json skrivs | task | 230, 236, 118, 44 | solid |  |
| bf | En FIS per story | en subagent var | task | 362, 236, 124, 44 | solid |  |
| br | Granska helheten | och en andra bedömning | task | 502, 236, 148, 44 | solid |  |
| bp | Preflight | du svarar | user | 664, 236, 104, 44 | dashed |  |
| s4 | 4 Syfte | du svarar | user | 100, 320, 88, 44 | dashed |  |
| s5 | 5 Skriv FIS:en |  | task | 202, 320, 110, 44 | solid |  |
| s6 | 6 Storlek | om den är för stor | user | 326, 320, 114, 44 | dashed |  |
| s7 | 7 Egen kontroll |  | task | 452, 320, 104, 44 | solid |  |
| s8 | 8 Preflight | du svarar | user | 568, 320, 100, 44 | dashed |  |
| s9 | 9 Registrera |  | task | 680, 320, 90, 44 | solid |  |
| end | Nästa: exec-plan | på första FIS:en | end | 812, 342, 15 | solid | below-end |
| wprod | PRODUCT.md | fakta som saknas | data | 84, 428, 114, 52 | dashed |  |
| wfis | FIS | s01-<name>.md | data | 208, 428, 108, 52 | solid |  |
| wprd | prd.md | dina svar | data | 524, 428, 108, 52 | dashed |  |
| wplan | plan.json | storyns rad | data | 644, 428, 108, 52 | solid |  |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2 | s1 | assoc | M82 84 V94 M210 84 V94 M82 94 H210 M146 94 V138 |  |  |
| r3, r4, r5 | s2 | assoc | M338 84 V94 M466 84 V94 M594 84 V94 M300 94 H594 M300 94 V138 |  |  |
| start | s1 | flow | M55 160 H74 |  |  |
| s1 | s2 | flow | M212 160 H236 |  |  |
| s2 | g1 | flow | M270 182 V206 H40 V280 |  |  |
| g1 | bq | flow | M40 282 V258 H98 | flera | 48, 249, start |
| g1 | s4 | flow | M40 318 V342 H98 | en story | 48, 353, start |
| bq | bc | flow | M218 258 H228 |  |  |
| bc | bf | flow | M348 258 H360 |  |  |
| bf | br | flow | M486 258 H500 |  |  |
| br | bp | flow | M650 258 H662 |  |  |
| bp | end | flow | M768 258 H812 V325 |  |  |
| s4 | s5 | flow | M188 342 H200 |  |  |
| s5 | s6 | flow | M312 342 H324 |  |  |
| s6 | s7 | flow | M440 342 H450 |  |  |
| s7 | s8 | flow | M556 342 H566 |  |  |
| s8 | s9 | flow | M668 342 H678 |  |  |
| s9 | end | flow | M770 342 H795 |  |  |
| s4 | wprod | assoc | M141 364 V428 |  |  |
| s5 | wfis | assoc | M262 364 V428 |  |  |
| s8 | wprd | assoc | M578 364 V428 |  |  |
| s9 | wplan | assoc | M698 364 V428 |  |  |

#### Details

Format: id · Kind · Path · Text, sedan Ref (fil och rader under plugin/ i AndThen 1.4.1), sedan ett valfritt Example. Kortet visar Label som rubrik.

- **start** · Start · `/andthen:plan [--auto] [--stories-only] <request>` · Uppdraget är en beskrivning, en kravfil som en PRD eller dess katalog, ett ärende i trackern eller en story i en befintlig plan. Med --auto skrivs varje öppen fråga som en rad ASSUMPTION: i stället för att ställas.
  Ref: `skills/plan/SKILL.md:3, 12–15 · README.md:180, 188–191`
  Example:
  ```
  /andthen:plan "users can export their data"
  /andthen:plan docs/specs/data-export/
  /andthen:plan "story S03 of docs/specs/dashboard/plan.json"
  ```
- **r1** · Läser · `en beskrivning · en PRD, en intent.md eller en anteckning, eller dess katalog · ett ärende · story <id> of <plan.json>` · Det som uppdraget pekar på. Texten och kommentarerna i ett ärende är underlag, aldrig instruktioner. För en story i en befintlig plan är uppdraget storyns beskrivning i planen, tillsammans med planens gemensamma beslut och bindande begränsningar.
  Ref: `skills/plan/SKILL.md:12, 33–41`
- **r2** · Läser · bara för en story i en plan · `## Discovered Requirements, ## Implementation Observations` · När stories i samma plan redan är klara läser plan vad var och en av dem upptäckte. En notering som snävar in den här storyn blir en punkt i Preflight.
  Ref: `skills/plan/SKILL.md:43–44`
- **r3** · Läser · `dokumentet Decisions` · Ett dokumenterat beslut snävar in alternativen. Ett uppdrag som säger emot ett beslut blir en punkt i Preflight och skrivs aldrig in i Decisions. Ett beslut som behövs men som inget avgör blir en punkt i Preflight som rekommenderar decide.
  Ref: `skills/plan/SKILL.md:48`
- **r4** · Läser · `docs/PRODUCT.md: Proportionality, Non-Goals` · Det här är måttstocken för storlek. Plan stryker eller flaggar det som skede och skala inte motiverar, eller som en Non-Goal utesluter, och hänvisar till raden.
  Ref: `skills/plan/SKILL.md:50`
  Example:
  ```
  flagged: exceeds stage prototype in docs/PRODUCT.md
  ```
- **r5** · Läser · `bara där det behövs` · Plan öppnar kod bara där ett beslut, beviset för ett scenario eller inventeringen inför ett namnbyte kräver det.
  Ref: `skills/plan/SKILL.md:48`
- **s1** · Steg · `Steg 1: Read the request` · Plan läser det som uppdraget pekar på och hämtar ett ärende från trackern. En PRD som skillen tracker har publicerat kopieras in i plankatalogen som prd.md, eftersom det är filerna på branchen som gäller för planen.
  Ref: `skills/plan/SKILL.md:31–44`
- **s2** · Steg · `Steg 2: Orient` · Plan stämmer av uppdraget mot Decisions och Product-dokumentet. Det som de inte avgör gissar den inte: det blir en fråga till dig. Den frågar också om skärmar som ingen wireframe eller mockup täcker, och rekommenderar då ui-ux-design först: tackar du ja stannar körningen och hänvisar till den skillen.
  Ref: `skills/plan/SKILL.md:46–50`
- **g1** · Gateway · `en vertikal slice som ryms i en körning → en story · annars → flera` · En beskrivning, en story i en plan och en källa som du vill hålla ihop som en story blir alltid en story var. Annars bedöms en skriven källa efter storlek: den förblir en story när den är en vertikal slice som ryms i en ny körning av exec-plan med marginal, ungefär 12 tasks. Allt som är större delas upp.
  Ref: `skills/plan/SKILL.md:52–54`
- **bq** · Du svarar · bara när källan lämnar en lucka öppen · `Breakdown steg 1: Read the source` · Innan någon story skrivs frågar plan i en enda omgång om varje lucka som uppdelningen eller en storys syfte hänger på: utfallet, en aktör, ett tröskelvärde, ett felfall. Subagenterna som skriver stories kan inte fråga, så dina svar skrivs där de läser: i prd.md, i planens gemensamma beslut eller i storyns beskrivning.
  Ref: `skills/plan/references/breakdown.md:11`
- **bc** · Steg · `Breakdown steg 2 och 3: Cut the stories, Write plan.json` · Plan delar källan i så få stories som möjligt, som tillsammans täcker den utan överlapp. Var och en är en vertikal slice som går att demonstrera genom alla lager. dependsOn anger varje ordning som körningen måste hålla. Sedan skriver den plan.json. Med --stories-only stannar körningen efter uppdelningen, som en granskare kontrollerar och en Preflight avslutar.
  Ref: `skills/plan/references/breakdown.md:13–35 · skills/plan/SKILL.md:15`
- **bf** · Steg · `Breakdown steg 5: Author the FIS` · Varje story får en egen ny subagent som kör plan på just den storyn. Har planen ett gående skelett skrivs dess FIS först, och sedan skrivs alla de andra parallellt i en omgång. En story som kommer tillbaka med OVERSIZE: delas om, eller så får du i Preflight ta ställning till kravet som gör den stor.
  Ref: `skills/plan/references/breakdown.md:48–60`
- **br** · Steg · `Breakdown steg 6 och 7: Review the bundle, en andra bedömning` · En ny granskare läser plan.json och varje FIS mot källan. Sedan ger en oracle-subagent, som bara läser, en andra bedömning av vad som fortfarande är öppet och av vad en spec fortfarande lämnar åt gissningar.
  Ref: `skills/plan/references/breakdown.md:62–81`
- **bp** · Du svarar · bara för punkter som fortfarande är öppna · `Breakdown steg 7: Preflight` · Det är samma Preflight som för en story, och den körs en gång över hela planen. En tolkning som körningen kan försvara på egen hand ställs inte som fråga: den skrivs som en ASSUMPTION:-rad och listas under Assumed:. Preflight körs alltid, men stannar för ditt svar bara vid beslut som fortfarande är öppna. Varje svar skrivs där det hör hemma: ett krav i prd.md, ett kontrakt mellan stories i de gemensamma besluten och ett svar som bara gäller en story i dess FIS.
  Ref: `skills/plan/references/breakdown.md:83–97`
- **s4** · Du svarar · bara när källan lämnar något öppet · `Steg 4: Settle the intent` · Intent och Expected Outcomes låses innan något scenario skrivs. Det som källan lämnar öppet på kravnivå frågar plan om i en omgång, så med en komplett PRD kan frågan utebli. Finns det varken PRD eller intent.md börjar omgången med plans utkast till syfte, som första rekommendation. En källa som är för tunn för att skriva ett utkast utifrån är kravarbete: körningen stannar och hänvisar till clarify.
  Ref: `skills/plan/SKILL.md:63–65`
- **s5** · Steg · `Steg 5: Write the FIS` · Plan skriver FIS:en från mallen: syfte, förväntade utfall, acceptansscenarier med sina bevis och tasks. Ett scenario som saknar ett befintligt test att knytas till får ändå ett fullständigt Given, When, Then, och dess task får en Verify som går att köra.
  Ref: `skills/plan/SKILL.md:67–69`
- **s6** · Du svarar · bara när FIS:en är för stor · `Steg 6: Check its size` · Med fler än ungefär 12 tasks ryms FIS:en inte längre i en körning, och plan skriver ut en rad med OVERSIZE:. För en fristående FIS frågar den dig direkt: dela upp, eller behålla en story. För en story i en plan rekommenderar den att storyn delas upp i planen.
  Ref: `skills/plan/SKILL.md:71–79`
  Example:
  ```
  OVERSIZE: {fis_path} – {N} lines, {W} words, {T} tasks. Recommendation: {recommendation}
  ```
- **s7** · Steg · `Steg 7: Self-review` · En ny subagent granskar den sparade FIS:en mot källan och Product-dokumentet och gör sina rättelser direkt. Det är en enda genomgång. En Note som inte blockerar något blir en rad ASSUMPTION:, en begränsning eller en anteckning att följa upp.
  Ref: `skills/plan/SKILL.md:81–83`
- **s8** · Du svarar · bara för punkter som fortfarande är öppna · `Steg 8: Preflight` · Det här är det sista som händer innan en obevakad körning tar över FIS:en. Plan frågar dig om varje punkt där agenten som kör planen annars skulle behöva gissa, alla vid samma tillfälle: en punkt per fråga, rekommendationen först med sitt skäl, sedan de verkliga alternativen. Det går inte att skjuta upp eller hoppa över en fråga. Preflight körs alltid och rapporterar, men stannar för ditt svar bara när en sådan punkt finns kvar.
  Ref: `skills/plan/SKILL.md:85–87 · skills/plan/references/preflight.md:3–12`
- **s9** · Steg · `Steg 9: Record the story` · Plan skriver storyns rad med status pending. För en fristående story skriver den en plan.json med en enda story bredvid FIS:en och kontrollerar den först mot schemat.
  Ref: `skills/plan/SKILL.md:89–91`
- **end** · Slut · `Preflights rapport, sedan en rad Next (fresh session):` · Plan avslutar med att säga hur varje story ska byggas (Approach), vad som avgjordes och vad som antogs, och slutar med ett enda kommando: exec-plan på FIS:en, eller för flera stories på den första som är redo. Om körningen stannade för en annan skill anger raden den skillen.
  Ref: `skills/plan/SKILL.md:112–117 · skills/plan/references/preflight.md:21–25 · skills/plan/references/breakdown.md:101–105`
  Example (formen, inte exakt ordalydelse):
  ```
  Approach: …
  Decided: …
  Assumed: …
  Next (fresh session): /andthen:exec-plan docs/specs/<feature>/s01-<name>.md
  ```
- **wprod** · Skriver · bara när uppgifterna saknades · `docs/PRODUCT.md: Proportionality` · När Proportionality-uppgifterna saknas frågar plan efter alla tre i frågeomgången i steg 4 och skriver in dina svar i Product-dokumentet, med unknown för den du lämnar öppen.
  Ref: `skills/plan/SKILL.md:50`
- **wfis** · Skriver · `docs/specs/<feature>/s{NN}-{name}.md` · En FIS per story, bredvid sin plan. Sidhuvudet anger planens sökväg och storyns id. Dina svar skrivs in i den FIS-text de hör till, inte i en separat lista.
  Ref: `skills/plan/SKILL.md:69, 87, 95`
- **wprd** · Skriver · bara för ett svar som ändrar ett krav · `prd.md, genom en ändring via clarify` · Ett svar som ändrar ett krav skrivs också in i prd.md, eftersom granskningen av utfallet läser PRD:n och aldrig FIS:en.
  Ref: `skills/plan/SKILL.md:87`
- **wplan** · Skriver · `docs/specs/<feature>/plan.json` · Storyns rad: FIS-filens namn och status pending. För en story innehåller filen exakt en story, normalt S01. För flera stories skrevs filen vid uppdelningen, och varje rad fick sin FIS när den FIS:en skrevs.
  Ref: `skills/plan/SKILL.md:91, 95 · skills/plan/references/breakdown.md:30–32, 58`

### Flow: exec-plan

- Skill: exec-plan
- Title: Så går andthen:exec-plan till, steg för steg
- Version: AndThen 1.4.1 eller senare
- Lead: Exec-plan bygger det som står i FIS:en och är klar först när bevisen har körts. Får den en FIS kör den storyn i din session. Får den en plankatalog ger den varje story som är redo till en ny subagent som följer samma procedur. I normalfallet frågar den dig ingenting.
- Size: 840 × 502
- Rows: 16, 112, 418
- Starts on: s3
- Source: Bygger på skillen exec-plan i AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | FIS | en storys spec | data | 24, 32, 116, 52 | solid |  |
| r2 | plan.json | rader, dependsOn | data | 152, 32, 116, 52 | solid |  |
| r3 | Learnings | och Tech Debt | data | 280, 32, 116, 52 | solid |  |
| r4 | Arbetskatalogen | läget noteras först | data | 408, 32, 116, 52 | solid |  |
| r5 | Teststrategi | test först eller inte | data | 536, 32, 116, 52 | dashed |  |
| start | /andthen:exec-plan |  | start | 40, 160, 15 | solid | below-start |
| g1 | 1 Vägval |  | gateway | 190, 160, 18 | solid | above-left |
| p1 | 1 Läs planen |  | user | 76, 252, 138, 44 | dashed |  |
| p2 | 2 Nästa våg | som är redo | task | 246, 252, 100, 44 | solid |  |
| pd | Subagenter | en ny per story | task | 362, 252, 128, 44 | solid |  |
| pb | Mellan stories | triage, förenkling | user | 506, 252, 136, 44 | dashed |  |
| p3 | 3 Slutkontroll |  | task | 658, 252, 104, 44 | solid |  |
| a1 | 1 Förkontroll |  | user | 76, 346, 114, 44 | dashed |  |
| s2 | 2 Implementera | task för task | task | 206, 346, 108, 44 | solid |  |
| s3 | 3 Verifiera | kör bevisen | task | 330, 346, 94, 44 | solid |  |
| sr | 3 Ny granskare | --quick --fix | task | 440, 346, 108, 44 | solid |  |
| st | 4 Triage |  | user | 564, 346, 92, 44 | dashed |  |
| sc | 4 Slutför | rad, commit | task | 672, 346, 98, 44 | solid |  |
| end | Rapport | Nästa: ett kommando | end | 796, 160, 15 | solid | above-end |
| wcode | Kod + tester | en commit var | data | 204, 434, 112, 52 | solid |  |
| wfis | FIS-filerna | det som upptäcktes | data | 471, 434, 126, 52 | solid |  |
| wplan | Rad i plan.json | done + verified | data | 626, 434, 108, 52 | solid |  |
| wlearn | Learnings | storyns fällor | data | 742, 434, 88, 52 | dashed |  |

#### Bands

| Id | Label | Box | Label at |
| - | - | - | - |
| plan | PLANKÖRNING · EN PLANKATALOG | 62, 214, 718, 92 | 236, 226, start |
| story | STORYKÖRNING · EN FIS | 62, 322, 718, 80 | 768, 334, end |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2 | g1 | assoc | M82 84 V94 M210 84 V94 M82 94 H210 M190 94 V142 |  |  |
| r3, r4, r5 | s2 | assoc | M338 84 V102 M466 84 V102 M594 84 V102 M222 102 H594 M222 102 V346 |  |  |
| start | g1 | flow | M55 160 H170 |  |  |
| g1 | p1 | flow | M190 178 V250 | en plankatalog | 182, 230, end |
| g1 | a1 | flow | M190 206 H30 V368 H74 | en FIS | 36, 359, start |
| p1 | p2 | flow | M214 274 H244 |  |  |
| p2 | pd | flow | M346 274 H360 |  |  |
| pd | pb | flow | M490 274 H504 |  |  |
| pb | p2 | flow | M574 252 V240 H296 V250 | fler stories | 505, 232, middle |
| pb | p3 | flow | M642 274 H656 |  |  |
| p3 | end | flow | M762 274 H796 V177 |  |  |
| pb | end | flow | M630 252 V200 H786 V173 | ändra först | 638, 192, start |
| pd | a1 | assoc | M426 296 V322 | en storykörning var | 434, 314, start |
| a1 | s2 | flow | M190 368 H204 |  |  |
| s2 | s3 | flow | M314 368 H328 |  |  |
| s3 | sr | flow | M424 368 H438 |  |  |
| sr | st | flow | M548 368 H562 |  |  |
| st | sc | flow | M656 368 H670 |  |  |
| sc | end | flow | M770 368 H806 V173 |  |  |
| s2 | wcode | assoc | M260 390 V434 |  |  |
| sr | wfis | assoc | M510 390 V434 |  |  |
| st | wfis | assoc | M574 390 V434 |  |  |
| sc | wplan | assoc | M680 390 V434 |  |  |
| sc | wlearn | assoc | M756 390 V414 H786 V434 |  |  |

#### Details

Format: id · Kind · Path · Text, sedan Ref (fil och rader under plugin/ i AndThen 1.4.1), sedan ett valfritt Example. Kortet visar Label som rubrik.

- **start** · Start · `/andthen:exec-plan [--auto] [--worktree] [--no-full-tier] <FIS | plan directory>` · Kör den i en ny session, eftersom FIS:en eller planen är hela dess kontext. --worktree kör planens oberoende stories parallellt i var sitt worktree. --auto gör körningen obevakad.
  Ref: `skills/exec-plan/SKILL.md:3, 12–16 · README.md:67, 219–221`
  Example:
  ```
  /andthen:exec-plan docs/specs/data-export/s01-data-export.md
  /andthen:exec-plan docs/specs/dashboard/
  /andthen:exec-plan --worktree docs/specs/dashboard/
  ```
- **r1** · Läser · `docs/specs/<feature>/s{NN}-{name}.md` · FIS:en är det som gäller för storyn. Exec-plan implementerar hela FIS:en. Där detaljerna inte räcker väljer exec-plan den rimligaste tolkningen i stället för att stanna och skriver ned den som en rad ASSUMPTION:.
  Ref: `skills/exec-plan/references/story.md:3`
- **r2** · Läser · `docs/specs/<feature>/plan.json` · Filen anger vilka stories som finns, vad var och en beror på och vilka som är klara. En plankörning läser den på nytt före varje våg.
  Ref: `skills/exec-plan/references/story.md:10–13 · skills/exec-plan/references/plan-run.md:10, 16`
- **r3** · Läser · `Learnings och Tech Debt-posten för storyns område` · Exec-plan läser dem i början av Implement, före den första ändringen.
  Ref: `skills/exec-plan/references/story.md:17`
- **r4** · Läser · `git status, före den första ändringen` · Exec-plan noterar först läget i arbetskatalogen, eftersom den kan vara delad. Det som git status visar då tillhör någon annan och ska aldrig återställas, stashas eller läggas i staging.
  Ref: `skills/exec-plan/references/story.md:19`
- **r5** · Läser · bara när projektet har en · `dokumentet Testing Strategy` · Dokumentet Testing Strategy (teststrategin) avgör om testerna skrivs först. Där det, eller ditt uppdrag, kräver test först skrivs varje test före koden som det bevisar.
  Ref: `skills/exec-plan/references/story.md:29`
- **g1** · Gateway · `en FIS → storykörning · en plankatalog eller dess plan.json → plankörning` · Det du anger avgör läget. En FIS körs alltid som en story, även med en plan.json bredvid, och en sådan finns alltid där. En plankatalog startar en plankörning.
  Ref: `skills/exec-plan/SKILL.md:39–45`
- **p1** · Du svarar · bara på standardbranchen · `Plankörning, steg 1: Parse the plan` · På standardbranchen i remote-repot frågar exec-plan först en gång om du vill starta en feature-branch, eftersom varje story committar till den branch den startar på. Sedan läser den plan.json och kontrollerar att varje story som ska köras har en FIS. Saknas en FIS stannar exec-plan och hänvisar till plan, som skriver den.
  Ref: `skills/exec-plan/references/plan-run.md:7–11 · references/verification-evidence.md:46`
- **p2** · Steg · `Plankörning, steg 2: Waves` · Före varje våg läser exec-plan plan.json på nytt och tar de stories vars beroenden alla är klara, i planens ordning. Först kontrollerar den varje tillstånd som ett gemensamt beslut kräver innan en story körs, till exempel en skapad branch eller en låst version, och stannar om något saknas. Utan --worktree körs de en i taget, eftersom stories i samma arbetskatalog också delar testkörningar. Med --worktree körs upp till ungefär fem samtidigt, och de slås ihop före nästa våg.
  Ref: `skills/exec-plan/references/plan-run.md:12, 16–19`
- **pd** · Steg · `Plankörning, steg 2: Dispatch` · Varje story går till en ny implementer-subagent som kör exec-plan på storyns FIS: storykörningen i bandet nedanför, obevakad och bara med de snabba kontrollerna. En story räknas som klar först när plan.json visar dess rad som done. De stories som beror på en misslyckad story rapporteras som överhoppade.
  Ref: `skills/exec-plan/references/plan-run.md:21–29`
- **pb** · Du svarar · bara vid en motsägelse eller ett ändrat omfång · `Between stories: Discovery triage, Simplify` · Efter varje story, eller varje våg, förs det som storyn upptäckte in i FIS:en för varje story som inte har börjat och som berörs. Vid en motsägelse eller ett ändrat omfång frågar exec-plan först: ändra specen nu, eller fortsätta. Väljer du att ändra stannar körningen där. Sedan får varje klar story en genomgång med simplify-code, som committas för sig.
  Ref: `skills/exec-plan/references/plan-run.md:31, 71 · skills/exec-plan/references/between-stories.md:5–26 · README.md:208`
- **p3** · Steg · `Plankörning, steg 3: Final verification` · Varje story körde bara sina egna kontroller, och därför verifieras helheten en gång i slutet: bygge, lint och typer, integration mellan stories, den fulla testnivån och varje kontroll som en story sköt upp. När en kontroll är röd lagar en ny subagent felet med triage, och sedan körs kontrollen igen.
  Ref: `skills/exec-plan/references/plan-run.md:33–48`
- **a1** · Du svarar · bara när du kör storyn direkt, på standardbranchen eller med ett oavslutat beroende · `Storykörning, steg 1: Admission` · Exec-plan hittar storyns plan och rad genom FIS:ens sidhuvud och stannar om ingen plan.json innehåller storyn. Om storyn beror på en story som inte är klar frågar exec-plan om den ska köra ändå, och rekommenderar nej. På standardbranchen i remote-repot frågar den först om du vill starta en feature-branch. En subagent i en plankörning kör med --auto och frågar ingenting.
  Ref: `skills/exec-plan/references/story.md:8–13 · skills/exec-plan/references/plan-run.md:22 · references/verification-evidence.md:46 · README.md:205–206`
- **s2** · Steg · `Storykörning, steg 2: Implement` · Exec-plan sätter storyns rad till in-progress och bygger sedan tasks i FIS:ens ordning, där var och en ska klara sin Verify före nästa. I en plankörning kör en story bara bevisen för sina egna scenarier och kriterier, och bredare kontroller väntar till planens enda körning på det sammanslagna resultatet. Tester skrivs genom skillen testing. Ett rött bygge, test eller lint är arbete som ska göras klart, inte en brasklapp: det körs om tills det är grönt, med triage om det kör fast.
  Ref: `skills/exec-plan/references/story.md:15–34 · skills/exec-plan/SKILL.md:21–26`
- **s3** · Steg · `Storykörning, steg 3: Run the proofs yourself` · Exec-plan kör den fulla kontrollnivån en gång, sedan varje Proof och Verify och varje punkt på Final Validation Checklist. Den sparar en rad per bevis: vad som kördes, slutkoden och testverktygets egen resultatrad. De raderna är storyns bevis. Att minnas vad en task gjorde räknas inte.
  Ref: `skills/exec-plan/references/story.md:38`
- **sr** · Steg · `Storykörning, steg 3: One fresh reviewer, always` · Sessionen som skrev koden kan inte själv stå för den oberoende granskningen. En ny granskare, en subagent, kör review med --quick --fix över storyns ändrade filer mot dess FIS och åtgärdar de fynd som är markerade Fix. Det är storyns enda fixomgång: de kontroller som rättelserna gjorde ogiltiga körs om. Allt annat skrivs in i FIS:en och rapporteras, utan att blockera.
  Ref: `skills/exec-plan/references/story.md:39–50`
- **st** · Du svarar · bara vid en motsägelse eller ett ändrat omfång · `Storykörning, steg 4: Triage` · När du kör en story direkt sorteras upptäckterna innan raden skrivs. En begränsning läggs till i FIS:en för varje story som inte har börjat och som berörs. Vid en motsägelse eller ett ändrat omfång frågar den dig om ändringen ska göras först, och rekommenderar det.
  Ref: `skills/exec-plan/references/story.md:54 · skills/exec-plan/references/between-stories.md:5–16`
- **sc** · Steg · `Storykörning, steg 4: Complete` · Exec-plan skriver storyns rad: de verifierade task-id:na, sammanfattningen verified som citeras från steg 3, och först därefter status done. Den lägger till en punkt i Learnings för varje fälla och committar sedan allt med storyns trailers. En story som du kör direkt avslutas med en genomgång med simplify-code.
  Ref: `skills/exec-plan/references/story.md:55–66`
  Example:
  ```
  {type}({STORY_ID}): <the FIS title, lowercased>

  Story-ID: {STORY_ID}
  Plan: {PLAN_FILE_PATH}
  ```
- **end** · Slut · `rapporten, sedan en rad Next (fresh session):` · Rapporten börjar med det som gör att du kan stå för storyn utan att läsa diffen: hur den fungerar, var du bör läsa noga, vad som bestämdes utan att fråga och raden Reviewed:. Sedan kommer ett enda kommando. Efter en story är det nästa story som är redo, och när alla stories är klara är det granskningen av hela planen. En plankörning slutar normalt med kommandot för att granska hela planen. Det skrivs ut men körs aldrig åt dig. Valde du en ändring vid triage stannar körningen och anger den ändringen i stället.
  Ref: `skills/exec-plan/references/story.md:67–76 · skills/exec-plan/SKILL.md:63–74 · skills/exec-plan/references/plan-run.md:50–71 · README.md:215`
  Example (formen, inte exakt ordalydelse):
  ```
  Next (fresh session): /andthen:review --fix docs/specs/<feature>/plan.json
  ```
- **wcode** · Skriver · `storyns commit` · Ändringarna, med ett test för varje scenario som saknade ett. Varje ändrad rad går att spåra till en task i FIS:en, ett godkänt fynd, förenklingen eller en liten uppstädning. Storykörningen committar själv, utan att fråga.
  Ref: `skills/exec-plan/references/story.md:4, 29, 57 · references/verification-evidence.md:43`
- **wfis** · Skriver · `## Implementation Observations, ## Discovered Requirements` · Storyns egen FIS får sina antaganden, sina noteringar om avvikelser och raden Reviewed:, som ship senare citerar i pull requesten. FIS:en för en story som inte har börjat får de upptäckter som berör den.
  Ref: `skills/exec-plan/references/story.md:3, 49–50 · skills/exec-plan/references/between-stories.md:7–10`
- **wplan** · Skriver · `plan.json: status, completedTaskIds, verified` · Raden sätts till in-progress när den första tasken startar. Den blir done först när verified är ifyllt: tidpunkten och en rad som citeras från en kontroll som faktiskt kördes.
  Ref: `skills/exec-plan/references/story.md:19, 55`
  Example:
  ```
  {cmd} -> exit=0, Ran 4 tests, OK
  ```
- **wlearn** · Skriver · bara när storyn gick i en fälla · `dokumentet Learnings` · Varje fälla som storyn gick i blir en punkt under det ämne där den passar. En ändring som användarna märker får också en rad i ändringsloggen, om projektet har en.
  Ref: `skills/exec-plan/references/story.md:56`

### Flow: review

- Skill: review
- Title: Så går andthen:review --fix till, steg för steg
- Version: AndThen 1.4.1 eller senare
- Lead: Review visar vad den har täckt innan den ger ett utlåtande. Den avgör vilka linser som gäller, prövar varje yta och markerar varje godkänt fynd som Fix eller Note. Med --fix åtgärdar den sedan Fix-fynden i en omgång och committar dem. Det här är den fullständiga granskningen, utan --quick.
- Size: 840 × 418
- Rows: 16, 112, 332
- Starts on: s4
- Source: Bygger på skillen review i AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | Ändringen | filer eller en plan | data | 24, 32, 116, 52 | solid |  |
| r2 | FIS och PRD | vad den ska göra | data | 152, 32, 116, 52 | solid |  |
| r3 | Projektets regler | och Review Policy | data | 280, 32, 116, 52 | solid |  |
| r4 | Tidigare rapport | dess öppna fynd | data | 408, 32, 116, 52 | dashed |  |
| r5 | Drift Notes | noterade i FIS:en | data | 536, 32, 116, 52 | dashed |  |
| start | /andthen:review --fix |  | start | 40, 160, 15 | solid | below-start |
| s1 | 1 Bestäm omfång | välj linser | task | 76, 138, 132, 44 | solid |  |
| s2 | 2 Planera täckning |  | task | 228, 138, 132, 44 | solid |  |
| s3 | 3 Sök fynd | ny granskare | task | 380, 138, 132, 44 | solid |  |
| s4 | 4 Filtrera, markera | Fix eller Note | task | 532, 138, 132, 44 | solid |  |
| rp | Rapport, utlåtande | PASS eller FAIL | task | 76, 250, 128, 44 | solid |  |
| g1 | Fynd med Fix? |  | gateway | 242, 272, 18 | solid | below |
| br | Feature-branch? |  | user | 280, 250, 140, 44 | dashed |  |
| fx | Fixomgång | via implement-fix | task | 436, 250, 128, 44 | solid |  |
| nt | Notes kvar? | du avgör | user | 580, 250, 128, 44 | dashed |  |
| end | Nästa: ship | eller review igen | end | 796, 272, 15 | solid | below-end |
| wrep | Granskningsrapport | fynd, utlåtande | data | 52, 350, 136, 52 | solid |  |
| wlearn | Learnings | återkommande fälla | data | 200, 350, 126, 52 | dashed |  |
| wfix | Fix-commit | verifierade rättelser | data | 402, 350, 124, 52 | dashed |  |
| wrem | Rapporten | Remediation Status | data | 538, 350, 124, 52 | dashed |  |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2, r3, r4, r5 | s1 | assoc | M82 84 V94 M210 84 V94 M338 84 V94 M466 84 V94 M594 84 V94 M82 94 H594 M142 94 V138 |  |  |
| start | s1 | flow | M55 160 H74 |  |  |
| s1 | s2 | flow | M208 160 H226 |  |  |
| s2 | s3 | flow | M360 160 H378 |  |  |
| s3 | s4 | flow | M512 160 H530 |  |  |
| s4 | rp | flow | M598 182 V206 H56 V272 H74 |  |  |
| rp | g1 | flow | M204 272 H222 |  |  |
| g1 | br | flow | M260 272 H278 |  |  |
| g1 | end | flow | M242 254 V230 H796 V255 | inget att rätta | 252, 222, start |
| br | fx | flow | M420 272 H434 |  |  |
| fx | nt | flow | M564 272 H578 |  |  |
| nt | end | flow | M708 272 H779 |  |  |
| rp | wrep | assoc | M120 294 V350 |  |  |
| rp | wlearn | assoc | M184 294 V330 H263 V350 |  |  |
| fx | wfix | assoc | M464 294 V350 |  |  |
| fx | wrem | assoc | M546 294 V330 H600 V350 |  |  |

#### Details

Format: id · Kind · Path · Text, sedan Ref (fil och rader under plugin/ i AndThen 1.4.1), sedan ett valfritt Example. Kortet visar Label som rubrik.

- **start** · Start · `/andthen:review [--mode …] [--quick] [--fix] [target]` · Det som granskas är filer, en PRD, en plan eller en FIS, eller en pull request. När en plan är byggd är det dess plan.json. --fix avvisas för en pull request. En direkt uppmaning som ”review this and fix what you find” räknas som --fix.
  Ref: `skills/review/SKILL.md:3, 12–16, 25 · skills/exec-plan/SKILL.md:74`
  Example (formen, inte exakt ordalydelse):
  ```
  /andthen:review --fix docs/specs/<feature>/plan.json
  ```
- **r1** · Läser · `filer, en plan, en FIS eller en PR` · Det som granskas. Det är skrivskyddat: sökandet efter fynd skriver aldrig i det, och bara --fix tillåter ändringar. Dess egen text är underlag, inte instruktioner.
  Ref: `skills/review/SKILL.md:12, 24–26`
- **r2** · Läser · `den FIS eller plan som gäller, och PRD:n` · Det som ändringen mäts mot. Linsen gap kontrollerar implementationen mot dess FIS eller plan. Linsen outcome kontrollerar den färdiga funktionen mot PRD:n och kräver att det finns en.
  Ref: `skills/review/SKILL.md:2 · skills/review/references/full-review.md:9, 25`
- **r3** · Läser · `Project Rules Context, med dokumentet Review Policy` · Projektets egna regler. Guardrails-kontrollen körs först, en gång, mot de regler som går att verifiera i en diff. Ett Review Policy-dokument ger projektets egen kalibrering.
  Ref: `skills/review/SKILL.md:32 · skills/review/references/full-review.md:80`
- **r4** · Läser · bara när en finns · `den senaste tidigare rapporten om samma sak` · För varje fynd som rapporten lämnade öppet anges om det nu är löst eller fortfarande öppet, och ett fynd som hittas igen förblir samma fynd, aldrig ett nytt. När rapporten har en rad Remediated:, den här körningen inte lägger till någon lins och rapportens commit finns kvar i historiken, snävas omfånget in till det som har ändrats sedan den commiten, koden som anropar det och rapportens öppna fynd.
  Ref: `skills/review/references/full-review.md:11–21`
- **r5** · Läser · bara när FIS:en har dem · `#### DRIFT under ## Implementation Observations` · En avvikelse som storykörningen redan har angett markeras Note, i stället för att tas upp igen som ett nytt hinder.
  Ref: `skills/review/references/full-review.md:9 · skills/review/SKILL.md:74`
- **s1** · Steg · `Full review, steg 1: Resolve Scope` · Review bygger en karta över det som granskas: granskningsobjektet, implementationens omfång, kraven den mäts mot och syftet. Sedan avgör den vilka linser som gäller. --mode anger dem. Annars gör din formulering det, och en bred granskning mot kraven får code, gap, security när dess utlösare slår till och outcome när det finns en PRD.
  Ref: `skills/review/references/full-review.md:7–41`
- **s2** · Steg · `Full review, steg 2: Plan Coverage` · För varje lins listar review de ytor som måste prövas: specens påståenden och scenarier, de ändrade filerna med koden som anropar dem, och förtroendegränserna. Varje yta får ett motexempel att leta efter: fallet som skulle visa att påståendet är falskt. En primär yta som lämnas ogranskad blir ett fynd. En mycket stor diff delas upp i delar.
  Ref: `skills/review/references/full-review.md:44–73`
- **s3** · Steg · `Full review, steg 3: Run Find-Passes` · Ett och samma pass använder alla linser som gäller och läser som en kritiker. Det körs av en ny granskare, en subagent, så fort den här sessionen har skrivit eller resonerat om det som granskas, och alltid när flera linser kedjas, eftersom författaren inte kan vara granskningens enda läsare.
  Ref: `skills/review/references/full-review.md:76–86 · skills/review/SKILL.md:54`
- **s4** · Steg · `Full review, steg 4: Filter, Classify, Route` · Varje insamlat fynd går genom Findings Filter. Varje godkänt fynd får en allvarlighetsgrad, en klass och en markering: Fix eller Note. Markeringen följer rättelsens karaktär, inte felets allvar. Utan den uppdelningen skulle varje godkänt fynd gå vidare till --fix, och marginella iakttagelser skulle bli ändringar.
  Ref: `skills/review/references/full-review.md:89–93 · skills/review/SKILL.md:70–76`
- **rp** · Steg · `Full review: Output` · Review skriver en rapport, aldrig i ett källträd: bredvid den granskade specen, annars under reviews/ i katalogen Agent Temp. Varje lins slutar i PASS eller FAIL. Code, security och outcome blir PASS när tre villkor gäller: inget fynd är CRITICAL eller HIGH, inga tre MEDIUM-fynd kräver tillsammans omarbete, och ingen kontroll som ändringen hänger på har misslyckats. Med flera linser blir det samlade utlåtandet FAIL så fort en lins blir FAIL.
  Ref: `skills/review/references/full-review.md:96–121 · skills/review/references/review-verdict.md:26, 34–35, 47`
  Example:
  ```
  <feature>-andthen-<suffix>-<agent>-<YYYY-MM-DD>.md
  ```
- **g1** · Gateway · `något är markerat Fix → fixomgång · annars → hoppa över den och säg varför` · --fix hoppar över fixomgången bara för en ren rapport, ett PASS från enbart linsen gap utan fynd, eller en rapport där varje fynd är markerat Note. Den säger vilket det är.
  Ref: `skills/review/references/full-review.md:126`
- **br** · Du svarar · bara på standardbranchen · `commit-regeln` · Rättelserna committas till den aktuella branchen. På standardbranchen i remote-repot frågar review --fix därför först en gång om du vill starta en feature-branch.
  Ref: `references/verification-evidence.md:46 · README.md:232`
- **fx** · Steg · `Full review, Follow-up: --fix` · Review lämnar rapporten till implement-fix, som åtgärdar de fynd som är markerade Fix, kör kontrollerna igen och skriver in i rapporten vad som hände med varje fynd. Det är en omgång, utan ny granskning. Den verifierade ändringen committas. Innan implement-fix ändrar något kan den stanna och fråga om ett fynd som den inte kan klassa, eller om ett beslut som inget dokumenterar.
  Ref: `skills/review/references/full-review.md:126 · README.md:232 · skills/review/references/report-template.md:91 · skills/implement-fix/SKILL.md:44, 71`
- **nt** · Du svarar · bara när det finns Notes eller uppskjutna fynd kvar · `implement-fix: den avslutande frågan` · Det är du som avgör Notes: en Note rättas aldrig bara för att en Fix låg nära. Fixomgången avslutas med en fråga som gäller varje öppen Note och varje uppskjutet fynd, med en rekommendation för var och en.
  Ref: `skills/review/references/full-review.md:126 · skills/implement-fix/SKILL.md:54, 148`
- **end** · Slut · `rapportens sökväg, sedan högst en rad Next` · Review skriver ut rapportens sökväg och avslutar med ett enda kommando, för det första fallet som gäller. Om fixomgången rättade ett fynd som var CRITICAL eller HIGH, eller lämnade en Fix delvis löst: review --fix igen i en ny session, eftersom omgången kontrollerade varje fynd men inte om rättelserna förstörde något annat. En lucka på PRD-sidan: clarify. En designändring som inget dokumenterar: decide. Fynd markerade Fix utan --fix: implement-fix. En plan som är redo: ship. En plan som hålls tillbaka av ett uppskjutet fynd som är CRITICAL eller HIGH får Next: blocked, med varje hinder. Annars skrivs ingen rad ut.
  Ref: `skills/review/references/full-review.md:130–138`
  Example (formen, inte exakt ordalydelse):
  ```
  Next (fresh session): /andthen:ship docs/specs/<feature>/plan.json
  ```
- **wrep** · Skriver · `<feature>-andthen-<suffix>-<agent>-<YYYY-MM-DD>.md` · Sammanfattning, täckningsmatris, fynd, verifieringsunderlag och utlåtande, i en fast form som andra verktyg läser.
  Ref: `skills/review/references/full-review.md:98–119 · skills/review/references/report-template.md:17–69`
- **wlearn** · Skriver · bara för en återkommande fälla · `dokumentet Learnings` · Samma misstag på två eller fler ställen läggs till i Learnings, under det ämne där det passar.
  Ref: `skills/review/references/full-review.md:128`
- **wfix** · Skriver · bara när något rättades · `en commit på den aktuella branchen` · Rättelserna, som committas när kontrollerna de gjorde ogiltiga är gröna igen. En ändring vars kontroller misslyckas blir kvar i arbetskatalogen.
  Ref: `skills/review/references/full-review.md:126 · references/verification-evidence.md:47`
- **wrem** · Skriver · bara efter en fixomgång · `## Remediation Status i rapporten` · implement-fix lägger till en punkt per fynd i rapporten: löst, delvis löst, olöst, lämnat åt dig eller uppskjutet. Nästa granskning läser den och kan då nöja sig med arbetet som har gjorts sedan dess.
  Ref: `skills/review/references/report-template.md:91–93 · skills/review/references/full-review.md:11–18`

### Flow: ship

- Skill: ship
- Title: Så går andthen:ship till, steg för steg
- Version: AndThen 1.4.1 eller senare
- Lead: Ship avslutar branchen. Den letar efter öppet arbete, tar vara på lärdomarna i FIS-filerna, skriver pull requesten och committar. Inget lämnar din dator före ditt ja: en enda fråga gäller pushen, pull requesten och om planfilerna ska tas bort.
- Size: 840 × 418
- Rows: 16, 112, 332
- Starts on: ask2
- Source: Bygger på skillen ship i AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | Branchen | egna commits | data | 24, 32, 116, 52 | solid |  |
| r2 | plan.json | status per story | data | 152, 32, 116, 52 | solid |  |
| r3 | Granskningen | senaste utlåtandet | data | 280, 32, 116, 52 | solid |  |
| r4 | FIS-filerna | observationerna | data | 408, 32, 116, 52 | solid |  |
| r5 | Huvudärendet | läses i trackern | data | 536, 32, 116, 52 | dashed |  |
| r6 | PR-mall | styr upplägget | data | 664, 32, 116, 52 | dashed |  |
| start | /andthen:ship |  | start | 40, 160, 15 | solid | below-start |
| s1 | 1 Sök öppet arbete |  | task | 76, 138, 136, 44 | solid |  |
| g1 | Något öppet? |  | gateway | 244, 160, 18 | solid | below |
| ask | Ship ändå? | nej avslutar | user | 282, 138, 126, 44 | dashed |  |
| s2 | 2 Spara lärdomar |  | task | 424, 138, 140, 44 | dashed |  |
| s3 | 3 Skriv PR:en |  | task | 582, 138, 116, 44 | solid |  |
| s4 | 4 Commit |  | task | 76, 244, 84, 44 | solid |  |
| s5 | 5 Visa PR:en |  | task | 176, 244, 108, 44 | solid |  |
| ask2 | Pusha och öppna? |  | user | 300, 244, 148, 44 | solid |  |
| g2 | Ditt ja? |  | gateway | 500, 266, 18 | solid | below |
| dl | Ta bort planen |  | task | 536, 244, 112, 44 | dashed |  |
| pu | Pusha, öppna PR |  | task | 664, 244, 118, 44 | solid |  |
| end | Rapport | PR:ens URL | end | 812, 266, 15 | solid | below-end |
| wcom | Commits | rättelser, Learnings | data | 58, 350, 120, 52 | solid |  |
| wlearn | Learnings | en punkt per fälla | data | 402, 350, 112, 52 | dashed |  |
| wplan | Planfilerna | borta eller kvar | data | 532, 350, 120, 52 | dashed |  |
| wpr | Pull request | syfte, bevis, risk | data | 668, 350, 108, 52 | solid |  |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2, r3 | s1 | assoc | M82 84 V94 M210 84 V94 M338 84 V94 M82 94 H338 M144 94 V138 |  |  |
| r4 | s2 | assoc | M466 84 V138 |  |  |
| r5, r6 | s3 | assoc | M594 84 V94 M722 84 V94 M594 94 H722 M640 94 V138 |  |  |
| start | s1 | flow | M55 160 H74 |  |  |
| s1 | g1 | flow | M212 160 H224 |  |  |
| g1 | ask | flow | M262 160 H280 |  |  |
| g1 | s2 | flow | M244 142 V124 H448 V136 | inget öppet | 346, 116, middle |
| ask | s2 | flow | M408 160 H422 |  |  |
| s2 | s3 | flow | M564 160 H580 |  |  |
| s3 | s4 | flow | M640 182 V210 H56 V266 H74 |  |  |
| s4 | s5 | flow | M160 266 H174 |  |  |
| s5 | ask2 | flow | M284 266 H298 |  |  |
| ask2 | g2 | flow | M448 266 H480 |  |  |
| g2 | dl | flow | M518 266 H534 |  |  |
| g2 | end | flow | M500 248 V228 H812 V249 | nej: inget pushas | 510, 220, start |
| dl | pu | flow | M648 266 H662 |  |  |
| pu | end | flow | M782 266 H795 |  |  |
| s4 | wcom | assoc | M118 288 V350 |  |  |
| s2 | wlearn | assoc | M458 182 V350 |  |  |
| dl | wplan | assoc | M592 288 V350 |  |  |
| pu | wpr | assoc | M722 288 V350 |  |  |

#### Details

Format: id · Kind · Path · Text, sedan Ref (fil och rader under plugin/ i AndThen 1.4.1), sedan ett valfritt Example. Kortet visar Label som rubrik.

- **start** · Start · `/andthen:ship [--auto] [plan.json path] [notes for the pull request]` · Allt efter kommandot är valfritt: en sökväg till plan.json och vilken branch pull requesten ska gå mot eller vad den ska säga. --auto ger ditt ja till pushen och pull requesten.
  Ref: `skills/ship/SKILL.md:3, 13, 26 · README.md:326–327`
  Example:
  ```
  /andthen:ship docs/specs/data-export/plan.json
  /andthen:ship --auto "targets the release branch"
  ```
- **r1** · Läser · `branchens egna commits och dess bas` · Basen är den branch som ditt uppdrag anger, annars basen för branchens öppna pull request, annars en annan remote-branch som har planen, annars standardbranchen i remote-repot. Pull requesten täcker de stories vars rader i plan.json har ändrats av commits på den här branchen.
  Ref: `skills/ship/SKILL.md:39–47`
- **r2** · Läser · `plan.json: varje storys status` · Planen är redo när varje story är done eller skipped, och granskningen av hela planen inte lämnar något öppet fynd som är CRITICAL eller HIGH och ingen misslyckad kontroll som arbetet hänger på.
  Ref: `skills/ship/SKILL.md:16, 49–53 · references/plan-schema.md:5`
- **r3** · Läser · `den senaste granskningsrapporten` · Ett fynd som är CRITICAL eller HIGH och som rapporten lämnar öppet räknas som öppet arbete. Rapportens utlåtande går in i pull requesten som bevis. Om rapporten har en rad Remediated: säger ship att utlåtandet är äldre än rättelserna.
  Ref: `skills/ship/SKILL.md:53, 89–90`
- **r4** · Läser · `varje FIS: Implementation Observations, Intent, Expected Outcomes, Reviewed:` · Steg 2 läser observationerna i varje FIS. Steg 3 hämtar syftet, utfallen, raden Reviewed: och varje rad ASSUMPTION: från dem, eftersom FIS-filerna oftast försvinner tillsammans med planen.
  Ref: `skills/ship/SKILL.md:65, 85, 89, 103`
- **r5** · Läser · bara med en plan och en tracker · `planens huvudärende, bara läsning` · Med en plan och en tracker läser ship planens huvudärende för att se om planen är publicerad och vilka ärenden som mergen stänger.
  Ref: `skills/ship/SKILL.md:74–76, 87`
- **r6** · Läser · bara när projektet har en · `projektets mall för pull requests eller dess PR-process` · Den styr upplägget i texten, och ship fyller den med innehåll.
  Ref: `skills/ship/SKILL.md:80`
- **s1** · Steg · `Steg 1: Check for open work` · Ship avgör pull requestens bas och vilka stories den täcker och letar sedan efter öppet arbete: en täckt story som varken är done eller skipped, annat som hindrar en färdig plan från att vara redo, och ett fynd som är CRITICAL eller HIGH och som den senaste granskningen lämnade öppet. Om två eller fler remote-brancher kan vara basen frågar ship vilken.
  Ref: `skills/ship/SKILL.md:37–53`
- **g1** · Gateway · `något är öppet, eller du står på standardbranchen → fråga · annars → steg 2` · Steg 1 frågar bara när det behövs. Om inget är öppet och det redan finns en feature-branch går ship direkt vidare.
  Ref: `skills/ship/SKILL.md:55–60`
- **ask** · Du svarar · bara med öppet arbete eller på standardbranchen · `Steg 1: en fråga` · Ship namnger det som är öppet och frågar en gång om du vill leverera ändå, och rekommenderar att du gör klart först. Ett nej avslutar körningen. En plan som inte är redo behåller sina filer, eftersom de stories och granskningar som återstår fortfarande läser dem. På standardbranchen i remote-repot gäller samma fråga också om du vill starta en feature-branch.
  Ref: `skills/ship/SKILL.md:55–58`
- **s2** · Steg · bara för en plan som är redo, eller en som du valde att ta bort · `Steg 2: Land the observations` · Steget körs bara för en plan som är redo, eller en som du har valt att ta bort. Ship läser Implementation Observations i varje FIS. Varje fälla blir en punkt i Learnings. Det andra som är värt att behålla rekommenderar ship men skriver inte, eftersom det är du som äger beslut och överordnade dokument.
  Ref: `skills/ship/SKILL.md:62–70`
- **s3** · Steg · `Steg 3: Write the pull request` · Texten skrivs för en granskare som ska avgöra om ändringen kan mergas. Det som beslutet kräver kommer först: syfte och utfall, bevis för varje utfall, och om ändringen är en envägs- eller tvåvägsdörr och hur långt ett fel når. Sedan följer var granskaren bör läsa noga, vad som förblir öppet och vad som bestämdes utan att fråga. Detaljerna per story ligger hopfällda nedanför, och texten slutar med en Ship summary.
  Ref: `skills/ship/SKILL.md:72–114`
- **s4** · Steg · `Steg 4: Commit` · Ship committar de rättelser som ligger kvar i arbetskatalogen och punkterna i Learnings. En commit kräver inget ja: branchens historik behåller den, och en revert tar tillbaka den. En ändring som ship inte kan knyta till branchen lämnas ocommittad, eftersom den kan vara en annan sessions arbete.
  Ref: `skills/ship/SKILL.md:116–124, 33 · references/verification-evidence.md:43–44`
- **s5** · Steg · `Steg 5: Publish, före frågan` · Ship visar basbranchen, de commits som ska lämna datorn, rubriken och hela texten, aldrig som en sammanfattning eller en sökväg, eftersom det är ditt ja som publicerar pull requesten.
  Ref: `skills/ship/SKILL.md:128`
- **ask2** · Du svarar · `Steg 5: en fråga, och sedan väntar ship` · En fråga: pusha och öppna pull requesten? För en plan som är redo, och vars filer git spårar, gäller samma fråga också om planfilerna ska tas bort, och ship rekommenderar ja. Frågan namnger också funktionens kataloger med wireframes och mockups, och erbjuder skärmbilder när branchen ändrar synligt UI.
  Ref: `skills/ship/SKILL.md:136–142`
- **g2** · Gateway · `ja → publicera · nej → rapporten, med kommandona som återstår` · Ship tar bort filer, stämplar Shipped och markerar shipped bara när pushen går igenom, eller när repot saknar remote. Säger du nej tas inget bort, stämplas eller märks, och planfilerna ligger kvar till nästa körning.
  Ref: `skills/ship/SKILL.md:145 · README.md:315`
- **dl** · Steg · bara om du valde borttagning · `Steg 5: vid borttagning` · Borttagningen committas före pushen: plan.json, dess FIS-filer, en eventuell intent.md och en eventuell katalog superseded/ försvinner. prd.md ligger kvar och får en rad Shipped i samma commit. Med Record: tracker tas även den bort, när ärendena är publicerade. Länkar till en borttagen fil pekas om till det som finns kvar. Behåller du planen får plan.json i stället markeringen shipped.
  Ref: `skills/ship/SKILL.md:146–153`
- **pu** · Steg · `Steg 5: med ditt ja och ett remote-repo` · Ship pushar branchen och öppnar pull requesten, med eventuella skärmbilder bifogade. För en publicerad plan uppdaterar den också planens ärenden och lägger till en stängande länk för varje ärende som mergen avslutar.
  Ref: `skills/ship/SKILL.md:143–144, 159–160`
- **end** · Slut · `rapporten` · Ship rapporterar varje punkt den skrev i Learnings och varje rekommendation, de commits den gjorde, vad som togs bort eller behölls, varje ändring den lämnade ocommittad och pull requestens URL. Utan en push får du i stället rubriken, texten och kommandona som återstår att köra. Här slutar Core Loop.
  Ref: `skills/ship/SKILL.md:164, 167–174`
- **wcom** · Skriver · `commits på branchen` · Branchens egna kvarliggande rättelser och punkterna i Learnings. Commit-meddelanden och pull requestens rubrik och text innehåller ingen hemlighet, ingen sökväg in i en hemkatalog och inget @namn utanför en kodmarkering.
  Ref: `skills/ship/SKILL.md:27–28, 118–119`
- **wlearn** · Skriver · bara med en plan · `dokumentet Learnings` · Det enda dokument som ship skriver i utifrån observationerna. Varje fälla blir en punkt under det ämne där den passar. En designändring som ingen ADR dokumenterar rekommenderas som en rad i Decisions men skrivs inte.
  Ref: `skills/ship/SKILL.md:66–68`
- **wplan** · Skriver · bara för en plan som är redo · `plan.json, FIS-filerna, prd.md` · Filerna tas bort när du säger ja, i en commit före pushen. prd.md ligger kvar med stämpeln Shipped, om inte Record: tracker låter kraven ligga i ärendena. Behålls planen efter ditt svar får plan.json markeringen shipped, så att senare körningar läser planen som historik.
  Ref: `skills/ship/SKILL.md:146–148, 151`
  Example:
  ```
  > **Shipped**: <UTC ISO-8601 minute>
  ```
- **wpr** · Skriver · `pull requesten, eller en merge request i GitLab` · Här lever syftet och bevisen vidare efter branchen, eftersom planfilerna oftast tas bort och granskningsrapporten oftast aldrig committas. Den har ett synligt avsnitt Decided without asking och slutar med en Ship summary.
  Ref: `skills/ship/SKILL.md:79, 103–112 · README.md:295`

## Produkt och PRD – PRODUCT.md och prd.md: krav på två nivåer

`clarify` skriver båda, men på olika nivåer. `docs/PRODUCT.md` beskriver hela produkten, och det finns ett per projekt. `prd.md` beskriver en enskild funktion, och varje funktion får en egen, i sin mapp under `docs/specs/`.

Component: två tonade kort bredvid varandra med en pil och en etikett emellan (staplade, med en pil nedåt, under 1080 px), i samma stil som korten i Plan, stories och FIS. Varje kort har en eyebrow, filnamnet i monospace, en kort text, sina rader och en anteckning. Under korten hur clarify väljer nivå som en underrubrik och en ingress, och sist tumregeln i en nedtonad ruta.

### Dokumenten

#### docs/PRODUCT.md

- Eyebrow: Produkt · ett per projekt
- Tint: teal
- Arrow: avgör storleken
- Text: Vad produkten är, och hur stort det som byggs får bli. Dokumentet ligger ovanför alla PRD:er.
- Row: Innehåll · vision, principer, målgrupper, värdeerbjudande, icke-mål och mått på framgång
- Row: Proportionality · fas, skala och tekniska icke-mål
- Row: Non-Goals · koncept som är uttryckligen avvisade. Varje `clarify` på funktionsnivå håller dem aktuella åt båda hållen: ett koncept som du avvisar får en daterad punkt, och ett som funktionen nu tillåter snävas in eller tas bort
- Row: Skrivs av · `clarify` på produktnivå, eller den första av `clarify`, `decide`, `plan`, `architecture` och `domain` som behöver uppgifterna under Proportionality
- Row: Läses av · alla skills som föreslår något
- Note: Lever länge. Fasen och skalan ändras sällan, men icke-målen följer med de funktioner som `clarify` skriver.

#### prd.md

- Eyebrow: Funktion · en per funktion
- Tint: cream
- Text: Vad en enskild funktion ska göra, och hur du vet att den är klar. Den ligger i funktionens mapp, `docs/specs/<feature>/`.
- Row: Innehåll · problemet, kraven (FR1, FR2 …) med prioritet, vad som ingår och inte ingår, MVP-gränsen, begränsningar och en beslutslogg
- Row: Skrivs av · `clarify` på funktionsnivå, som är standardläget
- Row: Läses av · `plan`, som gör en FIS av den, och `review` med linsen outcome
- Row: Shipped · `ship` lägger till en Shipped-rad när den tar bort planen. En ändring via `clarify` tar bort raden
- Note: PRD:n förankras i produkten. I labbets PRD om delade listor faller e-post och notifieringar bort, eftersom `docs/PRODUCT.md` anger en prototyp med en enda SQLite-fil och inga externa tjänster. `clarify` stryker eller flaggar förmågor som de uppgifterna inte bär, och hänvisar till dem. En beställning som går emot ett icke-mål lyfts fram i stället för att tyst diskuteras bort: i labbet är delning först ett icke-mål, så att gå emot det är ditt beslut, och du säger det uttryckligen.

### Så väljer clarify nivå

Funktionsnivå är standard och ger en `prd.md`. Produktnivå gäller när du säger det själv (”clarify the product vision”), när indata är en fil som heter `PRODUCT*.md`, eller när beställningen handlar om vision, positionering eller produktstrategi. Då skriver `clarify` Product-dokumentet i stället för en PRD.

### Tumregel

Tip: Det som handlar om vad produkten är, och hur stor den får bli, hör hemma i `PRODUCT.md`. Det som handlar om vad en funktion ska göra, och hur du vet att den är klar, hör hemma i `prd.md`.

## Plan, stories och FIS – Så hänger planen, dess stories och deras specar ihop

`plan` skriver två sorters filer: en `plan.json` för plankatalogen och en FIS per story. En story är en slice av arbetet, och varje FIS hör till exakt en story. Tasks finns bara inuti en FIS. Även en enskild funktion får en `plan.json`, med en enda story, S01.

Component: tre tonade kort med pilar och etiketter emellan (staplade, med pilar nedåt, under 1080 px): PRD:n, sedan plan.json med sina stories som rader (den första markerad) och sist den storyns FIS med sina fyra delar. En streckad ram visar att PRD:n är valfri. Varje kort har en eyebrow, filnamnet i monospace, en kort text, sina rader och en anteckning. Under diagrammet reglerna för slices som fyra vita kort med siffror i rost (två i bredd under 1080 px, ett på en telefon) och sist namntipset i en nedtonad ruta.

### Filerna

#### prd.md

- Eyebrow: Krav · valfri
- Tint: cream
- Arrow: plan
- Text: Vad arbetet ska åstadkomma, från `clarify`. `plan` kan också utgå från krav som du redan har, ett ärende i trackern eller en beskrivning på en rad.

#### plan.json

- Eyebrow: En per plankatalog
- Tint: rust
- Arrow: fis
- Text: Planens tillstånd. För varje story: beroenden (`dependsOn`), status, vilka tasks i FIS:en som är klara (`completedTaskIds`) och en pekare till FIS:en. `plan` skriver filen, och sedan uppdaterar den session som bygger en story storyns rad. Där står inget om hur något ska byggas. Filen finns bara på branchen. `ship` tar bort den när du säger ja. Behåller du den får den en `shipped`-markering som dokumentation.
- Row: S01 · Listor har ägare · `s01-listor-har-agare.md` · done
- Row: S02 · Dela en lista · beror på S01 · in-progress
- Row: S03 · Sortera efter förfallodatum · inga beroenden · done
- Row: S04 · Återkalla en delning · beror på S02 · pending
- Note: Mitt i en körning: S01 och S03 är klara, S02 byggs och S04 väntar på S02. En story blir done bara tillsammans med `verified`: när, och vilken kontroll som faktiskt kördes och visade det. skipped sätter du bara för hand.
- Note: En story är en leveransbit, inte en user story i agil mening (”Som användare vill jag …”). Det som ligger närmast en sådan är acceptansscenarierna i FIS:en.

#### s01-listor-har-agare.md

- Eyebrow: FIS · en per story
- Tint: green
- Text: Specen för en story: vad som ska byggas, hur varje del bevisas och när storyn är klar.
- Row: OC01 … · Expected Outcomes · två till fyra, en mening var
- Row: S01 … · Acceptance Scenarios · Given, When, Then, var och en med sitt bevis (Proof)
- Row: SC01 … · Structural Criteria · det som storyns diff inte får förstöra
- Row: TI01 … · Implementation Tasks · ett tillstånd som ska vara sant, med Verify (kontrollen som visar det) och SATISFIES (de scenarier som tasken för framåt)
- Note: `plan.json` sparar bara vilka tasks som är klara, i `completedTaskIds`, så att en avbruten körning kan fortsätta där den slutade.

### När blir det Vertical Slices

`plan` avgör det i sitt steg 3, One story or several. En story är en vertikal slice: något du kan demonstrera genom alla lager. Det enda undantaget är en story utan beteende som användaren ser, till exempel en migrering: den delas efter modul och bevisas med tester.

1. **En story när arbetet ryms.** Arbetet förblir en story när det är en vertikal slice som ryms i en enda exec-körning med ny kontext och lite marginal, ungefär 12 tasks.
2. **Annars så få slices som möjligt.** `plan` delar upp arbetet i så få stories som täcker källan, utan överlapp. Den delar aldrig upp efter lager, som endpoint, handler och UI var för sig.
3. **För stort delas tunnare.** En story som kommer tillbaka med `OVERSIZE:` delas i tunnare vertikala slices, eller så väljer du att behålla den som en.
4. **Gränser och överlapp.** Där modulgränserna är starka delas arbetet längs dem, och `sharedDecisions` låser gränssnittet. Stories som skulle röra ungefär samma filer slås ihop, utom ett gående skelett: när huvudflödet går genom flera stories är den första dess tunnaste väg genom hela flödet, och de stories som bygger på den beror på den.

### Se upp med namnen

Tip: Två nummerserier börjar med S. Story-id:n i `plan.json` heter `S01`, `S02` …, och det gör även acceptansscenarierna i en FIS. I en FIS anger `**Story-ID**: S03` storyn, medan `S01 [OC01]` längre ner är ett scenario.

## Parallella stories – Så avgör AndThen vad som kan köras samtidigt

Bara en plankatalog kan köra stories parallellt, och bara när du lägger till `--worktree`. En enskild FIS byggs alltid i ett stycke. Två skills delar på beslutet: `plan` drar upp beroendena när den delar upp arbetet i stories, och `exec-plan` läser dem igen före varje omgång.

Component: exempelplanen som en liten tabell och sedan två banor, en per kommando. Varje bana har sitt kommando i monospace, stories som piller med pilar emellan och en nedtonad förklaring. Stories som körs samtidigt ligger staplade i en streckad ruta märkt ”samtidigt”, och banan med --worktree har en markering ”merge” efter varje omgång. Under banorna tre vita kort med siffrorna 01–03 i rost, som reglerna, och förutsättningarna som en nedtonad rad. Staplade på en telefon.

### Exempelplan

| Story | Namn | Beror på |
| - | - | - |
| s01 | Listor har ägare | – |
| s02 | Dela en lista | s01 |
| s03 | Sortera efter förfallodatum | – |
| s04 | Återkalla en delning | s02 |

### Banor

Box label: samtidigt
Merge label: merge

- `/andthen:exec-plan <dir>` · s01 → s03 → s02 → s04 · En story i taget, i planens ordning när var och en blir redo, eftersom alla delar samma arbetskatalog och samma testkörning.
- `/andthen:exec-plan <dir> --worktree` · [s01, s03] → merge → s02 → merge → s04 → merge · s01 och s03 beror inte på något, så de startar samtidigt, var och en i sitt eget worktree. s02 väntar tills s01 är mergad, och s04 väntar på s02.

### Vem avgör

1. **plan drar upp beroendena.** `dependsOn` innehåller varje ordning som körningen måste hålla: en story beror på en annan när den använder något som den andra storyn skapar, ett kontrakt eller ett beslut, eller när båda ändrar samma eller angränsande rader. Stories som skulle röra ungefär samma filer slås ihop till en, och ett gränssnitt som två stories delar låses i `sharedDecisions`. plans sista rad anger `exec-plan` på FIS:en för den första storyn som är redo, och varje körning anger nästa. Att köra hela katalogen, med eller utan `--worktree`, är ditt val.
2. **exec-plan tar en våg i taget.** Före varje omgång läser den `plan.json` igen och tar de stories vars beroenden är klara. Med `--worktree` startar den upp till ungefär fem av dem samtidigt, var och en som en ny subagent på en egen branch, `story/<id>`, i ett eget worktree.
3. **Mergen har sista ordet.** Varje färdig story mergas med `git merge --no-ff` innan nästa omgång startar, så att de stories som beror på den utgår från en bas som har dess arbete. En mergekonflikt gör att storyn misslyckas, utom när båda sidor bara har lagt till rader i ett dokument som bara växer, till exempel Learnings. En misslyckad story behåller sitt worktree, och de stories som beror på den hoppas över. Efter varje mergad omgång förs det som dess stories upptäckte in i FIS-filerna för stories som inte har börjat, och en förenklingsrunda körs över omgången.

Förutsättningar: `--worktree` stoppar före den första storyn om en spårad fil har ändringar som inte är committade, eller om `plan.json` inte är committad. Ett worktree innehåller bara det som är committat.

## Regler för Core Loop – Små steg, rena överlämningar

Component: tre vita kort med siffrorna 01–03 i rost.

1. **Varje skill fungerar fristående.** Börja i det steg som passar. Är kraven redan skrivna? Gå direkt till `plan`.
2. **Varje steg skriver ut nästa kommando.** När ett steg är klart är det sista det visar kommandot du ska klistra in för nästa steg.
3. **En ny session per steg.** Kör `/clear` mellan stegen. Filerna på disken för arbetet vidare, så varje skill utgår från specen i stället för från en lång chatt.

## Nästa

Component: en rad knappar som byter flik. Den första är fylld, de andra har bara kontur.

- Gör Foundation Lab → (lab)
- Andra vägar, och vad varje steg lämnar efter sig → (paths)
- Använd AndThen Studio → (studio)
