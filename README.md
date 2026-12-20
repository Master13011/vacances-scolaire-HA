# vacances-scolaire-HA
![Home Assistant](https://img.shields.io/badge/Home--Assistant-2025.8+-blue?logo=home-assistant)
![Custom Component](https://img.shields.io/badge/Custom%20Component-oui-orange)
![Licence MIT](https://img.shields.io/badge/Licence-MIT-green)

Intégration Vacances Scolaire FR pour Home Assistant

Forum App : https://forum.hacf.fr/t/integration-vacances-scolaires/58499

Cette intégration personnalisée pour Home Assistant permet aux utilisateurs de récupérer et d'afficher les périodes de vacances scolaires en fonction de leur localisation. Les utilisateurs peuvent configurer la localisation et l'intervalle de mise à jour directement via l'interface de Home Assistant, offrant ainsi une flexibilité maximale. L'intégration utilise des données ouvertes du ministère de l'Éducation français pour fournir des informations précises sur les vacances scolaires. Compatible avec HACS, elle facilite l'installation et la mise à jour.

## Fonctionnalités

- **Affichage des vacances scolaires** : Montre les vacances en cours ou la prochaine pour une localisation spécifique par zone et/ou ville.
     - Zone académique métropole
     - Zone académique pour la Corse, les départements d'outre-mer et les collectivités d'outre-mer
- **Indicateur booléen en_vacances** : Indique si l'on est en vacances. (true ou false)
- **Localisation personnalisable** : Permet de choisir la localisation pour laquelle on souhaite obtenir les informations sur les vacances scolaires.
- **Intervalle de mise à jour configurable** : Offre la possibilité de définir la fréquence de mise à jour des données.
- **Données officielles** : Utilise l'API officielle du ministère de l'Éducation française pour des informations précises et à jour.
- **Attributs détaillés** : Fournit des informations supplémentaires telles que les dates de début et de fin des vacances.
- **Jours restants** : attribut `duration_days` sur les capteurs Vacances Scolaires, Aujourd'hui et Demain : nombre de jours jusqu'à la reprise, en comptant le jour testé (Demain a donc un jour de moins qu'Aujourd'hui). Avant le début des vacances, c'est la durée totale de la période.
- **Capteur « Jours avant prochaines vacances »** : calculé à partir des attributs `start_date` / `end_date` (aucune requête supplémentaire), rafraîchi à 23:30:05 (à partir de cette heure, le lendemain compte comme « aujourd'hui »). Vaut 0 pendant les vacances. Attributs : `start_date`, `end_date`, `description`, `location`, `zone`, `année_scolaire`.
- **Ajout calendrier** : Vous avez la possibilité d'ajouter un calendrier contenant les vacances en cours ou, à défaut, les prochaines.
- **Ajout capteurs** : Vacances Scolaires Aujourd'hui, Demain et Jours avant prochaines vacances.

## Installation

1. Assurez-vous que [HACS](https://hacs.xyz) est installé.

2. Ouvrez HACS.

3. Cherchez directement : vacances scolaire

Ou

3. Cliquez sur les trois points en haut à droite et choisissez "Dépôts personnalisés".

4. Ajoutez le dépôt :
   - URL : 'https://github.com/Master13011/vacances-scolaire-HA'
   - Type : Intégration

5. Cliquez sur "Ajouter".

6. Recherchez "Vacances Scolaires" dans les intégrations HACS et installez-la.

7. Redémarrez Home Assistant.

## Configuration

1. Allez dans Paramètres > Appareils et services dans Home Assistant.
2. Cliquez sur le bouton "+" pour ajouter une nouvelle intégration.
3. Recherchez "Vacances Scolaires" et sélectionnez-la.
4. Suivez les étapes de configuration :
   - Choisissez soit par la Ville, soit par la Zone
      - Ville : Choisissez la localisation (par exemple, "Aix-Marseille", "Paris", "Bordeaux", etc.)
           - Veuillez respecter le découpage des villes -> https://www.education.gouv.fr/calendrier-scolaire-100148
      - Zone : Choissisez la Zone (Zone A, Zone B, Zone C, Guyane, Nouvelle Calédonie, Wallis et Futuna, Saint Pierre et Miquelon, Polynésie, Mayotte, Martinique, Guadeloupe, Corse, Réunion)
   - Définissez l'intervalle de mise à jour en heures

![{258E39D5-FD11-412D-BC47-4C19B6FDA5B5}](https://github.com/user-attachments/assets/3b7d0038-141d-431a-b7c7-e056ff1b0815)


## Utilisation

Une fois installée et configurée, l'intégration Vacances Scolaires ajoutera des capteurs à votre instance Home Assistant. Le capteur principal affichera les informations sur les vacances en cours pour la localisation spécifiée.

<img width="561" height="370" alt="image" src="https://github.com/user-attachments/assets/ee10a107-7319-47c8-a37e-a3cfc86e6358" />

<img width="559" height="788" alt="image" src="https://github.com/user-attachments/assets/4f82ba2a-9011-49e6-a776-67e0313173d0" />

Le "state" retournera :

"Zone X - Holidays" ou "Zone X - Work"

## Automatisations

Quelques exemples d'automatisations possibles avec les entités créées (à adapter avec le nom de votre zone) :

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

## Contribution

Les contributions à ce projet sont les bienvenues. N'hésitez pas à soumettre des pull requests ou à ouvrir des issues pour des suggestions d'amélioration ou des rapports de bugs.
