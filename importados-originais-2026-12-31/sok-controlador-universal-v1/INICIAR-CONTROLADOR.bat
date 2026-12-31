@echo off
chcp 65001 >nul
title S.O.K. - Controlador Universal KORVIL
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel%==0 (
  python controlador_universal.py
) else (
  where py >nul 2>nul
  if %errorlevel%==0 (
    py controlador_universal.py
  ) else (
    echo Python nao encontrado. Instale o Python 3 em https://www.python.org/downloads/
    echo marcando a opcao "Add python.exe to PATH", depois abra este arquivo de novo.
    pause
  )
)
pause
