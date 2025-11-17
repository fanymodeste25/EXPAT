# EXPAT - Plateforme de Recrutement

Une plateforme de recrutement moderne avec un style inspiré de LinkedIn et une fonctionnalité de chat en temps réel entre utilisateurs et recruteurs.

## Fonctionnalités

### Style Professionnel
- **Design inspiré de LinkedIn** avec une palette de couleurs vertes professionnelles
- Interface utilisateur moderne et responsive
- Navigation intuitive avec icônes
- Cartes de profil et fil d'actualité

### Chat en Temps Réel
- **Messagerie instantanée** entre utilisateurs et recruteurs
- Liste des conversations avec indicateurs de messages non lus
- Interface de chat élégante et conviviale
- Historique des conversations sauvegardé localement
- Réponses automatiques simulées

### Autres Fonctionnalités
- Navigation sticky pour un accès rapide
- Affichage des offres d'emploi
- Tags pour les compétences
- Profil utilisateur avec statistiques
- Design responsive pour mobile et tablette

## Palette de Couleurs

### Couleurs Principales (Vert LinkedIn)
- **Vert Principal**: `#057642`
- **Vert Foncé**: `#044d2b`
- **Vert Clair**: `#0a8a53`
- **Vert Accent**: `#00b770`
- **Vert Secondaire**: `#e8f5e9`

### Couleurs Neutres
- **Fond Principal**: `#f3f2ef`
- **Fond Secondaire**: `#ffffff`
- **Texte Principal**: `#000000`
- **Texte Secondaire**: `#666666`

## Structure du Projet

```
EXPAT/
├── index.html       # Structure HTML principale
├── styles.css       # Styles CSS avec thème vert LinkedIn
├── chat.js          # Logique JavaScript pour le chat
├── README.md        # Documentation du projet
└── LICENSE          # Licence CC0 1.0
```

## Utilisation

### Installation
1. Clonez le repository
2. Ouvrez `index.html` dans votre navigateur

### Fonctionnalités du Chat
- Cliquez sur le bouton de chat flottant en bas à droite pour voir vos conversations
- Cliquez sur un contact pour ouvrir la fenêtre de chat
- Tapez votre message et appuyez sur Entrée ou cliquez sur le bouton d'envoi
- Les conversations sont sauvegardées automatiquement dans le navigateur

## Technologies Utilisées

- **HTML5** - Structure sémantique
- **CSS3** - Styles modernes avec variables CSS et Flexbox/Grid
- **JavaScript (Vanilla)** - Logique de chat sans framework
- **Font Awesome** - Icônes
- **LocalStorage** - Persistance des conversations

## Responsive Design

L'application est entièrement responsive et s'adapte à tous les écrans :
- **Desktop** (>1024px) - Affichage complet avec sidebars
- **Tablette** (768px - 1024px) - Optimisé pour tablette
- **Mobile** (<768px) - Interface simplifiée pour mobile

## Personnalisation

### Modifier les Couleurs
Les couleurs sont définies dans les variables CSS au début de `styles.css` :
```css
:root {
    --primary-green: #057642;
    --accent-green: #00b770;
    /* ... autres couleurs */
}
```

### Ajouter des Contacts
Modifiez l'objet `conversations` dans `chat.js` :
```javascript
let conversations = {
    'Nouveau Contact': [
        {
            type: 'received',
            text: 'Votre message',
            time: '10:30',
            sender: 'Nouveau Contact'
        }
    ]
};
```

## Améliorations Futures

- [ ] Backend avec Node.js et WebSocket pour le chat en temps réel
- [ ] Authentification des utilisateurs
- [ ] Base de données pour les offres d'emploi
- [ ] Recherche avancée d'emplois
- [ ] Notifications push
- [ ] Upload de CV
- [ ] Système de candidature en ligne

## Licence

Ce projet est sous licence CC0 1.0 Universal - voir le fichier [LICENSE](LICENSE) pour plus de détails.

## Auteur

Développé pour la plateforme EXPAT
