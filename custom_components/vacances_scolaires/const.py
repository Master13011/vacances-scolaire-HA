"""Constants for the Vacances Scolaires integration."""

from homeassistant.const import Platform

DOMAIN = "vacances_scolaires"

CONF_LOCATION = "location"
CONF_ZONE = "zone"
CONF_UPDATE_INTERVAL = "update_interval"
CONF_CONFIG_TYPE = "config_type"
CONF_CREATE_CALENDAR = "create_calendar"

CONFIG_TYPE_LOCATION = "location"
CONFIG_TYPE_ZONE = "zone"

DEFAULT_LOCATION = ""
DEFAULT_UPDATE_INTERVAL = 12
MIN_UPDATE_INTERVAL = 1
MAX_UPDATE_INTERVAL = 168

PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]

# Images of the periods, served by the integration (folder "images")
IMAGES_URL = "/vacances_scolaires/images"
IMAGE_SCHOOL = "ecole"

# Lovelace card, served by the integration (folder "frontend")
FRONTEND_URL = "/vacances_scolaires/frontend"
CARD_FILE = "vacances-scolaires-card.js"

ATTRIBUTION = "Data provided by education.gouv.fr"

ATTR_START_DATE = "start_date"
ATTR_END_DATE = "end_date"
ATTR_START_DATETIME = "start_datetime"
ATTR_END_DATETIME = "end_datetime"
ATTR_DESCRIPTION = "description"
ATTR_LOCATION = "location"
ATTR_ZONE = "zone"
ATTR_ANNEE_SCOLAIRE = "année_scolaire"
ATTR_EN_VACANCES = "en_vacances"
ATTR_DURATION_DAYS = "duration_days"

# Heure (locale) à laquelle le capteur « jours avant prochaines vacances » est
# rafraîchi ; à partir de cette heure, c'est le lendemain qui est pris comme
# « aujourd'hui » pour le calcul.
DAYS_SENSOR_HOUR = 23
DAYS_SENSOR_MINUTE = 30
DAYS_SENSOR_SECOND = 5

ZONE_OPTIONS = [
    "Zone A",
    "Zone B",
    "Zone C",
    "Corse",
    "Guadeloupe",
    "Guyane",
    "Martinique",
    "Mayotte",
    "Nouvelle Calédonie",
    "Polynésie française",
    "Réunion",
    "Saint Pierre et Miquelon",
    "Wallis et Futuna",
]
