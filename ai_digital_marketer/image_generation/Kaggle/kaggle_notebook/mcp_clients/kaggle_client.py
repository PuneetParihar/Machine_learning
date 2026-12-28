#######################################################################
# Some issue with Kaggle MCP
# We are not able to run notebooks though we can run some functions with mcp
# we will now run kaggle notebook from shell
#######################################################################
import os
import asyncio
import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from dotenv import load_dotenv

load_dotenv()

KAGGLE_MCP_URL = "https://www.kaggle.com/mcp"

http_client = httpx2.AsyncClient(
    headers={"Authorization": f"Bearer {os.getenv('KAGGLE_TOKEN')}"},
    timeout=30,
)
token = (os.getenv("KAGGLE_TOKEN") or "").strip()
print("token loaded:", bool(token), "| length:", len(token), "| starts with:", token[:5])

text = '''
!pip install -q -U git+https://github.com/huggingface/diffusers.git

import torch
from diffusers import Flux2KleinPipeline

MODEL_ID = "black-forest-labs/FLUX.2-klein-4B"

# Use BF16 where supported, otherwise FP16
dtype = (
    torch.bfloat16
    if torch.cuda.is_bf16_supported()
    else torch.float16
)

pipe = Flux2KleinPipeline.from_pretrained(
    MODEL_ID,
    torch_dtype=dtype
)

# Important for GPUs with limited VRAM
pipe.enable_model_cpu_offload()

print("FLUX.2 Klein loaded successfully!")

import torch
import matplotlib.pyplot as plt

prompt = """
A cinematic photograph of a futuristic airport at sunset,
modern glass skyscrapers, flying vehicles, warm orange lighting,
ultra realistic photography, highly detailed architecture.
"""

image = pipe(
    prompt=prompt,
    height=1024,
    width=1024,
    guidance_scale=1.0,
    num_inference_steps=4,
    generator=torch.Generator("cpu").manual_seed(42)
).images[0]

#display(image)

image.save("/kaggle/working/flux_klein_output.png")
'''

async def kaggle_mcp_connect():
    async with streamable_http_client(
        KAGGLE_MCP_URL,
        http_client=http_client
    ) as (read_stream, write_stream):
            
            async with ClientSession(
                    read_stream,
                    write_stream
            ) as session:
                    await session.initialize()

                    search_result = await session.call_tool(
                        "search_notebooks",
                        arguments={
                            "request": {
                                "group": "Profile",
                                "user": "puneetparihar",
                                "hasUser": True,
                                "page": 1,
                                "hasPage": True,
                                "pageSize": 20,
                                "hasPageSize": True
                            }
                        }
                    )
                    
                    print("\nNotebook search result:")
                    print("Error:", search_result.is_error)
                    
                    for item in search_result.content:
                        if hasattr(item, "text"):
                            print(item.text)
                        
                    tools = await session.list_tools()
                    for tool in tools.tools:
                        if tool.name == "search_notebooks":
                            print("\nTool:", tool.name)
                            print("Description:", tool.description)
                            print("Schema:", tool.input_schema)

                    request = {
                           'slugNullable': 'ai-digital-marketer-image-generation-2',
                           'textNullable': text,
                           'languageNullable': 'python',
                           'enableGpuNullable': True,
                           'enableInternetNullable': True,
                           "kernelTypeNullable": "notebook",
                           'sessionTimeoutSecondsNullable': 600
                    }

                    result = await session.call_tool("save_notebook", arguments = {"request": request})
                    profile = await session.call_tool(
                        "get_user_profile",
                        arguments={
                            "request": {
                                "userName": "puneetparihar"
                            }
                        }
                    )
                    
                    print("\nProfile result:")
                    print("Error:", profile.is_error)
                    print(profile.content)
                    print("result",result.content[0].text)
                    request2 = {
                           'userName': 'puneetparihar',
                           "kernelSlug": 'ai-digital-marketer-image-generation-2',
                    }
                    r2 = await session.call_tool("get_notebook_info",arguments = {"request": request2})
                    print("r2",r2.content[0].text)

a = asyncio.run(kaggle_mcp_connect())
