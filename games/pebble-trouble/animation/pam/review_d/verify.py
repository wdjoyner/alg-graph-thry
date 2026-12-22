"""Check the delivered edit, including decoded opening and zoom frames."""

import json
from pathlib import Path
import subprocess
import sys
import numpy as np


def check(path):
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        )
    )["streams"]
    video, audio = streams
    assert (video["width"], video["height"], video["r_frame_rate"]) == (
        1280,
        720,
        "30/1",
    )
    assert video["codec_name"] == "h264" and audio["codec_name"] == "aac"
    assert int(video["nb_frames"]) == 1402 and audio["sample_rate"] == "48000"
    for stream in streams:
        assert abs(float(stream["duration"]) - 1402 / 30) < 0.001

    def decode(start, count):
        data = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                str((start - 1) / 30),
                "-i",
                path,
                "-frames:v",
                str(count),
                "-f",
                "rawvideo",
                "-pix_fmt",
                "gray",
                "-",
            ]
        )
        return np.frombuffer(data, dtype=np.uint8).reshape(count, 720, 1280)

    opening = decode(1, 25).astype(float)
    # Separate entrances. The other actor's region should hold still.
    for x, first, last, hold in [(370, 0, 12, 24), (220, 12, 24, 0)]:
        patch = opening[:, 100:270, x - 50 : x + 50]
        change = np.abs(patch[first] - patch[last]).mean()
        still = np.abs(patch[hold] - patch[12]).mean()
        assert change > 10 and still < 2, (x, change, still)
    push = decode(1331, 72)
    assert len({frame.tobytes() for frame in push[:61]}) == 61
    assert np.abs(push[60:].astype(float) - push[60]).mean() < 1
    print(
        "Verified both entrances, 61 distinct push frames, title hold and stream durations."
    )


if __name__ == "__main__":
    check(Path(sys.argv[1]) / "Scene-1.mp4")
