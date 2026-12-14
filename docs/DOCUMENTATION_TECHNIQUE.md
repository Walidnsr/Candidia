# Candidia : documentation technique

Ce document décrit le fonctionnement interne de Candidia pour celles et ceux qui veulent comprendre, modifier ou contribuer au code. Pour installer et utiliser l'application, voir le [README](../README.md).

## Sommaire

1. [Présentation générale](#1-présentation-générale)
2. [Architecture des fichiers](#2-architecture-des-fichiers)
3. [Navigation et rubriques](#3-navigation-et-rubriques)
4. [Fonctions métier](#4-fonctions-métier)
5. [Connexion Gmail (OAuth)](#5-connexion-gmail-oauth)
6. [Recherche de contacts (OSINT)](#6-recherche-de-contacts-osint)
7. [Stockage des données](#7-stockage-des-données)
8. [Interface et thème](#8-interface-et-thème)
9. [Règles techniques importantes](#9-règles-techniques-importantes)

---

## 1. Présentation générale

Candidia est une application **locale** (Streamlit) qui automatise la rédaction et l'envoi de candidatures spontanées personnalisées par email. Elle s'appuie sur l'**API Anthropic (Claude)** pour rédiger des mails ciblés et sur **Gmail** (connexion OAuth) pour les envoyer depuis la boîte de l'utilisateur.

### Caractéristiques principales
- Rédaction automatique de mails personnalisés à partir d'un profil et d'une liste de contacts.
- Envoi via l'API Gmail en OAuth : l'application ne voit jamais le mot de passe de l'utilisateur.
- Détection automatique des réponses reçues par un scan de la boîte Gmail.
- Relance des candidatures sans réponse (filtres 15 / 30 / 60 jours).
- Tableau de bord : statistiques, graphique d'activité hebdomadaire, pipeline des candidatures.
- Recherche OSINT d'emails professionnels publics (Hunter.io ou recherche web par Claude).
- Outils complémentaires : coach entretien et générateur de lettre de motivation.

### Technologies

| Composant | Technologie |
|---|---|
| Langage | Python 3.10+ (testé sur 3.12) |
| Interface | Streamlit |
| IA de rédaction | API Anthropic : Claude Sonnet 4.6 (défaut), Haiku 4.5, Opus 4.6 |
| Email | Google Gmail API (OAuth 2.0) |

Tout le code tient dans `app.py` (environ 4 300 lignes, une soixantaine de fonctions).

---

## 2. Architecture des fichiers

| Fichier | Rôle |
|---|---|
| `app.py` | Application principale : toute la logique métier et l'interface |
| `requirements.txt` | Dépendances Python |
| `contacts_exemple.csv` | Modèle de format CSV pour les contacts |
| `.streamlit/config.toml` | Thème sombre de l'interface |
| `Candidia.ico`, `Candidia_logo.png` | Icône et logo |
| `Lancer_Candidia.bat`, `lancer.sh` | Lanceurs Windows et macOS / Linux |
| `Installer_le_raccourci.bat`, `Creer_raccourci.ps1` | Création d'un raccourci sur le Bureau (Windows) |

Les fichiers de données personnelles (configuration, profil, historique…) sont créés au premier usage : voir [Stockage des données](#7-stockage-des-données).

> `app.py` contient deux fonctions d'entrée : `main()` (interface actuelle, appelée au lancement) et `main_legacy()` (ancienne interface en étapes 01 à 05, conservée mais plus appelée).

---

## 3. Navigation et rubriques

L'application est organisée en rubriques accessibles depuis la barre latérale. La rubrique active est stockée dans `st.session_state["_sec"]`.

| Rubrique | Identifiant | Fonction |
|---|---|---|
| Tableau de bord | `dashboard` | Statistiques, scan Gmail, objectif hebdo, activité, pipeline, historique, entretiens |
| Configuration | `configuration` | Connexion Gmail, clé Anthropic, choix du modèle et pause entre envois |
| Profil | `profil` | Identité, description, CV par défaut (signature des mails) |
| Candidature spontanée | `candidature` | Cœur de l'app : contacts et CV, rédaction, relecture, envoi |
| Relance candidature | `relance` | Relance des candidatures sans réponse (15 / 30 / 60 jours) |
| Outils | `outils` | Recherche OSINT, coach entretien, lettre de motivation |
| Base de données | `database` | Contacts accumulés au fil des imports, export CSV |
| Recharger mon compte | `billing` | Lien vers la facturation Anthropic |
| Déconnexion session | `logout` | Déconnexion simple ou réinitialisation totale |

**Verrouillage** : « Candidature spontanée » et « Relance candidature » restent inaccessibles tant que « Configuration » et « Profil » ne sont pas complètes. Un message explicatif s'affiche au survol.

---

## 4. Fonctions métier

### Rédaction et envoi

| Fonction | Description |
|---|---|
| `generer_mail()` | Génère un brouillon personnalisé via Claude (anti-tirets, anti-flatterie, longueur contrôlée, signature du profil). Retourne `(objet, corps, usage)`. |
| `generer_relance()` | Rédige une relance courte (60 à 95 mots) pour une candidature sans réponse. |
| `generer_lettre_motivation()` | Produit une lettre de motivation complète. |
| `generer_fiche_entretien()` | Crée une fiche de préparation d'entretien (pitch, questions probables, questions à poser). |
| `send_mail()` | Envoie un mail via l'API Gmail (OAuth uniquement) ; lève `ValueError` si Gmail n'est pas connecté. |
| `envoyer_gmail_api()` | Construit le message MIME (pièce jointe comprise) et l'envoie avec `googleapiclient`. |
| `score_brouillon()` | Évalue localement la qualité d'un brouillon : score 0 à 100 et liste de conseils. |
| `_sans_tirets()` | Retire les tirets de ponctuation, conformément à la charte de rédaction. |
| `valider_cle_anthropic()` | Vérifie une clé API par un appel minimal (1 token). |
| `persister_cout()` | Cumule le coût réel des appels dans `config.json`. |

### Contacts et historique

| Fonction | Description |
|---|---|
| `analyser_csv()` | Lit un CSV de contacts (séparateur `,`, `;` ou tabulation), écarte doublons et emails invalides. |
| `deja_envoyes()` | Ensemble des emails déjà contactés (évite les doublons d'envoi). |
| `noter_envoi()` | Enregistre un envoi dans l'historique. |
| `historique_envois()` | Lit l'historique complet, du plus récent au plus ancien. |
| `upsert_contacts_base()` / `charger_contacts_base()` | Alimentent et lisent la base de contacts locale. |

### Profil

| Fonction | Description |
|---|---|
| `charger_profil_details()` / `sauver_profil_details()` | Lecture et écriture du profil structuré. |
| `profil_texte_depuis_details()` | Compose le texte de profil transmis à l'agent. |
| `profil_complet()` | Vérifie que tous les champs du profil et le CV sont présents. |

### Réinitialisation

| Fonction | Description |
|---|---|
| `reinitialiser_tout()` | Déconnecte Gmail et efface la clé API (garde l'historique et les identifiants Google). |
| `reset_usine()` | Révoque le jeton Google puis supprime les 11 fichiers de données : retour à l'état vierge. |

---

## 5. Connexion Gmail (OAuth)

Candidia se connecte à Gmail exclusivement via **Google OAuth 2.0**. L'utilisateur autorise l'accès directement chez Google ; l'application ne reçoit jamais son mot de passe et stocke un jeton d'accès localement pour les connexions suivantes. L'adresse de retour est `http://localhost:8501` (constante `OAUTH_REDIRECT`).

### Permissions demandées (scopes)

| Scope | Usage |
|---|---|
| `gmail.send` | Envoyer les candidatures depuis la boîte |
| `gmail.readonly` | Lire les en-têtes pour détecter les réponses (scan) |
| `userinfo.email` | Identifier l'adresse du compte connecté |
| `openid` | Authentification standard OpenID |

### Fonctions clés
- `gmail_auth_url()` : génère l'URL d'autorisation Google.
- `gmail_exchange_code()` : échange le code reçu contre un jeton.
- `gmail_get_user_email()` : récupère l'adresse du compte connecté.
- `scanner_reponses_gmail()` : analyse la boîte, détecte les réponses externes et met à jour les statuts.
- `revoquer_token_google()` : révoque l'accès lors de la réinitialisation.

Le scan exclut les messages envoyés par l'utilisateur lui-même et ne marque « Répondu » que les fils contenant une réponse d'un expéditeur externe. Les statuts « Entretien » et « Refus » saisis à la main ne sont jamais écrasés.

---

## 6. Recherche de contacts (OSINT)

La rubrique Outils intègre un module de recherche d'emails professionnels publics, avec deux sources au choix.

| Source | Principe | Fiabilité | Coût |
|---|---|---|---|
| Hunter.io (`osint_hunter()`) | API officielle de recherche par domaine | Emails vérifiés + score de confiance | Crédits Hunter (offre gratuite) |
| Recherche web (`osint_claude_web()`) | Claude cherche sur des pages publiques réelles (outil `web_search`) | Pistes « à vérifier » | Tokens Anthropic |

Filtres combinables : entreprise ou domaine, région, secteur ou poste (`_hunter_departement()` traduit le poste en département Hunter).

**Garde-fou anti-invention** : un modèle d'IA seul peut inventer des adresses plausibles mais fausses. Le mode « recherche web » impose donc des règles strictes : seuls les emails réellement trouvés sur des pages publiques sont retenus, les formats devinés sont écartés, chaque adresse est validée et dédoublonnée, et tous les résultats sont marqués « à vérifier ». Les résultats s'exportent en CSV (`osint_vers_csv()`), directement réutilisable dans la rubrique Candidature spontanée.

---

## 7. Stockage des données

Toutes les données sont stockées **localement**, dans le dossier de l'application (constante `DIR`). Aucune n'est envoyée ailleurs qu'aux API Anthropic (texte à rédiger) et Gmail (envoi et scan).

| Fichier | Contenu |
|---|---|
| `config.json` | Connexion Gmail (jeton), clé API Anthropic, préférences, coût cumulé |
| `profil.txt` | Profil texte transmis à l'agent |
| `profil_details.json` | Profil structuré (prénom, nom, téléphone, email, mobilité, LinkedIn, description) |
| `cv_profil.bin` | CV par défaut |
| `photo_utilisateur.bin`, `photo_utilisateur.json` | Photo de profil et son type |
| `envoyes.csv` | Historique de tous les mails envoyés |
| `statuts.json` | Statuts des candidatures (En attente, Répondu, Entretien, Refus) |
| `contacts_base.csv` | Base de données de contacts |
| `entretiens.csv` | Entretiens décrochés |
| `relances.csv` | Historique des relances |

Tous ces fichiers sont exclus du dépôt par le `.gitignore`.

---

## 8. Interface et thème

L'interface utilise un thème sombre défini par la fonction `design_css()` (variables CSS injectées) et par `.streamlit/config.toml`. De nombreux composants sont dessinés en HTML/CSS : barre latérale, indicateurs d'état, badges de statut, cartes de statistiques, graphique d'activité, pipeline. Les icônes sont des SVG dessinés sur mesure (dictionnaire `ICONES`) et des icônes Material.

| Élément | Couleur |
|---|---|
| Fond | `#030609` |
| Accent principal | `#4A8FFF` |
| Accent secondaire | `#00CFFF` |
| Validé (vert) | `#1FD47A` |
| Erreur (rouge) | `#F25757` |

Les indicateurs « Statut » en bas de la barre latérale passent au vert quand l'élément est valide (Gmail connecté, clé Anthropic validée, profil complet). Les animations respectent le réglage système « réduire les animations » et le mode contraste élevé.

---

## 9. Règles techniques importantes

1. **Toujours appliquer le filtre anti-tirets** : `_sans_tirets()` doit traiter toute sortie de génération de mail.
2. **Envoi via Gmail OAuth uniquement** : `send_mail()` route exclusivement vers `envoyer_gmail_api()`. Le code SMTP (`envoyer_smtp()`, `valider_smtp()`) est présent mais n'est plus appelé par l'interface.
3. **Garder le port 8501** : il doit correspondre à l'URI de redirection déclarée dans la console Google.
4. **Ne jamais committer de données personnelles** : tout nouveau fichier de données doit être ajouté au `.gitignore` et à la liste de `reset_usine()`.
5. **Rien ne part sans relecture** : le parcours impose génération, relecture puis envoi ; toute nouvelle fonctionnalité d'envoi doit conserver cette étape.
