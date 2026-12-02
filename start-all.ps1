#Requires -Version 5.1
<#
.SYNOPSIS
    链控 · 三端一键启动脚本（API + PC 管理端 + 移动端 H5）

.DESCRIPTION
    按顺序完成：环境自检 -> 依赖自检 -> 端口占用检查 -> 分别在新窗口拉起三个服务。
    每个服务运行在独立 cmd 窗口中，关闭对应窗口即可停止该服务。

.PARAMETER ApiHost
    API 监听地址，默认 127.0.0.1（仅本机访问）；真机联调可传 0.0.0.0。

.PARAMETER ApiPort
    API 端口，默认 8000。

.PARAMETER InstallDeps
    缺少依赖时自动执行 npm install / pip install -r requirements.txt。

.PARAMETER NoOpen
    启动后不自动打开浏览器。

.EXAMPLE
    .\start-all.ps1

.EXAMPLE
    .\start-all.ps1 -ApiHost 0.0.0.0 -NoOpen
#>
[CmdletBinding()]
param(
    [string]$ApiHost = '127.0.0.1',
    [int]$ApiPort = 8000,
    [switch]$InstallDeps,
    [switch]$NoOpen
)

$ErrorActionPreference = 'Stop'

$Root   = $PSScriptRoot
$ApiDir = Join-Path $Root 'api'
$PcDir  = Join-Path $Root 'pc'
$AppDir = Join-Path $Root 'app'

$AppPort = 5173
$PcPort  = 5174

function Write-Step { param([string]$Message) Write-Host "`n[步骤] $Message" -ForegroundColor Cyan }
function Write-Ok   { param([string]$Message) Write-Host "  √ $Message" -ForegroundColor Green }
function Write-Warn { param([string]$Message) Write-Host "  ! $Message" -ForegroundColor Yellow }
function Write-Err  { param([string]$Message) Write-Host "  × $Message" -ForegroundColor Red }

function Get-PortOwners {
    # 不按状态过滤：某些进程的 socket 会停在 CLOSED/Bound，仍会阻止新进程绑定（报 WinError 10013）
    param([int]$Port)
    $pids = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty OwningProcess -Unique |
        Where-Object { $_ -and $_ -ne 0 }
    foreach ($procId in $pids) {
        $info = Get-CimInstance Win32_Process -Filter "ProcessId=$procId" -ErrorAction SilentlyContinue
        [pscustomobject]@{
            Pid         = $procId
            Name        = if ($info) { $info.Name } else { '未知进程' }
            CommandLine = if ($info) { $info.CommandLine } else { '' }
            Executable  = if ($info) { $info.ExecutablePath } else { '' }
        }
    }
}

function Wait-Http {
    param([string]$Url, [int]$TimeoutSec = 60)
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $deadline) {
        try {
            $resp = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
            if ($resp.StatusCode -ge 200 -and $resp.StatusCode -lt 500) { return $true }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

function Get-LanIp {
    try {
        $ip = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction Stop |
            Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } |
            Select-Object -First 1 -ExpandProperty IPAddress
        return $ip
    } catch {
        return $null
    }
}

Write-Host '==================================================' -ForegroundColor Magenta
Write-Host '   链控 · 产品全链路溯源   三端一键启动' -ForegroundColor Magenta
Write-Host '==================================================' -ForegroundColor Magenta
Write-Host "   项目根目录：$Root"

# ---------- 1. 环境自检 ----------
Write-Step '环境自检'

$node = Get-Command node -ErrorAction SilentlyContinue
$npm  = Get-Command npm  -ErrorAction SilentlyContinue
if (-not $node -or -not $npm) {
    Write-Err '未检测到 Node.js / npm，请先安装 Node.js 18+ 并重新打开终端'
    exit 1
}
Write-Ok "Node.js $((& node -v).Trim())  /  npm $((& npm -v).Trim())"

$py = Join-Path $ApiDir '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) {
    Write-Err "未找到虚拟环境：$py"
    Write-Warn "请先在 api 目录创建并安装依赖：python -m venv .venv 然后 .venv\Scripts\python -m pip install -r requirements.txt"
    exit 1
}
Write-Ok 'api 虚拟环境正常'

& $py -c 'import fastapi, uvicorn' 2>$null
if ($LASTEXITCODE -ne 0) {
    if ($InstallDeps) {
        Write-Warn '未检测到 fastapi / uvicorn，开始安装后端依赖…'
        & $py -m pip install -r (Join-Path $ApiDir 'requirements.txt')
        if ($LASTEXITCODE -ne 0) { Write-Err '后端依赖安装失败'; exit 1 }
        Write-Ok '后端依赖安装完成'
    } else {
        Write-Err '后端依赖缺失，请执行：api\.venv\Scripts\python -m pip install -r api\requirements.txt（或加 -InstallDeps 自动安装）'
        exit 1
    }
} else {
    Write-Ok '后端依赖完整'
}

# ---------- 2. 前端依赖自检 ----------
Write-Step '前端依赖自检'

$frontends = @(
    @{ Name = 'PC 管理端'; Dir = $PcDir },
    @{ Name = '移动端 App'; Dir = $AppDir }
)

