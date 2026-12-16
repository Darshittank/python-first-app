import gradio as gr
import torch
from diffusers import StableDiffusionPipeline

MODEL_ID = "runwayml/stable-diffusion-v1-5"
device = "cuda" if torch.cuda.is_available() else "cpu"

pipe = StableDiffusionPipeline.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.float16 if device == "cuda" else torch.float32
)
pipe = pipe.to(device)

def generate_image(prompt):
    if not prompt.strip():
        return None
    image = pipe(
        prompt,
        guidance_scale=7.5,
        num_inference_steps=30
    ).images[0]
    return image

demo = gr.Interface(
    fn=generate_image,
    inputs=gr.Textbox(
        label="Prompt",
        placeholder="A futuristic city at sunset, ultra realistic"
    ),
    outputs=gr.Image(label="Generated Image"),
    title="AI Image Generator",
    description="Enter a prompt to generate an image using Stable Diffusion"
)

demo.launch()