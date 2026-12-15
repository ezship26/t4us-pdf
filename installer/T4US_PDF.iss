; T4US PDF - Windows install wizard (Inno Setup 6)
; Build from the project root with:  ISCC installer\T4US_PDF.iss
; Expects dist\T4US_PDF.exe (produced by PyInstaller from t4us_pdf.spec).
; Override the version in CI with:  ISCC /DAppVersion=1.4.0 installer\T4US_PDF.iss

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

#define AppName "T4US PDF"
#define AppExe "T4US_PDF.exe"

[Setup]
AppId={{8C4F2B7E-3A1D-4E59-9B6A-6F0D2C1E7A11}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=T4us LLC
AppPublisherURL=https://www.t4us.ai
AppSupportURL=https://www.t4us.ai
AppUpdatesURL=https://www.t4us.ai
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=T4US_PDF_Setup
SetupIconFile=..\logo\t4us-pdf.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: checkedonce

[Files]
Source: "..\dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion isreadme

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "Launch {#AppName} now"; Flags: nowait postinstall skipifsilent
