import io
import modal

# --------------------------------------------------
# 1. Create Modal application
# --------------------------------------------------

app = modal.App("ai-digital-marketer-flux")

# --------------------------------------------------
# 1. Create Persistent storage for model downloads
# --------------------------------------------------

hf_cache = modal.Volume.from_name(
    "flux-hf-cahce",
    create_if_missing=True
)

# --------------------------------------------------
# 1. Define Remote Python Environment
# --------------------------------------------------

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git")
    .pip_install(
        "torch",
        "transformers",
        "accelerate",
        "safetensors",
        "sentencepiece",
        "protobuf",
        "Pillow"
    )
    .pip_install("git+https://github.com/huggingface/diffusers.git")
    .env({
        "HF_HOME": "/cache"
    })
)

# --------------------------------------------------
# 1. Define the remote GPU class
# --------------------------------------------------
# @app is an instance of modal.app that acts as the container for your serverless cloud application
# This @app.cls decorator turns FluxGenerator to modal clss
@app.cls(
    image = image,
    gpu="A10G",
    memory=32768,
    timeout=900,
    scaledown_window=120,
    volumes={
        "/cache": hf_cache
    }
)

# Using a class lets the model load once per container and then serve many requests.
class FluxGenerator():
    # Load model once the container starts
    @modal.enter() # starts the container
    def load_model(self):
        import torch
        from diffusers import Flux2KleinPipeline

        print("Loading Flux.2klein4b")

        self.pipe = Flux2KleinPipeline.from_pretrained(
            "black-forest-labs/FLUX.2-klein-4B",
            torch_dtype=torch.bfloat16
        )

        self.pipe.enable_model_cpu_offload()

        hf_cache.commit()

        print("Flux model loaded successfully")

    @modal.method()
    def generate(
        self,
        prompt: str,
        height: int = 1080,
        width: int = 1350
    ) -> bytes:

        print(f"Generating image from prompt: {prompt}")

        result = self.pipe(
            prompt = prompt,
            height = height,
            width = width,
            num_inference_steps=4,
            guidance_scale=1.0
        )

        generated_image = result.images[0]

        buffer = io.BytesIO() # file-like object that lives in memory instead of on disk

        generated_image.save(
            buffer,
            format="PNG"
        )

        print("Image generation completed")

        return buffer.getvalue()