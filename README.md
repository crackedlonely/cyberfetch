# cyberfetch

A cyberpunk system dashboard for your terminal. Device, battery, RAM, storage, uptime and IP in neon colors with a glitch banner.

Built for Termux, works on Linux too.

## Install

```bash
git clone https://github.com/crackedlonely/cyberfetch.git
cd cyberfetch
python cyberfetch.py
```

Run it by name from anywhere:

```bash
echo "alias cyber='python ~/cyberfetch/cyberfetch.py'" >> ~/.bashrc
source ~/.bashrc
cyber
```

Battery reading in Termux uses `termux-battery-status` (install the Termux:API app + `pkg install termux-api`).

## License

MIT — see [LICENSE](LICENSE).
