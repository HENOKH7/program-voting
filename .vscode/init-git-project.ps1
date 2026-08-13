param(
  [string]$RepoName = $(Split-Path -Leaf (Get-Location)),
  [switch]$CreateRemote,
  [ValidateSet("public","private")]
  [string]$Visibility = "public"
)

function Find-GitExe {
  $cmd = (Get-Command git -ErrorAction SilentlyContinue).Source
  if ($cmd) { return $cmd }

  $candidates = @("C:\\Program Files\\Git\\cmd\\git.exe","C:\\Program Files (x86)\\Git\\cmd\\git.exe","C:\\Progra~1\\Git\\cmd\\git.exe","C:\\Program Files\\Git\\bin\\git.exe")
  foreach ($p in $candidates) {
    if (Test-Path $p) { return $p }
  }
  return $null
}

function Find-GhExe {
  $cmd = (Get-Command gh -ErrorAction SilentlyContinue).Source
  if ($cmd) { return $cmd }

  $candidates = @(
    "C:\\Program Files\\GitHub CLI\\gh.exe",
    "C:\\Program Files (x86)\\GitHub CLI\\gh.exe",
    "C:\\Progra~1\\GitHub CLI\\gh.exe",
    "C:\\Users\\$env:USERNAME\\AppData\\Local\\Microsoft\\WindowsApps\\gh.exe"
  )

  foreach ($p in $candidates) {
    if (Test-Path $p) { return $p }
  }

  return $null
}

$gitExe = Find-GitExe
if (-not $gitExe) {
  Write-Error "Git tidak ditemukan. Pastikan Git terinstal dan dapat dijalankan."; exit 1
}

Write-Host "Menggunakan git di: $gitExe"

if (-not (Test-Path .git)) {
  Write-Host "Inisialisasi repository lokal..."
  & $gitExe init
} else {
  Write-Host ".git sudah ada, melewati git init."
}

if (-not (Test-Path .gitignore)) {
  @"
.venv/
.streamlit/
__pycache__/
*.pyc
db.sqlite3
.env
.DS_Store
"@ | Out-File -Encoding utf8 .gitignore
  Write-Host "Menambahkan .gitignore default."
} else {
  Write-Host ".gitignore sudah ada, melewati pembuatan."
}

& $gitExe add -A
try {
  & $gitExe commit -m "Initial commit" -q
  Write-Host "Commit awal dibuat." 
} catch {
  Write-Host "Tidak ada perubahan baru untuk di-commit atau commit gagal: $($_.Exception.Message)"
}

if ($CreateRemote) {
  $originUrl = & $gitExe remote get-url origin 2>$null
  $ghPath = Find-GhExe
  if (-not $ghPath) {
    Write-Warning "GitHub CLI (gh) tidak ditemukan. Install gh untuk fitur pembuatan remote otomatis."
    exit 1
  }

  Write-Host "Menggunakan gh di: $ghPath"
  if ($originUrl) {
    Write-Host "Remote origin sudah ada: $originUrl"
    & $gitExe push -u origin HEAD
    Write-Host "Push ke remote yang sudah ada selesai."
  } else {
    Write-Host "Membuat repository di GitHub dengan nama '$RepoName' (visibility: $Visibility) dan push..."
    $args = @('repo','create',$RepoName,"--$Visibility","--source=.","--remote=origin","--push")
    $proc = Start-Process -FilePath $ghPath -ArgumentList $args -NoNewWindow -Wait -PassThru
    if ($proc.ExitCode -eq 0) { Write-Host "Remote dibuat dan push selesai." } else { Write-Warning "Gagal membuat remote lewat gh (exit $($proc.ExitCode))." }
  }
}

Write-Host "Selesai."
