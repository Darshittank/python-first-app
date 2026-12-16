import gradio as gr

def open_urls(url_text):
    lines = [u.strip() for u in url_text.splitlines() if u.strip()]
    urls = []
    for u in lines:
        if not u.startswith(("http://", "https://")):
            u = "https://" + u
        urls.append(u)

    if not urls:
        return "<p>No URLs found. Paste one URL per line.</p>"

    links = "".join(
        f'<p><a href="{u}" target="_blank" rel="noopener">{u}</a></p>'
        for u in urls
    )
    # Auto-open attempt with staggered delay (may be blocked by browser)
    script = """
    <script>
    const urls = %s;
    urls.forEach((u, i) => {
        setTimeout(() => window.open(u, '_blank'), i * 300);
    });
    </script>
    """ % str(urls).replace("'", '"')

    return f"<h3>Click to open:</h3>{links}{script}"

demo = gr.Interface(
    fn=open_urls,
    inputs=gr.Textbox(
        label="Paste URLs (one per line)",
        lines=8,
        placeholder="https://example.com\nhttps://gradio.app"
    ),
    outputs=gr.HTML(label="Results"),
    title="URL Opener",
    description="Paste a list of URLs, click Submit, then click each link to open it in a new tab."
)

demo.launch()