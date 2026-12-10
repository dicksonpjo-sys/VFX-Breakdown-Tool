==============================================================
  VFX BREAKDOWN TOOL  -  INSTALL AND USE GUIDE (Windows)
  Version 0.3
==============================================================

This tool makes VFX breakdown videos: the original plate plays,
each asset wipes in, then the final comp plays.
Everything runs on your own PC. Nothing is uploaded.

Setting it up takes about 15 minutes, once.
You do the 4 steps below only the first time.

What is in this ZIP:
  - README.txt          (this file)
  - VFXBreakdownTool    (the program folder)


--------------------------------------------------------------
STEP 1.  INSTALL PYTHON 3.12   (about 5 minutes)
--------------------------------------------------------------
Python is the free engine the tool runs on.

 1. Open this page in your web browser:
        https://www.python.org/downloads/windows/
 2. Find "Python 3.12" (any 3.12.x is fine) and click
    "Download Windows installer (64-bit)".
 3. Open the file you downloaded.
 4. VERY IMPORTANT: on the first screen, at the bottom,
    tick the box  "Add python.exe to PATH".
 5. Click "Install Now". Click "Yes" if Windows asks.
 6. When it says "Setup was successful", click "Close".


--------------------------------------------------------------
STEP 2.  UNZIP THE TOOL   (1 minute)
--------------------------------------------------------------
 1. Right-click this ZIP file and choose "Extract All...".
 2. Choose a simple place, for example:  D:\VFX
    Click "Extract".
 3. Open the extracted folder. You will see the folder
    "VFXBreakdownTool". Open it.
    Inside you must see "run_windows.bat", a folder "wheels"
    and a folder "bin".


--------------------------------------------------------------
STEP 3.  ADD FFMPEG   (about 5 minutes)
--------------------------------------------------------------
FFmpeg is the free program that reads and writes the videos.

 1. Open this link in your web browser. A ZIP file downloads:
        https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip
 2. Go to your Downloads folder. Right-click that ZIP and
    choose "Extract All...", then "Extract".
 3. Open the extracted folder, then the folder inside it,
    then the folder called "bin".
    You will see 3 files: ffmpeg.exe, ffplay.exe, ffprobe.exe
 4. Select ffmpeg.exe and ffprobe.exe (hold Ctrl and click both).
    Right-click and choose "Copy".
 5. Go back to VFXBreakdownTool, open its "bin" folder and
    paste (Ctrl+V).
    The "bin" folder must now contain ffmpeg.exe and ffprobe.exe
    (and the little note PUT_FFMPEG_HERE.txt).


--------------------------------------------------------------
STEP 4.  FIRST START   (1 to 3 minutes, only the first time)
--------------------------------------------------------------
 1. In VFXBreakdownTool, double-click "run_windows.bat".
    If Windows shows "Windows protected your PC", click
    "More info" and then "Run anyway".
 2. A black window opens and sets the tool up. Leave it alone
    until it closes by itself.
    You do NOT need internet: everything the tool needs is in
    the "wheels" folder. (Internet is only used if those files
    do not fit your Python. The window tells you.)
 3. The VFX Breakdown Tool window opens. Setup is done.

From now on, double-click "run_windows.bat" to start the tool.
It opens in a few seconds.
Tip: right-click run_windows.bat > "Show more options" >
"Send to" > "Desktop (create shortcut)" for a desktop icon.


==============================================================
  HOW TO MAKE A BREAKDOWN
==============================================================
 1. Click "New" in the left column (or File > New project).
    Type a project name. Click OK. Type the first shot name,
    e.g. SH010. Click OK.
    More shots later: "+ Add shot".
 2. Drag your files onto the three boxes:
      1  INPUT   = the original plate (one video file)
      2  ASSETS  = the asset images or clips used in the shot
                   (PNG, JPG, TIFF, or video clips)
      3  OUTPUT  = the final comp (one video file)
    Each file shows a small picture and its details (codec,
    size, frame rate, length). The picture can take a moment
    to appear for big files. You can keep working meanwhile.
    Plate and final comp must have the same size and frame rate.
 3. Look at the status line at the bottom:
      grey dot   = not ready yet (it tells you what is missing)
      green dot  = ready, press GENERATE
      amber dot  = busy making the video
      red dot    = something failed (read the message)
 4. Press GENERATE. The "Breakdown options" window opens:
      - Breakdown style : how the breakdown is put together,
                          or Random.
      - Wipe type       : vertical, horizontal, angled, soft,
                          or a random mix.
      - Direction, edge line on/off, line width and colour.
      - Wipe duration and hold time.
      - Asset frames    : leave this ticked. The tool finds the
                          frame each asset image was made from,
                          so the asset lines up with no jump.
    Press GENERATE in that window. Your choices are remembered.
 5. Wait for the bar to finish. You can press Cancel any time.
    When the dot turns green and it says "Final comp untouched,
    verified", the video is ready:
      "Open video"      plays it.
      "Show in folder"  opens the folder with the file selected.
 6. Click "Save" in the left column (or File > Save project)
    to save the project. It says "Project saved" for a moment.

Where are the videos?
    In the project folder:  Projects \ <project> \ <shot> \ BREAKDOWN
    Each new render gets a new number (_v001, _v002 ...).
    Nothing is ever overwritten.

If you drop a newer version of a file (for example the comp
again), the newest one is used and a drop-down under the box
lets you pick another version.

The final comp part of the video is copied exactly, not
re-encoded, and the tool checks this after every render.


==============================================================
  IF SOMETHING GOES WRONG
==============================================================
Every message in the black window says which STEP to redo.

"Python was not found"
    Do STEP 1 again. Make sure "Add python.exe to PATH" is ticked.
    Then double-click run_windows.bat again.

"ffmpeg was not found"
    Do STEP 3 again. ffmpeg.exe and ffprobe.exe must be inside
    VFXBreakdownTool\bin, not in a folder inside bin.

"Installing the libraries failed"
    Check the internet connection and double-click
    run_windows.bat again.

"The program's libraries are not working"
    The tool deleted its setup folder by itself.
    Double-click run_windows.bat again.

The window does not open at all
    Delete the hidden folder ".venv" inside VFXBreakdownTool
    (in File Explorer: View > Show > Hidden items), then
    double-click run_windows.bat again.

"Not ready yet" (grey dot)
    The line under it says what is missing, for example
    "The OUTPUT folder is empty". Drop the missing file in.

"Generation failed"
    Take a screenshot of the message. The file "render.log" in
    the shot's BREAKDOWN folder has details for support.


==============================================================
  UPDATING TO A NEWER VERSION LATER
==============================================================
Copy the new "breakdown_tool" folder over the old one and
choose "Replace". Your Projects, bin folder and settings stay.
If the new version comes with a new "wheels" folder, copy
that over too and delete the hidden ".venv" folder once.
