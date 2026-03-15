#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

GRADLE_VERSION="${GRADLE_VERSION:-8.8}"
BOOT_DIR="${BOOT_DIR:-.gradle-bootstrap}"
DIST_DIR="$BOOT_DIR/gradle-$GRADLE_VERSION"
ZIP_PATH="$BOOT_DIR/gradle-$GRADLE_VERSION-bin.zip"

mkdir -p "$BOOT_DIR"

if [ ! -d "$DIST_DIR" ]; then
  if [ ! -f "$ZIP_PATH" ]; then
    echo "Downloading Gradle $GRADLE_VERSION..."
    curl --http1.1 --retry 3 --retry-all-errors --retry-delay 2 \
      --connect-timeout 10 --max-time 600 \
      -fL "https://services.gradle.org/distributions/gradle-$GRADLE_VERSION-bin.zip" -o "$ZIP_PATH"
  fi
  rm -rf "$DIST_DIR"
  unzip -q "$ZIP_PATH" -d "$BOOT_DIR"
fi

"$DIST_DIR/bin/gradle" "$@"
