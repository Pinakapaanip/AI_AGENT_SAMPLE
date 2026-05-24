Set oWS = WScript.CreateObject("WScript.Shell")
strDesktop = oWS.SpecialFolders("Desktop")
Set oLink = oWS.CreateShortcut(strDesktop & "\🤖 Run AI Desktop App.lnk")
oLink.TargetPath = WScript.ScriptFullName.Replace("CREATE_DESKTOP_SHORTCUT.vbs", "RUN_DESKTOP_APP.bat")
oLink.WorkingDirectory = WScript.ScriptFullName.Replace("\CREATE_DESKTOP_SHORTCUT.vbs", "")
oLink.Description = "Start the AI Operating System Desktop App"
oLink.WindowStyle = 1
oLink.Save

MsgBox "✅ Desktop shortcut created! You can now run the app from your desktop.", 0, "Success"
