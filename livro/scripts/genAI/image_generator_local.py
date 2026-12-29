# Como correr: uv run image_generator_local.py
# /// script
# dependencies = [
#     "mflux",
#     "pillow",
# ]
# ///

# Como limpar cache do Hugging Face:
# du -sh ~/.cache/huggingface
# rm -rf ~/.cache/huggingface

import os
import json
from datetime import datetime
from pathlib import Path

# --- CONFIGURAÇÕES ---
# Opções de modelo: "flux1_dev", "flux1_schnell", "flux2_klein_9b", "flux2_klein_4b"
MODEL_TYPE = "flux1_dev"  
STYLE_CHOICE = "aged"

BASE_DIR = Path(__file__).resolve().parent
REINFORCEMENTS_FILE = BASE_DIR / "azulejo_style_reinforcements.json"

# Carregamento seguro da configuração de estilos e referências
if REINFORCEMENTS_FILE.is_file():
    REINFORCEMENTS_CONFIG = json.loads(REINFORCEMENTS_FILE.read_text(encoding="utf-8"))
    REFERENCE_IMAGE = (BASE_DIR / REINFORCEMENTS_CONFIG.get("reference_image", "")).resolve()
    IMAGE_STRENGTH = REINFORCEMENTS_CONFIG.get("image_strength", 0.0)
    REINFORCEMENTS = REINFORCEMENTS_CONFIG.get("reinforcements", {})
else:
    # Valores por defeito caso o JSON ainda não exista
    REFERENCE_IMAGE = BASE_DIR / "../../../../referencias_visuais/estilos/azulejos"
    IMAGE_STRENGTH = 0.0
    REINFORCEMENTS = {
        "perfect": "Painted in hand-painted cobalt blue pigment on glossy white tin-glazed ceramic tiles with visible square grout grid lines, ornate baroque border.",
        "aged": "Painted in hand-painted cobalt blue pigment on tin-glazed ceramic tiles with visible square grout grid lines, natural aging signs, and baroque border."
    }
# ---------------------

OUTPUT_DIR = "generated_images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Prompt único do quadro p002_q1, com posições e montadas explicitamente separadas.
PROMPT_BASE = "A single full-page, slightly tilted historical illustration of the frozen Battle of Alcacer-Quibir. On the RIGHT, King Sebastian I, age 24, is on foot, bareheaded with short hair, wearing Renaissance plate armor and the Cross of the Order of Christ; he twists to dodge, his short cape suspended. On the LEFT, a Saadian Moroccan cavalryman in a flowing burnoose and turban is the sole rider on one rearing horse, pointing a long lance toward the King's breastplate and stopping just short. Keep the King on foot and keep the three figures distinct; do not put the King on the horse or merge the bodies. Dust motes and one arrow hang frozen in mid-air. Behind the King, a vertical break in the tile wall exposes grey mortar and darkness; cracked, loose and missing tiles and a few shards are suspended nearby. Dry plain and arquebus smoke in the background."

if STYLE_CHOICE not in REINFORCEMENTS:
    raise ValueError(f"Estilo desconhecido: {STYLE_CHOICE}. Opções válidas: {list(REINFORCEMENTS.keys())}")

STYLE_REINFORCEMENT = REINFORCEMENTS[STYLE_CHOICE]
PROMPT = f"{PROMPT_BASE} {STYLE_REINFORCEMENT}"

def main():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] A carregar o modelo ({MODEL_TYPE}) via MLX...")
    
    # Carregamento condicional do modelo e definição do número de passos
    if MODEL_TYPE == "flux1_dev":
        from mflux.models.flux.variants.txt2img.flux import Flux1
        model = Flux1.from_name(model_name="dev", quantize=8)
        steps = 25
    elif MODEL_TYPE == "flux1_schnell":
        from mflux.models.flux.variants.txt2img.flux import Flux1
        model = Flux1.from_name(model_name="schnell", quantize=4)
        steps = 4
    elif MODEL_TYPE == "flux2_klein_9b":
        from mflux.models.flux2.variants.txt2img.flux2_klein import Flux2Klein
        from mflux.models.common.config.model_config import ModelConfig
        model = Flux2Klein(model_config=ModelConfig.flux2_klein_9b())
        steps = 8
    elif MODEL_TYPE == "flux2_klein_4b":
        from mflux.models.flux2.variants.txt2img.flux2_klein import Flux2Klein
        from mflux.models.common.config.model_config import ModelConfig
        model = Flux2Klein(model_config=ModelConfig.flux2_klein_4b())
        steps = 4
    else:
        raise ValueError(f"Modelo desconhecido: {MODEL_TYPE}")

    print(f"[{datetime.now().strftime('%H:%M:%S')}] A gerar imagem ({steps} passos com o estilo '{STYLE_CHOICE}')...")
    
    generation_kwargs = {
        "seed": 123,
        "prompt": PROMPT,
        "num_inference_steps": steps,
        "width": 1024,
        "height": 1024
    }
    
    # Apenas injeta imagem de referência se o modelo suportar e se a imagem existir
    if MODEL_TYPE in ["flux1_dev", "flux1_schnell"] and IMAGE_STRENGTH > 0.0:
        if REFERENCE_IMAGE.is_file() or REFERENCE_IMAGE.is_dir():
            # Se for diretório, pega na primeira imagem válida
            target_img = REFERENCE_IMAGE
            if REFERENCE_IMAGE.is_dir():
                ref_files = [f for f in os.listdir(REFERENCE_IMAGE) if f.lower().endswith(('png', 'jpg', 'jpeg'))]
                if ref_files:
                    target_img = REFERENCE_IMAGE / ref_files[0]

            if Path(target_img).is_file():
                print(f"[{datetime.now().strftime('%H:%M:%S')}] A usar imagem de referência: {target_img}")
                generation_kwargs["image_path"] = str(target_img)
                generation_kwargs["image_strength"] = IMAGE_STRENGTH
        else:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Aviso: Referência visual não encontrada em {REFERENCE_IMAGE}. A prosseguir em modo txt2img.")

    image = model.generate_image(**generation_kwargs)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_path = os.path.join(OUTPUT_DIR, f"azulejo_{MODEL_TYPE}_{STYLE_CHOICE}_{timestamp}.jpg")
    
    image.save(file_path)
    print(f"SUCESSO: Imagem guardada em '{file_path}'")

if __name__ == "__main__":
    main()