foreach ($fe in $frontends) {
    $nodeModules = Join-Path $fe.Dir 'node_modules'
    if (Test-Path $nodeModules) {
        Write-Ok "$($fe.Name) node_modules 已存在"
        continue
    }
    if ($InstallDeps) {
        Write-Warn "$($fe.Name) 缺少 node_modules，开始 npm install…"
        Push-Location $fe.Dir
        try {
            & npm install
            if ($LASTEXITCODE -ne 0) { throw "npm install 失败：$($fe.Name)" }
        } finally {
            Pop-Location
        }
        Write-Ok "$($fe.Name) 依赖安装完成"
    } else {
        Write-Err "$($fe.Name) 缺少 node_modules，请执行：cd $($fe.Dir); npm install（或加 -InstallDeps 自动安装）"
        exit 1
    }
}

# ---------- 3. 端口占用检查 ----------
Write-Step '端口占用检查'

$targets = @(
    @{ Name = 'API';        Port = $ApiPort },
    @{ Name = '移动端 H5';  Port = $AppPort },
    @{ Name = 'PC 管理端';  Port = $PcPort }
)

$busy = @()
foreach ($t in $targets) {
    $owners = @(Get-PortOwners -Port $t.Port)
    if ($owners.Count -eq 0) {
        Write-Ok "端口 $($t.Port) 可用（$($t.Name)）"
        continue
    }
    $busy += "$($t.Name) :$($t.Port)"
    Write-Warn "端口 $($t.Port) 已被占用（$($t.Name)），占用进程："
    foreach ($o in $owners) {
        $exe = if ($o.Executable) { $o.Executable } else { $o.Name }
        Write-Warn "    PID $($o.Pid)  $exe"
        if ($o.CommandLine) {
            Write-Warn "    命令行：$($o.CommandLine)"
        }
    }
}

if ($busy.Count -gt 0) {
    Write-Warn "冲突端口：$($busy -join '，')"
    Write-Warn '若确认是遗留进程，可执行：Stop-Process -Id <PID> -Force'
    Write-Warn "若该端口属于其他项目，可改用其他端口启动本脚本，例如：.\start-all.ps1 -ApiPort 8001"
    Write-Err '为避免端口漂移导致跨域/接口地址不一致，本次启动已中止'
    exit 1
}

# ---------- 4. 启动三个服务 ----------
Write-Step '启动三端服务'

$services = @(
    @{
        Title  = '链控 · API (:8000)'
        Dir    = $ApiDir
        Cmd    = '"' + $py + '" -m uvicorn app.main:app --reload --host ' + $ApiHost + ' --port ' + $ApiPort
        Url    = "http://127.0.0.1:$ApiPort/health"
        Label  = "API 后端        http://127.0.0.1:$ApiPort/docs"
    },
    @{
        Title  = '链控 · PC 管理端 (:5174)'
        Dir    = $PcDir
        Cmd    = 'npm run dev'
        Url    = "http://127.0.0.1:$PcPort/"
        Label  = "PC 管理端       http://localhost:$PcPort"
    },
    @{
        Title  = '链控 · 移动端 H5 (:5173)'
        Dir    = $AppDir
        Cmd    = 'npm run dev:h5'
        Url    = "http://127.0.0.1:$AppPort/"
        Label  = "移动端 H5       http://localhost:$AppPort"
    }
)

foreach ($svc in $services) {
    $full = "chcp 65001>nul & title $($svc.Title) & cd /d `"$($svc.Dir)`" & $($svc.Cmd)"
    Start-Process -FilePath 'cmd.exe' -ArgumentList '/k', $full -WorkingDirectory $svc.Dir | Out-Null
    Write-Ok "$($svc.Title) 已在新窗口启动"
}

# ---------- 5. 等待服务就绪 ----------
Write-Step '等待服务就绪（最长 60 秒）'

$ready = @{}
foreach ($svc in $services) {
    $ok = Wait-Http -Url $svc.Url -TimeoutSec 60
    $ready[$svc.Title] = $ok
    if ($ok) {
        Write-Ok "$($svc.Title) 已就绪"
    } else {
        Write-Warn "$($svc.Title) 未在 60 秒内响应，请查看对应窗口日志"
    }
}

# ---------- 6. 汇总 ----------
$lanIp = Get-LanIp

Write-Host "`n==================================================" -ForegroundColor Magenta
Write-Host '   启动完成，服务地址：' -ForegroundColor Magenta
Write-Host '==================================================' -ForegroundColor Magenta
Write-Host "   API 文档        http://127.0.0.1:$ApiPort/docs"
Write-Host "   API 健康检查    http://127.0.0.1:$ApiPort/health"
Write-Host "   PC 管理端       http://localhost:$PcPort"
Write-Host "   移动端 H5       http://localhost:$AppPort"
if ($lanIp) {
    Write-Host "   H5 局域网访问   http://${lanIp}:$AppPort" -ForegroundColor DarkGray
    if ($ApiHost -eq '0.0.0.0') {
        Write-Host "   API 局域网访问  http://${lanIp}:$ApiPort" -ForegroundColor DarkGray
    }
}
Write-Host "`n   提示：关闭对应的命令窗口即可停止该端服务" -ForegroundColor Yellow

if (-not $NoOpen) {
    if ($ready['链控 · PC 管理端 (:5174)']) { Start-Process "http://localhost:$PcPort" | Out-Null }
    if ($ready['链控 · 移动端 H5 (:5173)']) { Start-Process "http://localhost:$AppPort" | Out-Null }
}

if ($ready.Values -contains $false) {
    exit 2
}
