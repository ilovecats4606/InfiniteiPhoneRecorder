# InfiniteiPhoneRecorder
A small Python script that allows you to infinitely (with enough storage space) record iPhone footage with a PC (copies from iPhone to PC continuously) with pymobiledevice3.

This script by default uses Blackmagic Camera however other camera apps may work if they expose their filesystem through AFC/HouseArrest. I haven't touched on the vanilla camera app but there might be a way to do it?

> [!NOTE]
> This software is made possible by [pymobiledevice3](https://github.com/doronz88/pymobiledevice3). Go give it a star!

We:
- List files inside a specified directory through AFC/HouseArrest
- Keep listing until we detect a new .mov file
- Wait until that file's size stops changing
- Copy to a subdirectory adjacent to the destination (`_staging`)
- Check the file size matches with that of the iPhone
- And move the file to final destination and delete the file off the iPhone.

## Requirements
- Python on Windows with pymobiledevice3
- You may also need to install iTunes for USB daemon thing

## Files
- `InfiniteiPhoneRecorder.py`

## Configuration
This is the default configuration in the script:
```
BUNDLE_ID = "com.blackmagic-design.DaVinciCamera"
REMOTE_MEDIA_DIR = "Documents/Media"
DESTINATION = Path(r"D:\test")
CHECK_INTERVAL = 3
STABLE_SECONDS = 15
```
| Variable           | Description                                             |
| ------------------ | ------------------------------------------------------- |
| `BUNDLE_ID`        | iOS app bundle ID (Blackmagic Camera by default)        |
| `REMOTE_MEDIA_DIR` | Folder inside the app where videos are stored           |
| `DESTINATION`      | Local PC folder where files will be copied              |
| `CHECK_INTERVAL`   | Seconds between checks                                  |
| `STABLE_SECONDS`   | How long file size must remain unchanged before copying |


## Contributing
Fixes, suggestions and pull requests welcome.
