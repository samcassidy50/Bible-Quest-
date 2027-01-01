<#
 Builds the Android debug APK and sends it to testers with Firebase App Distribution (Google).

 One-time setup (see docs/distribution.md):
   1. Create a Firebase project, add an Android app with package com.biblequest.app,
      and copy its App ID (looks like 1:1234567890:android:abc123) into $env:FIREBASE_APP_ID.
   2. npx firebase-tools login          (opens a browser; sign in with your Google account)

 Usage:  powershell -File scripts/distribute-android.ps1 [-Notes "what changed"]
#>
param(
  [string]$Notes = (git log -1 --pretty=%s),
  [string]$Testers = 'myunwantedmail11@gmail.com'  # comma-separated for more people
)
$ErrorActionPreference = 'Stop'
if (-not $env:FIREBASE_APP_ID) { throw 'Set $env:FIREBASE_APP_ID first (Firebase console > Project settings > Your apps).' }
if (-not $env:ANDROID_HOME) { $env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk" }
if (-not $env:JAVA_HOME -and -not (Get-Command java -ErrorAction SilentlyContinue)) { throw 'Java 17+ is needed for Gradle.' }

Set-Location (Split-Path $PSScriptRoot -Parent)
# Testers get the Gospel of John, which ordinary builds leave out (src/core/content/hiddenBooks.ts).
npm run cap:sync:john
if ($LASTEXITCODE) { throw 'cap:sync:john failed' }
Push-Location android
.\gradlew.bat assembleDebug
if ($LASTEXITCODE) { throw 'gradle build failed' }
Pop-Location

$apk = 'android\app\build\outputs\apk\debug\app-debug.apk'
npx firebase-tools@13 appdistribution:distribute $apk --app $env:FIREBASE_APP_ID --testers $Testers --release-notes $Notes
