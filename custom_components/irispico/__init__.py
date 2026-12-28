"""Iris virtual displays."""

from pathlib import Path

from homeassistant.components import panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry

from . import catalog
from . import pairing, home, readonly, reader_https, control, scenes
from .const import DOMAIN
from .matrix import async_register_commands

PANEL_URL = '/irispico/panel.js'


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register the admin panel and its WebSocket commands once."""
    await hass.http.async_register_static_paths([
        StaticPathConfig(PANEL_URL, str(Path(__file__).with_name('panel.js')), False)
    ])
    async_register_commands(hass)
    pairing.async_register_commands(hass)
    readonly.register(hass)
    control.register(hass)
    scenes.register(hass)
    home.async_register_commands(hass)
    catalog.async_register_commands(hass)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path='iris-zuordnung',
        webcomponent_name='irispico-matrix',
        module_url=PANEL_URL + '?v=0.26.0',
        sidebar_title='Iris',
        sidebar_icon='mdi:tag-multiple-outline',
        require_admin=True,
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Register the virtual display."""
    if entry.unique_id is None:
        return False
    device_registry.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.unique_id)},
        name=entry.data[CONF_NAME],
    )
    await reader_https.attach(hass, entry.entry_id)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Close the optional listener after the last display unloads."""
    await reader_https.detach(hass, entry.entry_id)
    return True
