; Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
; SPDX-License-Identifier: MIT

; The portable installer (since release 9.77), built by build_exe.py with Inno Setup 6:
;
;     ISCC.exe /DAppVersion=9.77 /DSourceDir=dist\SimpleIRC-9.77 /DOutputDir=dist installer-portable.iss
;
; It makes dist\SimpleIRC-9.77-portable-setup.exe. That asks for a folder, such as one on a
; USB stick, and puts the program there with portable.txt, so everything it keeps stays in
; that folder (settings\paths.py). Windows is told nothing about it: no permission to ask
; for, no Start menu, no entry in the installed apps. To remove it, delete the folder.
;
; It is not a choice inside installer.iss, because that one asks Windows for permission
; before its first page, and knows about the copy already installed.

#ifndef AppVersion
  #error Give the version: /DAppVersion=9.77
#endif
#ifndef SourceDir
  #error Give the release folder: /DSourceDir=dist\SimpleIRC-9.77
#endif
#ifndef OutputDir
  #define OutputDir "dist"
#endif

[Setup]
; Not the AppId in installer.iss: this must never be taken for the installed copy.
AppId={{B0D5A7C4-3E96-4F18-A2C7-91D64E0B5F28}
AppName=Simple IRC Client Portable
AppVersion={#AppVersion}
AppVerName=Simple IRC Client Portable {#AppVersion}
AppPublisher=SympleIRC
VersionInfoVersion={#AppVersion}
DefaultDirName={userdocs}\Simple IRC Client Portable
; Asked in NextButtonClick below, in words that fit a portable copy.
DirExistsWarning=no
DisableDirPage=no
DisableProgramGroupPage=yes
Uninstallable=no
UsePreviousAppDir=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#OutputDir}
OutputBaseFilename=SimpleIRC-{#AppVersion}-portable-setup
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
ShowLanguageDialog=no

[Messages]
WizardSelectDir=Choose a folder
SelectDirDesc=Where should the portable copy go?
SelectDirLabel3=The program and everything it keeps, such as your settings, go in this folder. It can be on a USB stick.
SelectDirBrowseLabel=Type the folder, or choose Browse. Then choose Next.
ReadyLabel1=Setup is ready to make the portable copy.
FinishedHeadingLabel=The portable copy is ready
FinishedLabelNoIcons=To start it, open SimpleIRC.exe in the folder you chose.%n%nSaved passwords open only in the Windows account that saved them. On another computer, type them again.
FinishedLabel=To start it, open SimpleIRC.exe in the folder you chose.%n%nSaved passwords open only in the Windows account that saved them. On another computer, type them again.

[Files]
; First, so the program is never there without it. If you put your own there, it is kept.
Source: "tools\portable\portable.txt"; DestDir: "{app}"; Flags: onlyifdoesntexist
Source: "{#SourceDir}\SimpleIRC.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\USER-GUIDE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\RELEASE-NOTES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\LICENSE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\THIRD-PARTY-NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs createallsubdirs

[Run]
Filename: "{app}\SimpleIRC.exe"; Description: "Start Simple IRC Client now"; Flags: nowait postinstall skipifsilent

[Code]
// Whether anything in Folder matches Pattern, such as unins*.exe.
function Holds(Folder, Pattern: String): Boolean;
var
  Found: TFindRec;
begin
  Result := False;
  if FindFirst(AddBackslash(Folder) + Pattern, Found) then
  try
    repeat
      if (Found.Name <> '.') and (Found.Name <> '..') then
        Result := True;
    until Result or not FindNext(Found);
  finally
    FindClose(Found);
  end;
end;

// Whether files can be put in Folder. A folder made only to find out is taken away again.
function CanWrite(Folder: String): Boolean;
var
  Made: Boolean;
  Trial: String;
begin
  Made := not DirExists(Folder);
  Result := ForceDirectories(Folder);
  if Result then
  begin
    Trial := AddBackslash(Folder) + 'simple-irc-setup-trial.tmp';
    Result := SaveStringToFile(Trial, 'trial', False);
    DeleteFile(Trial);
  end;
  if Made then
    RemoveDir(Folder);
end;

// The folder is checked when you choose Next, so you can choose another straight away.
function NextButtonClick(CurPageID: Integer): Boolean;
var
  Folder, Question: String;
begin
  Result := True;
  if CurPageID <> wpSelectDir then
    Exit;
  Folder := WizardDirValue;
  // portable.txt beside the installed copy would hide its settings from it.
  if Holds(Folder, 'unins*.exe') then
  begin
    SuppressibleMsgBox('A program is installed in this folder, so a portable copy cannot go here. ' +
                       'Choose another folder.', mbError, MB_OK, IDOK);
    Result := False;
    Exit;
  end;
  if not CanWrite(Folder) then
  begin
    SuppressibleMsgBox('Windows does not let you put files in this folder. Choose another folder.',
                       mbError, MB_OK, IDOK);
    Result := False;
    Exit;
  end;
  if FileExists(AddBackslash(Folder) + 'portable.txt') then
    Question := 'There is a portable copy in this folder already. Update it to version {#AppVersion}? ' +
                'Your settings are kept.'
  else if FileExists(AddBackslash(Folder) + 'SimpleIRC.exe') then
    Question := 'There is a copy of Simple IRC Client in this folder that is not portable. ' +
                'Make it portable? It then starts with new settings. The old ones stay in your Windows account.'
  else if Holds(Folder, '*') then
    Question := 'There are other files in this folder. Put the portable copy here with them?'
  else
    Exit;
  Result := SuppressibleMsgBox(Question, mbConfirmation, MB_YESNO, IDYES) = IDYES;
end;
