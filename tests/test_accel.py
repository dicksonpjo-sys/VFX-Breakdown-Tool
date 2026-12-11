"""v0.5 checkpoint 2: probe, encoder choice (card 4.2), hardware-decode gate, CPU fallback. No GPU needed."""
import subprocess
import time
from fractions import Fraction

import pytest

from breakdown_tool import accel, media


def info(codec, pix="yuv422p10le", profile="", br=0):
    return media.MediaInfo(path="x.mov", width=64, height=64, fps=Fraction(24), frame_count=1, codec_name=codec,
                           profile=profile, pix_fmt=pix, bit_rate=br, duration=1.0, container=".mov")


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.delenv("VFX_ACCEL", raising=False)
    monkeypatch.setattr(accel, "_cache", None)
    monkeypatch.setattr(accel, "_hw_ok", {})


def test_defaults_keep_v04():
    for r in (info("prores", profile="HQ"), info("h264", "yuv420p", "High", 8_000_000), info("hevc", "yuv420p", "Main")):
        base = media.encoder_args(r)
        assert media.encoder_args(r, fast=False, threads=None) == base
        assert media.encoder_args(r, threads=3) == base + ["-threads", "3"]


def test_probe_cpu_only_is_fast_and_never_an_error():
    t = time.time()
    p = accel.probe()
    assert time.time() - t < 3
    assert p.vendor == "" and p.speed_line() == "Speed: CPU only" and not p.hwdecode      # this machine has no GPU
    assert accel.probe() is p                                                            # cached


def test_prores_uses_prores_aw_same_profile():
    r = info("prores", "yuv422p10le", "HQ")
    a, b = media.encoder_args(r), media.encoder_args(r, fast=True)
    assert "prores_aw" in b and "prores_ks" not in b
    assert [x for x in b if x != "prores_aw"] == [x for x in a if x != "prores_ks"]       # profile, pix_fmt, vendor same
    assert "-vendor" in b and "apl0" in b
    for pix in ("yuv444p10le", "yuva444p10le"):
        assert "prores_aw" in media.encoder_args(info("prores", pix, "4444"), fast=True)
    odd = info("prores", "yuv422p", "HQ")                                                 # not supported by prores_aw
    assert media.encoder_args(odd, fast=True) == media.encoder_args(odd)


def test_fast_off_and_other_codecs_unchanged():
    d = info("dnxhd", "yuv422p")
    assert media.encoder_args(d, fast=True) == media.encoder_args(d)
    h = info("h264", "yuv420p", "High")                                                   # no GPU found: CPU
    assert media.encoder_args(h, fast=True) == media.encoder_args(h)


@pytest.mark.parametrize("vendor,enc,cq", [("nvenc", "h264_nvenc", ["-cq", "16"]), ("qsv", "h264_qsv", ["-global_quality", "16"]),
                                           ("amf", "h264_amf", ["-qp_i", "16", "-qp_p", "16"])])
def test_fake_gpu_h264_args(monkeypatch, vendor, enc, cq):
    monkeypatch.setenv("VFX_ACCEL", vendor)
    r = info("h264", "yuv420p", "High", br=0)
    a = media.encoder_args(r, fast=True)
    assert a[a.index("-c:v") + 1] == enc and accel.is_gpu(a)
    assert all(x in a for x in cq)                                    # no bit rate in the comp: quality matched to CRF 14
    a = media.encoder_args(info("h264", "yuv420p", "High", br=8_000_000), fast=True)
    assert a[a.index("-b:v") + 1] == "8000000" and a[a.index("-maxrate") + 1] == "12000000" and a[a.index("-bufsize") + 1] == "16000000"


def test_fake_gpu_only_when_it_matches_exactly(monkeypatch):
    monkeypatch.setenv("VFX_ACCEL", "nvenc")
    for bad in (info("h264", "yuv422p10le", "High 4:2:2"), info("h264", "yuv444p", "High 4:4:4 Predictive"),
                info("h264", "yuv420p10le", "High 10"), info("hevc", "yuv422p10le", "Main 4:2:2 10")):
        assert media.encoder_args(bad, fast=True) == media.encoder_args(bad)         # CPU
    a = media.encoder_args(info("hevc", "yuv420p10le", "Main 10"), fast=True)
    assert "hevc_nvenc" in a and "main10" in a and "hvc1" in a
    assert "hevc_nvenc" in media.encoder_args(info("hevc", "yuv420p", "Main"), fast=True)


def test_vendor_order_and_speed_line(monkeypatch):
    p = accel.Probe({"h264_amf", "h264_qsv", "h264_nvenc"})
    assert p.vendor == "NVIDIA" and "NVIDIA GPU found" in p.speed_line()
    assert accel.Probe({"hevc_amf", "h264_qsv"}).vendor == "Intel"
    assert accel.Probe({"h264_amf"}).vendor == "AMD"
    assert accel._gpu_for("h264", p) == "h264_nvenc"
    assert accel.MAX_GPU_ENCODERS == 2


def test_preview_encoder(monkeypatch):
    x = ["-c:v", "libx264", "-preset", "veryfast"]
    assert accel.preview_encoder_args(x, fast=True) == x                                  # no GPU
    monkeypatch.setenv("VFX_ACCEL", "qsv")
    assert accel.preview_encoder_args(x, fast=True)[1] == "h264_qsv"
    assert accel.preview_encoder_args(x, fast=False) == x


def test_cores_used_table():
    assert [accel.cores_used(65, n)[0] for n in (4, 8, 16, 24)] == [3, 5, 10, 16]
    assert accel.cores_used(25, 1)[0] == 1 and accel.cores_used(100, 4) == (4, 4)


