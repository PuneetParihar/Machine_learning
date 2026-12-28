from pathlib import Path
import modal

# Modal Application and class name
APP_NAME="ai-digital-marketer-flux"
CLASS_NAME="FluxGenerator"

def generate_image(prompt: str) -> Path:
    print("Connecting to model")

    # Get reference to deployed modal class
    FluxGenerator = modal.Cls.from_name(
        APP_NAME,
        CLASS_NAME
    )

    # Create remote class instance
    generator = FluxGenerator()

    print("Sending prompt to modal")

    # Executing generation model on GPU
    # --------------------------------- #
    # Since FluxGenerator is modal class so .remote is added by decorator @app.cls
    # .remote - Serializes the arguments, Finds or starts a container, Runs the method, 
    # Serializes the return value and Blocks until done (i.e program waits)
    # other call styles are .remote, .local, .spawn, .map etc.
    # --------------------------------- #
    image_bytes = generator.generate.remote(
        prompt=prompt,
        height=1080,
        width=1350
    )

    # Save returned imag
    output_dir = Path("generate_image")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / 'flux_output.png'
    output_path.write_bytes(image_bytes)

    print(f"Image saved {output_path.resolve()}")

    return output_path

if __name__ == "__main__":
    prompt = """
    A cinematic advertising photograph of a premium
    electric vehicle driving through a scenic mountain
    road at sunrise, dramatic lighting, professional
    commercial photography, highly detailed.
    """

    generate_image(prompt)