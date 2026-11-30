"""Recorta as poses do Tepê, o mascote do programa, da arte original (build/mascote/tepe-base.jpg).

Cada pose sai num PNG transparente em src/renderer/shared/assets/tepe/, com um contorno Areia
(#F7E1C4) em volta, como um adesivo: o traço do desenho é roxo escuro e sumiria sobre o fundo
Noite das telas. O fundo creme da arte é tirado por preenchimento a partir das bordas do recorte,
então o que fica dentro do traço (as mãos brancas, a folha) não é tocado.

Uso: python -I scripts/recortar-mascote.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'build' / 'mascote' / 'tepe-base.jpg'
OUT = ROOT / 'src' / 'renderer' / 'shared' / 'assets' / 'tepe'

# Recortes na arte de 1536 x 1024 (esquerda, topo, direita, base), sem o letreiro.
POSES = {
    'principal': (40, 110, 730, 740),
    'acenando': (745, 55, 1110, 335),
    'pensando': (1130, 60, 1490, 330),
    'roteiro': (750, 375, 1095, 655),
    'tranquilo': (1115, 370, 1490, 655),
    'megafone': (720, 690, 1100, 970),
    'joinha': (1130, 700, 1490, 965),
}

BACKGROUND = np.array([254, 247, 241], dtype=np.float32)
BACKGROUND_TOLERANCE = 38.0
RIM = (0xF7, 0xE1, 0xC4)
RIM_FRACTION = 0.012  # largura do contorno em relação ao lado maior do recorte
PAD = 4


def cut(img: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    rgb = np.asarray(img.crop(box).convert('RGB')).astype(np.float32)
    h, w, _ = rgb.shape
    near_bg = np.linalg.norm(rgb - BACKGROUND, axis=2) < BACKGROUND_TOLERANCE
    labels, _ = ndimage.label(near_bg)
    border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    background = np.isin(labels, border[border > 0])
    # O vão entre as pernas fica fechado pela sombra do chão: os buracos com a cor do fundo na
    # parte de baixo, no meio, também são fundo. Os outros (as mãos, os olhos, a folha) ficam.
    for i, box in enumerate(ndimage.find_objects(labels), start=1):
        if box is None or i in border:
            continue
        rows, cols = box
        center_x = (cols.start + cols.stop) / 2 / w
        if rows.stop > 0.85 * h and (rows.start + rows.stop) / 2 > 0.72 * h and 0.3 < center_x < 0.6:
            background |= labels == i
    figure = ~background
    # Tira sujeira solta (pontos isolados de compressão do JPEG).
    parts, count = ndimage.label(figure)
    if count:
        sizes = ndimage.sum(figure, parts, range(1, count + 1))
        figure = np.isin(parts, 1 + np.flatnonzero(sizes >= 40))

    rim = max(3.0, RIM_FRACTION * max(w, h))
    dist = ndimage.distance_transform_edt(~figure)
    alpha = np.clip(rim + 1.0 - dist, 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.float32)
    out[..., :3] = RIM
    out[figure, :3] = rgb[figure]
    out[..., 3] = alpha * 255.0

    ys, xs = np.nonzero(alpha > 0)
    top, bottom = max(0, ys.min() - PAD), min(h, ys.max() + PAD + 1)
    left, right = max(0, xs.min() - PAD), min(w, xs.max() + PAD + 1)
    return Image.fromarray(out[top:bottom, left:right].round().astype(np.uint8), 'RGBA')


def main() -> None:
    img = Image.open(SOURCE)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, box in POSES.items():
        pose = cut(img, box)
        pose.save(OUT / f'{name}.png', optimize=True)
        print(f'{name}.png {pose.width}x{pose.height}')


if __name__ == '__main__':
    main()
