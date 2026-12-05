#define MyAppName "VYRON"
#define MyAppVersion "1.0.2"
#define MyAppPublisher "VYRON Project"
#define MyAppExeName "VYRON.exe"

[Setup]
AppId={{8E2D6E4A-8B39-4E65-9F1A-7B7B6D2C1020}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\VYRON
DefaultGroupName=VYRON
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename=VYRON_Setup_v{#MyAppVersion}
SetupIconFile=vyron\resources\icons\vyron.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
ArchitecturesAllowed=x64
PrivilegesRequired=admin
CloseApplications=yes
RestartApplications=no
Uninstallable=yes
; Keep per-user settings/profiles outside {app}; uninstall never deletes them.

[Languages]
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "Desktop-Verknüpfung erstellen"; GroupDescription: "Zusätzliche Verknüpfungen:"; Flags: unchecked

[Files]
Source: "dist\VYRON.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\VYRON"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\VYRON deinstallieren"; Filename: "{uninstallexe}"
Name: "{autodesktop}\VYRON"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "VYRON jetzt starten"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
; Absichtlich keine Löschung von %APPDATA%\VYRON: Profile und Einstellungen bleiben erhalten.
