<#
 Apply GPM_v101_win11.ips to YOUR OWN copy of GPM.EXE (English v1.01, 1,514,896 bytes).
 Never touches the input: writes a patched copy.  Usage:
   .\apply_patch.ps1 -Source E:\Games\GPM\GPM.EXE -Patch .\GPM_v101_win11.ips -Output E:\Games\GPM\GPM_patched.EXE
#>
param(
  [Parameter(Mandatory)] [string]$Source,
  [Parameter(Mandatory)] [string]$Patch,
  [Parameter(Mandatory)] [string]$Output
)
$ErrorActionPreference = 'Stop'
$expected = '7CB19C22A8F5E68601300A5824D0048189680B890FDFD2C06291A85483F7D697'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Source).Hash -ne $expected) { throw "Source is not the original GPM.EXE v1.01 (SHA-256 mismatch)." }
if ((Resolve-Path -LiteralPath $Source).Path -eq [IO.Path]::GetFullPath($Output)) { throw "Output must differ from Source." }
$d = [IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $Source).Path)
$p = [IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $Patch).Path)
if ([Text.Encoding]::ASCII.GetString($p, 0, 5) -ne 'PATCH') { throw 'Not an IPS file.' }
$i = 5
while ($true) {
  if ([Text.Encoding]::ASCII.GetString($p, $i, 3) -eq 'EOF') { break }
  $off  = ([int]$p[$i] * 65536) + ([int]$p[$i+1] * 256) + [int]$p[$i+2]
  $size = ([int]$p[$i+3] * 256) + [int]$p[$i+4]
  $i += 5
  if ($size -eq 0) { throw 'RLE records are not supported by this script.' }
  [Array]::Copy($p, $i, $d, $off, $size)
  $i += $size
}
[IO.File]::WriteAllBytes([IO.Path]::GetFullPath($Output), $d)
"Wrote $Output  SHA-256 $((Get-FileHash -Algorithm SHA256 -LiteralPath $Output).Hash)"
