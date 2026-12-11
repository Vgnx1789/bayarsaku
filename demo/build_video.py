#!/usr/bin/env python3
"""Build the BayarSaku demo video (<=3 min) from live screenshots + narration."""
import subprocess, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(ROOT, "demo")
W, H = 1280, 720
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

SEGMENTS = [
    ("title", None, "BayarSaku",
     "Pay with any Solana token. Priced in rupiah.",
     "This is BayarSaku. In Indonesia, prices live in rupiah, and small merchants will never quote in crypto. But customers already hold Solana tokens they cannot spend."),
    ("invoice", "screenshots/01-invoice.png", "Step 1: merchant prices in rupiah",
     "Live CoinGecko quote, Solana Pay QR, 60-second window",
     "The merchant just types the price. Nasi campur, twenty-five thousand rupiah. BayarSaku quotes one point three five USDC at the live CoinGecko rate, and renders a Solana Pay QR."),
    ("wallet", "screenshots/02-demo-flow.png", "Step 2: pay with what you hold",
     "Real on-chain balances, every token valued in rupiah",
     "The customer pastes a wallet address. Read only, no private key. BayarSaku reads the real balances on Solana mainnet, and prices every token in rupiah with CoinGecko, including BONK, WIF and JUP."),
    ("verdict", "screenshots/02-demo-flow.png", "One clear answer, safety-checked",
     "Mint authority + 24h move checked before quoting",
     "Tap BONK, and the answer is one sentence. Pay seven hundred twenty-six thousand BONK for the bill. Before quoting, it checks the mint authority on-chain and the twenty-four hour price move, and warns in plain language if the token is risky."),
    ("close", None, "BayarSaku",
     "CoinGecko data at work · Solana Pay · zero jargon",
     "Then a Solana Pay QR for the exact amount. The merchant sees rupiah, the customer spends what they already hold, and nobody needed an exchange account. BayarSaku."),
]

def frame(kind, img_rel, title, caption):
    im = Image.new("RGB", (W, H), (11, 16, 32))
    d = ImageDraw.Draw(im)
    if img_rel:
        src = Image.open(os.path.join(ROOT, img_rel)).convert("RGB")
        # crop focus per segment
        if kind == "invoice":
            src = src.crop((90, 90, 660, 1150))
        elif kind == "wallet":
            src = src.crop((640, 90, 1210, 1150))
        elif kind == "verdict":
            src = src.crop((640, 950, 1210, 1900))
        src.thumbnail((760, 600))
        im.paste(src, ((W - src.width) // 2, 70))
    else:
        f = ImageFont.truetype(FB, 92)
        d.text((W // 2, 270), title, font=f, fill=(20, 241, 149), anchor="mm")
        f2 = ImageFont.truetype(FR, 34)
        d.text((W // 2, 370), caption, font=f2, fill=(220, 226, 255), anchor="mm")
        return im
    d.rectangle([0, H - 118, W, H], fill=(8, 11, 24))
    d.text((40, H - 100), title, font=ImageFont.truetype(FB, 34), fill=(255, 255, 255))
    d.text((40, H - 52), caption, font=ImageFont.truetype(FR, 25), fill=(154, 166, 204))
    return im

parts = []
for i, (kind, img, title, caption, narration) in enumerate(SEGMENTS):
    png = os.path.join(DEMO, f"frame{i}.png")
    frame(kind, img, title, caption).save(png)
    mp3 = os.path.join(DEMO, f"voice{i}.mp3")
    subprocess.run(["/opt/hatch/bin/tts", "speak", "--language", "en",
                    "--text", narration, "--output", mp3], check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", mp3]).strip()) + 0.5
    part = os.path.join(DEMO, f"part{i}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", png, "-i", mp3,
                    "-t", str(dur), "-vf",
                    "zoompan=z='min(zoom+0.0006,1.06)':d=1:s=1280x720:fps=30",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-ar", "48000", "-shortest", part],
                   check=True, capture_output=True)
    parts.append(part)
    print(kind, round(dur, 1), "s")

with open(os.path.join(DEMO, "list.txt"), "w") as f:
    for p in parts:
        f.write(f"file '{p}'\n")
out = os.path.join(DEMO, "bayarsaku-demo.mp4")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i",
                os.path.join(DEMO, "list.txt"), "-c", "copy", out],
               check=True, capture_output=True)
total = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration",
     "-of", "csv=p=0", out]).strip())
print("TOTAL", round(total, 1), "s ->", out)
