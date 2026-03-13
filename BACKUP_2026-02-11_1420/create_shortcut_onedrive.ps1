$WshShell = New-Object -comObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("C:\Users\kanna\OneDrive\Desktop\Premium_Resume_App.lnk")
$Shortcut.TargetPath = "cmd.exe"
$Shortcut.Arguments = "/c start http://localhost:9091 && cd /d ""c:\Users\kanna\PREMIUM TOP RATING RESUME"" && python app.py"
$Shortcut.IconLocation = "shell32.dll,43"  # Star icon
$Shortcut.Save()
