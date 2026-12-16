#!/bin/bash
# System-wide defaults. Requires root.
set -euo pipefail

defaults write /Library/Preferences/com.apple.SubmitDiagInfo AutoSubmit -bool false
defaults write /Library/Preferences/com.apple.SubmitDiagInfo SubmitDiagInfo -bool false
