# Iris für Home Assistant

Iris verbindet externe Displays mit Home Assistant. Die Räume folgen den HA-Bereichen. Administratoren wählen pro Display die sichtbaren Geräte, Lichtwerte und Verbrauchssummen aus.

**Version 0.27.0** unterstützt Einzelbefehle, Raumschaltung und drei Szenentasten je HTTPS-Kopplung für kompatible Shelly-Leuchten und Shelly-Schaltausgänge. Jede Kopplung startet mit Lesezugriff. Beim Update bleiben die gespeicherten Freigaben erhalten. Iris erteilt keine zusätzlichen Rechte. Ein Gerät mit Schreibrechten kann reale Verbraucher einschalten oder abschalten. Prüfe deshalb vor der Freigabe, welche Verbraucher an den angezeigten Ausgängen hängen. Die Zuordnung von Verbrauchern zu Steckdosen kann Iris nicht feststellen.

## Installation

Getestet mit Home Assistant Core 2026.12.3. Wähle einen Installationsweg.

- **[Marketplace](https://www.home-assistant.io/integrations/marketplace/)** – Verbinde GitHub im Marketplace, füge `https://github.com/XVergiliusX/Iris` über einen Link als eigene Integration hinzu und installiere Iris. Folge der Aufforderung zum Neustart von Home Assistant. Lasse GitHub für die Updateprüfung verbunden.
- **Manuell** – Lade den Quellcode eines [Releases](https://github.com/XVergiliusX/Iris/releases) herunter. Kopiere daraus nur `custom_components/irispico` in den entsprechenden Ordner im Konfigurationsverzeichnis von Home Assistant. Die Datei `custom_components/irispico/manifest.json` muss dort direkt erreichbar sein. Starte Home Assistant neu. Bei manueller Installation musst Du Updates selbst einspielen.

## Update von 0.22.0 bis 0.26.0

Deine vorhandenen Displayprofile und lokalen Kopplungen bleiben erhalten. Für das Update musst Du die Integration weder entfernen noch neu einrichten. Erstelle vor dem Update eine Sicherung. Bei einer vom Marketplace verwalteten Installation findest Du neue Versionen unter **Einstellungen → Updates**. Starte nach der Installation Home Assistant neu. Der optionale HTTPS-Zugang bleibt ohne Konfiguration ausgeschaltet.

## Erstes Display

1. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen → Iris**.
2. Vergib eine dauerhafte Display-ID wie `a` und einen Namen wie `Display A`. Die ID beginnt mit einem Kleinbuchstaben und darf die Zeichen a–z, 0–9, Unterstrich und Bindestrich enthalten.
3. Öffne **Iris** in der Seitenleiste. Klappe einen unkritischen Sensor auf, wähle das Display aus und bestätige mit **Speichern → Jetzt speichern**. Überprüfe auch Zuordnungen, die über Tags entstanden sind.
4. Klappe rechts das Display auf. **Anzeigewerte** zeigt die gespeicherte Auswahl mit den aktuellen Werten. **Räume** zeigt die Gruppierung nach HA-Bereichen. Ohne Bereich erscheint ein Gerät unter **Ohne Raum**.

## Gerätezeilen

Öffne **Iris → Anzeigegeräte → Displays** und klicke auf den Stift. Wähle je Ausgang **Gerät** für die Lampe oder den Schalter, **W** für die Leistung, **kWh** für den Energiezähler und **R** für die Rückspeisung. Bei einer Lampe kannst Du die angezeigten Lichtfunktionen einzeln wählen. **Summe** zählt den Messkanal auch bei ausgeblendetem Einzelwert mit. **Szene** zeigt die gespeicherte Freigabe der oben ausgewählten Kopplung an. Über die drei Punkte erreichst Du weitere Werte und auf kleinen Bildschirmen die zusätzlichen Spalten.

Verschiebe die Zeile am Griff mit den sechs Punkten oder nutze dort die Pfeiltasten. Die sichtbaren Werte ziehen gemeinsam um. Bestätige mit **Fertig → Speichern → Jetzt speichern**. Kompatible Clients zeigen die ausgewählten Werte zusammen an. Iris gruppiert eindeutig erkannte Shelly-Kanäle im selben HA-Bereich. Mehrdeutige Zuordnungen bleiben getrennt.

## Leistung und Tagesverbrauch

1. Öffne in **Iris → Anzeigegeräte → Displays** den Stift neben dem Display. Unter **Sichtbarkeit → Verbrauchsanzeige und Sammelauswahl** wählst Du Gesamtverbrauch, Raumverbrauch, Leistung in W und den heutigen Verbrauch in kWh.
2. Aktiviere **Raumsumme** je Bereich oder wähle unter **Messquellen** einzelne Kanäle aus. **Alle Messkanäle auswählen** übernimmt die erkannten Kanäle mit HA-Bereich. Messgeräte dürfen in der Geräteliste ausgeblendet bleiben. Wähle bei in Reihe liegenden Zählern nur eine Messstelle.
3. Bestätige mit **Fertig → Speichern → Jetzt speichern**. Klappe das Display auf und kontrolliere unter **Räume** die Vorschau.

Die Summe umfasst die ausgewählten nativen Shelly-Messkanäle. Rückspeisezähler und separate REST-Werte werden nicht addiert. Die Tagesenergie ergibt sich aus dem Zählerverlauf im HA-Recorder seit Mitternacht in Europe/Berlin. Die erste Abfrage kann kurzzeitig leer sein. Ein ausgewählter Messkanal folgt seinem HA-Bereich automatisch, wenn die Zuordnung eindeutig ist. Die Schaltrechte bleiben dabei unverändert. REST-Sensoren ohne Gerätekennung und Bereich sind in der Geräteübersicht separat zusammengefasst.

**Ein Stern kennzeichnet eine Teilsumme.** Bei `384 W*` melden einige der ausgewählten Messkanäle zusammen 384 W. Für mindestens einen weiteren Kanal fehlt ein eindeutiger Wert. Sobald alle Werte vorliegen, verschwindet der Stern. Fehlen alle Werte, erscheint ein Strich. Ein tatsächlich gemessener Nullwert zählt mit. Iris bewertet Haus und Räume sowie Leistung und Tagesenergie unabhängig voneinander. Fehlt bei einem Zähler der Stand zu Mitternacht, kann die Leistung vollständig sein, während etwa `1,25 kWh*` nur einen Teil des Tagesverbrauchs erfasst.

## Schreibrechte für eine Kopplung

1. Wähle im Displayprofil die gewünschten Ausgänge und bei jeder Lampe die sichtbaren Funktionen. Für eine gemeinsame Auswahl gibt es beim Stift **Alle Shelly-Lampen und Schaltausgänge anzeigen**. Diese Anzeige gilt für alle Geräte mit diesem Profil. Speichere den Entwurf.
2. Öffne **Anzeigegeräte → Gekoppelte Geräte → Schreibrechte** beim gewünschten Client. Wähle einzelne Funktionen oder **Alle Einzelrechte auswählen** und prüfe die Liste mit Raum und HA-Kennung. **Schreibrechte speichern** gilt sofort für diese Kopplung. Spätere Ergänzungen erfordern eine neue Freigabe.
3. **Alles sperren** entzieht der Kopplung die Schreibrechte und erhält die Anzeige. **Verwalten → Widerrufen** beendet auch den Lesezugriff. Bereits ausgeführte Befehle bleiben wirksam.

Unterstützt werden einzelne Ein/Aus-Befehle, Helligkeit von 1 bis 100 Prozent, Weißtemperatur innerhalb der gemeldeten Grenzen und RGB. Bei manueller Einzelsteuerung lassen sich Lichtwerte nur bei eingeschalteter Lampe ändern. Sensoren sind immer lesend. Die lokale HTTP-Schnittstelle bleibt lesend.

## Raumschaltung

1. Gehe zu **Iris → Anzeigegeräte → Gekoppelte Geräte → Schreibrechte**. Setze bei den gewünschten Geräten **Ein/Aus** und zusätzlich **Raum**. Speichere die Schreibrechte. **Alle Einzelrechte auswählen** setzt keinen zusätzlichen Raum- oder Szenenhaken.
2. Öffne links bei **Smart-Home-Geräte** das Zahnrad am gewünschten HA-Bereich. Prüfe die aufgeführten Ziele und aktiviere die Raumschaltung für die gewünschte Kopplung. Die Änderung gilt sofort.
3. Aktualisiere das Display. Ein und Aus erscheinen am Raum, sobald es mindestens ein freigegebenes, erreichbares Ziel gibt. Ohne HA-Bereich ist keine Raumschaltung möglich. Beim Wechsel in einen anderen Bereich muss dort erneut freigegeben werden. **Raumsumme** ist davon unabhängig.

Beispiel für ein Wohnzimmer

| Gerät | Ein/Aus | Raum | Szene |
| --- | --- | --- | --- |
| Leselampe | ja | ja | ja |
| Radio | ja | ja | nein |
| PC-Steckdose | ja | nein | nein |

Der Raumschalter bedient in diesem Beispiel die Lampe und das Radio. Die Steckdose bleibt einzeln bedienbar. Eine außerhalb von Iris eingerichtete HA-Automation kann weiterhin auf Zustandsänderungen reagieren.

## Drei Szenentasten

Ohne gültige Belegung bleibt die Leiste auf dem Pico ausgeblendet. Der Stift zeigt die Zahl der sichtbaren Tasten. Im Szeneneditor erklärt ein Warnhinweis, wenn eine gespeicherte Belegung wegen geänderter Geräte, Bereiche oder Rechte fehlt. Prüfe vor dem erneuten Speichern jedes Ziel.

1. Öffne den Stift am Display und wähle oben die Kopplung. Aktiviere in **Schreibrechte** für jedes gewünschte Ziel **Ein/Aus** und **Szene**. Für Helligkeitsstufen zusätzlich **Helligkeit** freigeben. Die Raumteilnahme ist unabhängig.
2. Öffne **Szenen bearbeiten** beim Stift oder **Szenen** an der Kopplung. Wähle eine Taste und **Szene anlegen** oder **Morgenroutine**. Ein Name bis fünf Zeichen erscheint ganz, längere Namen mit vier Zeichen und Punkt. Die Zuordnung erfolgt nach Tastenplatz.
3. Lege bis zu 24 Schritte fest. Die Minuten zählen ab Start und liegen zwischen 0 und 1440. Bei gleicher Zeit zählt die Reihenfolge. Die Morgenroutine schaltet eine berechtigte Lampe auf 10 %, nach 15 Minuten auf 30 %, nach 30 Minuten auf 75 % und nach 45 Minuten auf 100 %. Ein Helligkeitsschritt kann die Lampe einschalten. **Speichern** startet keinen Ablauf. **Schnelltest** in HA führt die tatsächlichen Schritte beschleunigt aus. Verwende dafür ausschließlich geeignete Testlasten.
4. Zum Starten die Taste einmal drücken, zum Abbrechen dieselbe Taste erneut drücken. Bereits ausgeführte Schritte bleiben wirksam. Bei getrennter Verbindung läuft der Ablauf auf HA weiter. Bei Bedarf dort im Szenendialog stoppen. Ein HA-Neustart verwirft laufende Abläufe. Nach dem Wiederverbinden wird der Status gelesen.
5. Pro Kopplung läuft höchstens eine Szene. Eine weitere Kopplung kann dasselbe Ziel währenddessen nicht in einer zweiten Szene beanspruchen. Ein direkter Iris-Befehl für ein beteiligtes Ziel beendet den Ablauf. Vor weiteren Schritten prüft HA die Freigaben und den zuletzt beobachteten Schalt- und Lichtzustand erneut.

## Optionaler HTTPS-Zugang

Die Vorschau im HA-Frontend funktioniert ohne gekoppelten Client. Die lokale HTTP-Schnittstelle bleibt auf `127.0.0.1` am HA-Port 80 oder 8123 beschränkt. Für kompatible Clients im Heimnetz kannst Du einen separaten HTTPS-Port aktivieren. Der Zugang läuft im HA-Prozess. Der Zugang unterstützt Kopplung, Lesedaten und die explizit freigegebenen Befehle.

1. Lege im Home-Assistant-Konfigurationsverzeichnis den Ordner `irispico_https` außerhalb von `custom_components` an.
2. Hinterlege dort die Zertifikatskette als `chain.pem` und den passenden privaten Schlüssel als `server.key`. Der Schlüssel muss für HA lesbar sein und darf keine Gruppen- oder Fremdrechte haben, etwa mit Dateimodus 0600. Behalte ihn auf dem Server. Der Client muss die Zertifikatskette und den Servernamen prüfen können.
3. Erstelle dort `reader.json`. Ersetze die folgenden Beispielwerte durch die eigene HA-Adresse, den Port, den zum Zertifikat passenden Hostnamen und die erlaubten Client-Adressen.

```json
{
  "bind": "192.168.10.2",
  "port": 8443,
  "host": "iris.home.arpa",
  "clients": ["192.168.10.4"]
}
```

4. Verwende eine konkrete private IPv4-Adresse, einen freien Port von 1024 bis 65535 und bis zu 32 einzelne private Client-Adressen. Begrenze den Port auch in der Firewall auf die vorgesehenen Clients im Heimnetz. Verwende keine Internetfreigabe. Starte HA Core neu.
5. Verbinde den Client direkt mit dem HTTPS-Ziel, im Beispiel `https://iris.home.arpa:8443`. Starte eine neue Kopplung. Lokale Zugänge und HTTPS-Zugänge sind getrennt.

Unter `/api/irispico/device/` bleiben über HTTPS `POST start`, `POST poll` und die Leseabrufe `GET home`, `GET state` und `GET commands` verfügbar. Für Einzel-, Raum- und Szenenbefehle sendet ein kompatibler Client bei `GET home`, `GET commands`, `POST commands`, `POST room`, `GET scenes` und `POST scenes` zusätzlich zum Gerätetoken den Header `X-Iris-Control: individual-v1`. Das aktuelle Einmalticket ist an Kopplung und Konfigurationsstand gebunden und gilt höchstens zehn Sekunden. Der nächste Abruf im Steuermodus ersetzt es. Bei unbestätigtem Ergebnis den Zustand neu abrufen und niemals automatisch erneut schalten.

`GET home` kann für `home` und einzelne Räume bei `power_w` und `today_kwh` ein zusätzliches Objekt `partial` liefern. Es enthält `value`, `status` und `at` für die verfügbaren Quellen. Der äußere Wert bleibt dann `null` mit Status `unbekannt`, damit ältere Clients keine unmarkierte Teilsumme anzeigen. Vollständige Werte und komplett fehlende Messungen behalten ihr bisheriges Format.

Einträge in `GET home` können zusätzlich `row_id`, `row_name` und für Messwerte `quantity` mit `power`, `energy` oder `energy_returned` enthalten. Gruppiere nur innerhalb eines Raums nach gleicher Zeilenkennung. Für Befehle gilt weiter die originale freigegebene `entity_id`. Eine gemeinsame Zeile gibt keine zusätzlichen Funktionen frei.

Raumbefehle benötigen die aktuelle Revision aus `GET home`, die Raum-ID, den booleschen Zielzustand und das Einmalticket. Sind Steckdosen beteiligt, ist zusätzlich `include_outlets: true` erforderlich. Die Zielauswahl trifft HA. Fehlende Bestätigungen werden als `unconfirmed` zurückgegeben. Für den Szenenstart sind Platz, aktuelle Revision aus `GET scenes` und Einmalticket erforderlich. Ein Stopp benötigt die aktuelle Lauf-ID. Clients können keine eigenen Schrittfolgen oder HA-Dienste senden.

Zum Abschalten widerrufe die zugehörigen Kopplungen, entferne `reader.json` und starte HA Core neu.

## Grenzen und Datenschutz

Ein kompatibler Client startet die Kopplung. Bestätige seinen Code unter **Iris → Koppeln** nur für das gewünschte Profil. Gekoppelte Clients dürfen die freigegebenen Namen, Räume und Werte lesen. Unter **Koppeln** kannst Du den Zugriff widerrufen. Gib Kopplungscodes und Zugangsdaten nicht weiter. Veröffentliche keine privaten Konfigurationsdateien oder Diagnosedaten in Issues.

Zum Entfernen widerrufe zuerst Kopplungen und entferne die Iris-Einträge unter **Geräte & Dienste**. Deinstalliere anschließend über denselben Installationsweg und starte Home Assistant neu.
