SetRegView 64
WriteRegStr HKCU "Software\RegisteredApplications" "Aegis" "Software\Clients\StartMenuInternet\Aegis\Capabilities"
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis" "" "Aevora"
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis\DefaultIcon" "" '"$INSTDIR\aegis.ico",0'
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis\shell\open\command" "" '"$INSTDIR\pythonw.exe" "$INSTDIR\start.py"'
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis\Capabilities" "ApplicationName" "Aevora"
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis\Capabilities" "ApplicationDescription" "Browse web links with Aevora Browser"
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis\Capabilities" "ApplicationIcon" '"$INSTDIR\aegis.ico",0'
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis\Capabilities\Startmenu" "StartMenuInternet" "Aegis"
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis\Capabilities\URLAssociations" "http" "AegisPreview.URL"
WriteRegStr HKCU "Software\Clients\StartMenuInternet\Aegis\Capabilities\URLAssociations" "https" "AegisPreview.URL"
WriteRegStr HKCU "Software\Classes\AegisPreview.URL" "" "Aevora web link"
WriteRegStr HKCU "Software\Classes\AegisPreview.URL" "URL Protocol" ""
WriteRegStr HKCU "Software\Classes\AegisPreview.URL\Application" "ApplicationName" "Aevora"
WriteRegStr HKCU "Software\Classes\AegisPreview.URL\Application" "ApplicationIcon" '"$INSTDIR\aegis.ico",0'
WriteRegStr HKCU "Software\Classes\AegisPreview.URL\DefaultIcon" "" '"$INSTDIR\aegis.ico",0'
WriteRegStr HKCU "Software\Classes\AegisPreview.URL\shell\open\command" "" '"$INSTDIR\pythonw.exe" "$INSTDIR\start.py" "%1"'
