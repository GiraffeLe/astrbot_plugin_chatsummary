import asyncio


async def is_running():
    """Windows 系统检查 Obsidian 是否运行"""
    try:
        process = await asyncio.create_subprocess_exec(
            "tasklist",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, _ = await process.communicate()
        if b"Obsidian.exe" in stdout:
            return True
        return False
    except FileNotFoundError:
        return False

async def run_cli(args:list[str],obsidian_path:str):
    timeout = 15

    run = await is_running()
    if not run:
        return {
            "returncode": -1,
            "stdout": "",
            "stderr": "obsidian not launch",
        }

    pipe = asyncio.subprocess.PIPE
    try:
        process = await asyncio.create_subprocess_exec(
            obsidian_path,
            *args,
            stdout=pipe,
            stderr=pipe,
        )
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=timeout,
        )
        stdout=stdout.decode("utf-8", errors="replace").strip()
        stderr=stderr.decode("utf-8", errors="replace").strip()
    
    except FileNotFoundError as exc:
        print(exc)
    except TimeoutError:
        process.kill() # type: ignore
        await process.wait() # type: ignore
    finally:
        return {
            "returncode": process.returncode,
            "stdout": stdout,
            "stderr": stderr,
        }

async def append_daily(content:str,obsidian_path:str):
    if not content.strip():
        return f"stderr:content is empty"
    
    content = content.replace("\\","\\\\")
    content = content.replace("\n","\\n")
    content = content.replace("\t","\\t")

    args = ["daily:append",f"content={content}"]
    result = await run_cli(args,obsidian_path)

    return result
    # returncode = result["returncode"]
    # stdout = result["stdout"]
    # stderr = result["stderr"]

    # if returncode:
        # return f"failed,stderr:{stderr}"
    # else:
        # return f"success,stdout:{stdout}"
