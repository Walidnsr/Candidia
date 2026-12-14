<p align="center">
  <img src="docs/banner.png" alt="Candidia : candidatures spontanées personnalisées par IA" width="100%">
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="https://streamlit.io/"><img src="https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit"></a>
  <a href="https://www.anthropic.com/api"><img src="https://img.shields.io/badge/IA-Claude%20(Anthropic)-D97757?logo=anthropic&logoColor=white" alt="Claude API"></a>
  <a href="https://developers.google.com/gmail/api"><img src="https://img.shields.io/badge/Envoi-Gmail%20API-EA4335?logo=gmail&logoColor=white" alt="Gmail API"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Licence-MIT-22C55E" alt="Licence MIT"></a>
  <img src="https://img.shields.io/badge/donn%C3%A9es-100%25%20locales-0EA5E9" alt="100 % local">
</p>

<p align="center">
  <b>Candidia</b> transforme une simple liste de contacts en <b>candidatures spontanées vraiment personnalisées</b> :<br>
  l'IA rédige un mail unique pour chaque recruteur à partir de <i>ton</i> profil, tu relis, puis l'app l'envoie depuis <i>ton</i> Gmail avec ton CV en pièce jointe.
</p>

<p align="center">
  <a href="#-installation">Installation</a> ·
  <a href="#-fonctionnalités">Fonctionnalités</a> ·
  <a href="#-captures-décran">Captures</a> ·
  <a href="#-configuration">Configuration</a> ·
  <a href="#-confidentialité-et-sécurité">Confidentialité</a> ·
  <a href="#-faq--dépannage">FAQ</a> ·
  <a href="docs/DOCUMENTATION_TECHNIQUE.md">Doc technique</a>
</p>

<p align="center">
  <img src="docs/demo.gif" alt="Démo : import des contacts, rédaction par l'IA, aperçu, tableau de bord" width="900">
</p>

> [!NOTE]
> Les captures et la démo utilisent un profil et des entreprises **fictifs** (Camille Durand, Nordlys Data…).

---

## Pourquoi Candidia ?

