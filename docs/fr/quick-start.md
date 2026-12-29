---
sidebar_position: 2
---

# Démarrage rapide

## Installer HMG

Pour une première installation, téléchargez le script adapté à votre système depuis les [versions officielles v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8) dans un répertoire vide. Lisez-le avant de l’exécuter. Si vous utilisez une version personnalisée, vérifiez au préalable si la version publique risque d’écraser vos modifications.

### macOS / Linux

```bash
HMG_RELEASE_BASE_URL=https://github.com/HMG-AI/HMG-public/releases/download/v1.7.8 sh ./install.sh v1.7.8
```

### Windows PowerShell

```powershell
powershell.exe -NoProfile -Command {
    $env:HMG_RELEASE_BASE_URL = 'https://github.com/HMG-AI/HMG-public/releases/download/v1.7.8'
    .\install.ps1
}
```

## Vérifier l’installation

Le programme d’installation prépare l’environnement et démarre le service en arrière-plan. Sous Windows, attendez la fin de toute opération différée. Ouvrez ensuite un nouveau terminal.

```bash
hmg version
hmg doctor
hmg daemon status
```

Si la configuration est incomplète, examinez les opérations prévues avec `hmg setup --dry-run`. Exécutez `hmg setup` uniquement si une réparation est nécessaire, puis refaites les vérifications.

[Dépannage](troubleshooting.md#install-failure)

## Connecter un agent

Dans le répertoire du projet, lancez `hmg init --agent codex --dry-run` pour prévisualiser les changements. Si vous utilisez Codex et que ces changements vous conviennent, appliquez-les avec `hmg init --agent codex`. Les automatismes dépendent de l’agent et de sa configuration.

[Intégration](integration.md)

## Corriger une décision

Utilisez un projet de test isolé. Ces commandes créent un enregistrement persistant. Notez son identifiant et vérifiez que la recherche retrouve la décision concernant le format CSV.

```bash
hmg memorize "Nous exportons les données au format CSV en UTF-8." --source quick-start
hmg recall "Quel format utilisons-nous pour les exports ?"
```

Remplacez `ATOM_ID` par l’identifiant de cet enregistrement. Lancez la dernière requête dans une nouvelle session sur la même branche Git du même projet. Vérifiez que le format retenu est désormais JSON Lines et que le codage reste UTF-8.

```bash
hmg correct ATOM_ID --action replace --reason "Le système lit un objet JSON par ligne" --new-content "Nous exportons les données au format JSON Lines en UTF-8."
```

```bash
hmg recall "Quel format utilisons-nous pour les exports ?"
```

## Compte et maintenance

Les fonctions de base ne nécessitent pas de compte. `hmg login` vérifie votre compte en ligne. `hmg update` lance la mise à jour vers la version publique. Sauvegardez vos données au préalable. Pour désinstaller HMG, supprimez le répertoire du programme et son entrée dans `PATH`. Les données locales restent dans un répertoire séparé.

---

Étape suivante → [Utilisation quotidienne](daily-usage.md)
