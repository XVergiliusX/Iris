# Iris für Home Assistant

Iris stellt ausgewählte Zustände von Lampen und Sensoren für Displays bereit. Im Menü **Iris** können Administratoren pro Display festlegen, welche Werte es lesen darf. Die Räume stammen aus den Bereichen von Home Assistant.

**Version 0.22.0 ist eine reine Leseversion für Geräte.** Sie enthält keine Schalt-, Dimm- oder Szenenbefehle. Schalter sind von der Auswahl ausgeschlossen. Iris speichert die eigenen Displayprofile, Zuordnungen und Kopplungen in Home Assistant. Jedes neue Profil beginnt leer.

## Installation

Getestet mit Home Assistant Core 2026.12.3. Wähle einen Installationsweg.

- **[Marketplace](https://www.home-assistant.io/integrations/marketplace/)** – Verbinde GitHub im Marketplace, füge `https://github.com/XVergiliusX/Iris` über einen Link als eigene Integration hinzu und installiere Iris. Folge der Aufforderung zum Neustart von Home Assistant. Lasse GitHub für die Updateprüfung verbunden.
- **Manuell** – Lade den Quellcode eines [Releases](https://github.com/XVergiliusX/Iris/releases) herunter. Kopiere daraus nur `custom_components/irispico` in den entsprechenden Ordner im Konfigurationsverzeichnis von Home Assistant. Die Datei `custom_components/irispico/manifest.json` muss dort direkt erreichbar sein. Starte Home Assistant neu. Bei manueller Installation musst Du Updates selbst einspielen.

## Erstes Display

1. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen → Iris**.
2. Vergib eine dauerhafte Display-ID wie `a` und einen Namen wie `Display A`. Die ID beginnt mit einem Kleinbuchstaben und darf die Zeichen a–z, 0–9, Unterstrich und Bindestrich enthalten.
3. Öffne **Iris** in der Seitenleiste. Klappe einen unkritischen Sensor auf, wähle das Display aus und bestätige mit **Speichern → Jetzt speichern**. Überprüfe auch Zuordnungen, die über Tags entstanden sind.
4. Klappe rechts das Display auf. **Anzeigewerte** zeigt die gespeicherte Auswahl mit den aktuellen Werten. **Räume** zeigt die Gruppierung nach HA-Bereichen. Ohne Bereich erscheint ein Gerät unter **Ohne Raum**.

## Grenzen und Datenschutz

Die Vorschau im HA-Frontend funktioniert ohne gekoppelten Client. Die separate Geräteschnittstelle akzeptiert ausschließlich lokale HTTP-Verbindungen auf `127.0.0.1` am HA-Port 80 oder 8123. Ein direkt über WLAN angebundener Pico kann diese Version nicht abfragen. Die Tagesgrenze verwendet Europe/Berlin. Summen für Räume und Wohnung werden nicht berechnet.

Ein kompatibler lokaler Client startet die Kopplung. Bestätige seinen Code unter **Iris → Koppeln** nur für das gewünschte Profil. Gekoppelte Clients dürfen die freigegebenen Namen, Räume und Werte lesen. Unter **Koppeln** kannst Du den Zugriff widerrufen. Gib Kopplungscodes und Zugangsdaten nicht weiter. Veröffentliche keine privaten Konfigurationsdateien oder Diagnosedaten in Issues.

Zum Entfernen widerrufe zuerst Kopplungen und entferne die Iris-Einträge unter **Geräte & Dienste**. Deinstalliere anschließend über denselben Installationsweg und starte Home Assistant neu.
