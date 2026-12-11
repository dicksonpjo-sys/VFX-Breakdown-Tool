==============================================================
  VFX BREAKDOWN TOOL  -  INSTALL AND USE GUIDE (Windows)
  Version 0.4
==============================================================

This tool makes VFX breakdown videos: the original plate plays,
each asset wipes in, then the final comp plays.
Everything runs on your own PC. Nothing is uploaded.

Setting it up takes about 10 minutes, once. Three steps.
FFmpeg (the program that reads and writes videos) is already
inside this ZIP. The only thing you install is Python.

What is in this ZIP:
  - README.txt          (this file)
  - VFXBreakdownTool    (the program folder)


--------------------------------------------------------------
NEW IN 0.4
--------------------------------------------------------------
 - One window holds every choice. The options pop-up after
   GENERATE is gone.
 - Four one-click presets: Clean, Clear change (the default),
   Showcase, Quick. Any change by hand shows "Custom".
 - Wipes are named by how they move: shape (hard edge, soft
   edge, angled, grading) and direction (Left -> Right ...).
 - Clear ending: a before | after split that sweeps, then the
   whole final comp.
 - QUICK PREVIEW makes a small video to check. GENERATE makes
   the real export. The quick preview is never the export.
 - A small preview inside the window plays what your video
   will do, the moment you open the tool. Pictures on every
   choice move when you point at them.
 - No colour is changed anywhere in a wipe any more (the old
   dimmed "before" side is gone).
 - Optional label bar (off by default): the shot name and stage
   in the breakdown part only, never on the final comp.


--------------------------------------------------------------
STEP 1.  INSTALL PYTHON 3.12   (about 3 minutes)
--------------------------------------------------------------
Python is the free engine the tool runs on.

 1. Open this link in your web browser. The installer
    downloads at once:
        https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe
 2. Open the downloaded file.
 3. Click "Install Now". Click "Yes" if Windows asks.
    (Do not change anything else. No tick box is needed.)
 4. When it says "Setup was successful", click "Close".


--------------------------------------------------------------
STEP 2.  UNZIP THE TOOL   (1 minute)
--------------------------------------------------------------
 1. Right-click this ZIP file and choose "Extract All...".
 2. Click "Extract". The folder opens by itself.
    (A simple place such as D:\VFX works well too.)
 3. Open the folder "VFXBreakdownTool".
    Inside you must see "run_windows.bat", a folder "wheels"
    and a folder "bin" that already holds ffmpeg.exe and
    ffprobe.exe. You do not need to copy anything.


--------------------------------------------------------------
STEP 3.  FIRST START   (1 to 3 minutes, only the first time)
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
    The desktop now has a "VFX Breakdown Tool" icon.

From now on, double-click that desktop icon (or
"run_windows.bat") to start the tool. It opens in a few seconds.


==============================================================
  HOW TO MAKE A BREAKDOWN
==============================================================
 1. Click "New" in the left column (or File > New project).
    Type a project name. Click OK. Type the first shot name,
    e.g. SH010. Click OK.
    More shots later: "+ Add shot".
 2. Drag your files onto the three panels:
      1  Plate       = the original plate (one video file)
      2  Assets      = the asset images or clips used in the shot
                       (PNG, JPG, TIFF, or video clips)
      3  Final comp  = the final comp (one video file)
    Each file shows a small picture and its details (codec,
    size, frame rate, length). Plate and final comp must have
    the same size and frame rate.
 3. Pick a preset in "Step 1": Clean, Clear change, Showcase
    or Quick. Or change any choice on the three tabs
    (Style & speed, Wipe, Add-ons). Every choice has a picture;
    point at it to see it move. Your choices are remembered
    for every shot.
 4. The small preview on the right plays your whole video from
    the choices you made. Click a part of the strip under it
    to jump there. The "Real video" time is the true length.
 5. Press QUICK PREVIEW to make a small, fast file to check
    (it sits next to the export and is never the export).
    Happy? Press GENERATE for the real export.
 6. Wait for the bar to finish. You can press Cancel any time.
    When it says "Final comp untouched, verified", the video
    is ready:
      "Open video"      plays it.
      "Show in folder"  opens the folder with the file selected.
 7. Click "Save" in the left column (or File > Save project)
    to save the project.

Where are the videos?
    In the project folder:  Projects \ <project> \ <shot> \ BREAKDOWN
    Each new render gets a new number (_v001, _v002 ...).
    Nothing is ever overwritten.

No text is drawn, unless you switch on the label bar; even
then the final comp section has none.

The final comp part of the video is copied exactly, not
re-encoded, and the tool checks this after every render.

If your screen is small, the window fits it. In "Fine-tune
numbers" you choose what happens: scroll the Shot settings, or
shrink everything to fit.


==============================================================
  IF SOMETHING GOES WRONG
==============================================================
Every message in the black window says which STEP to redo.

"Python was not found"
    Do STEP 1 again: install it with the default settings,
    then double-click run_windows.bat again.

"The bin folder is incomplete"
    Unzip the whole ZIP again (STEP 2). The bin folder must
    hold ffmpeg.exe and ffprobe.exe.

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
    The line under it says what is missing. Drop the missing
    file in.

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
