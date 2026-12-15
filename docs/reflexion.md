# Reflexion

In diesem Text schaue ich auf mein Projekt „To-do-Manager“ zurück. Ich beantworte die drei Fragen aus der Projektaufgabe und erzähle außerdem, wie ich die Arbeit mit KI erlebt habe.

*Stand: 13.12.2026.*

## Was lief gut?

Ich habe am Ende ein Programm, das sehr gut läuft. Damit bin ich wirklich sehr zufrieden.

Am wichtigsten ist mir, dass es zuverlässig ist. Meine Aufgaben gehen nicht verloren, selbst wenn beim Speichern etwas schiefgeht. Außerdem laufen alle 382 automatischen Tests durch, unter Windows genauso wie unter Ubuntu.

Genauso wichtig ist mir, dass ich verstehe, was im Programm passiert. Ich kann erklären, wie die drei Schichten zusammenarbeiten. Am besten geht das mit dem Bild von einem Restaurant: Die Oberflächen sind die Kellner, sie nehmen meine Eingaben an. Der `TaskService` ist der Koch, er kennt die Regeln. Und das Repository ist die Vorratskammer, dort wird alles in einer Datei gespeichert. Weil diese Teile sauber getrennt sind, konnte später die Bedienung im Browser dazukommen, ohne dass der alte Code geändert werden musste.

## Was würde ich anders machen?

Ganz klar: früher anfangen. Ich habe erst am 07.12.2026 richtig mit dem Projekt begonnen, also kurz vor der Abgabe. Anforderungen, Architektur und Entwurf sind dadurch in wenigen Tagen entstanden, obwohl sie eigentlich über das ganze Semester verteilt sein sollten.

Beim nächsten Mal würde ich nach jeder Vorlesungswoche direkt den passenden Teil machen. Also nach der Woche zu Anforderungen die Anforderungen, nach der Woche zu Architektur die Architektur und so weiter. So sind die Meilensteine ja auch gedacht. Immerhin arbeite ich seit dem 08.12.2026 in kleinen Schritten: jeden Tag ein Stück, und für jeden Schritt ein eigenes Issue und einen eigenen Pull Request.

Beim Benutzbarkeitstest der Kommandozeile am 15.12.2026 hat am Ende nur eine von sechs Personen gezählt, weil die anderen den Befehl schon kannten. Woher genau, weiß ich nicht. Ich glaube, eine Person hinter mir hat gesehen, wie ich Claude während des Tests nach dem Befehl gefragt habe. Das würde ich nicht mehr so machen. Beim nächsten Mal würde ich die Personen einzeln in den Raum holen.

## Meine Erfahrung mit KI

Für das Projekt habe ich Claude (Claude Code) benutzt. Was die KI genau gemacht hat, steht in der [KI-Nutzung](ki-nutzung.md).

Ehrlich gesagt war ich wirklich überrascht, was KI heute alles kann. Sie hat mir viel Last abgenommen. Vor allem hat sie mir vieles sehr genau erklärt. Man kann unendlich viele Fragen stellen, und sie versucht immer, alles so einfach wie möglich zu machen. Nach jeder Erklärung kam eine Kontrollfrage, so habe ich gemerkt, ob ich es wirklich verstanden habe.

Ich muss aber auch zugeben, dass ich die KI zwischendurch ein bisschen gruselig fand. Sie erlaubt sich manchmal zu viel. Auf meinem Rechner hat sie selbst Programme gestartet und beendet, im Browser geklickt und meine Dateien durchsucht. Bei den Browsertests war das praktisch, aber man muss genau hinschauen, was sie gerade macht.

