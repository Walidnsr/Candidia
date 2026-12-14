<a id="readme-top"></a>

<div align="center">

<img src="docs/assets/hero.png" alt="Candidia : tes candidatures spontanées, rédigées une à une par Claude et envoyées depuis ton Gmail" width="100%">

<br><br>

<a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+"></a>
<a href="https://streamlit.io/"><img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"></a>
<a href="https://www.anthropic.com/api"><img src="https://img.shields.io/badge/Claude-Anthropic-D97757?style=for-the-badge&logo=claude&logoColor=white" alt="Claude par Anthropic"></a>
<a href="https://developers.google.com/gmail/api"><img src="https://img.shields.io/badge/Gmail-API-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Gmail API"></a>
<br>
<a href="LICENSE"><img src="https://img.shields.io/badge/Licence-MIT-1FD47A?style=for-the-badge" alt="Licence MIT"></a>
<img src="https://img.shields.io/badge/Donn%C3%A9es-100%25%20locales-00CFFF?style=for-the-badge" alt="Données 100 % locales">
<a href="https://github.com/Walidnsr/Candidia/commits/main"><img src="https://img.shields.io/github/last-commit/Walidnsr/Candidia?style=for-the-badge&color=4A8FFF&label=Mise%20%C3%A0%20jour" alt="Dernière mise à jour"></a>

<h3>Décroche des entretiens par le démarchage direct, sans y passer tes soirées.</h3>

<p>
  <a href="#comment-ça-marche"><b>Comment ça marche</b></a> ·
  <a href="#fonctionnalités"><b>Fonctionnalités</b></a> ·
  <a href="#aperçu"><b>Aperçu</b></a> ·
  <a href="#démarrage-rapide"><b>Démarrage rapide</b></a> ·
  <a href="#configuration"><b>Configuration</b></a> ·
  <a href="#confidentialité-et-sécurité"><b>Confidentialité</b></a> ·
  <a href="docs/DOCUMENTATION_TECHNIQUE.md"><b>Doc technique</b></a>
</p>

</div>

<br>

## Pourquoi Candidia

Répondre aux offres, c'est se battre avec des centaines de candidats. Écrire directement aux RH, managers et CTO des entreprises qui t'intéressent fonctionne bien mieux, **à condition que chaque mail soit vraiment personnel**. À la main, ça prend des heures. Avec un modèle copié-collé, ça finit à la corbeille.

Candidia fait le travail fastidieux et te laisse le dernier mot :

<table>
  <tr>
    <td align="center" width="33%"><h3>1 mail unique</h3>par recruteur, écrit à partir de <b>ton</b> profil et de <b>son</b> poste</td>
    <td align="center" width="33%"><h3>0 envoi automatique</h3>rien ne part sans ta relecture : tu valides chaque brouillon</td>
    <td align="center" width="33%"><h3>100 % local</h3>ton profil, ton CV et tes contacts restent sur ta machine</td>
  </tr>
</table>

<br>

## Comment ça marche

<img src="docs/assets/how-it-works.png" alt="1. Profil et contacts, 2. Claude rédige, 3. Tu relis, 4. Gmail envoie. Ensuite Candidia suit les réponses, le pipeline, les relances et les entretiens." width="100%">

<br>

## Fonctionnalités

<img src="docs/assets/features.png" alt="Rédaction sur mesure, qualité contrôlée, envoi depuis ton Gmail, suivi automatique, recherche de contacts, prépa entretien" width="100%">

<details>
<summary><b>Voir le détail de toutes les fonctionnalités</b></summary>

<br>

**Candidature spontanée**
- Import d'un CSV de contacts : séparateur `,` `;` ou tabulation détecté automatiquement, doublons et emails invalides écartés.
- Un brouillon par contact, avec réglage du **ton** (professionnel sobre, chaleureux, direct) et de la **longueur** (court ou standard), plus une consigne de style libre.
- Édition de l'objet et du corps, **aperçu** tel que le recruteur le verra, **score qualité** calculé localement (gratuit) avec des conseils, régénération guidée (« plus court », « accroche moins formelle »…).
- **Mail de test** envoyé dans ta propre boîte avant l'envoi groupé, puis envoi avec ton CV en pièce jointe et une pause réglable entre deux mails.
- Les contacts déjà sollicités ne sont jamais recontactés.

**Règles de rédaction intégrées**
- Pas de « Je me permets de vous contacter », pas de superlatifs creux, pas de paraphrase du CV.
- Le mail ne commence jamais par complimenter l'entreprise : il part de qui tu es et de ce que tu vises.
- Objet court (60 caractères maximum) et spécifique ; la colonne `note` du CSV sert d'angle d'accroche.
- Filtre anti-tirets pour éviter le style typique des textes générés par IA.

