import gradio as gr
import random

WORDS = (
    "lorem ipsum dolor sit amet consectetur adipiscing elit sed do "
    "eiusmod tempor incididunt ut labore et dolore magna aliqua enim "
    "ad minim veniam quis nostrud exercitation ullamco laboris nisi "
    "aliquip ex ea commodo consequat duis aute irure in reprehenderit "
    "voluptate velit esse cillum eu fugiat nulla pariatur excepteur "
    "sint occaecat cupidatat non proident sunt culpa qui officia "
    "deserunt mollit anim id est laborum"
).split()

OPENERS = [
    "Lorem ipsum dolor sit amet",
    "Sed ut perspiciatis unde omnis",
    "At vero eos et accusamus",
    "Nam libero tempore",
    "Temporibus autem quibusdam",
    "Itaque earum rerum",
]

def make_sentence():
    n = random.randint(6, 18)          # random sentence length
    words = [random.choice(WORDS) for _ in range(n)]
    sentence = " ".join(words).capitalize() + "."
    return sentence

def make_paragraph(first=False):
    n = random.randint(3, 7)            # random sentences per paragraph
    sentences = []
    if first:
        sentences.append(random.choice(OPENERS) + ".")
    sentences += [make_sentence() for _ in range(n - (1 if first else 0))]
    return " ".join(sentences)

def generate(num_paragraphs):
    num_paragraphs = int(num_paragraphs)
    paragraphs = [make_paragraph(first=(i == 0)) for i in range(num_paragraphs)]
    return "\n\n".join(paragraphs)

demo = gr.Interface(
    fn=generate,
    inputs=gr.Slider(1, 10, value=3, step=1, label="Number of paragraphs"),
    outputs=gr.Textbox(label="Random Lorem Ipsum", lines=12),
    title="Random Lorem Ipsum Generator",
    description="Every click gives a different random result.",
)

demo.launch()