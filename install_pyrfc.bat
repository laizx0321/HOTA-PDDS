@echo off
set SAPNWRFC_HOME=D:\111\win-nwrfc750P_6-70002755\nwrfcsdk
set PATH=%PATH%;D:\111\win-nwrfc750P_6-70002755\nwrfcsdk\lib
echo SAPNWRFC_HOME=%SAPNWRFC_HOME%
C:\Users\laizx\AppData\Local\Programs\Python\Python312\python.exe -m pip install git+https://github.com/SAP/PyRFC.git
pause
