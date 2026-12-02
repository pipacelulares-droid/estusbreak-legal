# Estus Break — image-to-video lab

Experimental image-to-video stage for Estus Break. This proof of concept sends an existing illustration to a public Hugging Face Space running Wan 2.2 and downloads the resulting short MP4. GitHub Actions coordinates the job; the model runs on Hugging Face shared GPU, not on the GitHub runner.

## First automated test
The workflow uses the existing Majula illustration and asks Wan 2.2 to animate only the sea and reflections while preserving architecture and framing.

- Backend: public Wan 2.2 Gradio Space
- Duration: 3.5 seconds; 6 inference steps
- Input limit: 8 MB
- Output: MP4, saved as a GitHub Actions artifact
- No Hugging Face token or paid API key is configured

## Limitations
The public community Space is shared infrastructure: it may cold-start, queue, rate-limit anonymous users, change its API, or go offline. Free access is best-effort, not an SLA. This uses the same upstream Space and Gradio request contract documented by the open-source NiftyVid implementation. Do not submit private or sensitive images. Artifacts in a public repository may be visible to anyone with read access.

## Relation to the main renderer
The existing Estus FFmpeg montage already applies a slow `zoompan` camera move, scaling/cropping, title overlays, concatenation and an audio fade. It does not create semantic motion inside the artwork (waves, flames, smoke or reflections). Wan 2.2 adds that missing image-to-video stage; FFmpeg remains responsible for editing, typography, transitions and final encoding.
