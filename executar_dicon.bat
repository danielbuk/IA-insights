@echo off
chcp 65001 >nul
title Sistema DICON - IA + Predição + WhatsApp

echo.
echo ============================================================
echo    🚀 SISTEMA COMPLETO DICON - IA + PREDIÇÃO + WHATSAPP
echo ============================================================
echo.
echo 📊 Análise preditiva de vendas com Machine Learning
echo 🧠 Insights estratégicos com IA (Google Gemini)
echo 📱 Geração automática de mensagens para WhatsApp
echo.
echo ============================================================
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERRO: Python não encontrado!
    echo.
    echo 📥 Instale o Python em: https://python.org
    echo 📋 Certifique-se de marcar "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo ✅ Python encontrado!
echo.

REM Verificar se requirements estão instalados
echo 🔍 Verificando dependências...
pip show pandas >nul 2>&1
if errorlevel 1 (
    echo.
    echo ⚠️ Dependências não instaladas. Instalando...
    echo.
    pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ❌ ERRO: Falha ao instalar dependências!
        echo.
        pause
        exit /b 1
    )
    echo.
    echo ✅ Dependências instaladas com sucesso!
    echo.
) else (
    echo ✅ Dependências já instaladas!
    echo.
)

REM Executar sistema
echo 🚀 Iniciando Sistema DICON...
echo.
python sistema_completo_dicon.py

echo.
echo ============================================================
echo ✅ Sistema DICON finalizado!
echo ============================================================
echo.
pause
