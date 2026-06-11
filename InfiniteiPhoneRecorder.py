import asyncio
import shutil
import time
from pathlib import Path
from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.services.house_arrest import HouseArrestService

BUNDLE_ID = "com.blackmagic-design.DaVinciCamera" # Blackmagic Cam bundleid
REMOTE_MEDIA_DIR = "Documents/Media" # where the vids are stored
DESTINATION = Path(r"D:\test")
CHECK_INTERVAL = 3
STABLE_SECONDS = 15


async def wait_for_stable(service, remote_path): # wait until file size stop changing 
    stable_start = None
    last_size = None
    while True:
        stat = await service.stat(remote_path)
        size = stat["st_size"]
        if size == last_size:
            if stable_start is None:
                stable_start = time.time()
            if time.time() - stable_start >= STABLE_SECONDS:
                return size
        else:
            stable_start = None
            last_size = size
        await asyncio.sleep(CHECK_INTERVAL)


async def copy_file(service, filename, max_attempts: int = 3): # try up to 3 times ig
    remote_path = f"{REMOTE_MEDIA_DIR}/{filename}"
    staging = DESTINATION / "_staging"
    staging.mkdir(parents=True, exist_ok=True)
    print(f"\nNew file detected: {filename}")
    for attempt in range(1, max_attempts + 1):
        try:
            print("Waiting for recording to finish...")
            remote_size = await wait_for_stable(service, remote_path)
            print("Copying from iPhone...")
            await service.pull(
                filename,
                str(staging),
                src_dir=REMOTE_MEDIA_DIR,
                progress_bar=True,
            )
            local_file = staging / filename
            if not local_file.exists():
                raise FileNotFoundError("Downloaded file not found after pull")
            local_size = local_file.stat().st_size
            if local_size != remote_size:
                raise ValueError(
                    f"Size mismatch. Phone={remote_size} Local={local_size}"
                )
            final_path = DESTINATION / filename
            if final_path.exists():
                stamp = time.strftime("%Y%m%d_%H%M%S")
                final_path = (
                    DESTINATION
                    / f"{Path(filename).stem}_{stamp}{Path(filename).suffix}"
                )
            shutil.move(str(local_file), str(final_path))
            print("Verified copy.")
            print("Deleting from iPhone...")
            await service.rm_single(remote_path)
            print(f"Saved: {final_path}")
            return
        except Exception as e:
            if attempt >= max_attempts:
                print(f"Copy failed after {attempt} attempts: {e}")
                return
            print(f"Copy attempt {attempt} failed: {e}")
            print("Retrying...")
            local_file = staging / filename
            if local_file.exists():
                try:
                    local_file.unlink()
                except Exception:
                    pass
            await asyncio.sleep(2)


async def main():
    print("InfiniteiPhoneRecorder")
    print("https://github.com/ilovecats4606/InfiniteiPhoneRecorder")
    DESTINATION.mkdir(parents=True, exist_ok=True)
    print("Connecting to iPhone...")
    lockdown = await create_using_usbmux()
    service = await HouseArrestService.create(
        lockdown,
        BUNDLE_ID,
        documents_only=True,
    )
    print("Connected.")
    print(f"Watching {REMOTE_MEDIA_DIR}")
    seen = set()
    files = await service.listdir(REMOTE_MEDIA_DIR)
    for f in files:
        if f.lower().endswith(".mov"):
            seen.add(f)
    print(f"Ignoring {len(seen)} existing clips.")
    while True:
        try:
            files = await service.listdir(REMOTE_MEDIA_DIR)
            for f in files:
                if not f.lower().endswith(".mov"):
                    continue
                if f in seen:
                    continue
                await copy_file(service, f)
                seen.add(f)
            await asyncio.sleep(CHECK_INTERVAL)
        except Exception as e:
            print("Error:", e)
            await asyncio.sleep(5)
if __name__ == "__main__":
    asyncio.run(main())