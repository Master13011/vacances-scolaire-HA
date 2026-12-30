# 🗓️ Vacances-scolaire-HA

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Master13011&repository=vacances-scolaire-HA&category=integration)
[![GitHub release](https://img.shields.io/github/v/release/Master13011/vacances-scolaire-HA)](https://github.com/Master13011/vacances-scolaire-HA/releases)
![Home Assistant](https://img.shields.io/badge/Home--Assistant-2026.11+-blue?logo=home-assistant)
![Custom Component](https://img.shields.io/badge/Custom%20Component-oui-orange)
![Licence MIT](https://img.shields.io/badge/Licence-MIT-green)

Intégration Home Assistant qui expose les vacances scolaires françaises (zones A, B, C, Corse, DOM-TOM…) sous forme de `sensor`, de `binary_sensor` et de `calendar`, avec une carte Lovelace dédiée. Les données proviennent de l'[API officielle du ministère de l'Éducation nationale](https://data.education.gouv.fr/).

Forum : https://forum.hacf.fr/t/integration-vacances-scolaires/58499

## ✨ En un coup d'œil

- 🏖️ **« En vacances » ou « Au travail » en un coup d'œil** : un capteur principal pour votre ville ou votre zone, avec `en_vacances` en attribut.
- 📆 **Aujourd'hui / Demain** : deux capteurs prêts à l'emploi pour vos automatisations (« En vacances » / « Pas en vacances »).
- 🔘 **Capteur binaire « En vacances »** : `on` pendant les vacances, `off` sinon, plus simple à utiliser dans une automatisation qu'un texte.
- 🃏 **Une carte dédiée**, qui s'adapte à sa taille, avec réglages, éditeur visuel et dates calculées dans le fuseau de la ville/zone.
- 🖼️ **Une image par période** (Toussaint, Noël, Hiver, Printemps, Été) sur le capteur principal, et une image d'école hors vacances.
- 🩺 **Diagnostics** téléchargeables depuis l'interface, pratiques pour signaler un bug.
- ⏳ **Compte à rebours** : un capteur « Jours avant prochaines vacances » et un attribut `duration_days` avec le nombre de jours restants.
- 📅 **Calendrier natif** (optionnel) avec les vacances en cours ou, à défaut, les prochaines.
- 🗺️ **Par ville ou par zone** : métropole, Corse, départements et collectivités d'outre-mer, avec le bon fuseau horaire.
- 🌙 **Bascule à 23:30** : à partir de 23:30, c'est le lendemain qui compte, pour être prévenu la veille au soir.
- ⚙️ **Zéro YAML** : tout se règle depuis l'interface, y compris l'intervalle de mise à jour.
- 🌐 **Données officielles** : une seule requête à l'API, et tous les calculs se font ensuite à partir des attributs.

## Sommaire

- [Installation](#installation)
- [Configuration](#configuration)
- [Entités créées](#entités-créées)
- [Carte Lovelace](#carte-lovelace)
- [Quand les capteurs basculent](#quand-les-capteurs-basculent)
- [Automatisations](#automatisations)
- [Mise à jour](#mise-à-jour)
- [Désinstaller](#désinstaller)
- [Bugs](#bugs)

## Installation

> Nécessite Home Assistant **2026.11** ou plus récent (Python **3.14.2+**).

L'intégration est disponible dans HACS (Home Assistant Community Store).

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Master13011&repository=vacances-scolaire-HA&category=integration)

<details>
    <summary>Cliquez ici pour afficher les instructions détaillées</summary>
    <ol>
        <li>Installation</li>
        <ul>
            <li>
                <u>Via HACS</u><br />
                <ol>
                    <li>Cliquer sur le badge ci-dessus (ouvre directement la fiche du dépôt dans HACS), ou ouvrir HACS manuellement et aller dans les Intégrations.</li>
                    <li>Chercher "Vacances scolaires" si vous n'êtes pas passé par le badge.</li>
                    <li>Cliquer sur le résultat puis sur "Télécharger".</li>
                </ol>
                Si l'intégration n'apparaît pas dans la recherche : trois points en haut à droite, "Dépôts personnalisés", ajouter <code>https://github.com/Master13011/vacances-scolaire-HA</code> en type "Intégration".
            </li>
            <li>
                <u>Manuellement</u><br />
                Télécharger la <a href="https://github.com/Master13011/vacances-scolaire-HA/releases">dernière release</a> au format ZIP et l'extraire dans le répertoire <code>custom_components</code> de votre installation HA.
            </li>
        </ul>
        <li>Redémarrer HA pour qu'il charge l'intégration.</li>
        <li>Aller dans 'Paramètres > Appareils et services' et cliquer sur le bouton bleu '+ Ajouter une intégration'. Chercher 'Vacances Scolaires' et le sélectionner.</li>
    </ol>
</details>

## Configuration

1. Aller dans **Paramètres > Appareils et services**.
2. Cliquer sur le bouton **+ Ajouter une intégration**.
3. Rechercher "Vacances Scolaires" et la sélectionner.
4. Choisir **Ville** ou **Zone** :
   - **Ville** : choisir l'académie (par exemple "Aix-Marseille", "Paris", "Bordeaux"…). Respecter le [découpage des villes](https://www.education.gouv.fr/calendrier-scolaire-100148).
   - **Zone** : Zone A, Zone B, Zone C, Corse, Guyane, Nouvelle Calédonie, Wallis et Futuna, Saint Pierre et Miquelon, Polynésie, Mayotte, Martinique, Guadeloupe, Réunion.
5. Définir l'**intervalle de mise à jour** en heures (de 1 à 168, 12 par défaut).
6. Cocher **Ajouter un calendrier** si vous le souhaitez, puis valider.

![Configuration](https://github.com/user-attachments/assets/3b7d0038-141d-431a-b7c7-e056ff1b0815)

> 💡 L'intervalle se modifie ensuite sans tout reconfigurer : Paramètres > Appareils et services > Vacances Scolaires > **Configurer**.

## Entités créées

Les noms ci-dessous sont suivis de votre ville ou de votre zone (par exemple `sensor.vacances_scolaires_nice`).

### 📊 Capteurs (`sensor`)

| Entité | État | Description |
| --- | --- | --- |
| Vacances Scolaires | `Zone C - Holidays` ou `Zone C - Work` | Capteur principal : les vacances en cours ou, à défaut, les prochaines. |
| Aujourd'hui | `En vacances` ou `Pas en vacances` | Est-ce que aujourd'hui est un jour de vacances ? |
| Demain | `En vacances` ou `Pas en vacances` | Est-ce que demain est un jour de vacances ? |
| Jours avant prochaines vacances | nombre de jours | Nombre de jours avant le début des vacances, `0` pendant les vacances. |

<img width="561" height="370" alt="Capteur principal" src="https://github.com/user-attachments/assets/ee10a107-7319-47c8-a37e-a3cfc86e6358" />

<img width="559" height="788" alt="Attributs" src="https://github.com/user-attachments/assets/4f82ba2a-9011-49e6-a776-67e0313173d0" />

### 🔘 Capteur binaire (`binary_sensor`)

| Entité | État | Description |
| --- | --- | --- |
| En vacances | `on` ou `off` | `on` pendant les vacances. Même règle que le capteur principal, avec la bascule à 23:30. |

### 🖼️ Images

Le capteur principal a une image (`entity_picture`) qui change avec la période. L'image d'école s'affiche hors vacances et pour les périodes sans image dédiée (les ponts, par exemple).

| Toussaint | Noël | Hiver |
| :---: | :---: | :---: |
| <img src="custom_components/vacances_scolaires/images/toussaint.webp" width="220" alt="Toussaint"> | <img src="custom_components/vacances_scolaires/images/noel.webp" width="220" alt="Noël"> | <img src="custom_components/vacances_scolaires/images/hiver.webp" width="220" alt="Hiver"> |

| Printemps (Pâques) | Été | École |
| :---: | :---: | :---: |
| <img src="custom_components/vacances_scolaires/images/printemps.webp" width="220" alt="Printemps"> | <img src="custom_components/vacances_scolaires/images/ete.webp" width="220" alt="Été"> | <img src="custom_components/vacances_scolaires/images/ecole.webp" width="220" alt="École"> |

Elles sont fournies avec l'intégration (dossier `images`) et s'affichent dans toutes les cartes standard, par exemple :

```yaml
type: picture-entity
entity: sensor.vacances_scolaires_nice
show_state: true
```

### 📅 Calendrier (optionnel)

| Entité | Description |
| --- | --- |
| `calendar` | Un événement avec les vacances en cours ou, à défaut, les prochaines. Son état est `on` pendant les vacances, `off` sinon. |

### 🧩 Attributs

Les capteurs **Vacances Scolaires**, **Aujourd'hui** et **Demain** portent les mêmes attributs :

| Attribut | Exemple | Description |
| --- | --- | --- |
| `start_date` | `18 décembre 2026 à 23:00:00 UTC` | Début de la période (heure UTC renvoyée par l'API : minuit à Paris = 22:00 ou 23:00 UTC). |
| `end_date` | `03 janvier 2027 à 23:00:00 UTC` | Fin de la période (veille de la reprise, en UTC). |
| `start_datetime` | `2026-12-18T23:00:00+00:00` | Même date que `start_date`, au format ISO 8601 (UTC), facile à utiliser dans un template. |
| `end_datetime` | `2027-01-03T23:00:00+00:00` | Même date que `end_date`, au format ISO 8601 (UTC). |
| `description` | `Vacances de Noël` | Nom de la période. |
| `location` | `Nice` | Ville choisie. |
| `zone` | `Zone B` | Zone scolaire. |
| `année_scolaire` | `2026-2027` | Année scolaire de la période. |
| `en_vacances` | `true` | `true` si le jour de référence est en vacances (voir [Quand les capteurs basculent](#quand-les-capteurs-basculent)). |
| `duration_days` | `16` | Nombre de jours restants jusqu'à la reprise, en comptant le jour testé : **Demain a donc un jour de moins qu'Aujourd'hui**. Avant le début des vacances, c'est la durée totale de la période. |

Le capteur **Jours avant prochaines vacances** porte `start_date`, `end_date`, `start_datetime`, `end_datetime`, `description`, `location`, `zone` et `année_scolaire`.

## Carte Lovelace

L'intégration ajoute sa propre carte, sans ressource à déclarer : après un redémarrage, cherchez **Vacances Scolaires** dans la liste des cartes. Elle affiche l'image de la période, l'état, le compte à rebours et les dates.

Elle s'adapte à sa taille (vue Sections ou Masonry) : quand la place manque, elle retire d'abord la zone, puis les dates, le badge et le compte à rebours. Le nom de la période reste toujours.

```yaml
type: custom:vacances-scolaires-card
entity: sensor.vacances_scolaires_nice
```

| Option | Défaut | Description |
| --- | --- | --- |
| `entity` | | Le capteur principal (obligatoire). |
| `name` | la période | Remplace le nom affiché. |
| `show_image` | `true` | Image de fond (sinon, une couleur par période). |
| `show_status` | `true` | Badge « En vacances » / « École ». |
| `show_name` | `true` | Nom de la période. |
| `show_countdown` | `true` | « Reprise dans 11 jours » / « Vacances dans 20 jours ». |
| `show_dates` | `true` | Dates de la période. |
| `show_zone` | `true` | Zone et année scolaire. |
| `text_position` | `bottom` | `bottom` ou `top`. |
| `overlay` | `soft` | Voile sur l'image pour lire le texte : `none`, `soft` ou `strong`. |
| `aspect_ratio` | `16 / 9` | Format en vue Masonry (`21 / 9`, `16 / 9`, `3 / 2`, `4 / 3`, `1 / 1`). En vue Sections, c'est la grille qui décide. |
| `tap_action` | `more-info` | Action au toucher, comme les autres cartes. |

Tout se règle aussi depuis l'éditeur visuel.

Après une mise à jour de l'intégration, faites **Ctrl+F5** dans le navigateur pour charger la nouvelle version de la carte.

## Quand les capteurs basculent

Tous les capteurs se rafraîchissent à **23:30:05** (heure locale de votre zone). À partir de cette heure, c'est le **lendemain** qui compte comme « aujourd'hui », ce qui vous permet d'être prévenu le soir de la veille.

Exemple avec les vacances de Noël 2026 (du samedi 19 décembre au dimanche 3 janvier inclus, reprise le lundi 4) :

| Moment | Vacances Scolaires | Aujourd'hui | Demain | Jours avant prochaines vacances |
| --- | --- | --- | --- | --- |
| Vendredi 18 décembre, 23:29 | `Work` | `Pas en vacances` | `En vacances` | 1 |
| Vendredi 18 décembre, 23:31 | `Holidays` | `En vacances` | `En vacances` | 0 |
| Dimanche 3 janvier, 23:29 | `Holidays` | `En vacances` | `Pas en vacances` | 0 |
| Dimanche 3 janvier, 23:31 | `Work` | `Pas en vacances` | `Pas en vacances` | inconnu jusqu'au prochain rafraîchissement de l'API |

> Après 23:30, **Aujourd'hui** désigne donc le jour suivant, et **Demain** le surlendemain.

Les calculs se font à partir des attributs `start_date` et `end_date`, sans requête supplémentaire. L'API n'est interrogée qu'à l'intervalle que vous avez choisi.

## Automatisations

Quelques exemples d'automatisations possibles avec les entités créées (à adapter avec le nom de votre ville ou de votre zone).

<details>
<summary>🔘 Exemple : condition simple avec le capteur binaire</summary>

```yaml
automation:
  - alias: "Pas de réveil pendant les vacances"
    triggers:
      - trigger: time
        at: "07:00:00"
    conditions:
      - condition: state
        entity_id: binary_sensor.vacances_scolaires_en_vacances_nice
        state: "off"
    actions:
      - action: light.turn_on
        target:
          entity_id: light.chambre
```

</details>

<details>
<summary>🔔 Exemple : notification la veille de la rentrée</summary>

```yaml
automation:
  - alias: "Notifier la veille de la rentrée"
    triggers:
      - trigger: time
        at: "18:00:00"
    conditions:
      - condition: state
        entity_id: sensor.vacances_scolaires_aujourd_hui_nice
        state: "En vacances"
      - condition: state
        entity_id: sensor.vacances_scolaires_demain_nice
        state: "Pas en vacances"
    actions:
      - action: notify.mobile_app_mon_telephone
        data:
          message: "C'est la rentrée demain !"
```

</details>

<details>
<summary>🏖️ Exemple : prévenir la veille du début des vacances</summary>

```yaml
automation:
  - alias: "Notifier la veille des vacances"
    triggers:
      - trigger: time
        at: "18:00:00"
    conditions:
      - condition: numeric_state
        entity_id: sensor.vacances_scolaires_jours_avant_prochaines_vacances_nice
        above: 0
        below: 2
    actions:
      - action: notify.mobile_app_mon_telephone
        data:
          message: >-
            Demain : {{ state_attr('sensor.vacances_scolaires_jours_avant_prochaines_vacances_nice', 'description') }} !
```

</details>

<details>
<summary>⏰ Exemple : condition « pas en vacances » pour un réveil scolaire</summary>

```yaml
automation:
  - alias: "Réveil jour d'école"
    triggers:
      - trigger: time
        at: "07:00:00"
    conditions:
      - condition: state
        entity_id: sensor.vacances_scolaires_aujourd_hui_nice
        state: "Pas en vacances"
      - condition: time
        weekday: [mon, tue, wed, thu, fri]
    actions:
      - action: light.turn_on
        target:
          entity_id: light.chambre
```

</details>

<details>
<summary>📊 Exemple : carte Markdown avec le compte à rebours</summary>

```yaml
type: markdown
content: >-
  {% if is_state_attr('sensor.vacances_scolaires_nice', 'en_vacances', true) %}
    🏖️ Encore {{ state_attr('sensor.vacances_scolaires_aujourd_hui_nice', 'duration_days') }} jours de vacances
  {% else %}
    📅 Prochaines vacances dans {{ states('sensor.vacances_scolaires_jours_avant_prochaines_vacances_nice') }} jours
  {% endif %}
```

</details>

> ⚠️ Les identifiants d'entités changent selon votre ville ou votre zone : vérifiez-les dans **Outils de développement > États**.

## Mise à jour

<details>
    <summary>Cliquez pour afficher les instructions de mise à jour</summary>
    <ol>
        <li>Mettre à jour les fichiers</li>
        <ul>
            <li>
                <u>Avec HACS</u><br>
                Dans le panneau HACS, une notification apparaît quand une nouvelle version est disponible. Suivre les instructions de HACS pour mettre à jour.
            </li>
            <li>
                <u>Manuellement</u><br>
                Télécharger la <a href="https://github.com/Master13011/vacances-scolaire-HA/releases">dernière release</a> au format ZIP et l'extraire dans le répertoire <code>custom_components</code> de votre installation HA pour écraser l'ancienne version.
            </li>
        </ul>
        <li>Redémarrer HA pour charger les modifications.</li>
        <li>Faire <b>Ctrl+F5</b> dans le navigateur pour charger la dernière version de la carte.</li>
    </ol>
</details>

## Désinstaller

<details>
    <summary>Cliquez pour afficher les instructions de désinstallation</summary>
    <ol>
        <li>
            <u>Supprimer Vacances Scolaires de HA :</u><br>
            Aller dans 'Paramètres > Appareils et services'. Dans la section Vacances Scolaires, cliquer sur le bouton '...', et sélectionner 'Supprimer'.
        </li>
        <li>Supprimer les fichiers</li>
        <ul>
            <li>
                <u>Avec HACS</u><br />
                Dans le panneau HACS, aller sur les intégrations et chercher 'Vacances Scolaires'.
                Cliquer sur le bouton '...' et sélectionner 'Supprimer'.
            </li>
            <li>
                <u>Manuellement</u><br />
                Dans le répertoire <code>custom_components</code>, supprimer le répertoire <code>vacances_scolaires</code>.
            </li>
        </ul>
        <li>Redémarrer HA pour supprimer toutes les traces de l'intégration.</li>
    </ol>
</details>

## Bugs

Avant de créer un nouveau ticket de bug :

1. Vérifiez les warnings et erreurs sur la page [Logs](https://my.home-assistant.io/redirect/logs/).
2. Activez et consultez les **logs de débogage** de l'intégration (Paramètres > Appareils et services > Vacances Scolaires > '...' > Activer le mode debug). Voir la [documentation Home Assistant](https://www.home-assistant.io/docs/configuration/troubleshooting/#debug-logs-and-diagnostics) pour plus de détails.
3. Vérifiez les [tickets **ouverts et fermés**](https://github.com/Master13011/vacances-scolaire-HA/issues?q=is%3Aissue).
4. Joignez le fichier de **diagnostics** (Paramètres > Appareils et services > Vacances Scolaires > '...' > Télécharger les diagnostics).
5. Indiquez dans votre ticket votre version de Home Assistant, votre ville ou zone, et la valeur des attributs `start_date` et `end_date` du capteur principal.

*Les données proviennent de l'API ouverte du ministère de l'Éducation nationale. Aucune donnée personnelle n'est transmise.*

## Contribution

Les contributions sont les bienvenues. N'hésitez pas à soumettre des pull requests ou à ouvrir des issues pour des suggestions d'amélioration ou des rapports de bugs.
