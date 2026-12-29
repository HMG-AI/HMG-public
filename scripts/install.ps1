# HMG CLI for native x64 Windows. Fresh, isolated install only.
# Windows PowerShell 5.1 or PowerShell 7. No administrator privileges needed.
[CmdletBinding(PositionalBinding = $false)]
param(
    [ValidateNotNullOrEmpty()][string]$InstallRoot = "$env:USERPROFILE\HMG-1.8.2-rc.3",
    [ValidateNotNullOrEmpty()][string]$ArchiveDirectory
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$version = '1.8.2-rc.3'
$source = 'b351b136be4cf7f11f2d0c6a95f70e663f83e2d9'
$target = 'x86_64-pc-windows-msvc'
$archive = "hmg-$version-$target.zip"
$download = "https://github.com/HMG-AI/HMG-public/releases/download/v$version/$archive"
$archiveHash = '9da37d3a69a4991d01b1694e865afc1500b13ac08c1a99bd5b5afac1618b8ecc'
$members = @{
    'hmg.exe' = '85c48850230d01536736d7089b9472769f20627272d0c94881b36500b1c3a81b'
    'hmg-server.exe' = 'a4488961310a1d5d35d99ca7b498df2a98282fba73911c832513a2ee9596295d'
    'hmg-hook-worker.exe' = '7a1a9a00d4d546d6c8a016397cf839925b5c252fe27f7fd5cfc9f3b876b36d4f'
}

function Assert-LocalPath([string]$Value) {
    if ($Value -notmatch '^[A-Za-z]:\\[^\\]' -or
        $Value.Substring(3) -match '[\x00-\x1f<>:"/|?*\[\];]' -or
        $Value -match '(^|\\)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\.|\\|$)' -or
        $Value -match '[ .](\\|$)|\\$' -or
        [IO.Path]::GetFullPath($Value) -cne $Value -or
        [IO.DriveInfo]::new($Value.Substring(0,3)).DriveType -ne 'Fixed') {
        throw 'Use an absolute local path without wildcards, traversal or a trailing backslash.'
    }
}

if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT -or
    -not [Environment]::Is64BitProcess -or
    [Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString() -ne 'X64') {
    throw 'Use 64-bit PowerShell on native x86_64 Windows.'
}
Assert-LocalPath $InstallRoot
if (Test-Path -LiteralPath $InstallRoot) {
    throw 'Fresh install only. The destination already exists.'
}
$parent = [IO.Directory]::GetParent($InstallRoot)
for ($dir = $parent; $null -ne $dir; $dir = $dir.Parent) {
    if (-not $dir.Exists -or ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Choose an existing parent directory without reparse points.'
    }
    foreach ($marker in @('hmg.exe','hmg-server.exe','bin\hmg.exe','bin\hmg-server.exe',
                          'install-receipt.json','data\hmg\stores','store\version','stores\default\version',
                          '.runtime\store.lock','keyspaces','observations\version')) {
        if (Test-Path -LiteralPath (Join-Path $dir.FullName $marker)) {
            throw 'Refusing an installation nested inside an HMG installation or store.'
        }
    }
}

# A failed download or check must never publish a partial installation.
$stage = Join-Path $parent.FullName ('.hmg-new-' + [Guid]::NewGuid().ToString('N'))
$null = New-Item -ItemType Directory -Path $stage
$zip = Join-Path $stage $archive
try {
    if ($ArchiveDirectory) {
        Assert-LocalPath $ArchiveDirectory
        [IO.File]::Copy((Join-Path $ArchiveDirectory $archive), $zip)
    } else {
        Invoke-WebRequest -UseBasicParsing -Uri $download -OutFile $zip -TimeoutSec 180
    }
    Add-Type -AssemblyName System.IO.Compression,System.IO.Compression.FileSystem
    $stream = [IO.File]::OpenRead($zip)
    try {
        if ((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash -ine $archiveHash) {
            throw 'Archive SHA-256 mismatch.'
        }
        $stream.Position = 0
        $bundle = [IO.Compression.ZipArchive]::new($stream)
        try {
            if ($bundle.Entries.Count -ne $members.Count) { throw 'Unexpected archive contents.' }
            $bin = Join-Path $stage 'bin'
            $null = New-Item -ItemType Directory -Path $bin
            foreach ($name in $members.Keys) {
                $exe = Join-Path $bin $name
                [IO.Compression.ZipFileExtensions]::ExtractToFile($bundle.GetEntry($name), $exe)
                if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ine $members[$name]) {
                    throw "Executable SHA-256 mismatch for $name."
                }
            }
        } finally { $bundle.Dispose() }
    } finally { $stream.Dispose() }
    [IO.File]::Delete($zip)

    foreach ($subdir in 'home','data','cache','config','temp','local','roaming','runtime','state') {
        $null = New-Item -ItemType Directory -Path (Join-Path $stage $subdir)
    }

    # Both launchers use the same private environment even after the directory moves.
    $launcher = @'
if ($MyInvocation.InvocationName -eq '.') { throw 'Run this file as a command.' }
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$exe = Join-Path $root 'bin\__EXE__'
if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ine '__HASH__') {
    throw 'HMG executable checksum mismatch.'
}
$store = Join-Path $root 'data\hmg\stores\default'
if ('__EXE__' -eq 'hmg-server.exe') {
    if ($args.Count -eq 0) { $args = @($store) }
    elseif ($args.Count -ne 1 -or $args[0] -notin '--version','--help') {
        throw 'Start the isolated MCP server without arguments.'
    }
} else {
    if ($args -match '^--store(=|$)') { throw 'This launcher uses the isolated store.' }
    # Inspect the subcommand only. A recall query can contain the word update.
    for ($i = 0; $i -lt $args.Count; $i++) {
        if ($args[$i] -in '--format','--color') { $i++; continue }
        if ($args[$i] -like '-*') { continue }
        if ($args[$i] -in 'install','uninstall','update') {
            throw 'This release candidate supports fresh installation only.'
        }
        break
    }
}
$settings = @{
    PATH = (Join-Path $root 'bin') + ';' + $env:PATH
    HMG_NO_UPDATE_CHECK = '1'
    HMG_SKIP_AGENT_ADAPTERS = '1'
    HMG_USE_LOCAL_DAEMON = '0'
    HMG_DIRECT_STORE_OPEN = '1'
    HMG_EMBEDDING_MODE = 'off'
    HMG_EMBEDDING_CACHE_DIR = Join-Path $root 'cache\embeddings'
    HMG_STORE = $store
    HMG_STORE_DIR = $store
    HMG_DATA_DIR = $store
}
$directories = @{
    home='HOME USERPROFILE'; local='LOCALAPPDATA'; roaming='APPDATA'; temp='TEMP TMP TMPDIR'
    data='XDG_DATA_HOME'; config='XDG_CONFIG_HOME'; cache='XDG_CACHE_HOME'
    state='XDG_STATE_HOME'; runtime='XDG_RUNTIME_DIR'
}
foreach ($dir in $directories.Keys) {
    foreach ($key in $directories[$dir].Split(' ')) { $settings[$key] = Join-Path $root $dir }
}
foreach ($key in [Environment]::GetEnvironmentVariables().Keys) {
    if ($key -like 'HMG_*' -and -not $settings.ContainsKey($key)) { $settings[$key] = $null }
}
$saved = @{}
try {
    foreach ($key in $settings.Keys) {
        $saved[$key] = [Environment]::GetEnvironmentVariable($key)
        [Environment]::SetEnvironmentVariable($key,$settings[$key])
    }
    & $exe @args
    $code = $LASTEXITCODE
} finally {
    foreach ($key in $saved.Keys) { [Environment]::SetEnvironmentVariable($key,$saved[$key]) }
}
exit $code
'@
    foreach ($program in 'hmg','hmg-server') {
        $text = $launcher.Replace('__EXE__',"$program.exe").Replace('__HASH__',$members["$program.exe"])
        [IO.File]::WriteAllText((Join-Path $stage "$program.ps1"),$text)
    }
    Push-Location -LiteralPath $stage
    try {
        $cli = @(& .\hmg.ps1 version)
        if ($LASTEXITCODE -ne 0 -or $cli[0] -cne "hmg $version-community (build b351b136)") {
            throw 'Unexpected CLI identity.'
        }
        $server = @(& .\hmg-server.ps1 --version)
        if ($LASTEXITCODE -ne 0 -or $server[0] -cne "hmg $version-community") {
            throw 'Unexpected server identity.'
        }
        $worker = & .\bin\hmg-hook-worker.exe --build-identity-json | ConvertFrom-Json
        if ($LASTEXITCODE -ne 0 -or $worker.build_identity -cne "hmg/$version/$source/$target/release") {
            throw 'Unexpected worker identity.'
        }
        $setup = & .\hmg.ps1 setup --no-daemon --no-model --no-agent-adapters
        if ($LASTEXITCODE -ne 0 -or -not [IO.Directory]::Exists("$stage\data\hmg\stores\default")) {
            throw "The isolated store was not initialized. $setup"
        }
    } finally { Pop-Location }
    # Same-volume rename, with no replace even if another process won the race.
    [IO.Directory]::Move($stage, $InstallRoot)
} catch {
    Write-Warning "Installation stopped. Staging files retained in $stage."
    throw
}
Write-Output "HMG $version installed at $InstallRoot"
Write-Output "Run the isolated CLI with & '$($InstallRoot.Replace("'","''"))\hmg.ps1' version"
