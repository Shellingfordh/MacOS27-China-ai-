#!/bin/bash
# User-space defaults that survive OTA.
set -euo pipefail

defaults write com.apple.desktopservices DSDontWriteNetworkStores -bool true
defaults write com.apple.desktopservices DSDontWriteUSBStores -bool true