Répondre aux offres, c'est se battre avec des centaines d'autres candidats. Le **démarchage direct** (écrire aux RH, managers ou CTO d'entreprises ciblées) fonctionne beaucoup mieux, à condition que chaque mail soit **personnel**. Le faire à la main prend des heures ; les modèles génériques finissent à la corbeille.

Candidia automatise la partie pénible sans sacrifier la qualité :

- **un mail unique par contact** : l'agent choisit dans ton profil les 2 ou 3 éléments les plus pertinents pour *ce* destinataire et adapte son vocabulaire (un RH ne lit pas comme un CTO) ;
- **tu gardes le contrôle** : rien ne part sans ta relecture, chaque brouillon est modifiable et reçoit une note de qualité ;
- **suivi complet** : réponses détectées automatiquement dans Gmail, pipeline, relances, entretiens décrochés.

---

## ✨ Fonctionnalités

### Candidature spontanée, le cœur de l'app
| Étape | Ce qui se passe |
|---|---|
| **1 · Contacts et CV** | Import d'un CSV (séparateur `,` `;` ou tabulation détecté automatiquement), nettoyage des doublons et des emails invalides, CV du profil joint par défaut. |
| **2 · Rédaction** | Claude rédige un brouillon par contact. Réglages : **ton** (professionnel sobre, chaleureux, direct), **longueur** (court ou standard), consigne de style libre. |
| **3 · Relecture** | Édition de l'objet et du corps, **aperçu réaliste** tel que le recruteur le verra, **score qualité** local (gratuit, sans IA) avec conseils, régénération guidée (« plus court », « accroche moins formelle »…). |
| **4 · Envoi** | Envoi via l'API Gmail avec le CV en pièce jointe, pause réglable entre deux envois, **mail de test** dans ta propre boîte avant l'envoi groupé. Les contacts déjà sollicités ne sont jamais recontactés. |

### Règles de rédaction intégrées
- Pas de « Je me permets de vous contacter », pas de superlatifs creux, pas de paraphrase du CV.
- Le mail ne commence **jamais** par complimenter l'entreprise : il part de qui tu es et de ce que tu vises.
- Objet court (≤ 60 caractères) et spécifique ; colonne `note` du CSV utilisée comme angle d'accroche.
- Filet de sécurité « anti-tirets » pour éviter le style typique des textes générés par IA.

### Suivi et productivité
- **Tableau de bord** : mails envoyés, entreprises touchées, taux de réponse, entretiens, graphique d'activité par semaine.
- **Scan Gmail** : détection automatique des réponses (lecture des en-têtes uniquement) et mise à jour du pipeline.
- **Pipeline** : statuts *En attente*, *Répondu*, *Entretien*, *Refus*, avec recherche et tri.
- **Objectif hebdomadaire** avec barre de progression.
- **Relances** : sélection des candidatures restées sans réponse (15, 30 ou 60 jours et plus) et relances courtes rédigées par l'IA.
- **Historique** complet, exportable en CSV, et **base de contacts** locale alimentée par tes imports.

### Boîte à outils
- **Recherche de contacts (OSINT)** : via [Hunter.io](https://hunter.io) (emails vérifiés, clé gratuite) ou via la recherche web de Claude, export CSV direct.
- **Coach entretien** : pitch de 30 secondes, questions probables avec l'angle de réponse tiré de ton profil, questions à poser, fiche téléchargeable.
- **Lettre de motivation** complète pour une entreprise et un poste donnés, modifiable puis téléchargeable.

### Pratique
- Suivi du **coût réel** de l'API Anthropic (tokens et dollars) et lien direct pour recharger ton compte.
- Choix du modèle : **Claude Sonnet 4.6** (par défaut), **Haiku 4.5** (le moins cher) ou **Opus 4.6**.
- Interface sombre soignée, navigation au clavier, respect du réglage système « réduire les animations ».
- **Déconnexion** simple ou **réinitialisation complète** qui efface toutes les données locales.

---

## 📸 Captures d'écran

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/dashboard.png" alt="Tableau de bord"><p align="center"><b>Tableau de bord</b> : statistiques, objectif, activité</p></td>
    <td width="50%"><img src="docs/screenshots/redaction.png" alt="Rédaction des brouillons"><p align="center"><b>Rédaction</b> : un brouillon par contact, noté et modifiable</p></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/apercu.png" alt="Aperçu du mail"><p align="center"><b>Aperçu</b> : le mail tel que le recruteur le verra</p></td>
    <td><img src="docs/screenshots/contacts.png" alt="Import des contacts"><p align="center"><b>Contacts et CV</b> : import CSV et CV de campagne</p></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/configuration.png" alt="Configuration"><p align="center"><b>Configuration</b> : Gmail, clé API, modèle, cadence</p></td>
    <td><img src="docs/screenshots/profil.png" alt="Profil candidat"><p align="center"><b>Profil</b> : la source de vérité de l'agent</p></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/outils.png" alt="Outils"><p align="center"><b>Outils</b> : OSINT, coach entretien, lettre de motivation</p></td>
    <td><img src="docs/screenshots/base-de-donnees.png" alt="Base de données"><p align="center"><b>Base de données</b> : contacts accumulés, exportables</p></td>
  </tr>
</table>

---

## 🚀 Installation

### Prérequis
- **Python 3.10 ou plus** ([python.org](https://www.python.org/downloads/), coche *Add Python to PATH* sous Windows)
- Un **compte Gmail**
- Une **clé API Anthropic** ([console.anthropic.com](https://console.anthropic.com/), facturation à l'usage)

### 1. Récupérer le projet
```bash
git clone https://github.com/Walidnsr/Candidia.git
cd Candidia
```
*(ou bouton **Code → Download ZIP** sur GitHub, puis décompresse)*

### 2. Installer les dépendances
```bash
python -m pip install -r requirements.txt
```

### 3. Lancer l'application

**Windows** : double-clic sur `Lancer_Candidia.bat`.
Pour avoir une icône sur le Bureau, lance une fois `Installer_le_raccourci.bat`.

**macOS / Linux** :
```bash
chmod +x lancer.sh && ./lancer.sh
```

**Ou partout** :
```bash
python -m streamlit run app.py
```

L'application s'ouvre dans ton navigateur sur **http://localhost:8501**. Laisse la fenêtre du terminal ouverte pendant l'utilisation.

> [!IMPORTANT]
> Garde le port **8501** : c'est l'adresse de retour déclarée chez Google pour la connexion Gmail.

---

## 🔑 Configuration

Au premier lancement, ouvre la rubrique **Configuration**. Tout est guidé dans l'app ; voici le résumé.

### Clé API Anthropic
1. Crée un compte sur [console.anthropic.com](https://console.anthropic.com/) et ajoute quelques crédits.
2. Génère une clé dans **API Keys**, colle-la dans Candidia et clique sur **Valider**.

### Connexion Gmail (OAuth Google, une seule fois, environ 5 minutes)
Candidia utilise la connexion officielle de Google : l'app ne voit **jamais** ton mot de passe et tu peux révoquer l'accès à tout moment.

1. Va sur [console.cloud.google.com](https://console.cloud.google.com/) et crée un projet (par exemple « Candidia »).
2. **API et services → Bibliothèque** : cherche **Gmail API** et clique sur **Activer**.
3. **API et services → Écran de consentement OAuth** : type **Externe**, nom de l'app, ton email, puis ajoute-toi dans **Utilisateurs de test**.
4. **API et services → Identifiants → Créer des identifiants → ID client OAuth**, type **Application Web**.
5. Dans **URI de redirection autorisés**, ajoute exactement : `http://localhost:8501`
6. Copie le **Client ID** et le **Client Secret** dans Candidia, puis clique sur **Se connecter avec Google**.

Autorisations demandées : `gmail.send` (envoyer tes candidatures) et `gmail.readonly` (détecter les réponses pour le tableau de bord).

### Profil
Dans **Profil**, remplis ton identité, ta mobilité, ton LinkedIn, une description concrète (formation, compétences, **réalisations chiffrées**, ce que tu recherches) et dépose ton CV. Plus la description est précise, meilleurs sont les mails.

Les rubriques **Candidature spontanée** et **Relance** se débloquent dès que la configuration et le profil sont complets.

---

## 📇 Format du fichier de contacts

Un CSV avec ces colonnes (voir [`contacts_exemple.csv`](contacts_exemple.csv)) :

| Colonne | Obligatoire | Rôle |
|---|---|---|
| `email` | ✅ | Adresse du destinataire |
| `entreprise` | conseillé | Personnalise l'accroche et l'objet |
| `prenom`, `nom` | conseillé | Formule d'appel personnalisée |
| `poste` | conseillé | Adapte le vocabulaire (RH, CTO, manager…) |
| `note` | optionnel | Angle d'accroche prioritaire (« forte activité data », « recommandé par un ami »…) |

```csv
prenom,nom,email,entreprise,poste,note
Marie,Dupont,marie.dupont@exemple.com,Exemple SA,Responsable RH,Forte activité data en ce moment
,,recrutement@exemple.org,Exemple Org,,Pôle innovation qui m'intéresse
```

Les exports Excel français (séparateur `;`) sont acceptés tels quels.

---

## 🔒 Confidentialité et sécurité

- **Tout tourne en local** sur ta machine. Seuls deux services externes sont contactés : l'API Anthropic (pour rédiger le texte) et l'API Gmail (pour envoyer et détecter les réponses).
- Tes identifiants, ton profil, ton CV, tes contacts et ton historique sont stockés dans le dossier de l'application :

  | Fichier | Contenu |
  |---|---|
  | `config.json` | Clé API, jeton Gmail, préférences |
  | `profil.txt`, `profil_details.json`, `cv_profil.bin` | Ton profil et ton CV |
  | `envoyes.csv`, `statuts.json`, `relances.csv`, `entretiens.csv` | Historique et suivi |
  | `contacts_base.csv` | Base de contacts |

- Tous ces fichiers sont listés dans le [`.gitignore`](.gitignore) : ils ne peuvent pas être publiés par erreur si tu forkes le projet.
- La **réinitialisation complète** (rubrique Déconnexion) révoque le jeton Google et supprime tous ces fichiers.

> [!WARNING]
> Ne partage jamais ton `config.json` : il contient ta clé API Anthropic et ton jeton Gmail.

---

## 💶 Coûts

| Service | Prix |
|---|---|
| Candidia | **Gratuit** et open source |
| API Gmail | Gratuite |
| API Anthropic | À l'usage, selon le modèle choisi (moins d'un centime par mail avec Sonnet, encore moins avec Haiku). Le coût réel s'affiche dans l'app. |
| Hunter.io (optionnel) | Offre gratuite disponible |

---

## 🗂 Structure du projet

```
Candidia/
├── app.py                     # Application Streamlit (logique + interface)
├── requirements.txt           # Dépendances Python
├── contacts_exemple.csv       # Exemple de fichier de contacts
├── .streamlit/config.toml     # Thème sombre
├── Lancer_Candidia.bat        # Lanceur Windows
├── Installer_le_raccourci.bat # Crée l'icône sur le Bureau (Windows)
├── Creer_raccourci.ps1        # Script utilisé par le .bat ci-dessus
├── lancer.sh                  # Lanceur macOS / Linux
├── Candidia.ico, Candidia_logo.png
└── docs/
    ├── DOCUMENTATION_TECHNIQUE.md # Fonctionnement interne détaillé
    └── banner.png, demo.gif, screenshots/
```

**Stack** : Python · Streamlit · SDK `anthropic` · `google-api-python-client` + `google-auth-oauthlib`.

Pour comprendre le code avant de le modifier (rubriques, fonctions métier, OAuth, stockage, règles à respecter), lis la **[documentation technique](docs/DOCUMENTATION_TECHNIQUE.md)**.

---

## ❓ FAQ / Dépannage

<details>
<summary><b>Google affiche « Accès bloqué » ou « Cette application n'a pas été validée »</b></summary>

Ton projet Google est en mode test : ajoute ton adresse Gmail dans **Écran de consentement OAuth → Utilisateurs de test**. Sur l'écran d'avertissement « Google n'a pas validé cette application », clique sur **Continuer** : c'est normal, l'application est la tienne.
</details>

<details>
<summary><b>Erreur <code>redirect_uri_mismatch</code></b></summary>

L'URI de redirection doit être **exactement** `http://localhost:8501` (sans `/` final) et l'app doit tourner sur le port 8501.
</details>

<details>
<summary><b>« Clé invalide » alors que je viens de la créer</b></summary>

Vérifie qu'il reste des crédits sur ton compte Anthropic (rubrique **Recharger mon compte** dans l'app) et que la clé a été copiée en entier.
</details>

<details>
<summary><b><code>localhost:8501</code> refuse la connexion</b></summary>

Le serveur s'arrête quand on ferme la fenêtre du terminal. Relance `Lancer_Candidia.bat` (ou `./lancer.sh`).
</details>

<details>
<summary><b>Le scan des réponses ne fonctionne pas</b></summary>

Si tu t'es connecté avec une ancienne version, clique sur **Réautoriser Gmail pour le scan** dans Configuration pour accorder la lecture.
</details>

---

## ⚖️ Usage responsable

Candidia est conçu pour des candidatures **ciblées et personnalisées**, pas pour du spam de masse. Écris à des professionnels dont le poste a un lien avec ta candidature, garde un rythme raisonnable (la pause entre envois est là pour ça) et respecte les demandes de ne plus être contacté. Tu restes responsable des mails envoyés depuis ton compte.

---

## 🤝 Contribuer

Les contributions sont les bienvenues (commence par la [documentation technique](docs/DOCUMENTATION_TECHNIQUE.md)) :

1. Forke le dépôt et crée une branche (`git checkout -b ma-fonctionnalite`)
2. Commite tes changements (`git commit -m "Ajoute ma fonctionnalité"`)
3. Pousse la branche et ouvre une **Pull Request**

Bugs et idées : ouvre une [issue](https://github.com/Walidnsr/Candidia/issues).

---

## 📄 Licence

Distribué sous licence **MIT**. Voir [`LICENSE`](LICENSE).

## 👤 Auteur

**Walid Nassir Elhak**
[LinkedIn](https://www.linkedin.com/in/walid-nassir-elhak-0a4870224/) · [GitHub @Walidnsr](https://github.com/Walidnsr)

<p align="center"><sub>Si Candidia t'aide à décrocher un entretien, laisse une ⭐ au dépôt !</sub></p>
