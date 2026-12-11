@echo off
setlocal
if not exist .venv (
  py -3 -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if "%SKILLS_SESSION_SECRET%"=="" (
  for /f "delims=" %%i in ('python -c "import secrets; print(secrets.token_urlsafe(48))"') do set SKILLS_SESSION_SECRET=%%i
)
python -m uvicorn app:app --reload
