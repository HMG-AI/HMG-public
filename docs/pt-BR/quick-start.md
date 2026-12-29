---
sidebar_position: 2
---

# Início rápido

## Instalar o HMG

Para uma nova instalação, baixe o script do seu sistema na página de [versões oficiais v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8) e salve-o em uma pasta vazia. Revise o conteúdo antes de executá-lo. Se você usa uma versão personalizada, verifique se a versão pública pode sobrescrever suas alterações.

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

## Verificar a instalação

O instalador prepara o ambiente de execução e inicia o serviço em segundo plano. No Windows, aguarde a conclusão de operações pendentes. Depois, abra um novo terminal.

```bash
hmg version
hmg doctor
hmg daemon status
```

Se a configuração estiver incompleta, confira as alterações previstas com `hmg setup --dry-run`. Execute `hmg setup` somente se precisar reparar a instalação e repita as verificações.

[Solução de problemas](troubleshooting.md#install-failure)

## Conectar um agente

Na pasta do projeto, use `hmg init --agent codex --dry-run` para conferir as alterações. Se você usa o Codex e aprova as mudanças, aplique-as com `hmg init --agent codex`. A automação depende do agente e da configuração escolhida.

[Integração](integration.md)

## Corrigir uma decisão

Use um projeto de teste separado. Os comandos abaixo gravam um registro persistente. Anote o ID retornado e verifique se a busca encontra a decisão sobre o formato CSV.

```bash
hmg memorize "Exportamos em CSV com codificação UTF-8." --source quick-start
hmg recall "Qual é o formato de exportação?"
```

Substitua `ATOM_ID` pelo ID do registro de teste. Execute a última consulta em uma nova sessão no mesmo projeto e na mesma branch do Git. Verifique se o formato atual passou a ser JSON Lines e a codificação continua UTF-8.

```bash
hmg correct ATOM_ID --action replace --reason "O importador lê um objeto JSON por linha" --new-content "Exportamos em JSON Lines com codificação UTF-8."
```

```bash
hmg recall "Qual é o formato de exportação?"
```

## Conta e manutenção

Os recursos básicos funcionam sem login. `hmg login` verifica sua conta pela internet. `hmg update` inicia a atualização para a versão pública. Faça um backup antes. Para desinstalar, remova a pasta de instalação e a entrada correspondente no `PATH`. Os dados locais ficam armazenados separadamente.

---

Próximo passo → [Uso diário](daily-usage.md)