**Suivi**
- Tableau de bord : mails envoyés, entreprises touchées, taux de réponse, entretiens, activité par semaine, objectif hebdomadaire.
- Scan Gmail : les réponses sont détectées automatiquement (lecture des en-têtes uniquement).
- Pipeline : *En attente*, *Répondu*, *Entretien*, *Refus*, avec recherche et tri.
- Relances des candidatures restées sans réponse (15, 30 ou 60 jours et plus), rédigées courtes par l'IA.
- Historique exportable en CSV et base de contacts locale alimentée par tes imports.

**Outils**
- Recherche de contacts : [Hunter.io](https://hunter.io) (emails vérifiés) ou recherche web de Claude, avec export CSV direct.
- Coach entretien : pitch de 30 secondes, questions probables avec l'angle de réponse tiré de ton profil, questions à poser.
- Lettre de motivation complète pour une entreprise et un poste donnés.

**Pratique**
- Choix du modèle : **Claude Sonnet 4.6** (par défaut), **Haiku 4.5** (le moins cher) ou **Opus 4.6**.
- Suivi du coût réel de l'API Anthropic et lien direct pour recharger ton compte.
- Navigation au clavier, mode contraste élevé et réglage « réduire les animations » respectés.
- Déconnexion simple ou réinitialisation complète qui efface toutes les données locales.

</details>

<br>

## Aperçu

<div align="center">
  <img src="docs/screenshots/dashboard.png" alt="Tableau de bord de Candidia" width="100%">
  <p><b>Tableau de bord</b> : taux de réponse, entretiens, objectif de la semaine et activité, mis à jour par le scan de ta boîte Gmail.</p>
</div>

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/screenshots/redaction.png" alt="Rédaction des brouillons">
      <p align="center"><b>Rédaction</b><br><sub>Un brouillon par contact, noté et modifiable</sub></p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/screenshots/apercu.png" alt="Aperçu du mail">
      <p align="center"><b>Aperçu</b><br><sub>Le mail exactement comme le recruteur le recevra</sub></p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <img src="docs/screenshots/contacts.png" alt="Import des contacts et du CV">
      <p align="center"><b>Contacts et CV</b><br><sub>Import CSV nettoyé automatiquement, CV de campagne</sub></p>
    </td>
    <td valign="top">
      <img src="docs/screenshots/relance.png" alt="Relances">
      <p align="center"><b>Relances</b><br><sub>Les candidatures sans réponse, triées par ancienneté</sub></p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <img src="docs/screenshots/outils.png" alt="Outils">
      <p align="center"><b>Outils</b><br><sub>Recherche de contacts, coach entretien, lettre de motivation</sub></p>
    </td>
    <td valign="top">
      <img src="docs/screenshots/profil.png" alt="Profil candidat">
      <p align="center"><b>Profil</b><br><sub>La source de vérité de l'IA, avec ton CV par défaut</sub></p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <img src="docs/screenshots/configuration.png" alt="Configuration">
      <p align="center"><b>Configuration</b><br><sub>Gmail, clé API, modèle Claude et cadence d'envoi</sub></p>
    </td>
    <td valign="top">
      <img src="docs/screenshots/base-de-donnees.png" alt="Base de données">
      <p align="center"><b>Base de données</b><br><sub>Tous tes contacts, recherchables et exportables</sub></p>
    </td>
  </tr>
</table>

> [!NOTE]
> Toutes les captures utilisent un profil et des entreprises **fictifs** (Camille Durand, Zéphyr Aéro…).

<p align="right"><a href="#readme-top">↑ Retour en haut</a></p>

## Démarrage rapide

**Prérequis** : [Python 3.10+](https://www.python.org/downloads/) (sous Windows, coche *Add Python to PATH*), un compte Gmail et une [clé API Anthropic](https://console.anthropic.com/).

**1. Récupère le projet**

```bash
git clone https://github.com/Walidnsr/Candidia.git
cd Candidia
```

<sub>Sans git : bouton <b>Code → Download ZIP</b> en haut de cette page, puis décompresse l'archive.</sub>

**2. Installe les dépendances**

```bash
python -m pip install -r requirements.txt
```

**3. Lance l'application**

| Système | Commande |
|---|---|
| Windows | Double-clic sur `Lancer_Candidia.bat` (et une fois sur `Installer_le_raccourci.bat` pour avoir l'icône sur le Bureau) |
| macOS / Linux | `chmod +x lancer.sh && ./lancer.sh` |
| Partout | `python -m streamlit run app.py` |

Candidia s'ouvre dans ton navigateur sur **http://localhost:8501**. Laisse la fenêtre du terminal ouverte pendant que tu l'utilises.

> [!IMPORTANT]
> Garde le port **8501** : c'est l'adresse de retour déclarée chez Google pour la connexion Gmail.

## Configuration

Au premier lancement, ouvre la rubrique **Configuration**. Tout est expliqué dans l'app ; voici l'essentiel.

**Clé API Anthropic**
1. Crée un compte sur [console.anthropic.com](https://console.anthropic.com/) et ajoute quelques crédits.
2. Génère une clé dans **API Keys**, colle-la dans Candidia et clique sur **Valider**.

<details>
<summary><b>Connexion Gmail : créer ton Client ID Google (une seule fois, environ 5 minutes)</b></summary>

<br>

Candidia utilise la connexion officielle de Google : l'app ne voit **jamais** ton mot de passe et tu peux révoquer l'accès à tout moment depuis ton compte Google.

1. Va sur [console.cloud.google.com](https://console.cloud.google.com/) et crée un projet (par exemple « Candidia »).
2. **API et services → Bibliothèque** : cherche **Gmail API** et clique sur **Activer**.
3. **API et services → Écran de consentement OAuth** : type **Externe**, nom de l'app, ton email, puis ajoute-toi dans **Utilisateurs de test**.
4. **API et services → Identifiants → Créer des identifiants → ID client OAuth**, type **Application Web**.
5. Dans **URI de redirection autorisés**, ajoute exactement `http://localhost:8501`.
6. Copie le **Client ID** et le **Client Secret** dans Candidia, puis clique sur **Se connecter avec Google**.

Autorisations demandées : `gmail.send` pour envoyer tes candidatures et `gmail.readonly` pour détecter les réponses dans le tableau de bord.

</details>

**Profil**
Renseigne ton identité, ta mobilité, ton LinkedIn et une description concrète : formation, compétences, **réalisations chiffrées**, ce que tu recherches. Dépose ton CV. Plus la description est précise, meilleurs sont les mails.

Les rubriques **Candidature spontanée** et **Relance** se débloquent dès que la configuration et le profil sont complets.

### Fichier de contacts

Un CSV avec les colonnes suivantes (exemple prêt à l'emploi : [`contacts_exemple.csv`](contacts_exemple.csv)). Les exports Excel français, séparés par `;`, sont acceptés tels quels.

| Colonne | | Rôle |
|---|:---:|---|
| `email` | requis | Adresse du destinataire |
| `entreprise` | conseillé | Personnalise l'accroche et l'objet |
| `prenom`, `nom` | conseillé | Formule d'appel personnalisée |
| `poste` | conseillé | Adapte le vocabulaire (RH, CTO, manager…) |
| `note` | optionnel | Angle d'accroche prioritaire, par exemple « forte activité data » |

```csv
prenom,nom,email,entreprise,poste,note
Marie,Dupont,marie.dupont@exemple.com,Exemple SA,Responsable RH,Forte activité data en ce moment
,,recrutement@exemple.org,Exemple Org,,Pôle innovation qui m'intéresse
```

<p align="right"><a href="#readme-top">↑ Retour en haut</a></p>

## Confidentialité et sécurité

<img src="docs/assets/architecture.png" alt="Candidia tourne sur ton ordinateur : seuls le texte à rédiger part vers l'API Anthropic et les mails vers l'API Gmail" width="100%">

- **Tout tourne sur ta machine.** Seuls deux services externes sont contactés : l'API Anthropic pour rédiger le texte, et l'API Gmail pour envoyer et détecter les réponses.
- **Ton mot de passe Gmail n'est jamais demandé** : la connexion passe par OAuth, révocable à tout moment.
- **Tes données ne peuvent pas être publiées par erreur** : tous les fichiers personnels sont exclus par le [`.gitignore`](.gitignore).
- **Tu peux tout effacer** : la réinitialisation complète (rubrique Déconnexion) révoque le jeton Google et supprime toutes les données locales.

<details>
<summary><b>Quels fichiers Candidia crée-t-il ?</b></summary>

<br>

| Fichier | Contenu |
|---|---|
| `config.json` | Clé API, jeton Gmail, préférences |
| `profil.txt`, `profil_details.json`, `cv_profil.bin` | Ton profil et ton CV |
| `envoyes.csv`, `statuts.json`, `relances.csv`, `entretiens.csv` | Historique et suivi |
| `contacts_base.csv` | Base de contacts |

</details>

> [!WARNING]
> Ne partage jamais ton `config.json` : il contient ta clé API Anthropic et ton jeton Gmail.

## Coûts

| Service | Prix |
|---|---|
| **Candidia** | Gratuit et open source |
| **API Gmail** | Gratuite |
| **API Anthropic** | À l'usage : moins d'un centime par mail avec Sonnet, encore moins avec Haiku. Le coût réel s'affiche dans l'app. |
| **Hunter.io** *(optionnel)* | Offre gratuite disponible |

## Feuille de route

- [x] Rédaction personnalisée avec Claude, ton et longueur réglables
- [x] Envoi Gmail OAuth avec CV en pièce jointe et mail de test
- [x] Scan des réponses, pipeline, relances et tableau de bord
- [x] Recherche de contacts, coach entretien et lettre de motivation
- [ ] Autres fournisseurs d'IA : OpenAI, Google Gemini, Mistral, Ollama en local

Une idée ? [Ouvre une issue](https://github.com/Walidnsr/Candidia/issues).

## FAQ

<details>
<summary><b>Google affiche « Accès bloqué » ou « Google n'a pas validé cette application »</b></summary>
<br>
Ton projet Google est en mode test : ajoute ton adresse Gmail dans <b>Écran de consentement OAuth → Utilisateurs de test</b>. Sur l'écran d'avertissement, clique sur <b>Continuer</b> : c'est normal, l'application est la tienne.
</details>

<details>
<summary><b>Erreur <code>redirect_uri_mismatch</code></b></summary>
<br>
L'URI de redirection doit être <b>exactement</b> <code>http://localhost:8501</code> (sans <code>/</code> final) et l'app doit tourner sur le port 8501.
</details>

<details>
<summary><b>« Clé invalide » alors que je viens de la créer</b></summary>
<br>
Vérifie qu'il reste des crédits sur ton compte Anthropic (rubrique <b>Recharger mon compte</b>) et que la clé a été copiée en entier.
</details>

<details>
<summary><b><code>localhost:8501</code> refuse la connexion</b></summary>
<br>
Le serveur s'arrête quand on ferme la fenêtre du terminal. Relance <code>Lancer_Candidia.bat</code> ou <code>./lancer.sh</code>.
</details>

<details>
<summary><b>Le scan des réponses ne fonctionne pas</b></summary>
<br>
Clique sur <b>Réautoriser Gmail pour le scan</b> dans Configuration pour accorder la lecture des en-têtes.
</details>

<details>
<summary><b>Est-ce que Candidia fonctionne avec ChatGPT, Gemini ou Mistral ?</b></summary>
<br>
Pas encore : la rédaction utilise l'API d'Anthropic (Claude). Le support d'autres fournisseurs est dans la <a href="#feuille-de-route">feuille de route</a>, les contributions sont bienvenues.
</details>

## Usage responsable

Candidia sert à envoyer des candidatures **ciblées et personnalisées**, pas du spam. Écris à des professionnels dont le poste a un lien avec ta candidature, garde un rythme raisonnable (la pause entre deux envois est là pour ça) et respecte les demandes de ne plus être contacté. Tu restes responsable des mails envoyés depuis ton compte.

## Contribuer

Les contributions sont les bienvenues. Commence par la [documentation technique](docs/DOCUMENTATION_TECHNIQUE.md), qui décrit les rubriques, les fonctions métier et les règles à respecter.

1. Forke le dépôt et crée une branche : `git checkout -b ma-fonctionnalite`
2. Commite tes changements : `git commit -m "Ajoute ma fonctionnalité"`
3. Pousse la branche et ouvre une **Pull Request**

<details>
<summary><b>Structure du projet</b></summary>

```
Candidia/
├── app.py                      Application Streamlit (logique + interface)
├── requirements.txt            Dépendances Python
├── contacts_exemple.csv        Exemple de fichier de contacts
├── .streamlit/config.toml      Thème sombre
├── Lancer_Candidia.bat         Lanceur Windows
├── Installer_le_raccourci.bat  Icône sur le Bureau (Windows)
├── Creer_raccourci.ps1         Script utilisé par le .bat ci-dessus
├── lancer.sh                   Lanceur macOS / Linux
├── Candidia.ico, Candidia_logo.png
└── docs/
    ├── DOCUMENTATION_TECHNIQUE.md
    ├── assets/                 Visuels du README
    └── screenshots/            Captures d'écran
```

**Stack** : Python · Streamlit · SDK `anthropic` · `google-api-python-client` · `google-auth-oauthlib`

</details>

## Licence

Distribué sous licence **MIT**. Voir [`LICENSE`](LICENSE).

<br>

<div align="center">

<img src="Candidia_logo.png" alt="Logo Candidia" width="72">

**Candidia**, conçu et développé par **Walid Nassir Elhak**

<a href="https://www.linkedin.com/in/walid-nassir-elhak-0a4870224/"><img src="https://img.shields.io/badge/LinkedIn-Walid%20Nassir%20Elhak-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
<a href="https://github.com/Walidnsr"><img src="https://img.shields.io/badge/GitHub-Walidnsr-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"></a>

<sub>Si Candidia t'aide à décrocher un entretien, laisse une ⭐ au dépôt, ça aide d'autres candidats à le trouver.</sub>

</div>
