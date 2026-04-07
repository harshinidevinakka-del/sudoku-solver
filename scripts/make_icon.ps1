Add-Type -AssemblyName System.Drawing

$root = Split-Path -Parent $PSScriptRoot
$assetsDir = Join-Path $root "assets"
if (-not (Test-Path $assetsDir)) {
    New-Item -ItemType Directory -Path $assetsDir | Out-Null
}

$iconPath = Join-Path $assetsDir "app_icon.ico"
$size = 256
$bitmap = New-Object System.Drawing.Bitmap $size, $size
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
$graphics.Clear([System.Drawing.ColorTranslator]::FromHtml("#0D0D0F"))

$accent = [System.Drawing.ColorTranslator]::FromHtml("#00D4FF")
$accent2 = [System.Drawing.ColorTranslator]::FromHtml("#FF6B35")
$muted = [System.Drawing.ColorTranslator]::FromHtml("#1A1A20")
$white = [System.Drawing.ColorTranslator]::FromHtml("#F0F0FF")

$graphics.FillRectangle((New-Object System.Drawing.SolidBrush $muted), 16, 16, 224, 224)
$outerPen = New-Object System.Drawing.Pen $accent, 8
$innerPen = New-Object System.Drawing.Pen $accent, 4
$graphics.DrawRectangle($outerPen, 16, 16, 224, 224)

foreach ($offset in 1, 2) {
    $graphics.DrawLine($innerPen, 16 + 74 * $offset, 16, 16 + 74 * $offset, 240)
    $graphics.DrawLine($innerPen, 16, 16 + 74 * $offset, 240, 16 + 74 * $offset)
}

$fontBig = New-Object System.Drawing.Font("Segoe UI", 50, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$fontSmall = New-Object System.Drawing.Font("Segoe UI", 28, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$brushAccent = New-Object System.Drawing.SolidBrush $accent
$brushAccent2 = New-Object System.Drawing.SolidBrush $accent2
$brushWhite = New-Object System.Drawing.SolidBrush $white

$format = New-Object System.Drawing.StringFormat
$format.Alignment = [System.Drawing.StringAlignment]::Center
$format.LineAlignment = [System.Drawing.StringAlignment]::Center

$graphics.DrawString("5", $fontBig, $brushWhite, (New-Object System.Drawing.RectangleF 22, 18, 68, 68), $format)
$graphics.DrawString("3", $fontBig, $brushAccent2, (New-Object System.Drawing.RectangleF 96, 18, 68, 68), $format)
$graphics.DrawString("7", $fontBig, $brushAccent, (New-Object System.Drawing.RectangleF 170, 18, 68, 68), $format)
$graphics.DrawString("1", $fontSmall, $brushAccent, (New-Object System.Drawing.RectangleF 22, 92, 68, 68), $format)
$graphics.DrawString("9", $fontSmall, $brushWhite, (New-Object System.Drawing.RectangleF 96, 92, 68, 68), $format)
$graphics.DrawString("6", $fontSmall, $brushAccent2, (New-Object System.Drawing.RectangleF 170, 166, 68, 68), $format)

$icon = [System.Drawing.Icon]::FromHandle($bitmap.GetHicon())
$stream = [System.IO.File]::Create($iconPath)
$icon.Save($stream)
$stream.Close()

$graphics.Dispose()
$bitmap.Dispose()
$outerPen.Dispose()
$innerPen.Dispose()
$fontBig.Dispose()
$fontSmall.Dispose()
$brushAccent.Dispose()
$brushAccent2.Dispose()
$brushWhite.Dispose()
$icon.Dispose()

Write-Output "Created $iconPath"
