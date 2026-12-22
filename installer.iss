; Inno Setup script for AI Invoice Reader.
; Build: first build_exe.bat (or PyInstaller), then
;   iscc /DAppVersion=1.3.0 installer.iss
; Output: dist\AI-Invoice-Reader-Setup-<version>.exe
;
; Installs for the current user only (no administrator rights needed) into
; %LOCALAPPDATA%\Programs\AI Invoice Reader. Invoices, Excel files and settings live in
; Documents\AI Invoice Reader and are kept when the app is uninstalled.

#ifndef AppVersion
  #define AppVersion "1.3.0"
#endif
#define AppName "AI Invoice Reader"
#define AppExe "AI Invoice Reader.exe"
#ifndef SourceExe
  #define SourceExe "dist\AI Invoice Reader.exe"
#endif

[Setup]
AppId={{6E1C2A57-3B8F-4D0A-9C4E-7A2B5F1D8E36}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Hristijan6
AppPublisherURL=https://github.com/Hristijan6/ai-invoice-reader
AppSupportURL=https://github.com/Hristijan6/ai-invoice-reader/issues
AppUpdatesURL=https://github.com/Hristijan6/ai-invoice-reader/releases
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=dist
OutputBaseFilename=AI-Invoice-Reader-Setup-{#AppVersion}
SetupIconFile=assets\app.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
LicenseFile=LICENSE
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#SourceExe}"; DestDir: "{app}"; DestName: "{#AppExe}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "samples\*"; DestDir: "{app}\samples"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\Sample invoices"; Filename: "{app}\samples"
Name: "{group}\{cm:UninstallProgram,{#AppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
