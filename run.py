#!/usr/bin/env python3
import subprocess
import sys

def install_requirements():
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def run_server():
    subprocess.run([sys.executable, "main.py"])

if __name__ == "__main__":
    print("Installing requirements...")
    install_requirements()
    print("Starting server...")
    run_server()
