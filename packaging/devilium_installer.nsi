; Devilium Browser Windows Installer (NSIS)
; Build on Windows after compiling out\WinRelease (target_os="win"):
;   makensis packaging\devilium_installer.nsi

!define APPNAME "Devilium"
!define APPVER "1.0.0"
!define EXENAME "brave.exe"
!define OUTEXE "Devilium-Setup-${APPVER}-x64.exe"

Name "${APPNAME} ${APPVER}"
OutFile "${OUTEXE}"
InstallDir "$LOCALAPPDATA\Programs\${APPNAME}"
RequestExecutionLevel user
SetCompressor /SOLID lzma

Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles

Section "Install Devilium"
  SetOutPath "$INSTDIR"
  File /r "..\..\workspace\src\out\WinRelease\*.*"
  File "..\LICENSE"
  File "..\LICENSE.chromium"
  File "..\THIRD_PARTY_NOTICES.md"
  SetOutPath "$INSTDIR\assets"
  File /r "..\assets\*.*"
  CreateShortcut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\${EXENAME}" "--user-data-dir=%LOCALAPPDATA%\Devilium --load-extension=$INSTDIR\assets\devilium-neon-theme,$INSTDIR\assets\devilium-guardian --force-dark-mode --force-webrtc-ip-handling-policy --webrtc-ip-handling-policy=disable_non_proxied_udp --no-first-run"
  CreateDirectory "$SMPROGRAMS\${APPNAME}"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk" "$INSTDIR\${EXENAME}" "--user-data-dir=%LOCALAPPDATA%\Devilium --load-extension=$INSTDIR\assets\devilium-neon-theme,$INSTDIR\assets\devilium-guardian --force-dark-mode --force-webrtc-ip-handling-policy --webrtc-ip-handling-policy=disable_non_proxied_udp --no-first-run"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
  Delete "$DESKTOP\${APPNAME}.lnk"
  RMDir /r "$SMPROGRAMS\${APPNAME}"
  RMDir /r "$INSTDIR"
SectionEnd
