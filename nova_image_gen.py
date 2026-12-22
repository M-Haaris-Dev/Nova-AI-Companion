"""
Nova Generative AI Image Feature
================================
Adds text-to-image generation to Nova using Hugging Face Diffusers
(Stable Diffusion). When the user asks Nova to "draw" or "generate"
something, this module produces an image from a text prompt.

This is the Generative AI capability layer for Nova.
"""

from __future__ import annotations

import os
from datetime import datetime

import torch
from diffusers import StableDiffusionPipeline
from PIL import Image


class NovaImageGenerator:
    """Wraps a Stable Diffusion pipeline for text-to-image generation."""

    def __init__(self, model_id: str = "stable-diffusion-v1-5/stable-diffusion-v1-5"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.pipeline = StableDiffusionPipeline.from_pretrained(
            model_id, torch_dtype=dtype
        ).to(self.device)

    def generate(
        self,
        prompt: str,
        steps: int = 30,
        width: int = 512,
        height: int = 512,
        seed: int | None = None,
    ) -> Image.Image:
        """Generate an image from a text prompt. Returns a PIL Image."""
        generator = torch.Generator(device=self.device)
        if seed is not None:
            generator.manual_seed(seed)
        result = self.pipeline(
            prompt,
            num_inference_steps=steps,
            width=width,
            height=height,
            generator=generator,
        )
        return result.images[0]


# Shared singleton so the model loads once, not per call.
_generator: NovaImageGenerator | None = None


def get_generator() -> NovaImageGenerator:
    """Lazily create a single shared image generator."""
    global _generator
    if _generator is None:
        _generator = NovaImageGenerator()
    return _generator


def draw(prompt: str, **kwargs) -> Image.Image:
    """Convenience: generate an image from a prompt.

    Example:
        >>> img = draw("a cozy mountain cabin at sunset")
        >>> img.save("nova_drawing.png")
    """
    return get_generator().generate(prompt, **kwargs)


def draw_to_file(prompt: str, out_dir: str = "nova_drawings") -> str:
    """Generate an image from a prompt and save it as a PNG file.

    Returns the path to the saved file. Used by Nova's [CMD:image:...]
    command so generated drawings appear in the chat and stay on disk.
    """
    image = draw(prompt)
    os.makedirs(out_dir, exist_ok=True)
    filename = f"draw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    path = os.path.join(out_dir, filename)
    image.save(path)
    return path


if __name__ == "__main__":
    # Simple smoke test / CLI usage: python nova_image_gen.py "a prompt"
    import sys

    prompt = sys.argv[1] if len(sys.argv) > 1 else "a serene landscape"
    image = draw(prompt)
    out = "nova_drawing.png"
    image.save(out)
    print(f"Generated image for '{prompt}' -> {out}")
