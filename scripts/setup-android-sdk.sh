#!/usr/bin/env bash
# Install the Android command-line SDK (platform 35) into ~/Android/Sdk on Linux.
# JDK 21 must already be installed (Arch/CachyOS: sudo pacman -S jdk21-openjdk).
set -euo pipefail

if ! command -v java >/dev/null 2>&1; then
  echo "java not found. On Arch/CachyOS: sudo pacman -S jdk21-openjdk" >&2
  exit 1
fi

SDK_ROOT="${ANDROID_HOME:-$HOME/Android/Sdk}"
CMDLINE_DIR="$SDK_ROOT/cmdline-tools/latest"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

if [ ! -x "$CMDLINE_DIR/bin/sdkmanager" ]; then
  echo "Downloading Android command-line tools..."
  archive="$(curl -fsSL https://dl.google.com/android/repository/repository2-3.xml \
    | grep -o 'commandlinetools-linux-[0-9]*_latest.zip' | sort -u | tail -1)"
  if [ -z "$archive" ]; then
    echo "Could not resolve the command-line tools archive name" >&2
    exit 1
  fi
  curl -fsSL -o "$TMP_DIR/cmdline-tools.zip" \
    "https://dl.google.com/android/repository/$archive"
  mkdir -p "$SDK_ROOT/cmdline-tools"
  unzip -q "$TMP_DIR/cmdline-tools.zip" -d "$TMP_DIR"
  rm -rf "$CMDLINE_DIR"
  mv "$TMP_DIR/cmdline-tools" "$CMDLINE_DIR"
fi

export ANDROID_HOME="$SDK_ROOT"
yes | "$CMDLINE_DIR/bin/sdkmanager" --licenses >/dev/null 2>&1 || true
"$CMDLINE_DIR/bin/sdkmanager" "platform-tools" "platforms;android-35" "build-tools;35.0.0"
echo "Android SDK ready at $SDK_ROOT"