Dazu kommt, dass sie manchmal Dinge behauptet, die nicht stimmen. Sie hatte zum Beispiel geschrieben, die Bedienung im Browser sei eine „Vorgabe des Lehrenden“. So eine Vorgabe gibt es aber nicht. Wir haben dann in der Aufgabenstellung und in den Kursunterlagen nachgesucht und den Text korrigiert ([#54](https://github.com/zabihsediqi2000-lang/todo-manager/issues/54)).

Um ehrlich zu sein, hat vieles die KI übernommen. Ich musste aber auch selbst vieles kontrollieren und mir durchlesen, was die KI macht. Zum ersten Mal habe ich in diesem Projekt mit Issues und Pull Requests gearbeitet, Tests mit Personen gemacht und mit KI programmiert. Beim nächsten Projekt würde ich wieder KI benutzen, aber nicht für alles. Ich muss aber sagen, dass mein Projekt ohne KI schwierig gewesen wäre.

Übernommen wurde jede Änderung erst, nachdem ich sie freigegeben hatte. In der KI-Nutzung steht außerdem bei jedem Schritt, was ich selbst geprüft habe.

## Welche Artefakte haben mir am meisten geholfen?

Am meisten geholfen haben mir die Akzeptanztests, vor allem die Tests, die man von Hand im Browser macht ([Akzeptanztests 2.2](testing/02-akzeptanztests.md#22-manuelle-abnahmetests-im-browser)). Dort habe ich nämlich selbst Fehler gefunden, und darauf bin ich sehr stolz.

Beim Testen am 09.12.2026 sind mir im Browser Dinge aufgefallen, die nicht richtig aussahen. Ich habe Screenshots davon gemacht, und bei der Suche nach der Ursache kamen drei echte Fehler heraus. Keiner der automatischen Tests hatte sie gefunden:

- Bei erledigten Aufgaben waren nicht nur der Titel, sondern auch die Knöpfe durchgestrichen ([#43](https://github.com/zabihsediqi2000-lang/todo-manager/issues/43)).
- Der Status einer Aufgabe ließ sich scheinbar nicht ändern. Der Grund war, dass unter Windows unbemerkt mehrere Server gleichzeitig auf demselben Port liefen ([#45](https://github.com/zabihsediqi2000-lang/todo-manager/issues/45)).
- Das Browserfenster blieb schwarz und lud endlos. Chrome öffnet schon vorab Verbindungen, und die haben den Server blockiert ([#49](https://github.com/zabihsediqi2000-lang/todo-manager/issues/49)).

Alle drei Fehler sind behoben. Für jeden gibt es jetzt einen eigenen Test, damit er nicht wiederkommt ([Testbericht 3.4](testing/03-testbericht.md#34-gefundene-fehler)).

Aufgefallen ist mir auch, dass aus meinem Datum 08.12. plötzlich der 12.08. wurde. Erst dachte ich, das liegt nur an meinem Chrome, weil er auf Englisch eingestellt ist und das Datum als Monat/Tag/Jahr erwartet. Aber als es im Benutzbarkeitstest auch einer anderen Person passiert ist, habe ich gemerkt, dass es doch ein Problem im Programm war. Jetzt gibt man die Frist einfach als TT.MM.JJJJ ein ([#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62)).

Den Benutzbarkeitstest im Browser habe ich zweimal gemacht, jedes Mal mit drei Personen, die das Programm noch nie gesehen hatten ([Akzeptanztests 2.3](testing/02-akzeptanztests.md#23-benutzbarkeitstest-nfr-03)). Im ersten Durchgang hat eine Person die Frist falsch gespeichert. Überrascht hat mich, dass so ein kleines Detail wie das Datumsformat so viel ausmacht. Nach der Verbesserung habe ich den Test am 13.12.2026 mit drei neuen Personen wiederholt ([#86](https://github.com/zabihsediqi2000-lang/todo-manager/issues/86)). Diesmal haben es alle drei richtig geschafft, in 10, 26 und 12 Sekunden. Ich war erleichtert, weil es beim ersten Mal nicht geklappt hatte, und auch stolz, weil meine Verbesserung funktioniert hat. Gelernt habe ich daraus, dass automatische Tests nicht reichen. Man muss ein Programm auch mit echten Menschen ausprobieren. Den Test der Kommandozeile habe ich erst am 15.12.2026 gemacht. Was dabei schiefging, steht oben unter „Was würde ich anders machen?“.

## Mein Fazit

Mit dem Ergebnis bin ich sehr zufrieden, und ich habe verstanden, wie mein Programm aufgebaut ist. Beim nächsten Projekt fange ich früher an.

---

*Die Inhalte stammen aus meinen eigenen Antworten. Beim Formulieren hat mir Claude geholfen (siehe [KI-Nutzung](ki-nutzung.md)).*
