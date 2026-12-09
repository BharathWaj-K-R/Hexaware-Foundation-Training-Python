$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
py -m unittest discover -s test -p "Test*.py" -v
