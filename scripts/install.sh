#!/bin/sh
# HMG CLI 1.8.2-rc.3, fresh installs only. Never upgrades an existing store.
# Usage: sh install.sh [absolute-new-directory [absolute-archive-directory]]
# The second argument selects offline installation with the same integrity checks.
# Parse the complete script before installing, including when invoked with sh -s.
(
set -eu
umask 077
PATH=/usr/bin:/bin:/usr/sbin:/sbin
export PATH
unset CDPATH ENV BASH_ENV TAR_OPTIONS GZIP GZIP_OPT COPYFILE_DISABLE
fail() { printf 'Installation refused. %s\n' "$1" >&2; exit 1; }
version=1.8.2-rc.3
source_sha=b351b136be4cf7f11f2d0c6a95f70e663f83e2d9
base=https://github.com/HMG-AI/HMG-public/releases/download/v$version
[ "$#" -le 2 ] || fail 'Usage: sh install.sh [absolute-new-directory [absolute-archive-directory]]'
[ "$(id -u)" != 0 ] || fail 'Run as an ordinary user.'
if [ "$#" -eq 0 ]; then
    root=${HOME:?Set HOME or specify a destination}/HMG-$version
else
    root=$1
fi
case "$root/" in
    *//*|*/../*|*/./*|*:*|*'
'*) fail 'Use a clean absolute path without dot components, colons or trailing slash.' ;;
    /*) ;;
    *) fail 'The new directory must be an absolute path.' ;;
esac
if [ -e "$root" ] || [ -L "$root" ]; then
    fail 'The destination already exists. Existing installations and data are never upgraded.'
fi
parent=$(dirname "$root")
physical=$(cd -P "$parent" && pwd -P) || fail 'Create the parent directory first.'
[ "$physical" = "$parent" ] || fail 'Specify the physical parent path without symbolic links.'
ancestor=$parent
while [ "$ancestor" != / ]; do
    for marker in bin/hmg bin/hmg-server hmg-server .runtime keyspaces data/hmg/stores; do
        if [ -e "$ancestor/$marker" ] || [ -L "$ancestor/$marker" ]; then
            fail 'Choose a destination outside an existing HMG installation or store.'
        fi
    done
    ancestor=$(dirname "$ancestor")
done

case "$(uname -s)/$(uname -m)" in
    Linux/x86_64)
        target=x86_64-unknown-linux-gnu
        archive_hash=415c6ce78cd06ff95518b36c2582980fcf137de2e1dec1f9ab82232f923d45c0
        cli_hash=e82363705ee52375565ace6e0861fa48aac2609fec3ab86cc76976e2a5e9065c
        server_hash=53553a5356daaa081f5c736bf8b2210c5f459fc7fdf3cb44554bbff55565eb54
        worker_hash=9bdbe1981d62b0e4d378e8c4aa3d0c8855b9284da8edb02bc7e2b8b8780aa9f5 ;;
    Darwin/arm64)
        target=aarch64-apple-darwin
        archive_hash=72e64d2b6074e1c4cfec389b474d0fb1e073894648b88071c64d448c8c585ce9
        cli_hash=6d48a265078396daa619cd37795666c77a992da327773ab5d97a7b5ba3d835d6
        server_hash=4c7a11ed3fb8953a4e1b433fe843b8c47599ae297f8e4702f9c5ac9a13b26dfb
        worker_hash=351debb0853ba98136d8207d26a0a9855d326298fd99c3c78f62af92ed21775d ;;
    *) fail 'This preview supports Linux x86_64 and native macOS arm64 only on Unix.' ;;
esac

verify() {
    if [ ! -f "$1" ] || [ -L "$1" ]; then
        fail "A regular local file is required at $1"
    fi
    if command -v sha256sum >/dev/null 2>&1; then
        sum=$(sha256sum <"$1")
    else
        sum=$(shasum -a 256 <"$1")
    fi
    [ "${sum%% *}" = "$2" ] || fail "SHA-256 mismatch for $1"
}

# Download outside the destination. A failed or interrupted download leaves
# the requested install path free for a retry. Never remove an existing tree.
filename=hmg-$version-$target.tar.gz
if [ "$#" -eq 2 ]; then
    case "$2" in /*) archive=$2/$filename ;; *) fail 'The archive directory must be absolute.' ;; esac
else
    command -v curl >/dev/null 2>&1 || fail 'Install curl or supply a local archive directory.'
    stage=$(mktemp -d "$parent/.hmg-download.XXXXXXXX")
    archive=$stage/$filename
    trap 'rm -f "$archive"; rmdir "$stage"' EXIT
    trap 'exit 1' HUP INT TERM
    printf 'Downloading %s\n' "$filename"
    curl -q -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 20 \
        --max-time 300 -o "$archive" "$base/$filename" || fail 'Release download failed.'
fi

# Claim the destination atomically. Check the private copy again before extraction.
verify "$archive" "$archive_hash"
mkdir -m 700 "$root" || fail 'The new directory could not be reserved.'
cd -P "$root"
[ "$(pwd -P)" = "$root" ] || fail 'The destination changed.'
mkdir bin home data config cache state runtime tmp
cp "$archive" ./package.tar.gz
verify ./package.tar.gz "$archive_hash"
env -i PATH="$PATH" tar -xzf ./package.tar.gz -C bin hmg hmg-server hmg-hook-worker
verify bin/hmg "$cli_hash"
verify bin/hmg-server "$server_hash"
verify bin/hmg-hook-worker "$worker_hash"
chmod 700 bin/hmg bin/hmg-server bin/hmg-hook-worker
rm ./package.tar.gz

# The launcher supplies the same private environment during and after setup.
cat > ./launch <<'LAUNCH'
#!/bin/sh
set -eu
umask 077
PATH=/usr/bin:/bin:/usr/sbin:/sbin
export PATH
unset CDPATH
root=$(cd -P "$(dirname "$0")" && pwd -P)
exe=$1
shift
case "$exe" in
    hmg)
        # Skip global options when identifying the subcommand. A literal
        # "update" in the text of a memory is still valid input.
        command_seen=no
        for arg do
            case "$arg" in
                --store|--store=*) echo 'This fresh install uses its own store. Omit --store.' >&2; exit 2 ;;
            esac
            case "$command_seen:$arg" in
                value:*) command_seen=no ;;
                no:--format|no:--color) command_seen=value ;;
                no:-*) ;;
                no:update) echo 'This release candidate supports fresh installation only. Updates are disabled.' >&2; exit 2 ;;
                *) command_seen=yes ;;
            esac
        done ;;
    hmg-server)
        if [ "$#" -eq 0 ]; then
            set -- "$root/data/hmg/stores/default"
        elif [ "$#" -ne 1 ] || [ "$1" != --version ]; then
            echo 'Run hmg-server without arguments to use the isolated store.' >&2
            exit 2
        fi ;;
    hmg-hook-worker) ;;
    *) exit 2 ;;
esac
exec env -i PATH="$root/bin:$PATH" HOME="$root/home" TMPDIR="$root/tmp" \
    XDG_DATA_HOME="$root/data" XDG_CONFIG_HOME="$root/config" \
    XDG_CACHE_HOME="$root/cache" XDG_STATE_HOME="$root/state" \
    XDG_RUNTIME_DIR="$root/runtime" HMG_NO_UPDATE_CHECK=1 \
    HMG_DIRECT_STORE_OPEN=1 HMG_USE_LOCAL_DAEMON=0 \
    HMG_SKIP_AGENT_ADAPTERS=1 HMG_EMBEDDING_CACHE_DIR="$root/cache/embeddings" \
    "$root/bin/$exe" "$@"
LAUNCH
chmod 700 ./launch
cli_version=$(./launch hmg version)
server_version=$(./launch hmg-server --version)
[ "$(printf '%s\n' "$cli_version" | head -n 1)" = "hmg $version-community (build b351b136)" ] || fail 'CLI identity mismatch.'
[ "$(printf '%s\n' "$server_version" | head -n 1)" = "hmg $version-community" ] || fail 'Server identity mismatch.'
identity=$(./launch hmg-hook-worker --build-identity-json)
printf '%s' "$identity" | tr -d '[:space:]' | grep -Fq "\"build_identity\":\"hmg/$version/$source_sha/$target/release\"" || fail 'Worker identity mismatch.'
./launch hmg setup --no-daemon --no-model --no-agent-adapters </dev/null
[ -d "$root/data/hmg/stores/default" ] || fail 'Fresh store not created under the new root.'

cat > ./hmg <<'HMG'
#!/bin/sh
set -eu
unset CDPATH
root=$(cd -P "$(/usr/bin/dirname "$0")" && pwd -P)
exec "$root/launch" "${0##*/}" "$@"
HMG
cp ./hmg ./hmg-server
chmod 700 ./hmg-server
chmod 700 ./hmg
printf 'HMG %s installed in %s\nLauncher: %s/hmg\n' "$version" "$root" "$root"
)
