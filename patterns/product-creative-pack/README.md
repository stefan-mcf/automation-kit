# Product creative review

The [sample brief](fixtures/input.json) describes a travel bottle and requests three advertising formats. The workflow prepares **three prompts and three mock asset records** for a marketing manager to review. It generates no images.

## Prompt and job records

Each prompt combines the campaign goal, audience and brand voice with a composition selected by aspect ratio. The template carries the same restrictions into every negative prompt, including the exclusions for medical claims and competitor logos.

| Format | Composition |
| :--- | :--- |
| **1:1** | Studio product shot on a neutral background |
| **4:5** | Vertical layout for a social advert |
| **16:9** | Website banner with space for copy |

The job seed depends on the product name, prompt ID and aspect ratio. The [saved result](fixtures/expected_output.json) links each prompt to a job and a mock asset. Its `mock://` addresses identify records in the result. They do not point to files.

## Review decision

The packet names the reviewer and lists the checks for approval, revision or rejection. The workflow ends with approval pending. It has no publishing step.

The [ComfyUI template](comfyui_workflow_api.json) illustrates job parameters. The Python code builds prompts from fixed text, reads no source images and never submits jobs to a model provider.

## Local checks

Run the command line checks in the repository root. The [MCP transport test](../../tests/test_mcp_transport.py) verifies that the server declines a request to run this workflow.

```bash
name=product-creative-pack
pattern=patterns/$name
auto-kit run "$pattern"
python -m pytest -q "$pattern"
```

[Local setup](../../docs/quickstart.md) · [Workflow](workflow.json) · [Python](python/main.py) · [Tests](python/test_product_creative_pack.py)
