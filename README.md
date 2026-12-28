# Iris für Home Assistant

Iris verbindet externe Displays mit Home Assistant. Die Räume folgen den HA-Bereichen. Administratoren wählen pro Display die sichtbaren Geräte, Lichtwerte und Verbrauchssummen aus.

**Version 0.24.0** unterstützt zusätzlich die Einzelsteuerung kompatibler Shelly-Leuchten und Shelly-Schaltausgänge über HTTPS. Jede Kopplung startet mit Lesezugriff. Auch nach einem Update bestehen zunächst keine Schreibrechte für bisherige Lesegeräte. Ein Gerät mit Schreibrechten kann reale Verbraucher einschalten oder abschalten. Prüfe deshalb vor der Freigabe, welche Verbraucher an den angezeigten Ausgängen hängen. Die Zuordnung von Verbrauchern zu Steckdosen kann Iris nicht feststellen.

## Installation

Getestet mit Home Assistant Core 2026.12.3. Wähle einen Installationsweg.

- **[Marketplace](https://www.home-assistant.io/integrations/marketplace/)** – Verbinde GitHub im Marketplace, füge `https://github.com/XVergiliusX/Iris` über einen Link als eigene Integration hinzu und installiere Iris. Folge der Aufforderung zum Neustart von Home Assistant. Lasse GitHub für die Updateprüfung verbunden.
- **Manuell** – Lade den Quellcode eines [Releases](https://github.com/XVergiliusX/Iris/releases) herunter. Kopiere daraus nur `custom_components/irispico` in den entsprechenden Ordner im Konfigurationsverzeichnis von Home Assistant. Die Datei `custom_components/irispico/manifest.json` muss dort direkt erreichbar sein. Starte Home Assistant neu. Bei manueller Installation musst Du Updates selbst einspielen.

## Update von 0.22.0 oder 0.23.0

Deine vorhandenen Displayprofile und lokalen Kopplungen bleiben erhalten. Für das Update musst Du die Integration weder entfernen noch neu einrichten. Erstelle vor dem Update eine Sicherung. Bei einer vom Marketplace verwalteten Installation findest Du neue Versionen unter **Einstellungen → Updates**. Starte nach der Installation Home Assistant neu. Der optionale HTTPS-Zugang bleibt ohne Konfiguration ausgeschaltet.

## Erstes Display

1. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen → Iris**.
2. Vergib eine dauerhafte Display-ID wie `a` und einen Namen wie `Display A`. Die ID beginnt mit einem Kleinbuchstaben und darf die Zeichen a–z, 0–9, Unterstrich und Bindestrich enthalten.
3. Öffne **Iris** in der Seitenleiste. Klappe einen unkritischen Sensor auf, wähle das Display aus und bestätige mit **Speichern → Jetzt speichern**. Überprüfe auch Zuordnungen, die über Tags entstanden sind.
4. Klappe rechts das Display auf. **Anzeigewerte** zeigt die gespeicherte Auswahl mit den aktuellen Werten. **Räume** zeigt die Gruppierung nach HA-Bereichen. Ohne Bereich erscheint ein Gerät unter **Ohne Raum**.

## Leistung und Tagesverbrauch

1. Öffne in **Iris → Anzeigegeräte → Displays** den Stift neben dem Display. Unter **Sichtbarkeit → Verbrauchsanzeige** wählst Du Gesamtverbrauch, Raumverbrauch, Leistung in W und den heutigen Verbrauch in kWh.
2. Aktiviere **Raumsumme** je Bereich oder wähle unter **Messquellen** einzelne Kanäle aus. **Alle Messkanäle auswählen** übernimmt die erkannten Kanäle mit HA-Bereich. Messgeräte dürfen in der Geräteliste ausgeblendet bleiben. Wähle bei in Reihe liegenden Zählern nur eine Messstelle.
3. Bestätige mit **Fertig → Speichern → Jetzt speichern**. Klappe das Display auf und kontrolliere unter **Räume** die Vorschau.

Die Summe umfasst die ausgewählten nativen Shelly-Messkanäle. Rückspeisezähler und separate REST-Werte werden nicht addiert. Die Tagesenergie ergibt sich aus dem Zählerverlauf im HA-Recorder seit Mitternacht in Europe/Berlin. Die erste Abfrage kann kurzzeitig leer sein. Bei fehlenden oder mehrdeutigen Werten bleibt die betroffene Summe unbekannt. Prüfe nach einem Raumwechsel die Quellenauswahl. REST-Sensoren ohne Gerätekennung und Bereich sind in der Geräteübersicht separat zusammengefasst.

## Schreibrechte für eine Kopplung

1. Wähle im Displayprofil die gewünschten Ausgänge und bei jeder Lampe unter **Funktionsfreigaben** die sichtbaren Funktionen. Für eine gemeinsame Auswahl gibt es beim Stift **Alle Shelly-Lampen und Schaltausgänge anzeigen**. Diese Anzeige gilt für alle Geräte mit diesem Profil. Speichere den Entwurf.
2. Öffne **Anzeigegeräte → Gekoppelte Geräte → Schreibrechte** beim gewünschten Client. Wähle einzelne Funktionen oder **Alle auswählen** und prüfe die Liste mit Raum und HA-Kennung. **Schreibrechte speichern** gilt sofort für diese Kopplung. Spätere Ergänzungen erfordern eine neue Freigabe.
3. **Alles sperren** entzieht der Kopplung die Schreibrechte und erhält die Anzeige. **Verwalten → Widerrufen** beendet auch den Lesezugriff. Bereits ausgeführte Befehle bleiben wirksam.

Unterstützt werden einzelne Ein/Aus-Befehle, Helligkeit von 1 bis 100 Prozent, Weißtemperatur innerhalb der gemeldeten Grenzen und RGB. Lichtwerte lassen sich nur bei eingeschalteter Lampe ändern. Sensoren sind immer lesend. Raum- und Szenenbefehle sind nicht enthalten. Die lokale HTTP-Schnittstelle bleibt lesend.

## Optionaler HTTPS-Zugang

Die Vorschau im HA-Frontend funktioniert ohne gekoppelten Client. Die lokale HTTP-Schnittstelle bleibt auf `127.0.0.1` am HA-Port 80 oder 8123 beschränkt. Für kompatible Clients im Heimnetz kannst Du einen separaten HTTPS-Port aktivieren. Der Zugang läuft im HA-Prozess. Der Zugang unterstützt Kopplung, Lesedaten und die explizit freigegebene Einzelsteuerung.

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

Unter `/api/irispico/device/` bleiben über HTTPS `POST start`, `POST poll` und die Leseabrufe `GET home`, `GET state` und `GET commands` verfügbar. Für die Einzelsteuerung sendet ein kompatibler Client bei `GET commands` und `POST commands` zusätzlich zum Gerätetoken den Header `X-Iris-Control: individual-v1`. Das aktuelle Einmalticket ist an Kopplung und Konfigurationsstand gebunden und gilt höchstens zehn Sekunden. Der nächste Abruf im Steuermodus ersetzt es. Bei unbestätigtem Ergebnis den Zustand neu abrufen und niemals automatisch erneut schalten.

Zum Abschalten widerrufe die zugehörigen Kopplungen, entferne `reader.json` und starte HA Core neu.

## Grenzen und Datenschutz

Ein kompatibler Client startet die Kopplung. Bestätige seinen Code unter **Iris → Koppeln** nur für das gewünschte Profil. Gekoppelte Clients dürfen die freigegebenen Namen, Räume und Werte lesen. Unter **Koppeln** kannst Du den Zugriff widerrufen. Gib Kopplungscodes und Zugangsdaten nicht weiter. Veröffentliche keine privaten Konfigurationsdateien oder Diagnosedaten in Issues.

Zum Entfernen widerrufe zuerst Kopplungen und entferne die Iris-Einträge unter **Geräte & Dienste**. Deinstalliere anschließend über denselben Installationsweg und starte Home Assistant neu.
