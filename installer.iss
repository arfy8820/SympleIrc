; Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
; SPDX-License-Identifier: MIT

; The installer (since release 2.0), built by build_exe.py with Inno Setup 6:
;
;     ISCC.exe /DAppVersion=9.13 /DSourceDir=dist\SimpleIRC-9.13 /DOutputDir=dist installer.iss
;
; It makes dist\SimpleIRC-9.13-setup.exe. That asks whether to install for everyone
; (Program Files, which Windows asks you to allow) or only for you, adds the
; program and its user guide to the Start menu, and a desktop shortcut only if
; you tick it. Windows' installed apps list uninstalls it, and asks whether to
; remove your settings in AppData\SimpleIRC too; the answer at first is No.

#ifndef AppVersion
  #error Give the version: /DAppVersion=9.13
#endif
#ifndef SourceDir
  #error Give the release folder: /DSourceDir=dist\SimpleIRC-9.13
#endif
#ifndef OutputDir
  #define OutputDir "dist"
#endif

[Setup]
; Never change AppId: it is how Windows knows a new version replaces the old one.
AppId={{6F3C1E52-8B0A-4D7E-9C41-2A5B7E9D0F13}
AppName=Simple IRC Client
AppVersion={#AppVersion}
AppVerName=Simple IRC Client {#AppVersion}
AppPublisher=SympleIRC
VersionInfoVersion={#AppVersion}
DefaultDirName={autopf}\Simple IRC Client
DefaultGroupName=Simple IRC Client
DisableProgramGroupPage=yes
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog commandline
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#OutputDir}
OutputBaseFilename=SimpleIRC-{#AppVersion}-setup
UninstallDisplayName=Simple IRC Client
UninstallDisplayIcon={app}\SimpleIRC.exe
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
ShowLanguageDialog=no

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"; Flags: unchecked

[Files]
Source: "{#SourceDir}\SimpleIRC.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\USER-GUIDE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\RELEASE-NOTES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\LICENSE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\THIRD-PARTY-NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Simple IRC Client"; Filename: "{app}\SimpleIRC.exe"
; The guide is Markdown (release 9.13). Notepad opens it, as Windows may have no program
; for .md files and would ask which to use.
Name: "{autoprograms}\Simple IRC Client user guide"; Filename: "{win}\notepad.exe"; Parameters: """{app}\USER-GUIDE.md"""
Name: "{autodesktop}\Simple IRC Client"; Filename: "{app}\SimpleIRC.exe"; Tasks: desktopicon

[InstallDelete]
; The documents were plain text before release 9.13; upgrading takes the old copies away.
Type: files; Name: "{app}\USER-GUIDE.txt"
Type: files; Name: "{app}\RELEASE-NOTES.txt"
Type: files; Name: "{app}\LICENSE.txt"
Type: files; Name: "{app}\THIRD-PARTY-NOTICES.txt"

[Run]
Filename: "{app}\SimpleIRC.exe"; Description: "Start Simple IRC Client now"; Flags: nowait postinstall skipifsilent
; Release 9.37: /update runs this installer quietly with /startagain=1, and the program starts again after.
Filename: "{app}\SimpleIRC.exe"; Flags: nowait runasoriginaluser; Check: StartAgain

[Code]
// Release 9.38: this runs once Windows has allowed the installer. The program, still open,
// looks for this name (update_check.py, BEGUN_MUTEX) and closes only then.
function InitializeSetup: Boolean;
begin
  if ExpandConstant('{param:startagain|0}') = '1' then
    CreateMutex('SimpleIRC-update-begun');
  Result := True;
end;

// Release 9.37: only a quiet update from /update starts the program again by itself.
function StartAgain: Boolean;
begin
  Result := WizardSilent and (ExpandConstant('{param:startagain|0}') = '1');
end;

// Your settings, sounds, scripts and chat logs are in AppData\SimpleIRC (settings\paths.py),
// not in the program's folder. They are removed only if you say so, and never when
// uninstalling without questions (/SILENT or /VERYSILENT).
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Folder: String;
begin
  if (CurUninstallStep = usPostUninstall) and not UninstallSilent then
  begin
    Folder := ExpandConstant('{userappdata}\SimpleIRC');
    if DirExists(Folder) then
      if MsgBox('Also remove your settings, sounds, scripts and chat logs?' + #13#10 + #13#10 +
                'They are in ' + Folder + '. Choose No to keep them for next time.',
                mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        DelTree(Folder, True, True, True);
  end;
end;
