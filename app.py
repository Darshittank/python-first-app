import gradio as gr

def on_click():
    gr.Info("You have Clicked the Button")

with gr.Blocks() as demo:
    gr.Markdown(
        "<h1 style='text-align: center;'>Click the Button Demo</h1>"
    )
    with gr.Row():
        with gr.Column(scale=1):
            pass
        with gr.Column(scale=2):
            btn = gr.Button("Click Me", variant="primary", size="lg")
        with gr.Column(scale=1):
            pass

    btn.click(fn=on_click)

demo.launch()