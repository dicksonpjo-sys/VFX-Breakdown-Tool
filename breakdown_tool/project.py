"""Finding and checking the three folders: INPUT, ASSETS, OUTPUT.

A 'Shot' is the validated result: one plate, one or more assets, one final comp.
Problems are reported as plain-English messages the editor can act on.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .media import IMAGE_EXTENSIONS, VIDEO_EXTENSIONS, MediaInfo, probe

MEDIA_EXTENSIONS = VIDEO_EXTENSIONS | IMAGE_EXTENSIONS


def list_media(folder: Path) -> list[Path]:
    """All video / image files in a folder, sorted by name. Hidden files are skipped."""
    if not folder.exists():
        return []
    files = [p for p in sorted(folder.iterdir())
             if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in MEDIA_EXTENSIONS]
    return files


@dataclass
class Asset:
    info: MediaInfo
    name: str
    needs_upscale: bool = False      # smaller than the plate: will be scaled up (AI-department clips, etc.)
    anchor_frame: Optional[int] = None   # still assets: the plate frame it was made from (see matching.py)
    match_score: float = 0.0

    @property
    def path(self) -> str:
        return self.info.path


@dataclass
class Shot:
    plate: MediaInfo
    comp: MediaInfo
    assets: list[Asset]
    warnings: list[str] = field(default_factory=list)
    name: str = ""                   # the shot folder's name (e.g. SH0420); used by the optional label bar

    @property
    def width(self) -> int:
        return self.plate.width

    @property
    def height(self) -> int:
        return self.plate.height


class ShotError(Exception):
    """Something about the folders stops us from generating. The message is for the user."""


def load_shot(input_dir: Path, assets_dir: Path, output_dir: Path,
              plate_file: Optional[Path] = None, comp_file: Optional[Path] = None,
              asset_order: Optional[list] = None) -> Shot:
    """Read the three folders and return a validated Shot, or raise ShotError.

    If INPUT or OUTPUT holds several versions, the newest version is used (see projects.newest_version)
    unless plate_file / comp_file name a specific one.
    """
    from .projects import newest_version  # local import: projects.py imports this module too

    plates = list_media(input_dir)
    comps = list_media(output_dir)
    asset_files = list_media(assets_dir)
    if asset_order:                       # the list order is the reveal order (card 4.11); else name order
        from .projects import apply_order
        asset_files = apply_order(asset_files, asset_order)
    warnings: list[str] = []

    if len(plates) == 0:
        raise ShotError("The INPUT folder is empty. Drop the plate (one video file) into it.")
    if len(comps) == 0:
        raise ShotError("The OUTPUT folder is empty. Drop the final comp from Nuke into it.")
    if len(asset_files) == 0:
        raise ShotError("The ASSETS folder is empty. Drop at least one asset (stock clip, paint-over, PNG...) into it.")

    plate_path = plate_file or newest_version(plates)
    comp_path = comp_file or newest_version(comps)
    if len(plates) > 1:
        warnings.append(f"INPUT has {len(plates)} versions. Using {plate_path.name}.")
    if len(comps) > 1:
        warnings.append(f"OUTPUT has {len(comps)} versions. Using {comp_path.name}.")

    plate = probe(plate_path)
    comp = probe(comp_path)

    if plate.is_image:
        raise ShotError("The plate must be a video, not a still image.")
    if comp.is_image:
        raise ShotError("The final comp must be a video, not a still image.")

    # Hard rule 3 and 4: fps and resolution must match. We refuse rather than guess.
    if plate.fps != comp.fps:
        raise ShotError(f"Frame rate mismatch: plate is {plate.fps_float:g} fps, final comp is {comp.fps_float:g} fps. They must match.")
    if abs(plate.fps_float - 24.0) > 0.01:
        warnings.append(f"The plate is {plate.fps_float:g} fps, not 24. The breakdown will be exported at {plate.fps_float:g} fps to match it.")
    if (plate.width, plate.height) != (comp.width, comp.height):
        raise ShotError(f"Resolution mismatch: plate is {plate.width}x{plate.height}, final comp is {comp.width}x{comp.height}. They must match.")
    if plate.codec_name != comp.codec_name:
        warnings.append(f"Plate codec ({plate.codec_name}) differs from the final comp codec ({comp.codec_name}). "
                        f"The breakdown is exported with the final comp's codec so the comp can be copied untouched.")
    if plate.frame_count != comp.frame_count:
        warnings.append(f"The plate has {plate.frame_count} frames and the final comp {comp.frame_count}. "
                        f"The breakdown uses the shorter length for aligned sections.")

    assets: list[Asset] = []
    for f in asset_files:
        try:
            info = probe(f)
        except Exception as e:  # noqa: BLE001
            warnings.append(f"Skipped asset {f.name}: {e}")
            continue
        if info.width > plate.width or info.height > plate.height:
            warnings.append(f"Asset {f.name} is {info.width}x{info.height}, larger than the plate. "
                            f"It will be shown at 100% and cropped, never downscaled.")
        a = Asset(info=info, name=f.stem, needs_upscale=(info.width < plate.width or info.height < plate.height))
        if a.needs_upscale:
            warnings.append(f"Asset {f.name} is {info.width}x{info.height}. It will be upscaled to {plate.width}x{plate.height}.")
        if not info.is_image and info.fps != plate.fps:
            warnings.append(f"Asset {f.name} is {info.fps_float:g} fps. Its frames are used one-to-one at {plate.fps_float:g} fps.")
        assets.append(a)

    if not assets:
        raise ShotError("None of the files in ASSETS could be read as video or image.")

    return Shot(plate=plate, comp=comp, assets=assets, warnings=warnings, name=Path(input_dir).resolve().parent.name)
