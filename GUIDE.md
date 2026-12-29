# Mini Market: setup and APK build (Windows 10 + WSL2)

## 1. Install Ubuntu 24.04 (PowerShell as Administrator)

    wsl --install -d Ubuntu-24.04

Already have Ubuntu? Run `lsb_release -a` inside it. Use 24.04 for these steps.

## 2. System packages (Ubuntu terminal)

    sudo apt update
    sudo apt install -y git zip unzip openjdk-17-jdk python3-pip python3-venv \
      python3-virtualenv autoconf libtool pkg-config zlib1g-dev libncurses5-dev \
      libncursesw5-dev libtinfo6 cmake libffi-dev libssl-dev automake autopoint gettext

## 3. Python environment

Ubuntu 24.04 already has Python 3.12. Do not install another version.

    python3 -m venv ~/kivyenv
    source ~/kivyenv/bin/activate
    pip install buildozer==1.6.0 setuptools cython==0.29.34

## 4. Copy the project into Linux

Put `main.py` and `buildozer.spec` in Windows Downloads, then:

    mkdir ~/minimarket
    cp /mnt/c/Users/pc/Downloads/main.py /mnt/c/Users/pc/Downloads/buildozer.spec ~/minimarket/
    cd ~/minimarket

Build here, not under `/mnt/c`.
You do not need your manually downloaded SDK: Buildozer downloads its own SDK and NDK.
Do not run `buildozer init`, because the spec file is already there.

## 5. Build

    buildozer -v android debug
    cp bin/*.apk /mnt/c/Users/pc/Downloads/

The first build needs good internet and can take a long time.
Copy the APK to your phone, tap it and allow installing from that source.

## Optional: preview on Windows first

With Python 3.12 installed on Windows:

    py -3.12 -m venv kivytest
    kivytest\Scripts\activate
    pip install kivy==2.3.1
    python main.py

## If it fails

- Build error: scroll up to the first `error` line, not the last one.
- After changing `requirements`: run `buildozer android clean`, then build again.
- App closes on the phone: enable USB debugging, install Android platform-tools on Windows,
  then run `adb logcat -s python` and open the app. The traceback shows the cause.
