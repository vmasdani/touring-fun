#!/usr/bin/env bash
# Builds the Android app of Touring Fun: a small shell that opens the game's page full screen in Chrome (a Trusted Web Activity).
# Run in Git Bash from the repository: bash tools/apk/bangun.sh [version name]. The result is .work/apk/touring-fun.apk.
# Everything it needs lies on drive D: in .work/apk (git-ignored): the JDK (jdk/), the Android command line tools (sdk/cmdline-tools/),
# Bubblewrap (npm/), the signing key (kunci/touring-fun.keystore with its password in kunci/sandi.txt) and the generated project (proyek/).
# How they got there, and what must never be lost, is in docs/AGENT_GUIDE.md, chapter 6, "The Android app".
set -e
A="$(cd "$(dirname "$0")/../.." && pwd -W | tr '\\' '/')/.work/apk"; U="$(cygpath -u "$A")"
JDK="$(ls -d "$U"/jdk/jdk-* | head -1)"; export JAVA_HOME="$(cygpath -m "$JDK")"; export PATH="$JDK/bin:$PATH"
export USERPROFILE="$(cygpath -w "$U/rumah")" HOME="$U/rumah" GRADLE_USER_HOME="$A/gradle" ANDROID_USER_HOME="$A/android" npm_config_cache="$A/npm-cache" # nothing goes to drive C:
unset NoDefaultCurrentDirectoryInExePath # with it set, the command prompt does not find gradlew.bat in the project folder and the build stops with "not recognized"
export BUBBLEWRAP_KEYSTORE_PASSWORD="$(cat "$U/kunci/sandi.txt")"; export BUBBLEWRAP_KEY_PASSWORD="$BUBBLEWRAP_KEYSTORE_PASSWORD"
BW="node $A/npm/node_modules/@bubblewrap/cli/bin/bubblewrap.js"
mkdir -p "$U/proyek"; cp "$(dirname "$0")/twa-manifest.json" "$U/proyek/twa-manifest.json"; cp "$U/kunci/touring-fun.keystore" "$U/proyek/touring-fun.keystore"
cd "$U/proyek"
if [ -n "$1" ]; then $BW update --appVersionName "$1"; else $BW update --skipVersionUpgrade; fi # a version name as argument raises the version code too: copy both back into tools/apk/twa-manifest.json
$BW build --skipPwaValidation
cp app-release-signed.apk "$U/touring-fun.apk"; ls -la "$U/touring-fun.apk"
