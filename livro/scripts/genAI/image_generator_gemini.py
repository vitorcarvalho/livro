# Como correr: export GEMINI_API_KEY="a_sua_chave" && uv run /Volumes/share/git/misc/bd/livro/scripts/genAI/image_generator_gemini.py
# /// script
# dependencies = [
#     "google-genai",
#     "pillow",
# ]
# ///

import os
from io import BytesIO
from datetime import datetime
from PIL import Image
from google import genai
from google.genai import types

# Escolha o modelo que quer usar descomentando apenas UMA das opções abaixo:
MODEL_TYPE = "gemini-2.5-flash-image"  # Opções: "imagen-3.0-generate-002", "gemini-2.5-flash-image"

OUTPUT_DIR = "generated_images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

PROMPT = (
    "Full-page illustration in the style of an 18th-century Portuguese hand-painted azulejo "
    "tile panel, cobalt blue brush painting and engraving-style hatching on glossy white "
    "tin-glazed ceramic tiles with visible square grout joints, subtle gold-ochre accents on "
    "royal emblems and sword hilts. Framed by an ornate baroque border of blue acanthus scrolls "
    "and shells. Dynamic tilted camera angle freezing a split-second of action at the Battle of "
    "Alcacer-Quibir: King Sebastian I of Portugal, 24 years old, bareheaded with short reddish-blond "
    "hair, sparse beard, prominent lower lip, wearing dented Renaissance plate armor with a white "
    "ruff collar and the Cross of the Order of Christ on his breastplate, twisting his body mid-dodge "
    "with his short cape suspended in the air. A Saadian Moroccan cavalryman in a flowing burnoose "
    "and turban on a rearing horse thrusts a long lance whose tip stops millimeters from the King's "
    "chest. Dust motes, a single drop of blood, and an arrow hang frozen in mid-air. Directly behind "
    "the King, the ceramic tile wall is shattered in a vertical fissure: cracked, loose, and missing "
    "tiles expose bare grey mortar and darkness behind the wall, with broken tile shards suspended "
    "in the air as physical damage without any glowing light or sci-fi effects. Background of dry "
    "plains, arquebus smoke, and Portuguese Quinas banners, fading toward desaturated grey around "
    "the cracked tiles. Single borderless illustration, crisp focus."
)

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        raise EnvironmentError("A variável de ambiente GEMINI_API_KEY não está definida.")

    print(f"[{datetime.now().strftime('%H:%M:%S')}] A ligar à API do Google GenAI...")
    client = genai.Client()

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_path = os.path.join(OUTPUT_DIR, f"azulejo_{MODEL_TYPE.replace('.', '_')}_{timestamp}.jpg")

    print(f"[{datetime.now().strftime('%H:%M:%S')}] A gerar imagem com o modelo '{MODEL_TYPE}'...")

    # Ambos os modelos utilizam agora a interface unificada generate_content
    response = client.models.generate_content(
        model=MODEL_TYPE,
        contents=PROMPT,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        )
    )

    image_saved = False
    if response.candidates:
        for part in response.candidates[0].content.parts:
            if part.inline_data:
                image = Image.open(BytesIO(part.inline_data.data))
                if image.mode in ("RGBA", "P"):
                    image = image.convert("RGB")
                image.save(file_path, format="JPEG", quality=95)
                image_saved = True
                break

    if not image_saved:
        raise RuntimeError("A API não devolveu nenhuma imagem na resposta.")

    print(f"SUCESSO: Imagem guardada em '{file_path}'")

if __name__ == "__main__":
    main()