def test_hwaccel_only_when_probe_passed_and_hash_equal(monkeypatch):
    h = info("h264", "yuv420p", "High")
    assert accel.hwaccel_args(h, True, accel.Probe(set(), hwdecode=False)) == []
    pr = accel.Probe({"h264_nvenc"}, hwdecode=True)
    monkeypatch.setattr(accel, "_frame_md5", lambda path, hw: "aa")
    assert accel.hwaccel_args(h, True, pr) == ["-hwaccel", "auto"]
    monkeypatch.setattr(accel, "_hw_ok", {})
    monkeypatch.setattr(accel, "_frame_md5", lambda path, hw: "bb" if hw else "aa")
    assert accel.hwaccel_args(h, True, pr) == []
    assert accel.hwaccel_args(h, False, pr) == []                                         # switch off: never
    assert accel.hwaccel_args(info("prores"), True, pr) == []                                   # ProRes: always CPU
    img = info("png"); img.is_image = True
    assert accel.hwaccel_args(img, True, pr) == []


def test_fallback_on_error_and_on_bad_verify(tmp_path):
    log = []
    calls = []

    def make(fast):
        calls.append(fast)
        if fast:
            raise RuntimeError("ffmpeg encoding failed")
        return "cpu-result"
    res, warns = accel.with_cpu_fallback(make, log=log.append)
    assert (res, calls, warns) == ("cpu-result", [True, False], [accel.FALLBACK_WARNING]) and "FAST PATH FAILED" in log[0]
    calls.clear()
    res, warns = accel.with_cpu_fallback(lambda f: calls.append(f) or f, check=lambda r: None if not r else "not identical", log=log.append)
    assert (res, calls, warns) == (False, [True, False], [accel.FALLBACK_WARNING])
    calls.clear()
    res, warns = accel.with_cpu_fallback(lambda f: calls.append(f) or "ok", check=lambda r: None)
    assert calls == [True] and warns == []


def test_fake_gpu_encoder_really_fails_here_then_cpu_works(tmp_path, monkeypatch):
    """With VFX_ACCEL=nvenc this machine's FFmpeg has no NVIDIA card, so the GPU encode truly fails; the fallback works."""
    monkeypatch.setenv("VFX_ACCEL", "nvenc")
    ref = info("h264", "yuv420p", "High")

    def make(fast):
        out = tmp_path / ("fast.mp4" if fast else "plain.mp4")
        cmd = [media.ffmpeg(), "-v", "error", "-nostdin", "-y", "-f", "lavfi", "-i", "testsrc=s=128x128:d=0.2:r=24",
               "-pix_fmt", "yuv420p", *media.encoder_args(ref, fast=fast), str(out)]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode:
            raise RuntimeError(r.stderr.decode(errors="replace"))
        return media.probe(str(out)).frame_count
    res, warns = accel.with_cpu_fallback(make, log=lambda t: None)
    assert res == 5 and warns == [accel.FALLBACK_WARNING]


def test_switch_off_means_no_gpu_anywhere(monkeypatch, shot_dir, tmp_path, capsys):
    """Dickson's rule: with fast_encoding off no ffmpeg command has -hwaccel, a GPU encoder or prores_aw."""
    import shutil
    from breakdown_tool import cli
    own = tmp_path / "own_shot"
    shutil.copytree(shot_dir, own)           # never write into the shared test shot
    shot_dir = own
    monkeypatch.setenv("VFX_ACCEL", "nvenc")
    cmds = []
    real_popen, real_run = subprocess.Popen, subprocess.run
    monkeypatch.setattr(subprocess, "Popen", lambda c, *a, **k: cmds.append(list(c)) or real_popen(c, *a, **k))
    monkeypatch.setattr(subprocess, "run", lambda c, *a, **k: cmds.append(list(c)) or real_run(c, *a, **k))
    rc = cli.main([str(shot_dir), "--template", "A", "--seed", "7", "--set", "fast_encoding=false"])
    assert rc == 0 and cmds, capsys.readouterr().out
    for c in cmds:
        text = " ".join(map(str, c))
        assert "-hwaccel" not in text and "_nvenc" not in text and "prores_aw" not in text, text
    h = info("h264", "yuv420p", "High")
    assert accel.hwaccel_args(h, False, accel.Probe({"h264_nvenc"}, hwdecode=True)) == []
    assert not accel.is_gpu(media.encoder_args(h, fast=False))


def test_hwdec_env_follows_the_switch(monkeypatch):
    monkeypatch.setenv("VFX_ACCEL", "nvenc")
    accel.set_hwdec_env(False)
    import os
    assert os.environ["VFX_HWDEC"] == "0"
    accel.set_hwdec_env(True)
    assert os.environ["VFX_HWDEC"] == "1"
    monkeypatch.delenv("VFX_ACCEL")
    monkeypatch.setattr(accel, "_cache", accel.Probe(set()))      # CPU only: never tried
    accel.set_hwdec_env(True)
    assert os.environ["VFX_HWDEC"] == "0"


def test_gpu_encoder_limits_workers_to_two(monkeypatch):
    from breakdown_tool import parallel
    r = info("h264", "yuv420p", "High")
    spec = parallel.EncodeSpec(fast=True, cpu_bound=True)
    assert parallel.encode_workers(16, spec, r) == 16                # no GPU: one x264 per core
    monkeypatch.setenv("VFX_ACCEL", "nvenc")
    assert parallel.encode_workers(16, spec, r) == accel.MAX_GPU_ENCODERS == 2
    assert parallel.encode_workers(16, parallel.EncodeSpec(fast=False, cpu_bound=True), r) == 16     # switch off
    assert parallel.encode_workers(1, spec, r) == 1
