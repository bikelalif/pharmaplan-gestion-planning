[Setup]
AppName=PlanningPharma
AppVersion=1.0
DefaultDirName={localappdata}\PlanningPharma
DefaultGroupName=PlanningPharma
OutputDir=output
OutputBaseFilename=PlanningPharma_Installer
Compression=lzma
SolidCompression=yes

[Files]
Source: "login.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "utilisateurs.db"; DestDir: "{app}"; Flags: ignoreversion
; ajoute ici les autres fichiers si tu en as (ex : images, .dll, .txt, etc.)
; Source: "image.png"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\PlanningPharma"; Filename: "{app}\login.exe"
Name: "{userdesktop}\PlanningPharma"; Filename: "{app}\login.exe"

[Run]
Filename: "{app}\login.exe"; Description: "Lancer PlanningPharma"; Flags: nowait postinstall skipifsilent
