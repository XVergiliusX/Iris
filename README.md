# Iris für Home Assistant

Iris stellt ausgewählte Zustände von Lampen und Sensoren für Displays bereit. Im Menü **Iris** können Administratoren pro Display festlegen, welche Werte es lesen darf. Die Räume stammen aus den Bereichen von Home Assistant.

**Version 0.23.0 ist eine reine Leseversion für Geräte.** Sie enthält keine Schalt-, Dimm- oder Szenenbefehle. Schalter sind von der Auswahl ausgeschlossen. Iris speichert die eigenen Displayprofile, Zuordnungen und Kopplungen in Home Assistant. Jedes neue Profil beginnt leer.

## Installation

Getestet mit Home Assistant Core 2026.12.3. Wähle einen Installationsweg.

- **[Marketplace](https://www.home-assistant.io/integrations/marketplace/)** – Verbinde GitHub im Marketplace, füge `https://github.com/XVergiliusX/Iris` über einen Link als eigene Integration hinzu und installiere Iris. Folge der Aufforderung zum Neustart von Home Assistant. Lasse GitHub für die Updateprüfung verbunden.
- **Manuell** – Lade den Quellcode eines [Releases](https://github.com/XVergiliusX/Iris/releases) herunter. Kopiere daraus nur `custom_components/irispico` in den entsprechenden Ordner im Konfigurationsverzeichnis von Home Assistant. Die Datei `custom_components/irispico/manifest.json` muss dort direkt erreichbar sein. Starte Home Assistant neu. Bei manueller Installation musst Du Updates selbst einspielen.

## Update von 0.22.0

Deine vorhandenen Displayprofile und lokalen Kopplungen bleiben erhalten. Für das Update musst Du die Integration weder entfernen noch neu einrichten. Erstelle vor dem Update eine Sicherung. Bei einer vom Marketplace verwalteten Installation findest Du neue Versionen unter **Einstellungen → Updates**. Starte nach der Installation Home Assistant neu. Der optionale HTTPS-Zugang bleibt ohne Konfiguration ausgeschaltet.

## Erstes Display

1. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen → Iris**.
2. Vergib eine dauerhafte Display-ID wie `a` und einen Namen wie `Display A`. Die ID beginnt mit einem Kleinbuchstaben und darf die Zeichen a–z, 0–9, Unterstrich und Bindestrich enthalten.
3. Öffne **Iris** in der Seitenleiste. Klappe einen unkritischen Sensor auf, wähle das Display aus und bestätige mit **Speichern → Jetzt speichern**. Überprüfe auch Zuordnungen, die über Tags entstanden sind.
4. Klappe rechts das Display auf. **Anzeigewerte** zeigt die gespeicherte Auswahl mit den aktuellen Werten. **Räume** zeigt die Gruppierung nach HA-Bereichen. Ohne Bereich erscheint ein Gerät unter **Ohne Raum**.

## Optionaler HTTPS-Zugang für Lesegeräte

Die Vorschau im HA-Frontend funktioniert ohne gekoppelten Client. Die lokale HTTP-Schnittstelle bleibt auf `127.0.0.1` am HA-Port 80 oder 8123 beschränkt. Für kompatible Clients im Heimnetz kannst Du einen separaten HTTPS-Port aktivieren. Der Zugang läuft im HA-Prozess. Er stellt nur die Kopplung und die lesenden Geräteabfragen bereit.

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

Unter `/api/irispico/device/` gibt es über HTTPS nur `POST start`, `POST poll` und die Leseabrufe `GET home`, `GET state` und `GET commands`. Letzterer liefert ausschließlich freigegebene Lichtzustände. Die Verwaltung erfolgt im HA-Frontend. Zum Abschalten widerrufe die zugehörigen Kopplungen, entferne `reader.json` und starte HA Core neu.

## Grenzen und Datenschutz

Die Tagesgrenze verwendet Europe/Berlin. Summen für Räume und Wohnung werden nicht berechnet.

Ein kompatibler Client startet die Kopplung. Bestätige seinen Code unter **Iris → Koppeln** nur für das gewünschte Profil. Gekoppelte Clients dürfen die freigegebenen Namen, Räume und Werte lesen. Unter **Koppeln** kannst Du den Zugriff widerrufen. Gib Kopplungscodes und Zugangsdaten nicht weiter. Veröffentliche keine privaten Konfigurationsdateien oder Diagnosedaten in Issues.

Zum Entfernen widerrufe zuerst Kopplungen und entferne die Iris-Einträge unter **Geräte & Dienste**. Deinstalliere anschließend über denselben Installationsweg und starte Home Assistant neu.
