"""Read one Cap MP4 with FFmpeg. Emit a stable manifest for Rust Anything."""
import array
import hashlib
import json
import math

from pathlib import Path
import subprocess
import sys


def inspect(source, mutate=False):
    parts = ("format=format_name,duration,start_time:"
             "stream=index,codec_type,codec_name,time_base,start_pts,duration_ts,"
             "sample_rate,channels,channel_layout,width,height,pix_fmt,avg_frame_rate,"
             "nb_frames,color_space,color_transfer,color_primaries:"
             "packet=stream_index,pts,duration")
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries", parts,
                             "-of", "json", "-i", source], check=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.stderr:
        raise RuntimeError(result.stderr.decode())
    data = json.loads(result.stdout)
    streams = data["streams"]
    if sorted(s["codec_type"] for s in streams) != ["audio", "video"]:
        raise ValueError("Expected exactly one audio and one video stream")
    for stream in streams:
        times = [(p["pts"], p.get("duration")) for p in data["packets"]
                 if p["stream_index"] == stream["index"]]
        if not times or int(stream["duration_ts"]) <= 0:
            raise ValueError("Empty stream")
        stream["packet_count"] = len(times)
        stream["packet_timing_sha256"] = hashlib.sha256(
            json.dumps(sorted(times), separators=(",", ":")).encode()).hexdigest()
    audio = next(s for s in streams if s["codec_type"] == "audio")
    result = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i",
                             source, "-map", "0:a:0", "-c:a", "pcm_f32le",
                             "-f", "f32le", "pipe:1"], check=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    if result.stderr:
        raise RuntimeError(result.stderr.decode())
    raw = result.stdout
    size = 4 * int(audio["channels"])
    if len(raw) < size or len(raw) % size:
        raise ValueError("Invalid PCM length")
    if mutate:
        # Flip the sign of exactly one decoded nonzero sample. Keep timing and size unchanged.
        offset = next(i for i in range(0,len(raw),4)
                      if int.from_bytes(raw[i:i+4], "little") & 0x7fffffff)
        raw = raw[:offset+3] + bytes([raw[offset+3] ^ 0x80]) + raw[offset+4:]
    floats = array.array("f", raw)
    if sys.byteorder != "little":
        floats.byteswap()
    if not all(math.isfinite(x) for x in floats) or not any(floats):
        raise ValueError("Non-finite or silent PCM")
    digest = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-xerror","-i",source,
                                      "-map","0:v:0","-c:v","copy","-f","hash","-hash","sha256","-"])
    if not digest.startswith(b'SHA256=') or len(digest.strip())!=71:
        raise ValueError("Invalid compressed video digest")
    return {"format":data["format"], "streams":streams,
            "video_payload_sha256":digest.decode().strip()[7:],
            "pcm_frames":len(raw)//size, "pcm_sha256":hashlib.sha256(raw).hexdigest()}


if __name__ == "__main__":
    variant, case = sys.argv[1:]
    folder = Path(__file__).resolve().parent
    jobs = json.loads((folder/"pairs.json").read_text())
    path = jobs[case]["before" if variant in ("negative", "overlay") else variant]
    if variant=="overlay":
        path = jobs["hidden-c2-1"]["before"]
    result = inspect(path, variant=="negative")
    report = json.dumps(result, indent=2, sort_keys=True)
    (folder/variant/(case+".json")).write_text(report+"\n")
    print(report)
